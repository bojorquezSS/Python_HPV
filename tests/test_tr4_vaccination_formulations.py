"""Tr4 vaccination-only changes, exact legacy replay and Tr0 formula agreement."""
from dataclasses import asdict
import unittest

import numpy as np

from hpv.models.tr0.vaccination import female_coverage_and_rate as tr0_conversion
from hpv.models.tr4.vaccination import female_coverage_and_rate
from hpv.models.tr4.parameters import adapt_parameters
from hpv.models.tr4.central_inputs import central_inputs
from hpv.calibrations.tr4.selected import selected_simulation as science
from hpv.calibrations.tr4.selected.vaccination_formulations import annual_nodes, with_vaccination_formulation
from hpv.calibrations.tr4.selected.vaccination_simulation import replay_check
from hpv.calibrations.tr4.selected.comparison_sicam import _validate_prediction
from hpv.utils.vaccination import coverage_to_rate, vaccination_schedule


class Tr4VaccinationFormulationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.candidates = {label: science.load_candidate(label, vaccination_formulation="weighted_rate") for label in ("F1", "G")}

    def test_matches_validated_Tr0_conversion_and_no_second_weight(self):
        nodes = annual_nodes(np.arange(2016, 2024), vaccination_formulation="weighted_coverage")
        c, w = nodes["coverage_f"], nodes["weights"]
        for mode in ("weighted_rate", "weighted_coverage"):
            for duration in (1., 2.):
                expected = tr0_conversion(c, w, duration, formulation=mode)
                actual = female_coverage_and_rate(c, w, duration, formulation=mode)
                for first, second in zip(actual, expected):
                    np.testing.assert_array_equal(first, second)
        np.testing.assert_array_equal(nodes["effective_coverage_f"], c*w)
        np.testing.assert_array_equal(nodes["k_f"], coverage_to_rate(c*w))
        np.testing.assert_allclose(-np.expm1(-nodes["k_f"]), c*w, rtol=1e-14, atol=1e-16)
        self.assertFalse(np.allclose(nodes["k_f"], coverage_to_rate(c*w)*w))
        np.testing.assert_array_equal(nodes["weights"], nodes["P15_19_f"]/nodes["P15_49_f"])

    def test_legacy_nodes_exact_and_only_k_f_changes_at_every_annual_endpoint(self):
        for candidate in self.candidates.values():
            old = with_vaccination_formulation(candidate, vaccination_formulation="weighted_rate")
            new = with_vaccination_formulation(candidate, vaccination_formulation="weighted_coverage")
            again = with_vaccination_formulation(new, vaccination_formulation="weighted_coverage")
            np.testing.assert_array_equal(new["theta"], candidate["theta"])
            self.assertIs(new["inputs"].conditioning, candidate["inputs"].conditioning)
            for original, legacy, current, repeated in zip(candidate["inputs"].segments, old["inputs"].segments, new["inputs"].segments, again["inputs"].segments):
                np.testing.assert_array_equal(original.k_f, legacy.k_f)
                np.testing.assert_array_equal(current.k_f, repeated.k_f)
                self.assertIs(current.demographic, original.demographic)
                for i, year in enumerate(current.observations.years):
                    for offset in (0., .5, 1.):
                        args = (float(year-2016+offset), candidate["theta"])
                        c = candidate["inputs"].conditioning
                        p0 = science.f.segment_parameter_at(*args, original, c, i)
                        p1 = science.f.segment_parameter_at(*args, current, c, i)
                        values0, values1 = asdict(p0), asdict(p1)
                        values0.pop("k_f")
                        self.assertEqual(values1.pop("k_f"), new["vaccination_nodes"]["k_f"][year-2016])
                        self.assertEqual(values0, values1)

    def test_legacy_full_trajectories_and_saved_counts_reproduced_without_recalibration(self):
        for candidate in self.candidates.values():
            baseline = science.simulate_candidate(candidate)
            legacy = with_vaccination_formulation(candidate, vaccination_formulation="weighted_rate")
            explicit = science.simulate_candidate(legacy, vaccination_formulation="weighted_rate")
            differences = replay_check(candidate, baseline, explicit)
            self.assertTrue(all(value == 0. for value in differences.values()))
            current = science.simulate_candidate(candidate, vaccination_formulation="weighted_coverage")
            _validate_prediction(candidate, current)
            self.assertGreater(np.max(np.abs(current["states"]-baseline["states"])), .01)
            np.testing.assert_array_equal(current["states"][0], baseline["states"][0])
            np.testing.assert_allclose(current["states"][:, :6].sum(axis=1), 1., rtol=0, atol=1e-9)
            np.testing.assert_allclose(current["states"][:, 6:].sum(axis=1), 1., rtol=0, atol=1e-9)

    def test_general_Tr4_adapter_supports_explicit_formulation_and_legacy_default(self):
        general = central_inputs()
        schedule = vaccination_schedule(scenario="historical_then_fixed", case=0)
        legacy = adapt_parameters(general, vaccination_schedule=schedule, vaccination_formulation="weighted_rate")
        current = adapt_parameters(general, vaccination_schedule=schedule, vaccination_formulation="weighted_coverage")
        weights = general.inputs.original_data["demography"]["P15_19_f"] / general.inputs.original_data["demography"]["Nf_datos"]
        np.testing.assert_array_equal(legacy.values["k_f"], schedule.k_f*weights)
        np.testing.assert_array_equal(current.values["k_f"], coverage_to_rate(schedule.coverage_f*weights))
        for name in legacy.values:
            if name != "k_f":
                np.testing.assert_array_equal(legacy.values[name], current.values[name])
        self.assertEqual(legacy.vaccination_formulation, "weighted_rate")
        self.assertEqual(current.vaccination_formulation, "weighted_coverage")
        for year in range(1, 8):
            self.assertEqual(current.at_time(year).k_f, current.values["k_f"][year])

    def test_invalid_formulation_and_missing_original_coverages_rejected(self):
        with self.assertRaises(ValueError):
            female_coverage_and_rate(.5, .2, formulation="bad")
        with self.assertRaises(ValueError):
            annual_nodes(np.arange(2017, 2024), vaccination_formulation="weighted_coverage")
        for coverage, weight, duration in ((1., .2, 1.), (.5, 2., 1.), (.5, .2, 0.)):
            with self.assertRaises(ValueError):
                female_coverage_and_rate(coverage, weight, duration, formulation="weighted_coverage")
        with self.assertRaisesRegex(ValueError, "original coverages"):
            adapt_parameters(central_inputs(), k_f=.1, vaccination_source="test", vaccination_formulation="weighted_coverage")


if __name__ == "__main__":
    unittest.main()
