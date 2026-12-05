"""Pruebas del factor PL, objetivo prescrito y minimización escalar reproducible."""
from hpv.utils.result_paths import resolve_result_path
from copy import deepcopy
from pathlib import Path
from types import SimpleNamespace
import unittest
from unittest.mock import patch
import numpy as np
from numpy.testing import assert_allclose
from hpv.models.tr4 import stage2_pl_calibration as calibration
from hpv.models.tr4 import stage2_discrepancy_diagnostics as discrepancy

SOURCE = resolve_result_path(Path(__file__).resolve().parents[1]/"results/tr4_stage2_initial_conditions/diagnostic_20261105", prefer_existing=True)


class Stage2PLCalibrationTests(unittest.TestCase):
    @classmethod
    # Comparte las referencias congeladas sin recalcular tasas ni estimar CI o betas.
    def setUpClass(cls):
        cls.config, cls.x, cls.series, cls.counts, cls.den = discrepancy.load_frozen(SOURCE)
        cls.evaluator = calibration.CalibrationEvaluator(cls.config, cls.x, cls.series, cls.counts, cls.den)

    # Verifica la reproducción obligatoria y el límite explícito sin eventos LSIL nuevos.
    def test_baseline_and_zero_without_progression_recalculation(self):
        with patch("hpv.parameters.progression.calculate_progression", side_effect=AssertionError("Forbidden")):
            baseline = self.evaluator.evaluate(1.)
            zero = self.evaluator.evaluate(0.)
        self.assertAlmostEqual(baseline["prediction"][0, 2]*self.den[0, 2], 260219.94413816603, places=5)
        assert_allclose(zero["prediction"][:, 2], 0., atol=1e-15)
        assert_allclose(zero["residual"], -1., atol=1e-12)
        self.assertAlmostEqual(zero["objective"], 8., places=12)
        self.assertEqual(zero["checks"]["method"], "LSODA")
        self.assertEqual(zero["checks"]["demography_mode"], "constant_population_differentiated")

    # Contrasta el objetivo con una suma independiente de los ocho errores relativos en casos.
    def test_prescribed_objective_and_error_metrics(self):
        expected = np.array([-.2, .1, 0., -.3, .25, -.1, .4, -.5])
        synthetic = self.counts/self.den
        synthetic[:, 2] *= 1+expected
        actual = calibration.lsil_residuals(synthetic, self.counts, self.den)
        assert_allclose(actual, expected, atol=1e-15)
        metrics = calibration.error_metrics(synthetic[:, 2]*self.den[:, 2], self.counts[:, 2])
        self.assertAlmostEqual(metrics["SSE_relative"], sum(v*v for v in expected), places=13)
        difference = synthetic[:, 2]*self.den[:, 2]-self.counts[:, 2]
        self.assertAlmostEqual(metrics["RMSE_cases"], np.sqrt(sum(difference*difference)/8), places=10)

    # Comprueba que solo cambie PL, con interpolación y cierre consistentes hasta t=8.
    def test_nonnegative_factor_only_changes_local_PL(self):
        before = deepcopy(self.series.values)
        modified = calibration.scaled_series(self.series, .03)
        for t in (0., .5, 6.5, 7., 7.5, 8.):
            year = min(int(t), 7)
            a = calibration.stage2.parameters_at(self.series, t, year, self.config["betas"]["anchor2016"])
            b = calibration.stage2.parameters_at(modified, t, year, self.config["betas"]["anchor2016"])
            self.assertAlmostEqual(b.PL, .03*a.PL, places=14)
            for name in vars(a):
                if name != "PL":
                    self.assertEqual(getattr(a, name), getattr(b, name))
        for name in before:
            assert_allclose(self.series.values[name], before[name], rtol=0, atol=0)
        for invalid in (-1., np.inf, np.nan, True, "0.1"):
            with self.assertRaises(ValueError):
                calibration.scaled_series(self.series, invalid)

    # Recupera mínimos interiores y de frontera con intervalos amplios y malla logarítmica.
    def test_scalar_search_interior_and_boundary(self):
        interior = calibration.calibrate(SimpleNamespace(objective=lambda a: 3.+(a-.03125)**2))
        self.assertAlmostEqual(interior["a_L"], .03125, places=6)
        self.assertLess(interior["J"], 3.+1e-12)
        boundary = calibration.calibrate(SimpleNamespace(objective=lambda a: 8.+a))
        self.assertEqual(boundary["a_L"], 0.)
        self.assertEqual(boundary["J"], 8.)
        self.assertTrue(all(r["success"] for r in interior["optimizations"]))

    # Contrasta derivadas anuales con perturbaciones independientes y pasos de distinta magnitud.
    def test_factor_sensitivity_and_trajectory_response(self):
        factor = .03
        sensitivity = calibration.factor_sensitivity(self.evaluator, factor)
        h = sensitivity["step"]
        plus = self.evaluator.evaluate(factor+h)["prediction"]
        minus = self.evaluator.evaluate(factor-h)["prediction"]
        assert_allclose(sensitivity["absolute_case_derivative"], (plus-minus)*self.den/(2*h), rtol=1e-12, atol=1e-8)
        self.assertLess(sensitivity["double_step_relative_change"], 1e-4)
        self.assertGreater(sensitivity["LSIL_relative_residual_jacobian_norm"], 0)
        self.assertFalse(np.allclose(self.evaluator.evaluate(factor)["prediction"][:, 0], self.evaluator.evaluate(1.)["prediction"][:, 0]))

    # Contrasta la cota de cola con la simulación y descarta factores grandes sin un techo arbitrario.
    def test_upper_tail_certificate(self):
        certificate = calibration.upper_tail_certificate(self.evaluator)
        baseline_cases = self.evaluator.evaluate(1.)["prediction"][0, 2]*self.den[0, 2]
        self.assertLess(certificate["LSIL2016_cases_lower_bound_for_all_larger_factors"], baseline_cases)
        self.assertGreater(certificate["J_lower_bound_for_all_larger_factors"], self.evaluator.objective(0.))


if __name__ == "__main__":
    unittest.main()
