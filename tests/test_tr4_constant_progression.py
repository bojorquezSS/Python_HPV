"""Pruebas del contrato de once parámetros con progresiones constantes."""
from hpv.utils.result_paths import resolve_result_path
from copy import deepcopy
from dataclasses import replace
from pathlib import Path
import json
import tempfile
import unittest
from unittest.mock import patch
import numpy as np
from numpy.testing import assert_allclose
from hpv.models.tr4 import constant_progression_calibration as constant

ROOT=Path(__file__).resolve().parents[1]
SOURCE=resolve_result_path(ROOT/"results/tr4_stage2_initial_conditions/diagnostic_20261105", prefer_existing=True)


class ConstantProgressionTests(unittest.TestCase):
    @classmethod
    # Carga únicamente datos archivados y define un candidato numérico sin CI fijas.
    def setUpClass(cls):
        cls.config,cls.reference,cls.series,cls.counts,cls.den=constant.observation.load_frozen(SOURCE)
        cls.theta=np.r_[cls.reference,.1,2.,.2,.15,.3]

    # Recupera todas las CI y tasas mediante la transformación sin fijar stocks anteriores.
    def test_round_trip_balance_and_all_CI_free(self):
        rng=np.random.default_rng(20261105)
        for _ in range(20):
            female=rng.dirichlet(np.ones(6))
            theta=np.r_[female[1:],rng.uniform(),rng.uniform(0,50,5)]
            recovered=constant.decode(constant.encode(theta))
            assert_allclose(recovered,theta,rtol=1e-12,atol=1e-14)
            state=constant.base.balanced_state(recovered[:6])
            self.assertTrue(np.all(state>=0))
            assert_allclose([sum(state[:6]),sum(state[6:])],1.,atol=1e-14)
        for j in range(6):
            changed=self.theta.copy()
            changed[j]*=.5
            self.assertNotEqual(constant.decode(constant.encode(changed))[j],self.theta[j])

    # Comprueba ceros y fronteras de población sin techos finitos heredados para tasas.
    def test_mathematical_domain_only(self):
        theta=np.zeros(11)
        theta[0]=1.
        theta[5]=1.
        assert_allclose(constant.decode(constant.encode(theta)),theta,atol=0)
        theta=self.theta.copy()
        theta[6:]=[10001.,10001.,2.,3.,20000.]
        assert_allclose(constant.decode(constant.encode(theta)),theta)
        self.assertTrue(np.isinf(constant.UPPER[6:]).all())
        for bad in (np.full(11,np.nan),-self.theta,np.r_[np.ones(6),np.zeros(5)]):
            with self.assertRaises(ValueError):
                constant.validate_theta(bad)

    # Verifica las tres progresiones en todos los intervalos y fronteras, incluido t=8.
    def test_progressions_and_other_fixed_inputs(self):
        before=deepcopy(self.series.values)
        provider=constant.ConstantProgressionProvider(self.series,self.theta)
        for t in (0.,.5,1.,3.25,6.9,7.,7.5,8.):
            year=min(int(t),7)
            p=constant.base.parameters_at(provider,t,year,self.theta[6:8])
            old=constant.base.parameters_at(self.series,t,year,self.theta[6:8])
            assert_allclose([p.PL,p.PH,p.PrC],self.theta[8:],rtol=0,atol=0)
            for name in vars(old):
                if name not in ("PL","PH","PrC"):
                    self.assertAlmostEqual(getattr(p,name),getattr(old,name),places=11)
        for name in before:
            assert_allclose(self.series.values[name],before[name],rtol=0,atol=0)

    # Demuestra que no hay dependencia residual de las series históricas de progresión.
    def test_poisoned_historical_progressions_do_not_affect_predictions(self):
        poisoned=replace(self.series,values={**self.series.values,**{k:np.full(8,99999.) for k in ("PL","PH","PrC")}})
        ordinary=constant.Evaluator(self.config,self.series,self.counts,self.den).physical(self.theta)
        changed=constant.Evaluator(self.config,poisoned,self.counts,self.den).physical(self.theta)
        assert_allclose(ordinary["prediction"],changed["prediction"],rtol=0,atol=0)

    # Prueba que derivadas y acumuladores reciben exactamente el mismo objeto de parámetros.
    def test_same_parameter_object_for_derivatives_and_incidence(self):
        original_derivatives=constant.base.derivatives
        original_flows=constant.base.incidence_flows
        last=[]
        calls=[]
        # Conserva el objeto de parámetros que utiliza la derivada científica original.
        def checked_derivatives(state,p,*,demography_mode):
            last[:]=[p]
            self.assertEqual(demography_mode,constant.base.MODE)
            return original_derivatives(state,p,demography_mode=demography_mode)
        # Contrasta el mismo objeto y las tres identidades de eventos de progresión.
        def checked_flows(state,p):
            self.assertIs(p,last[0])
            value=original_flows(state,p)
            assert_allclose(value[2:],self.theta[8:]*state[2:5],rtol=0,atol=0)
            calls.append(1)
            return value
        with patch.object(constant.base,"derivatives",side_effect=checked_derivatives),patch.object(constant.base,"incidence_flows",side_effect=checked_flows):
            item=constant.Evaluator(self.config,self.series,self.counts,self.den).physical(self.theta)
        self.assertGreater(len(calls),100)
        self.assertEqual(item["checks"]["end_t"],8.)
        self.assertLess(item["checks"]["max_balance_error"],1e-9)

    # Verifica 31 residuos y excluye masculino derivado y CC reconstruido sin cambiar pesos.
    def test_exact_original_objective_mask(self):
        prediction=self.counts/self.den*1.2
        prediction[:,1]*=100
        prediction[0,4]*=100
        checks={"max_balance_error":0.,"min_state":0.,"min_accumulator":0.}
        with patch.object(constant.base,"simulate",return_value=(prediction,checks)):
            item=constant.Evaluator(self.config,self.series,self.counts,self.den).physical(self.theta)
        self.assertEqual(item["residual"].shape,(31,))
        assert_allclose(item["residual"],.2,atol=1e-14)
        self.assertAlmostEqual(item["J"],31*.2**2,places=12)

    # Comprueba transferencias de PL, PH y PrC con sus acumuladores, sin modificar ecuaciones.
    def test_rate_transfer_consistency(self):
        p=constant.ConstantProgressionProvider(self.series,self.theta).at_time(.5)
        state=constant.base.balanced_state(self.theta[:6])
        dx=constant.base.derivatives(state,p,demography_mode=constant.base.MODE)
        q=constant.base.incidence_flows(state,p)
        for name,source,destination,column in (("PL",2,3,2),("PH",3,4,3),("PrC",4,5,4)):
            changed=replace(p,**{name:getattr(p,name)+.037})
            expected=np.zeros(8)
            expected[source]=-.037*state[source]
            expected[destination]=.037*state[source]
            assert_allclose(constant.base.derivatives(state,changed,demography_mode=constant.base.MODE)-dx,expected,atol=1e-14)
            expected_q=np.zeros(5)
            expected_q[column]=.037*state[source]
            assert_allclose(constant.base.incidence_flows(state,changed)-q,expected_q,atol=1e-14)

    # Comprueba dimensión del Jacobiano, presupuesto y registro de un ajuste breve no convergido.
    def test_jacobian_and_budget_are_eleven_dimensional(self):
        evaluator=constant.Evaluator(self.config,self.series,self.counts,self.den,max_simulations=30)
        self.assertEqual(evaluator.jacobian(constant.encode(self.theta)).shape,(31,11))
        short=constant.Evaluator(self.config,self.series,self.counts,self.den,max_simulations=30)
        record,item=constant.optimize("test",self.theta,short,1)
        self.assertFalse(record["success"])
        self.assertTrue(record["budget_exhausted"])
        self.assertIsNotNone(item)
        self.assertLessEqual(record["actual_simulations"],30)

    # Confirma semillas variadas y ausencia de reconstrucción epidemiológica al simular.
    def test_eight_seeds_and_no_progression_recalculation(self):
        old=json.loads((resolve_result_path(ROOT/"results/tr4_stage2_joint_least_squares/calibration_20261105/selected_solution.json", prefer_existing=True)).read_text(encoding="utf-8"))
        seeds=constant.initializations(self.reference,self.series,old,self.config["betas"]["anchor2016"])
        self.assertEqual(len(seeds),8)
        for j in range(6):
            self.assertGreater(np.ptp([theta[j] for _,theta in seeds]),0)
        with patch("hpv.parameters.progression.calculate_progression",side_effect=AssertionError("Forbidden recalculation")):
            item=constant.Evaluator(self.config,self.series,self.counts,self.den).physical(self.theta)
        self.assertTrue(np.isfinite(item["J"]))

    # Reproduce el caso de transmisión alta y verifica la cuadratura sin relajar sus umbrales.
    def test_strict_instrumented_trajectory_regression(self):
        theta=np.array([.308152683827,0.,.0026892884865,0.,0.,0.,.01145964,423.2407,2.2426243,.06756263,1.1808838])
        provider=constant.ConstantProgressionProvider(self.series,theta)
        spec={"CI":theta[:6].tolist(),"betas":theta[6:8].tolist(),"no_new_vaccination":False,"rate_changes":[]}
        tight=dict(self.config,rtol=1e-11,atol=1e-14)
        annual,moments,sols,checks=constant.observation.integrate_experiment(theta[:6],provider,spec,tight)
        standard=constant.Evaluator(self.config,self.series,self.counts,self.den).physical(theta)
        assert_allclose(annual,standard["prediction"],rtol=1e-7,atol=1e-12)
        self.assertLess(max(row["max_quadrature_accumulator_error"] for row in checks),1e-10)
        self.assertLess(max(row["max_flow_budget_error"] for row in checks),1e-9)

    # Garantiza que recuperar finales guardados no ejecute de nuevo mínimos cuadrados.
    def test_resume_postprocessing_does_not_optimize(self):
        item=constant.Evaluator(self.config,self.series,self.counts,self.den).physical(self.theta)
        with tempfile.TemporaryDirectory() as folder:
            output=Path(folder)
            seeds=[{"label":f"seed{i}"} for i in range(8)]
            (output/"configuration.json").write_text(json.dumps({"seeds":seeds}),encoding="utf-8")
            (output/"preservation_manifest.json").write_text("{}",encoding="utf-8")
            for seed in seeds:
                record={"label":seed["label"],"theta":self.theta.tolist(),"J":item["J"],"elapsed_seconds":.1}
                (output/("candidate_"+seed["label"]+".json")).write_text(json.dumps(record),encoding="utf-8")
            with patch.object(constant,"protected_manifest",return_value={}),patch.object(constant,"optimize",side_effect=AssertionError("Optimization must not repeat")) as optimize_mock,patch.object(constant,"finalize",return_value=output):
                result=constant.resume_postprocessing(SOURCE,resolve_result_path(ROOT/"results/tr4_stage2_joint_least_squares/calibration_20261105", prefer_existing=True),output,ROOT)
            self.assertEqual(result,output)
            optimize_mock.assert_not_called()
            recovery=json.loads((output/"postprocessing_recovery.json").read_text(encoding="utf-8"))
            self.assertTrue(recovery["no_optimization_repeated"])
            self.assertEqual(len(recovery["saved_candidates_reproduced"]),8)

    # Resuelve direcciones de frontera cambiando el donante del simplex sin fijar una CI.
    def test_tangent_jacobian_at_simplex_boundary(self):
        theta=np.array([.99,0.,.005,0.,.005,.02,.4,5.,2.,.07,1.2])
        before=theta.copy()
        evaluator=constant.Evaluator(self.config,self.series,self.counts,self.den)
        jac,diagnostics=constant.tangent_sensitivity(evaluator,theta)
        self.assertEqual(jac.shape,(31,11))
        self.assertEqual(diagnostics["dependent_stock"],"Vf0")
        self.assertIn("Sf0",diagnostics["names"])
        self.assertTrue(np.isfinite(jac).all())
        self.assertGreater(np.linalg.norm(jac[:,diagnostics["names"].index("If0")]),0.)
        assert_allclose(theta,before,rtol=0,atol=0)


if __name__=="__main__":
    unittest.main()
