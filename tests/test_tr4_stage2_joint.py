"""Pruebas focalizadas del ajuste conjunto, observaciones y restricciones de balance."""
from hpv.utils.result_paths import resolve_result_path
from copy import deepcopy
from pathlib import Path
import unittest
from unittest.mock import patch
import numpy as np
from numpy.testing import assert_allclose
from hpv.models.tr4 import stage2_joint_least_squares as joint

ROOT = Path(__file__).resolve().parents[1]
SOURCE = resolve_result_path(ROOT/"results/tr4_stage2_initial_conditions/diagnostic_20261105", prefer_existing=True)
PRIOR = resolve_result_path(ROOT/"results/tr4_stage2_pl_calibration/calibration_20261105", prefer_existing=True)


class JointStage2Tests(unittest.TestCase):
    @classmethod
    # Carga referencias congeladas sin recalcular progresiones ni modificar entradas centrales.
    def setUpClass(cls):
        cls.config, cls.ref, cls.series, cls.counts, cls.den = joint.observation.load_frozen(SOURCE)
        cls.theta = np.r_[cls.ref[1:4],cls.config["betas"]["anchor2016"],1.]

    # Verifica la correspondencia exacta de los 31 registros que entran al objetivo.
    def test_observation_mask_and_prescribed_residuals(self):
        mask = joint.observation_mask()
        self.assertEqual(mask.sum(),31)
        self.assertFalse(mask[0,4])
        self.assertFalse(mask[:,1].any())
        predicted = self.counts/self.den*1.2
        predicted[:,1] *= 100
        predicted[0,4] *= 100
        checks = {"max_balance_error":0.,"min_state":0.,"min_accumulator":0.}
        with patch.object(joint.base,"simulate",return_value=(predicted,checks)):
            evaluator = joint.Evaluator(self.config,self.ref,self.series,self.counts,self.den)
            item = evaluator.physical(self.theta)
        assert_allclose(item["residual"],.2,atol=1e-14)
        self.assertAlmostEqual(item["J"],31*.2**2,places=12)

    # Comprueba balances, inversión de coordenadas y restricciones en un conjunto reproducible de puntos.
    def test_simplex_parameterization(self):
        rng = np.random.default_rng(42)
        remaining = 1-self.ref[0]-self.ref[4]
        for _ in range(20):
            female = rng.dirichlet(np.ones(4))*remaining
            theta = np.r_[female[:3],rng.uniform(0,10,2),rng.uniform(0,5)]
            decoded = joint.decode(joint.encode(theta,self.ref),self.ref)
            assert_allclose(decoded,theta,atol=1e-14,rtol=1e-12)
            state = joint.base.balanced_state(joint.initial_vector(theta,self.ref))
            self.assertTrue(np.all(state>=0))
            assert_allclose([sum(state[:6]),sum(state[6:])],1.,atol=1e-14)
        with self.assertRaises(ValueError):
            joint.encode(np.array([.6,.6,.1,1.,1.,1.]),self.ref)
        with self.assertRaises(ValueError):
            joint.decode(np.full(6,-1.),self.ref)

    # Contrasta cada tasa del proveedor rápido contra la interpolación histórica ya validada.
    def test_historical_provider_and_local_PL(self):
        before = deepcopy(self.series.values)
        provider = joint.HistoricalProvider(self.series,.046451243)
        for t in (0.,.5,1.,2.3,6.9,7.,7.9,8.):
            year = min(int(t),7)
            old = joint.base.parameters_at(self.series,t,year,self.theta[3:5])
            new = joint.base.parameters_at(provider,t,year,self.theta[3:5])
            for name in vars(old):
                expected = getattr(old,name)*(.046451243 if name=="PL" else 1.)
                self.assertAlmostEqual(getattr(new,name),expected,places=11)
        for name in before:
            assert_allclose(self.series.values[name],before[name],rtol=0,atol=0)

    # Reproduce A y B con las CI y betas originales antes de liberar seis parámetros.
    def test_A_B_reproduction_without_recalculation(self):
        with patch("hpv.parameters.progression.calculate_progression",side_effect=AssertionError("Forbidden recalculation")):
            evaluator = joint.Evaluator(self.config,self.ref,self.series,self.counts,self.den)
            A = evaluator.physical(self.theta)
            theta = self.theta.copy()
            theta[5] = .046451243475563404
            B = evaluator.physical(theta)
        self.assertAlmostEqual(A["prediction"][0,2]*self.den[0,2],260219.94413816603,places=3)
        prior = np.array([float(r["normalized_simulated"]) for r in joint.observation.read_csv(PRIOR/"annual_incidence.csv") if r["scenario"]=="calibrated"]).reshape(5,8).T
        assert_allclose(B["prediction"],prior,rtol=1e-8,atol=1e-13)

    # Comprueba el Jacobiano usado por el optimizador mediante un incremento externo del mismo residuo.
    def test_coordinate_jacobian(self):
        evaluator = joint.Evaluator(self.config,self.ref,self.series,self.counts,self.den)
        z = joint.encode(self.theta,self.ref)
        jac = evaluator.jacobian(z)
        self.assertEqual(jac.shape,(31,6))
        step = max(abs(z[5]),joint.COORDINATE_SCALES[5])*2e-5
        shifted = z.copy()
        shifted[5] += step
        assert_allclose(jac[:,5],(evaluator.residual(shifted)-evaluator.residual(z))/step,atol=1e-10)

    # Verifica que el presupuesto interrumpa la evaluación y nunca se convierta en una penalización.
    def test_budget_is_a_stop_condition(self):
        evaluator = joint.Evaluator(self.config,self.ref,self.series,self.counts,self.den,max_simulations=1)
        first = evaluator.physical(self.theta)
        self.assertEqual(evaluator.physical(self.theta)["J"],first["J"])
        changed = self.theta.copy()
        changed[5] = .9
        with self.assertRaises(joint.BudgetExhausted):
            evaluator.physical(changed)

    # Ejecuta un ajuste breve para verificar que se registren los finales que agotan evaluaciones.
    def test_short_optimization_reports_budget(self):
        evaluator = joint.Evaluator(self.config,self.ref,self.series,self.counts,self.den,max_simulations=30)
        record, final = joint.optimize_start("test_two_evaluations",self.theta,evaluator,2)
        self.assertTrue(record["budget_exhausted"])
        self.assertFalse(record["success"])
        self.assertIsNotNone(final)
        self.assertLessEqual(record["actual_simulations"],30)


if __name__ == "__main__":
    unittest.main()
