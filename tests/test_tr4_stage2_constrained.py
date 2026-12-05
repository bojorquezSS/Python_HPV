"""Pruebas de perfiles, cotas combinadas y objetivo inalterado de 2B.3."""
from hpv.utils.result_paths import resolve_result_path
from pathlib import Path
import json
import unittest
import numpy as np
from numpy.testing import assert_allclose
from hpv.models.tr4 import stage2_constrained_calibration as constrained

ROOT=Path(__file__).resolve().parents[1]
SOURCE=resolve_result_path(ROOT/"results/tr4_stage2_initial_conditions/diagnostic_20261105", prefer_existing=True)
PRIOR=resolve_result_path(ROOT/"results/tr4_stage2_joint_least_squares/calibration_20261105", prefer_existing=True)


class ConstrainedStage2Tests(unittest.TestCase):
    @classmethod
    # Recupera exactamente la configuración y la candidata anterior para las verificaciones.
    def setUpClass(cls):
        cls.config,cls.ref,cls.series,cls.counts,cls.den=constrained.joint.observation.load_frozen(SOURCE)
        cls.previous=json.loads((PRIOR/"selected_solution.json").read_text(encoding="utf-8"))
        cls.theta=np.array([cls.previous["theta"][name] for name in constrained.joint.NAMES])
        cls.specs=constrained.scenario_definitions(cls.config["betas"]["anchor2016"][1])

    # Construye evaluadores independientes sin cambiar datos o pesos del objetivo.
    def evaluator(self,max_simulations=1000):
        return constrained.joint.Evaluator(self.config,self.ref,self.series,self.counts,self.den,max_simulations=max_simulations)

    # Reproduce J y las 31 observaciones del escenario libre antes de cualquier restricción.
    def test_reference_and_objective(self):
        item=self.evaluator().physical(self.theta)
        self.assertEqual(len(item["residual"]),31)
        self.assertAlmostEqual(item["J"],4.088670929142995,places=10)
        self.assertAlmostEqual(item["J"],sum(item["residual"]**2),places=12)

    # Verifica un perfil de cinco parámetros libres con If0 exactamente fijo en toda perturbación.
    def test_fixed_profile_removes_initial_infection(self):
        spec=next(s for s in self.specs if s["fixed_If0"]==.021)
        problem=constrained.RestrictedProblem(self.evaluator(),spec)
        seed=problem.initial(self.theta)
        self.assertEqual(len(seed),5)
        self.assertAlmostEqual(problem.theta(seed)[0],.021,places=15)
        shifted=seed.copy()
        shifted[-1]+=.01
        self.assertAlmostEqual(problem.theta(shifted)[0],.021,places=15)
        self.assertEqual(problem.jacobian(seed).shape,(31,5))

    # Comprueba cotas inferiores y superiores simultáneas preservando ambas poblaciones unitarias.
    def test_combined_restrictions_and_balance(self):
        spec=next(s for s in self.specs if s["name"]=="C_lower_0p021_cap_10")
        problem=constrained.RestrictedProblem(self.evaluator(),spec)
        seed=problem.initial(self.theta)
        theta=problem.theta(seed)
        self.assertGreaterEqual(theta[0],.021-1e-15)
        self.assertLessEqual(theta[4],10*self.config["betas"]["anchor2016"][1])
        state=constrained.joint.base.balanced_state(constrained.joint.initial_vector(theta,self.ref))
        assert_allclose([sum(state[:6]),sum(state[6:])],1.,atol=1e-14)
        invalid=seed.copy()
        invalid[0]=problem.bounds[0][0]-.001
        with self.assertRaises(ValueError):
            problem.theta(invalid)

    # Confirma que la restricción solo cambia el dominio, nunca las componentes del residuo.
    def test_residual_matches_unrestricted_evaluator(self):
        spec=next(s for s in self.specs if s["name"]=="B_cap_100")
        evaluator=self.evaluator()
        problem=constrained.RestrictedProblem(evaluator,spec)
        seed=problem.initial(self.theta)
        assert_allclose(problem.residual(seed),evaluator.physical(problem.theta(seed))["residual"],rtol=0,atol=0)

    # Comprueba el registro de límites activos y la serialización de sus indicadores lógicos.
    def test_active_constraints_are_explicit(self):
        spec=next(s for s in self.specs if s["name"]=="B_cap_1")
        theta=self.theta.copy()
        theta[4]=spec["beta_m_cap"]
        active=constrained.active_constraints(theta,spec,self.ref)
        self.assertTrue(active["beta_m_cap_active"])
        self.assertTrue(active["If0_lower_active"])
        json.dumps(active,allow_nan=False)

    # Verifica escenarios predefinidos y terminación explícita cuando el presupuesto es pequeño.
    def test_predeclared_scenarios_and_budget(self):
        self.assertEqual(len(self.specs),25)
        self.assertEqual(sum(s["fixed_If0"] is not None for s in self.specs),11)
        spec=next(s for s in self.specs if s["name"]=="B_cap_10")
        evaluator=self.evaluator(max_simulations=20)
        record,item=constrained.optimize(constrained.RestrictedProblem(evaluator,spec),self.theta,"test",1)
        self.assertFalse(record["success"])
        self.assertTrue(record["budget_exhausted"])
        self.assertIsNotNone(item)
        self.assertLessEqual(record["actual_simulations"],20)


if __name__=="__main__":
    unittest.main()
