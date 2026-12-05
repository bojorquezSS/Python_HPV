"""Focused constraints, objective, transfer and optimizer-injection validation."""
from contextlib import redirect_stdout
from io import StringIO
from types import SimpleNamespace
import unittest

import numpy as np

from hpv.calibrations.tr6 import calibrate_selected_waning as calibration


class CalibrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.candidates = {label: calibration.transfer.selected.load_candidate(label) for label in ("F1", "G")}

    def test_six_starts_primary_exact_and_domains_preserved(self):
        for label, candidate in self.candidates.items():
            starts = calibration.initializations(candidate, self.candidates)
            self.assertEqual(len(starts), 6)
            np.testing.assert_array_equal(starts[0][1], candidate["theta"])
            module, c = candidate["module"], candidate["inputs"].conditioning
            lower, upper = module.coordinate_bounds(c, label)
            for _, theta in starts:
                self.assertEqual(theta.shape, (14,))
                encoded = module.encode(theta, c)
                self.assertTrue(np.all(encoded >= lower) and np.all(encoded <= upper))
            self.assertEqual(candidate["inputs"].conditioning.vf0, 0.)
        with self.assertRaises(ValueError):
            self.candidates["G"]["module"].validate_theta(self.candidates["F1"]["theta"])

    def test_objective_exactly_31_cells_and_temporal_balance(self):
        candidate = self.candidates["F1"]
        module, obs = candidate["module"], candidate["inputs"].observations
        counts = np.nan_to_num(obs.counts)
        r = module.residual_from_counts(counts, obs, calibration.ARM)
        np.testing.assert_array_equal(r, np.zeros(31))
        counts[0, 3] = 1e12
        np.testing.assert_array_equal(module.residual_from_counts(counts, obs, calibration.ARM), r)
        counts[0, 0] += 1.
        r = module.residual_from_counts(counts, obs, calibration.ARM)
        expected = 1 / obs.scales[0] / np.sqrt(np.sum(module.weights(obs, calibration.ARM)))
        self.assertAlmostEqual(r[0], expected)
        self.assertEqual(np.count_nonzero(r), 1)

    def test_preflight_zero_omega_and_original_seed_parameters(self):
        with redirect_stdout(StringIO()):
            checks = calibration.preflight(self.candidates)
        for check in checks.values():
            self.assertEqual(check["residual_count"], 31)
            self.assertEqual(len(check["parameters"]), 14)
            self.assertEqual(check["max_abs_counts"], 0.)
            self.assertEqual(check["max_abs_states"], 0.)

    def test_reestimated_parameters_use_Tr6_without_changing_fixed_inputs(self):
        candidate = self.candidates["G"]
        before = candidate["theta"].copy()
        theta = before.copy()
        theta[3] *= .95
        omega = calibration.transfer.omega_rates()["A16"]
        result = calibration.simulate(candidate, theta, omega, strict=True)
        calibration.validate_strict(candidate, theta, result)
        np.testing.assert_array_equal(candidate["theta"], before)
        self.assertEqual(result["states"][0, 1], 0.)
        self.assertEqual(result["states"][0, 5], candidate["inputs"].conditioning.cf0)
        self.assertEqual(result["states"][0, 7], candidate["inputs"].conditioning.im0)

    def test_original_joint_optimizer_applies_all_14_coordinates_for_both_domains(self):
        for label, candidate in self.candidates.items():
            module, c = candidate["module"], candidate["inputs"].conditioning
            seed = candidate["theta"].copy()
            target = module.encode(seed, c).copy()
            target[:3] = .4
            target[3:] += .01
            budget = calibration.budget_module.Budget(max_simulations=1000, seconds=10.)
            class SyntheticEvaluator:
                conditioning = c
                scenario = label
                def __init__(self):
                    self.budget = budget
                def physical(self, theta):
                    self.budget.reserve()
                    module.validate_theta(theta, c)
                    residual = np.r_[module.encode(theta, c) - target, np.zeros(17)]
                    return dict(theta=theta.copy(), residual=residual, J=float(residual @ residual))
            record, item = calibration.optimize_block(SyntheticEvaluator(), seed, range(14), "joint", 30, adapter=module)
            self.assertEqual(record["indices"], list(range(14)))
            self.assertIsNotNone(item)
            self.assertTrue(record["success"], record["message"])
            np.testing.assert_allclose(module.encode(item["theta"], c), target, atol=1e-5)

    def test_budget_interruption_is_not_reported_as_convergence(self):
        record = dict(success=False, blocks=[dict(numerical_failure=False, budget_exhausted=True)])
        self.assertEqual(calibration.convergence_status(record), "budget_exhausted")
        record["success"] = True
        self.assertEqual(calibration.convergence_status(record), "converged")


if __name__ == "__main__":
    unittest.main()
