"""Equivalencia de progresión, reconstrucción y CI de la carpeta 9."""
from copy import deepcopy
from decimal import Decimal, ROUND_HALF_UP
from fractions import Fraction
from pathlib import Path
import re
import sys
import unittest
from unittest.mock import patch

import numpy as np
from numpy.testing import assert_allclose, assert_array_equal
from scipy.io import loadmat

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from hpv.parameters.demography import calculate_demography
from hpv.parameters.transmission import calculate_transmission
from hpv.parameters.progression import (
    original_observations, calculate_progression,
    calculate_initial_conditions, extract_a2_2022,
)

FIXTURE = Path(__file__).parent / "fixtures" / "demography"
RTOL = 1e-13
ATOL = 1e-15

class ProgressionEquivalenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.reference = loadmat(FIXTURE / "BD_Rev_2016a2040.mat", simplify_cells=True)
        cls.a2 = loadmat(FIXTURE / "BD_Rev_A2.mat", simplify_cells=True)
        cls.source = (FIXTURE / "main_BD_ParamRev2016_2040.m.txt").read_text(encoding="utf-8-sig")

    def test_every_observed_count_and_time_axis_matches_source(self):
        observed = original_observations()
        assert_array_equal(observed.years, np.arange(2016, 2024))
        assert_array_equal(observed.cc_years, np.arange(2017, 2024))
        for name in ("Pob_F", "casos_HPV_f", "casos_LSIL", "casos_HSIL", "casos_CC"):
            match = re.search(r"SICAM\." + name + r"\s*=\s*\[(.*?)\];", self.source, re.S)
            self.assertIsNotNone(match)
            content = re.sub(r"%[^\n]*", "", match.group(1))
            expected = [int(value) for value in re.findall(r"\d+", content)]
            with self.subTest(observation=name):
                assert_array_equal(getattr(observed, name), expected)
        rate = re.search(r"SICAM\.tasa_CC_2016\s*=\s*([\d.]+)\s*;", self.source)
        self.assertEqual(observed.tasa_CC_2016, float(rate.group(1)))
        self.assertEqual(observed.casos_CC.shape, (7,))

    def test_all_24_historical_progression_rates_against_matlab(self):
        result = calculate_progression()
        self.assertEqual(set(result.pf), {"PL", "PH", "PrC", "rL", "rH"})
        assert_array_equal(result.years, np.arange(2016, 2024))
        for name in ("PL", "PH", "PrC"):
            with self.subTest(parameter=name):
                self.assertEqual(result.pf[name].shape, (8,))
                self.assertEqual(self.reference["pf"][name].shape, (25,))
                assert_allclose(result.pf[name], self.reference["pf"][name][:8],
                                rtol=RTOL, atol=ATOL)
        # Preserve the original unrestricted ratios, including values above 1.
        self.assertGreater(result.pf["PL"][6], 1)
        self.assertGreater(result.pf["PrC"][4], 1)

    def test_regression_constants_against_matlab_and_source(self):
        result = calculate_progression()
        for name in ("rL", "rH"):
            with self.subTest(parameter=name):
                assert_allclose(result.pf[name], self.reference["pf"][name],
                                rtol=RTOL, atol=ATOL)
                value = re.search(r"pf\." + name + r"\s*=\s*([\d.]+)\s*;", self.source)
                self.assertEqual(result.pf[name], float(value.group(1)))

    def test_cc_reconstruction_and_complete_series_independently(self):
        observed = original_observations()
        result = calculate_progression(observed)
        raw = Decimal("6.08") * int(observed.Pob_F[0]) / Decimal("100000")
        self.assertEqual(raw, Decimal("1374.369408"))
        expected = float(raw.quantize(Decimal("1"), rounding=ROUND_HALF_UP))
        self.assertEqual(expected, 1374)
        self.assertEqual(result.reconstructed.casos_CC_2016, expected)
        self.assertEqual(result.reconstructed.tasa_CC_2016, observed.tasa_CC_2016)
        assert_array_equal(result.reconstructed.casos_CC_completo,
                           np.concatenate(([expected], observed.casos_CC)))
        # Independent consistency with the final quantity stored by MATLAB.
        assert_allclose(result.reconstructed.casos_CC_2016 / observed.casos_HSIL[0],
                        self.reference["pf"]["PrC"][0], rtol=RTOL, atol=ATOL)

    def test_reconstruction_uses_matlab_rounding_at_half_ties(self):
        for rate, expected in ((2.5, 3.0), (-2.5, -3.0)):
            observed = original_observations()
            observed.Pob_F[0] = 100000
            observed.tasa_CC_2016 = rate
            with self.subTest(rate=rate):
                result = calculate_progression(observed)
                self.assertEqual(result.reconstructed.casos_CC_2016, expected)
        # Artificial inputs test numerical semantics, not epidemiological scenarios.

    def test_all_cc_incidences_against_exact_rational_values(self):
        observed = original_observations()
        result = calculate_progression(observed)
        expected_counts = [1374] + observed.casos_CC.tolist()
        expected = np.array([
            float(Fraction(int(count), int(pop)) * 100000)
            for count, pop in zip(expected_counts, observed.Pob_F)
        ])
        self.assertEqual(set(result.tasa), {"CC"})
        assert_allclose(result.tasa["CC"], expected, rtol=RTOL, atol=ATOL)
        # Rounding the reconstructed count means this need not equal exactly 6.08.
        self.assertNotEqual(result.tasa["CC"][0], observed.tasa_CC_2016)

    def test_all_initial_conditions_and_order_against_matlab(self):
        initial = calculate_initial_conditions()
        self.assertEqual(initial.year, 2016)
        self.assertEqual(set(initial.pf), {"CI_Sf", "CI_Vf", "CI_If", "CI_L", "CI_H", "CI_C"})
        self.assertEqual(set(initial.pm), {"CI_Sm", "CI_Vm", "CI_Im"})
        names = (
            ("pf", "CI_Sf"), ("pf", "CI_Vf"), ("pf", "CI_If"),
            ("pf", "CI_L"), ("pf", "CI_H"), ("pf", "CI_C"),
            ("pm", "CI_Sm"), ("pm", "CI_Vm"), ("pm", "CI_Im"),
        )
        expected = np.array([self.reference[group][name] for group, name in names])
        self.assertEqual(initial.Compartimento, ("Sf", "Vf", "If", "L", "H", "C", "Sm", "Vm", "Im"))
        for group, name in names:
            with self.subTest(condition=group + "." + name):
                assert_allclose(getattr(initial, group)[name], self.reference[group][name],
                                rtol=RTOL, atol=ATOL)
        assert_allclose(initial.CI, expected, rtol=RTOL, atol=ATOL)
        assert_allclose(np.sum(initial.CI[:6]), self.reference["pf"]["N0F"], rtol=0, atol=1e-6)
        assert_allclose(np.sum(initial.CI[6:]), self.reference["pm"]["N0M"], rtol=0, atol=1e-6)

    def test_initial_presentation_rounding_independent_of_implementation(self):
        initial = calculate_initial_conditions()
        names = (("pf", "CI_Sf"), ("pf", "CI_Vf"), ("pf", "CI_If"),
                 ("pf", "CI_L"), ("pf", "CI_H"), ("pf", "CI_C"),
                 ("pm", "CI_Sm"), ("pm", "CI_Vm"), ("pm", "CI_Im"))
        expected = np.array([
            float(Decimal(str(float(self.reference[group][name]) * 1e5))
                  .quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))
            for group, name in names
        ])
        assert_allclose(initial.CI_100mil, expected, rtol=0, atol=1e-12)

    def test_a2_2022_exports_exactly_the_original_progression_field(self):
        result = calculate_progression()
        extracted = extract_a2_2022(result)
        self.assertEqual(set(extracted), {"A2_2022_pf"})
        self.assertEqual(set(extracted["A2_2022_pf"]), {"PrC"})
        assert_allclose(extracted["A2_2022_pf"]["PrC"], self.a2["A2_2022_pf"]["PrC"],
                        rtol=RTOL, atol=ATOL)
        for name in ("PL", "PH", "PrC"):
            assert_allclose(result.pf[name][6], self.reference["pf"][name][6],
                            rtol=RTOL, atol=ATOL)

    def test_changed_observations_recalculate_dependencies_without_file_reads(self):
        baseline = calculate_progression()
        for changed_field in ("casos_HPV_f", "casos_LSIL", "casos_HSIL", "casos_CC"):
            observed = original_observations()
            getattr(observed, changed_field)[:] *= 2
            with (
                patch("builtins.open", side_effect=AssertionError("Unexpected file read")),
                patch.object(Path, "open", side_effect=AssertionError("Unexpected file read")),
                patch("scipy.io.loadmat", side_effect=AssertionError("Unexpected MAT read")),
            ):
                result = calculate_progression(observed)
            factors = {"PL": np.ones(8), "PH": np.ones(8), "PrC": np.ones(8)}
            if changed_field == "casos_HPV_f":
                factors["PL"] *= 0.5
            elif changed_field == "casos_LSIL":
                factors["PL"] *= 2
                factors["PH"] *= 0.5
            elif changed_field == "casos_HSIL":
                factors["PH"] *= 2
                factors["PrC"] *= 0.5
            else:
                factors["PrC"][1:] *= 2
            for name, factor in factors.items():
                with self.subTest(changed=changed_field, parameter=name):
                    assert_allclose(result.pf[name], baseline.pf[name] * factor,
                                    rtol=RTOL, atol=ATOL)

    def test_initial_conditions_reuse_inputs_without_mutation_or_files(self):
        from hpv.parameters.demography import original_inputs
        from hpv.parameters.initial_conditions import COVERAGE_2012
        data = original_inputs()
        demography = calculate_demography(data)
        before_d = deepcopy(demography)
        before_counts = deepcopy(data.pob)
        with (
            patch("builtins.open", side_effect=AssertionError("Unexpected file read")),
            patch.object(Path, "open", side_effect=AssertionError("Unexpected file read")),
            patch("scipy.io.loadmat", side_effect=AssertionError("Unexpected MAT read")),
        ):
            result = calculate_initial_conditions(
                demography, demographic_inputs=data,
                coverage=2*COVERAGE_2012, CI_If=0.03, CI_Im=0.06)
        expected_vf = (data.pob["P15_19_f"][0]/5/data.pob["Nf_datos"][0])*(2*COVERAGE_2012)
        self.assertEqual(result.pf["CI_Vf"], expected_vf)
        self.assertEqual(result.pf["CI_If"], 0.03)
        self.assertEqual(result.pm["CI_Im"], 0.06)
        assert_allclose(np.sum(result.CI[:6]), demography.pf["N0F"], rtol=0, atol=1e-6)
        assert_allclose(np.sum(result.CI[6:]), demography.pm["N0M"], rtol=0, atol=1e-6)
        for group in ("pf", "pm"):
            for key, value in getattr(before_d, group).items():
                assert_array_equal(getattr(demography, group)[key], value)
        for key,value in before_counts.items():
            assert_array_equal(data.pob[key],value)

    def test_inputs_and_results_are_not_shared_or_mutated(self):
        first, second = original_observations(), original_observations()
        before = deepcopy(first)
        result = calculate_progression(first)
        for name in ("years", "cc_years", "Pob_F", "casos_HPV_f", "casos_LSIL", "casos_HSIL", "casos_CC"):
            assert_array_equal(getattr(first, name), getattr(before, name))
        first.casos_CC[0] = 0
        self.assertNotEqual(second.casos_CC[0], 0)
        self.assertNotEqual(result.reconstructed.casos_CC_completo[1], 0)
        first.years[0] = 2000
        self.assertEqual(result.years[0], 2016)
        result.pf["PL"][0] = -1
        self.assertGreater(calculate_progression().pf["PL"][0], 0)

    def test_years_and_shapes_cannot_silently_misalign(self):
        for name in ("years", "cc_years"):
            observed = original_observations()
            getattr(observed, name)[0] -= 1
            with self.subTest(axis=name), self.assertRaises(ValueError):
                calculate_progression(observed)
        for name in ("Pob_F", "casos_HPV_f", "casos_LSIL", "casos_HSIL", "casos_CC"):
            observed = original_observations()
            setattr(observed, name, getattr(observed, name)[:, None])
            with self.subTest(series=name), self.assertRaises(ValueError):
                calculate_progression(observed)

if __name__ == "__main__":
    unittest.main()
