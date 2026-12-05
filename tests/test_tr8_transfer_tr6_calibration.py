"""Saved Tr6 calibration transfer, numerical equivalence and no-optimizer checks."""
from contextlib import redirect_stdout
import copy
from io import StringIO
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import numpy as np
import scipy.optimize

from hpv.calibrations.tr6 import calibrate_selected_waning as calibration
from hpv.calibrations.tr8 import transfer_tr6_calibration as transfer


class Tr6CalibrationTransferTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source, cls.solutions = transfer.load_solutions(transfer.SOURCE)
        with patch.object(scipy.optimize, "least_squares", side_effect=AssertionError("No optimizer")), \
             patch.object(calibration, "calibrate", side_effect=AssertionError("No calibration")), \
             patch.object(calibration, "optimize_block", side_effect=AssertionError("No optimization")), \
             patch.object(calibration, "initializations", side_effect=AssertionError("No starts")), \
             redirect_stdout(StringIO()):
            cls.results, cls.rows = transfer.evaluate(cls.solutions)

    def test_all_optimized_parameters_fixed_values_and_initial_states_loaded_from_Tr6(self):
        self.assertEqual(len(self.solutions), 4)
        for key, solution in self.solutions.items():
            source = json.loads(solution["source_parameters"].read_text(encoding="utf-8"))
            candidate = solution["candidate"]
            original = transfer.tr8.tr6.selected.load_candidate(source["candidate"])
            np.testing.assert_array_equal(candidate["theta"], [source["parameters"][name] for name in source["parameter_names"]])
            self.assertFalse(np.array_equal(candidate["theta"], original["theta"]))
            self.assertEqual(transfer.asdict(candidate["inputs"].conditioning), source["conditioning"])
            np.testing.assert_array_equal(self.results[key]["states"][0, transfer.tr8.SHARED], source["initial_state"])
            self.assertEqual(self.results[key]["states"][0, 7], 0.)

    def test_all_four_solutions_equivalent_without_optimization(self):
        self.assertEqual(len(self.rows), 4)
        for row in self.rows:
            self.assertFalse(row["optimization_performed"])
            self.assertEqual(row["origin"], "calibrated_in_Tr6_transferred_to_Tr8")
            self.assertEqual(row["observations"], 31)
            for name in ("max_abs_states", "max_abs_counts", "max_abs_Vm", "max_abs_Tr8_vs_saved_Tr6"):
                self.assertEqual(row[name], 0.)
            self.assertLessEqual(row["max_balance_error"], 1e-9)

    def test_missing_saved_parameter_never_falls_back_to_Tr4(self):
        with tempfile.TemporaryDirectory() as directory:
            folder = Path(directory)
            (folder / "optimization_results.json").write_bytes((self.source / "optimization_results.json").read_bytes())
            spec = transfer.read_json(self.source / "F1_A16_parameters.json")
            del spec["parameters"]["beta_f1"]
            (folder / "F1_A16_parameters.json").write_text(json.dumps(spec), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "fourteen named optimized parameters"):
                transfer.load_solutions(folder)

    def test_historical_formulation_cannot_override_active_default(self):
        saved = transfer.read_json(self.source / "optimization_results.json")
        for recorded in (None, "weighted_rate"):
            historical = copy.deepcopy(saved)
            if recorded is None:
                historical["methodology"].pop("vaccination_formulation", None)
            else:
                historical["methodology"]["vaccination_formulation"] = recorded
            with self.subTest(recorded=recorded), \
                 patch.object(transfer, "read_json", return_value=historical), \
                 patch.object(transfer.tr8.tr6.selected, "load_candidate", side_effect=AssertionError("Must reject before loading")):
                with self.assertRaisesRegex(ValueError, "requires explicit selection"):
                    transfer.load_solutions(self.source)

    def test_historical_formulation_remains_available_explicitly(self):
        historical = self.source.parent / "run_20261112_184442"
        with self.assertRaisesRegex(ValueError, "requires explicit selection"):
            transfer.load_solutions(historical)
        _, solutions = transfer.load_solutions(historical, vaccination_formulation="weighted_rate")
        self.assertEqual(len(solutions), 4)
        for solution in solutions.values():
            self.assertEqual(solution["candidate"]["vaccination_formulation"], "weighted_rate")

    def test_significant_saved_prediction_or_Vm_discrepancy_rejected(self):
        solution = self.solutions["F1_A16"]
        counts = solution["source_counts"].copy()
        counts[0, 0] += 1.
        with self.assertRaisesRegex(ValueError, "differ significantly"):
            transfer.compare_saved_counts(solution["candidate"], counts, solution["source_counts"])
        result = copy.deepcopy(self.results["F1_A16"])
        reference = transfer.tr8.shared_result(self.results["F1_A16"])
        result["states"][1, 7] = 1e-4
        with self.assertRaisesRegex(ValueError, "Vm is not zero"):
            transfer.tr8.verify_equivalence(solution["candidate"], reference, result)

    def test_failed_equivalence_stops_before_figure_or_directory_creation(self):
        with patch.object(transfer, "load_solutions", return_value=(self.source, self.solutions)), \
             patch.object(transfer, "evaluate", side_effect=ValueError("discrepancy")), \
             patch.object(transfer, "make_figure", side_effect=AssertionError("Must not plot")), \
             patch.object(transfer, "create_run_directory", side_effect=AssertionError("Must not create output")):
            with self.assertRaisesRegex(ValueError, "discrepancy"):
                transfer.run()


if __name__ == "__main__":
    unittest.main()
