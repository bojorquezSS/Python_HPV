"""Verificación de observables, reducción, balances y persistencia retrospectiva."""
from dataclasses import replace, asdict
import tempfile
import unittest
import numpy as np
from numpy.testing import assert_allclose, assert_array_equal
from hpv.data import original_dataset, recalculate
from hpv.retrospective_reconstruction import Configuration, run, save, load, model_state
from hpv.retrospective_reconstruction.historical_parameters import reference_parameters
from hpv.retrospective_reconstruction.observations import from_dataset
from hpv.retrospective_reconstruction.objective import residuals
from hpv.retrospective_reconstruction.trajectory import integrate
from hpv.retrospective_reconstruction.dynamics import reduced_derivatives
from hpv.models.tr6.parameters import Tr6Parameters
from hpv.models.tr8.parameters import Tr8Parameters
from hpv.models.tr6.equations import derivatives as derivatives6
from hpv.models.tr8.equations import derivatives as derivatives8

class ReconstructionTests(unittest.TestCase):
    # Prepara la referencia central una sola vez para estas pruebas.
    @classmethod
    def setUpClass(cls):
        cls.dataset = recalculate(original_dataset())
        cls.observed = from_dataset(cls.dataset)
        cls.reference = reference_parameters(cls.dataset)

    # Contrasta acumuladores con la solución analítica de infección femenina sin salidas.
    def test_analytic_accumulators(self):
        p = replace(self.reference, A_f=0., A_m=0., J_d=0., J_df=0., J_dm=0.,
            PL=0., PH=0., PrC=0., gamma_f=0., gamma_m=0., r_I=0., r_L=0.,
            beta_f=.3, beta_m=0.)
        config = Configuration(horizon=1, step=.05, method="rk4", initial=(1., 0., 0., 0., 0., .8, .2))
        t = integrate(config, p, self.observed)
        susceptible = np.exp(-.06*(t.years-2015))
        assert_allclose(t.states[:, 0], susceptible, atol=2e-12, rtol=0)
        assert_allclose(t.cumulative[:, 0], 1-susceptible, atol=2e-12, rtol=0)
        assert_allclose(t.cases[0]/t.scales[0], np.exp(-.06)-np.exp(-.12), atol=2e-12)
        assert_array_equal(t.cumulative[:, 1:], 0.)

    # Verifica que regresiones y crecimiento de compartimentos no sustituyan incidencias.
    def test_residuals_and_central_targets(self):
        o = self.observed
        assert_allclose(o.targets, [27319, 36880.65, 10798, 4317, 1374])
        assert_allclose(residuals(o.targets, o, np.ones(5)), 0., atol=1e-15)
        predicted = o.targets.copy(); predicted[0] *= 2
        self.assertAlmostEqual(residuals(predicted, o, np.ones(5))[1], -1.)

    # Comprueba las tres derivadas con estados positivos y vacunados cero.
    def test_reduction_and_balances(self):
        x = np.array([.7, .1, .05, .04, .01, .8, .2])
        values = asdict(self.reference)
        p6 = Tr6Parameters(**values, omega=.2)
        p8 = Tr8Parameters(**values, k_m=0., omega=.2)
        dx = reduced_derivatives(x, self.reference)
        assert_allclose(dx, derivatives6(model_state(x, "tr6"), p6)[[0,2,3,4,5,6,7]], atol=1e-15)
        assert_allclose(dx, derivatives8(model_state(x, "tr8"), p8)[[0,2,3,4,5,6,8]], atol=1e-15)
        p = self.reference
        self.assertAlmostEqual(sum(dx[:5]), p.A_f-p.J_df*sum(x[:4])-p.J_d*x[4])
        self.assertAlmostEqual(sum(dx[5:]), p.A_m-p.J_dm*sum(x[5:]))

    # Verifica convergencia de RK4 y el retorno exacto de los datos persistidos.
    def test_fit_refinement_and_persistence(self):
        result = run(self.dataset, Configuration(horizon=1, step=.1, max_nfev=35))
        self.assertLess(result["diagnostics"]["refinement_max_state_difference"], 1e-6)
        self.assertLess(max(result["diagnostics"]["max_balance_residual"]), 1e-12)
        self.assertTrue(np.all(result["trajectory"].states >= 0))
        with tempfile.TemporaryDirectory() as tmp:
            from pathlib import Path
            root = save(result, Path(tmp)/"run")
            recovered = load(root)
            assert_array_equal(recovered["trajectory"].states, result["trajectory"].states)
            assert_array_equal(recovered["trajectory"].cases, result["trajectory"].cases)
            assert_array_equal(recovered["trajectory"].state_2016, result["trajectory"].state_2016)

    # Rechaza vacunación no implementada y simulaciones con etapas negativas.
    def test_invalid_configuration_and_simulation(self):
        with self.assertRaises(NotImplementedError):
            Configuration(observation_vaccination="observed_2016")
        with self.assertRaises(ValueError):
            Configuration(initial=(1., -.1, 0., 0., 0., 1., 0.))
        with self.assertRaises(ValueError):
            integrate(Configuration(step=1., method="rk4"), replace(self.reference, beta_f=1e4), self.observed)
