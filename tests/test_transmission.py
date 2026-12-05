"""Transmisión histórica: todas las posiciones se verifican, sin ejecutar MATLAB."""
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
from hpv.parameters.transmission import (
    calculate_transmission, original_observations, extract_a2_2022,
    extract_a2_2022_matlab, MATLAB_INCIDENCE_NAMES,
)

# Misma fuente/version y bases que demography; no se duplican referencias.
FIXTURE = Path(__file__).parent / "fixtures" / "demography"
RTOL = 1e-13
ATOL = 1e-15

class TransmissionEquivalenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.reference = loadmat(FIXTURE / "BD_Rev_2016a2040.mat", simplify_cells=True)
        cls.a2 = loadmat(FIXTURE / "BD_Rev_A2.mat", simplify_cells=True)
        cls.source = (FIXTURE / "main_BD_ParamRev2016_2040.m.txt").read_text(encoding="utf-8-sig")

    def test_observations_match_all_source_counts(self):
        observed = original_observations()
        assert_array_equal(observed.years, np.arange(2016, 2024))
        for name in ("Pob_F", "Pob_M", "casos_HPV_f"):
            match = re.search(r"SICAM\." + name + r"\s*=\s*\[(.*?)\];", self.source, re.S)
            self.assertIsNotNone(match)
            content = re.sub(r"%[^\n]*", "", match.group(1))
            expected = [int(value) for value in re.findall(r"\d+", content)]
            with self.subTest(series=name):
                assert_array_equal(getattr(observed, name), expected)

    def test_all_historical_betas_against_matlab(self):
        result = calculate_transmission()
        for group, key in (("pf", "incidence_f"), ("pm", "incidence_m")):
            with self.subTest(parameter=group + "." + key):
                actual = getattr(result, group)[key]
                self.assertEqual(actual.shape, (8,))
                # MATLAB stores historical + future. Only 2016-2023 migrated.
                self.assertEqual(self.reference[group][MATLAB_INCIDENCE_NAMES.get(key, key)].shape, (25,))
                assert_allclose(actual, self.reference[group][MATLAB_INCIDENCE_NAMES.get(key, key)][:8],
                                rtol=RTOL, atol=ATOL)
        assert_array_equal(result.years, np.arange(2016, 2024))

    def test_all_fixed_parameters_against_matlab_and_source(self):
        result = calculate_transmission()
        expected_fields = {
            "pf": {"gammaf"},
            "pm": {"gammam", "gammamR", "gammamL"},
            "pV": {"eV"},
        }
        for group, names in expected_fields.items():
            for name in names:
                with self.subTest(parameter=group + "." + name):
                    actual = getattr(result, group)[name]
                    assert_allclose(actual, self.reference[group][name], rtol=RTOL, atol=ATOL)
                    expression = re.search(
                        re.escape(group + "." + name) + r"\s*=\s*([\d.]+)\s*;",
                        self.source,
                    )
                    self.assertIsNotNone(expression)
                    self.assertEqual(actual, float(expression.group(1)))
        self.assertEqual(set(result.pf), expected_fields["pf"] | {"incidence_f"})
        self.assertEqual(set(result.pm), expected_fields["pm"] | {"incidence_m"})
        self.assertEqual(set(result.pV), expected_fields["pV"])

    def test_male_estimates_and_incidences_against_exact_rational_values(self):
        # The .mat saves final betas, not SICAM/tasa intermediates.
        # Verify all intermediate values independently using exact fractions.
        observed = original_observations()
        result = calculate_transmission(observed)
        self.assertEqual(result.estimated.factor_HPV_m, float(Fraction(27, 20)))
        expected_cases = np.array([
            float(Fraction(int(count)) * Fraction(27, 20))
            for count in observed.casos_HPV_f
        ])
        assert_allclose(result.estimated.casos_HPV_m, expected_cases, rtol=RTOL, atol=ATOL)
        for sex, populations, factor in (
            ("f", observed.Pob_F, Fraction(1)),
            ("m", observed.Pob_M, Fraction(27, 20)),
        ):
            with self.subTest(incidence=sex):
                expected = np.array([
                    float(Fraction(int(count), int(population)) * factor * 100000)
                    for count, population in zip(observed.casos_HPV_f, populations)
                ])
                assert_allclose(result.tasa["HPV_" + sex], expected, rtol=RTOL, atol=ATOL)

    def test_a2_all_transmission_fields_against_matlab(self):
        result = extract_a2_2022(calculate_transmission())
        self.assertEqual(set(result["A2_2022_pf"]), {"gammaf", "incidence_f"})
        self.assertEqual(set(result["A2_2022_pm"]),
                         {"gammam", "gammamR", "gammamL", "incidence_m"})
        for group, values in result.items():
            for field, value in values.items():
                with self.subTest(parameter=group + "." + field):
                    assert_allclose(value, self.a2[group][MATLAB_INCIDENCE_NAMES.get(field, field)], rtol=RTOL, atol=ATOL)

    def test_recalculates_from_changed_observations_without_files(self):
        baseline = calculate_transmission()
        observed = original_observations()
        observed.casos_HPV_f *= 2
        with (
            patch("builtins.open", side_effect=AssertionError("Unexpected file read")),
            patch.object(Path, "open", side_effect=AssertionError("Unexpected file read")),
            patch("scipy.io.loadmat", side_effect=AssertionError("Unexpected MAT read")),
        ):
            changed = calculate_transmission(observed)
        assert_allclose(changed.estimated.casos_HPV_m,
                        baseline.estimated.casos_HPV_m * 2, rtol=RTOL, atol=ATOL)
        for sex, group in (("f", "pf"), ("m", "pm")):
            assert_allclose(changed.tasa["HPV_" + sex],
                            baseline.tasa["HPV_" + sex] * 2, rtol=RTOL, atol=ATOL)
            assert_allclose(getattr(changed, group)["incidence_" + sex],
                            getattr(baseline, group)["incidence_" + sex] * 2,
                            rtol=RTOL, atol=ATOL)
        self.assertEqual(changed.pf["gammaf"], baseline.pf["gammaf"])
        self.assertEqual(changed.pV, baseline.pV)

    def test_inputs_are_not_mutated_or_shared(self):
        first, second = original_observations(), original_observations()
        before = {name: getattr(first, name).copy()
                  for name in ("years", "Pob_F", "Pob_M", "casos_HPV_f")}
        result = calculate_transmission(first)
        for name, expected in before.items():
            assert_array_equal(getattr(first, name), expected)
        first.Pob_F[0] = 0
        self.assertNotEqual(second.Pob_F[0], 0)
        first.years[0] = 2000
        self.assertEqual(result.years[0], 2016)
        result.pf["incidence_f"][0] = -1
        self.assertGreater(calculate_transmission().pf["incidence_f"][0], 0)

    def test_time_axis_and_shapes_are_explicit(self):
        observed = original_observations()
        observed.years[0] = 2015
        with self.assertRaises(ValueError):
            calculate_transmission(observed)
        for name in ("Pob_F", "Pob_M", "casos_HPV_f"):
            observed = original_observations()
            setattr(observed, name, getattr(observed, name)[:, None])
            with self.subTest(series=name), self.assertRaises(ValueError):
                calculate_transmission(observed)

if __name__ == "__main__":
    unittest.main()
