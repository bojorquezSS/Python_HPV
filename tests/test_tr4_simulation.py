"""Validacion numerica determinista de Tr4 para HPV y CC."""
import unittest
import numpy as np
from numpy.testing import assert_allclose, assert_array_equal
from hpv.data import original_dataset
from hpv.models.tr4.central_inputs import central_inputs as recalculate
from hpv.utils import vaccination_schedule
from hpv.utils.integration import rk4_step
from hpv.models.tr4 import initial_conditions,adapt_parameters
from hpv.models.tr4.simulation import simulate as _simulate,validate_result
from functools import partial
# Conserva las pruebas de convergencia y etapas del integrador historico.
simulate = partial(_simulate, method="rk4")
# Conserva explícitamente las tasas originales de la batería histórica.
adapt_parameters=partial(adapt_parameters,vaccination_population="poblacion_total")


class Tr4SimulationTests(unittest.TestCase):
    # Prepara solo el caso historico mas fijo cero para HPV y CC.
    @classmethod
    def setUpClass(cls):
        g=recalculate(original_dataset()); cls.initial=initial_conditions(g)
        cls.schedule=vaccination_schedule(scenario="historical_then_fixed",case=0)
        cls.parameters=adapt_parameters(g,beta_mode="tr4_calculated",vaccination_schedule=cls.schedule)
        cls.coarse=simulate(cls.parameters,cls.initial,step=.1)
        cls.fine=simulate(cls.parameters,cls.initial,step=.05)

    # Contrasta RK4 con una solucion analitica independiente de HPV y CC.
    def test_shared_rk4_analytic(self):
        x=np.array([1.])
        for i in range(10):x=rk4_step(lambda t,y:-y,i/10,x,.1)
        assert_allclose(x,[np.exp(-1)],rtol=1e-6)

    # Comprueba orden, dimensiones y calendario de los ocho estados de HPV y CC.
    def test_dimensions_and_order(self):
        self.assertEqual(self.coarse.states.shape,(241,8))
        self.assertEqual(self.fine.states.shape,(481,8))
        self.assertEqual(self.coarse.compartments,("Sf","Vf","If","L","H","Cf","Sm","Im"))
        assert_array_equal(self.coarse.states[0],self.initial.state)
        self.assertEqual(self.coarse.t[-1]+2016,2040)

    # Verifica reproducibilidad, finitud y positividad numerica sin corregir estados.
    def test_reproducibility_finiteness_and_nonnegativity(self):
        assert_array_equal(simulate(self.parameters,self.initial).states,self.coarse.states)
        for result in (self.coarse,self.fine):
            report=validate_result(result,negative_tolerance=1e-12)
            self.assertTrue(report["finite"])
            self.assertTrue(report["nonnegative_within_tolerance"])

    # Verifica parametros anuales y cambio de vacunacion HPV al inicio de 2024.
    def test_temporal_parameters(self):
        for i in range(25):
            p=self.parameters.at_time(i)
            self.assertEqual(p.k_f,self.schedule.k_f[i])
            self.assertAlmostEqual(p.beta_f,self.parameters.values["beta_f"][i])
        self.assertGreater(self.parameters.at_time(7.999).k_f,0)
        self.assertEqual(self.parameters.at_time(8).k_f,0)
        self.assertEqual(self.schedule.coverage_f[2],.9884)

    # Comprueba balances poblacionales sin imponer poblacion constante para HPV y CC.
    def test_population_balances(self):
        for result in (self.coarse,self.fine):
            report=validate_result(result)
            self.assertLess(report["max_balance_residual_f"],1e-14)
            self.assertLess(report["max_balance_residual_m"],1e-14)
            self.assertNotEqual(report["final_Nf"],1.)

    # Contrasta los pasos RK4 en los mismos instantes para HPV y CC.
    def test_step_convergence(self):
        assert_allclose(self.coarse.t,self.fine.t[::2],rtol=0,atol=1e-13)
        difference=np.max(np.abs(self.coarse.states-self.fine.states[::2]))
        # Tolerancia absoluta explicita; verifica ademas reduccion con un tercer paso.
        self.assertLess(difference,2e-4)
        finer=simulate(self.parameters,self.initial,step=.025)
        refined=np.max(np.abs(self.fine.states-finer.states[::2]))
        self.assertLess(refined,difference/8)

    # Rechaza pasos y horizontes que no corresponden al calendario de Tr4.
    def test_invalid_configuration(self):
        for kwargs in ({"step":0},{"step":np.nan},{"duration":25},{"duration":0},{"step":.7}):
            with self.assertRaises(ValueError):simulate(self.parameters,self.initial,**kwargs)
