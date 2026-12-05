"""Focused Tr8 transfer, shared-state equivalence and output isolation checks."""
from contextlib import redirect_stdout
from dataclasses import asdict
from datetime import datetime
from io import StringIO
import copy
import csv
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import numpy as np

from hpv.calibrations.tr8 import selected_waning as experiment


class Tr8SelectedWaningTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.candidate = experiment.tr6.selected.load_candidate("F1")
        cls.omega = experiment.tr6.omega_rates()["A16"]
        cls.reference = experiment.tr6.simulate_transfer(cls.candidate, cls.omega)
        cls.result = experiment.simulate_transfer(cls.candidate, cls.omega)

    def test_nine_state_integration_shared_states_Vm_and_incidence(self):
        differences = experiment.verify_equivalence(self.candidate, self.reference, self.result)
        self.assertEqual(self.result["states"].shape, (801, 9))
        self.assertLessEqual(differences["max_abs_Vm"], experiment.VM_ATOL)
        np.testing.assert_array_equal(experiment.initial_vector(self.candidate)[experiment.SHARED], self.reference["states"][0])
        obs = self.candidate["inputs"].observations
        np.testing.assert_array_equal(self.result["counts"], self.result["annual_normalized"] * obs.denominators[:, None])
        experiment.tr6._validate_prediction(self.candidate, experiment.shared_result(self.result))
        rows = list(csv.DictReader(StringIO(experiment.tr6._prediction_csv(self.candidate, self.result).decode())))
        self.assertEqual(len(rows), 32)
        self.assertEqual(sum(row["included"] == "True" for row in rows), 31)
        self.assertEqual(rows[3]["indicator"], "CC")
        self.assertEqual(rows[3]["observed"], "")

    def test_all_provider_values_preserved_including_annual_endpoints(self):
        for label in ("F1", "G"):
            candidate = experiment.tr6.selected.load_candidate(label)
            for omega in experiment.tr6.omega_rates().values():
                original = experiment.tr6.parameter_provider(candidate, omega)
                provide = experiment.parameter_provider(candidate, omega)
                for segment in candidate["inputs"].segments:
                    for i, year in enumerate(segment.observations.years):
                        for offset in (0., .5, 1.):
                            args = (float(year - 2016 + offset), candidate["theta"], segment, candidate["inputs"].conditioning, i)
                            p6, p8 = original(*args), provide(*args)
                            values = asdict(p8)
                            self.assertEqual(values.pop("k_m"), 0.)
                            self.assertEqual(values, asdict(p6))
                            state = experiment.initial_vector(candidate)
                            expected = experiment.tr6.engine.family.incidence_flows(state[experiment.SHARED], p6)
                            np.testing.assert_array_equal(experiment.incidence_flows(state, p8), expected)

    def test_significant_state_count_or_Vm_difference_rejected(self):
        for field, index in (("states", (1, 0)), ("counts", (0, 0)), ("states", (1, 7))):
            result = copy.deepcopy(self.result)
            result[field][index] += 1.
            with self.assertRaisesRegex(ValueError, "equivalence failed"):
                experiment.verify_equivalence(self.candidate, self.reference, result)

    def test_failed_equivalence_generates_no_figures_or_results(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "not_created"
            with patch.object(experiment, "OUTPUT", output), \
                 patch.object(experiment.tr6, "simulate_transfer", return_value=self.reference), \
                 patch.object(experiment, "simulate_transfer", return_value=self.result), \
                 patch.object(experiment, "verify_equivalence", side_effect=ValueError("equivalence failed")), \
                 patch.object(experiment.tr6, "make_figure", side_effect=AssertionError("Must not plot")), \
                 redirect_stdout(StringIO()):
                with self.assertRaisesRegex(ValueError, "equivalence failed"):
                    experiment.run()
            self.assertFalse(output.exists())

    def test_same_second_uses_extra_identifier_and_preserves_existing_files(self):
        with tempfile.TemporaryDirectory() as directory:
            parent = Path(directory)
            previous = parent / "old.csv"
            previous.write_bytes(b"previous results")
            with patch.object(experiment, "OUTPUT", parent), patch.object(experiment, "datetime") as clock:
                clock.now.return_value = datetime(2026, 11, 12, 15, 30, 0)
                first = experiment.create_run_directory()
                second = experiment.create_run_directory()
            self.assertEqual(first.name, "run_20261112_153000")
            self.assertEqual(second.name, "run_20261112_153000_01")
            self.assertEqual(previous.read_bytes(), b"previous results")
            self.assertEqual(list(first.iterdir()), [])
            self.assertEqual(list(second.iterdir()), [])


if __name__ == "__main__":
    unittest.main()
