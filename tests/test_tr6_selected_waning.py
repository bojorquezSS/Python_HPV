"""Focused fixed-parameter transfer, incidence and fail-closed checks."""
from dataclasses import asdict
from contextlib import redirect_stdout
from datetime import datetime
from io import StringIO
import copy
import csv
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import numpy as np

from hpv.calibrations.tr6 import selected_waning as experiment


class SelectedWaningTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.candidates = {label: experiment.selected.load_candidate(label) for label in ("F1", "G")}
        cls.references, cls.zeros = {}, {}
        for label, candidate in cls.candidates.items():
            cls.references[label] = experiment.selected.simulate_candidate(candidate)
            cls.zeros[label] = experiment.simulate_transfer(candidate, 0.)

    def test_zero_waning_recovers_all_states_and_32_annual_predictions(self):
        for label, candidate in self.candidates.items():
            with self.subTest(candidate=label):
                differences = experiment.verify_equivalence(candidate, self.references[label], self.zeros[label])
                self.assertEqual(self.zeros[label]["states"].shape, (801, 8))
                self.assertEqual(self.zeros[label]["counts"].shape, (8, 4))
                self.assertTrue(all(np.isfinite(list(differences.values()))))

    def test_every_instantaneous_parameter_and_only_waning_flow_transferred(self):
        rates = experiment.omega_rates()
        for candidate in self.candidates.values():
            theta = candidate["theta"].copy()
            c = candidate["inputs"].conditioning
            for omega in rates.values():
                provider = experiment.parameter_provider(candidate, omega)
                for segment in candidate["inputs"].segments:
                    for i, year in enumerate(segment.observations.years):
                        for offset in (0., .5, 1.):
                            t = float(year - 2016 + offset)
                            original = experiment.engine.family.segment_parameter_at(t, theta, segment, c, i)
                            transferred = provider(t, theta, segment, c, i)
                            values = asdict(transferred)
                            self.assertEqual(values.pop("omega"), omega)
                            self.assertEqual(values, asdict(original))
                            x = np.array([.6, .2, .1, .04, .03, .03, .8, .2])
                            common = dict(demography_mode="constant_population_differentiated")
                            delta = experiment.tr6_derivatives(x, transferred, **common) - experiment.engine.family.derivatives(x, original, **common)
                            np.testing.assert_allclose(delta, np.r_[omega*x[1], -omega*x[1], np.zeros(6)], rtol=0, atol=1e-15)
            np.testing.assert_array_equal(theta, candidate["theta"])

    def test_accumulators_denominators_missing_CC_and_existing_objective(self):
        for label, candidate in self.candidates.items():
            result = self.zeros[label]
            obs = candidate["inputs"].observations
            np.testing.assert_array_equal(result["counts"], result["annual_normalized"] * obs.denominators[:, None])
            experiment._validate_prediction(candidate, result)
            rows = list(csv.DictReader(StringIO(experiment._prediction_csv(candidate, result).decode())))
            self.assertEqual(len(rows), 32)
            self.assertEqual(sum(row["included"] == "True" for row in rows), 31)
            self.assertEqual((rows[3]["year"], rows[3]["indicator"], rows[3]["observed"]), ("2016", "CC", ""))
            metrics = experiment.descriptive_errors(candidate, result)
            expected = candidate["module"].objectives(result["counts"], obs, "B_temporal")
            self.assertEqual(metrics["J_bal"], expected["J_bal"])
            self.assertEqual(metrics["observations"], 31)

    def test_failed_equivalence_stops_before_positive_omega_or_output(self):
        candidate = self.candidates["F1"]
        corrupted = copy.deepcopy(self.zeros["F1"])
        corrupted["counts"][0, 0] += 1.
        with self.assertRaisesRegex(ValueError, "equivalence failed"):
            experiment.verify_equivalence(candidate, self.references["F1"], corrupted)
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "not_created"
            with patch.object(experiment, "OUTPUT", output), \
                 patch.object(experiment.selected, "load_candidate", side_effect=self.candidates.__getitem__), \
                 patch.object(experiment.selected, "simulate_candidate", return_value=self.references["F1"]), \
                 patch.object(experiment, "simulate_transfer", return_value=corrupted), \
                 patch.object(experiment, "omega_rates", side_effect=AssertionError("Must stop before positive omega")):
                with self.assertRaisesRegex(ValueError, "equivalence failed"):
                    experiment.run()
            self.assertFalse(output.exists())

    def test_existing_results_rejected_before_loading_or_simulating(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory)
            (output / "previous.csv").write_bytes(b"original")
            with patch.object(experiment, "new_run_path", return_value=output), \
                 patch.object(experiment.selected, "load_candidate", side_effect=AssertionError("Must not load")):
                with self.assertRaises(FileExistsError):
                    experiment.run()
            self.assertEqual((output / "previous.csv").read_bytes(), b"original")


class RunDirectoryTests(unittest.TestCase):
    """Output organization only; all scientific execution is mocked."""

    def test_repeated_runs_preserve_existing_results_and_use_separate_folders(self):
        candidates = {label: experiment.selected.load_candidate(label) for label in ("F1", "G")}
        counts = np.ones((8, 4))
        result = {"counts": counts, "checks": {}}
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory)
            previous = output / "F1_A16_B16_vs_SICAM.png"
            previous.write_bytes(b"previous figure")
            moments = [datetime(2026, 11, 12, 15, 30, 0, 1), datetime(2026, 11, 12, 15, 30, 0, 2)]
            with patch.object(experiment, "OUTPUT", output), \
                 patch.object(experiment, "datetime") as clock, \
                 patch.object(experiment.selected, "load_candidate", side_effect=candidates.__getitem__), \
                 patch.object(experiment.selected, "simulate_candidate", return_value=result), \
                 patch.object(experiment, "simulate_transfer", return_value=result), \
                 patch.object(experiment, "verify_equivalence", return_value={}), \
                 patch.object(experiment, "omega_rates", return_value={"A16": .1, "B16": .2}), \
                 patch.object(experiment, "descriptive_errors", return_value={}), \
                 patch.object(experiment, "_prediction_csv", return_value=b"csv"), \
                 patch.object(experiment, "make_figure", return_value=b"png"), \
                 redirect_stdout(StringIO()):
                clock.now.side_effect = moments
                first = Path(experiment.run()["output"])
                second = Path(experiment.run()["output"])
            self.assertNotEqual(first, second)
            for folder in (first, second):
                self.assertEqual(folder.parent, output)
                self.assertTrue(folder.name.startswith("run_20261112_153000_"))
                self.assertEqual(len(list(folder.iterdir())), 6)
            self.assertEqual(previous.read_bytes(), b"previous figure")

    def test_run_collision_rejected_before_scientific_execution(self):
        with tempfile.TemporaryDirectory() as directory:
            destination = Path(directory) / "run_existing"
            destination.mkdir()
            with patch.object(experiment, "new_run_path", return_value=destination), \
                 patch.object(experiment.selected, "load_candidate", side_effect=AssertionError("Must not load")):
                with self.assertRaises(FileExistsError):
                    experiment.run()
            self.assertEqual(list(destination.iterdir()), [])


if __name__ == "__main__":
    unittest.main()
