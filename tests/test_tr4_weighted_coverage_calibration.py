"""Focused constraints, objective and strict-simulation checks; no fitting on import."""
import unittest
import numpy as np

from hpv.calibrations.tr4.selected import weighted_coverage_calibration as experiment


class WeightedCoverageCalibrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.candidates = experiment.load_candidates()

    def test_six_independent_starts_preserve_original_different_domains(self):
        for label, candidate in self.candidates.items():
            starts = experiment.initializations(candidate, self.candidates)
            self.assertEqual(len(starts), 6)
            self.assertEqual(len({tuple(theta) for _, theta in starts}), 6)
            np.testing.assert_array_equal(starts[0][1], candidate["theta"])
            module = candidate["module"]
            for _, theta in starts:
                self.assertEqual(theta.shape, (14,))
                module.check_scenario(theta, label)
                state = module.initial_state(theta, candidate["inputs"].conditioning)
                self.assertEqual(state[1], 0.)
                np.testing.assert_allclose([state[:6].sum(), state[6:].sum()], 1., atol=1e-15)
                if label == "G":
                    self.assertTrue(np.all(theta[:3] >= module.LOWER))
                    self.assertTrue(np.all(theta[:3] <= module.UPPER))
        with self.assertRaises(ValueError):
            self.candidates["G"]["module"].validate_theta(self.candidates["F1"]["theta"])

    def test_exact_original_31_residuals_weights_normalization_and_missing_CC(self):
        for candidate in self.candidates.values():
            obs, module = candidate["inputs"].observations, candidate["module"]
            counts = np.where(obs.mask, obs.counts+obs.scales, 1e99)
            residual = module.residual_from_counts(counts, obs, experiment.ARM)
            weights = np.asarray([1., 1., 1., 1., .3, .3, 1.5, 1.5])[:, None]
            expected = np.broadcast_to(np.sqrt(weights/(weights*obs.mask).sum(axis=0)), (8, 4))[obs.mask]
            np.testing.assert_allclose(residual, expected, rtol=1e-14)
            self.assertEqual(residual.shape, (31,))
            self.assertFalse(obs.mask[0, 3])
            self.assertEqual(module.objectives(counts, obs, experiment.ARM)["J_bal"], residual@residual)

    def test_new_parameters_use_coverage_and_original_strict_engine(self):
        for candidate in self.candidates.values():
            theta = candidate["theta"].copy()
            theta[3:] *= .95
            result = experiment.simulate(candidate, theta, strict=True)
            checks = experiment.validate_solution(candidate, theta, result)
            self.assertLess(checks["max_female_balance_error"], 1e-9)
            self.assertLess(checks["max_male_balance_error"], 1e-9)
            self.assertEqual(checks["method"], "LSODA")
            self.assertEqual(checks["rtol"], 1e-11)
            self.assertEqual(checks["atol"], 1e-14)
            rows = experiment.metrics_rows(candidate, result)
            self.assertEqual(rows[4]["n_observations"], 31)
            self.assertEqual(rows[3]["n_observations"], 7)
            self.assertEqual(rows[9]["n_observations"], 8)
            np.testing.assert_array_equal(candidate["vaccination_nodes"]["k_m"], np.zeros(8))
            blocks = candidate["scientific_configuration"]["calendar"]["parameter_blocks"]
            self.assertEqual([b["start_year"] for b in blocks], [2016, 2019, 2020, 2022])
            for b in blocks:
                p = candidate["module"].parameter_at(b["start_year"]-2016., theta, candidate["inputs"], annual_year=b["start_year"])
                self.assertTrue(all(np.isfinite(getattr(p, n)) for n in ("beta_f", "beta_m", "PL", "PH", "PrC")))


if __name__ == "__main__":
    unittest.main()
