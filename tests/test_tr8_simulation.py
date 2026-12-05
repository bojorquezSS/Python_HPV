"""Verificacion numerica RK4 de Tr8 para HPV y CC, caso historico mas fijo cero."""
from dataclasses import replace
import importlib.util
from pathlib import Path
import tempfile
import unittest
import numpy as np
from numpy.testing import assert_allclose,assert_array_equal
from hpv.data import original_dataset,recalculate
from hpv.utils import vaccination_schedule
from hpv.models.tr8 import initial_conditions,adapt_parameters,OmegaSelection
from hpv.models.tr8.simulation import simulate as _simulate,validate_result
from functools import partial
# Conserva las pruebas de convergencia y etapas del integrador historico.
simulate = partial(_simulate, method="rk4")
from hpv.models.tr6 import initial_conditions as initial6,adapt_parameters as adapt6,OmegaSelection as Omega6
from hpv.models.tr6.simulation import simulate as _simulate6
simulate6 = partial(_simulate6, method="rk4")


class Tr8SimulationTests(unittest.TestCase):
    # Prepara solo el caso y omega autorizados para la primera simulacion de HPV y CC.
    @classmethod
    def setUpClass(cls):
        cls.g=recalculate(original_dataset());cls.initial=initial_conditions(cls.g)
        cls.schedule=vaccination_schedule(scenario="historical_then_fixed",case=0)
        cls.parameters=adapt_parameters(cls.g,beta_mode="tr8_calculated",vaccination_schedule=cls.schedule,
                                        omega_selection=OmegaSelection("A16",.01,"central","group"),
                                        reference_male_policy=cls.initial.male_policy)
        cls.coarse=simulate(cls.parameters,cls.initial,step=.1)
        cls.fine=simulate(cls.parameters,cls.initial,step=.05)

    # Verifica nueve estados finitos y no negativos sin alterar la normalizacion de HPV y CC.
    def test_shape_finiteness_nonnegativity_and_reproducibility(self):
        self.assertEqual(self.coarse.states.shape,(241,9));self.assertEqual(self.fine.states.shape,(481,9))
        self.assertEqual(self.coarse.compartments,("Sf","Vf","If","L","H","Cf","Sm","Vm","Im"))
        assert_array_equal(self.coarse.states[0],self.initial.state)
        assert_array_equal(simulate(self.parameters,self.initial).states,self.coarse.states)
        for result in (self.coarse,self.fine):
            report=validate_result(result)
            self.assertTrue(report["finite"]);self.assertTrue(report["nonnegative_within_tolerance"])
            self.assertNotEqual(report["final_Nf"],1.)

    # Contrasta trayectorias Tr8-Tr6 sin vacunacion masculina para HPV y CC.
    def test_dynamic_reduction_to_tr6_and_zero_vm(self):
        p6=adapt6(self.g,beta_mode="tr6_calculated",vaccination_schedule=self.schedule,
                  omega_selection=Omega6("A16",.01,"central","group"))
        for result in (self.coarse,self.fine):
            other=simulate6(p6,initial6(self.g),step=result.step)
            assert_array_equal(result.t,other.t)
            assert_allclose(result.states[:,[0,1,2,3,4,5,6,8]],other.states,rtol=0,atol=1e-12)
            assert_array_equal(result.states[:,7],np.zeros(len(result.t)))

    # Verifica balances, traslados de proteccion e infecciones residuales de HPV.
    def test_balances_and_transfer_residuals(self):
        for result in (self.coarse,self.fine):
            r=validate_result(result)
            for name in ("max_balance_residual_f","max_balance_residual_m",
                         "max_protection_transfer_residual","max_infection_transfer_residual"):
                self.assertLess(r[name],1e-14)

    # Confirma betas y tasas vacunales temporales del caso solicitado para HPV.
    def test_temporal_parameters(self):
        self.assertEqual(self.initial.state[7],0)
        self.assertEqual(self.parameters.metadata["beta_calculation"]["reference_male_policy"],self.initial.male_policy.value)
        for i in range(25):
            p=self.parameters.at_time(i)
            self.assertEqual(p.k_f,self.schedule.k_f[i]);self.assertEqual(p.k_m,0)
            self.assertAlmostEqual(p.beta_m,self.parameters.values["beta_m"][i])
            self.assertAlmostEqual(p.beta_f,self.parameters.values["beta_f"][i])
        self.assertGreater(self.parameters.at_time(7.999).k_f,0)
        self.assertEqual(self.parameters.at_time(8).k_f,0)

    # Comprueba refinamiento RK4 sobre las mismas mallas para HPV y CC.
    def test_convergence(self):
        third=simulate(self.parameters,self.initial,step=.025)
        d1=np.max(abs(self.coarse.states-self.fine.states[::2]))
        d2=np.max(abs(self.fine.states-third.states[::2]))
        self.assertLess(d1,2e-4);self.assertLess(d2,d1/8)

    # Rechaza politicas desalineadas y omega pendiente antes de integrar HPV y CC.
    def test_invalid_configuration_and_reference_policy(self):
        with self.assertRaises(ValueError):simulate(self.parameters,replace(self.initial,male_policy=type(self.initial.male_policy).POPULATION_CONSISTENT))
        pending=adapt_parameters(self.g,beta_mode="tr8_calculated",vaccination_schedule=self.schedule)
        with self.assertRaisesRegex(ValueError,"omega"):simulate(pending,self.initial)
        for kwargs in ({"step":0},{"duration":25},{"step":.7}):
            with self.assertRaises(ValueError):simulate(self.parameters,self.initial,**kwargs)

    # Mantiene obligatoria la seleccion de omega para el ejemplo de HPV y CC.
    def test_example_requires_explicit_selection(self):
        path=Path(__file__).resolve().parents[1]/"examples/tr8_deterministic.py"
        spec=importlib.util.spec_from_file_location("tr8_example",path)
        module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
        with tempfile.TemporaryDirectory() as folder:
            output=Path(folder)/"not_created"
            with self.assertRaisesRegex(ValueError,"explicit OmegaSelection"):module.run(output)
            self.assertFalse(output.exists())
