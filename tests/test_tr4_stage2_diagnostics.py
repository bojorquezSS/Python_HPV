"""Pruebas focalizadas del operador anual y de sus restricciones locales."""
from dataclasses import replace
import unittest
from unittest.mock import patch
import numpy as np
from numpy.testing import assert_allclose
from hpv.models.tr4 import stage2_diagnostics as diag


class Stage2DiagnosticsTests(unittest.TestCase):
    # Carga referencias sin ajustar parámetros ni trayectorias.
    @classmethod
    # Comparte las referencias inmutables entre las comprobaciones.
    def setUpClass(cls):
        cls.x, cls.series, cls.counts, cls.den, cls.beta, cls.schedule = diag.references()

    # Comprueba balances y rechazo explícito de entradas inadmisibles.
    def test_initial_balance_and_invalid_states(self):
        state = diag.balanced_state(self.x)
        assert_allclose([sum(state[:6]), sum(state[6:])], 1., atol=1e-15)
        for bad in (np.full(6, .9), np.full(6, np.nan), -self.x):
            with self.assertRaises(ValueError):
                diag.balanced_state(bad)

    # Verifica el término vacunal residual y los flujos de progresión por separado.
    def test_observation_flows(self):
        p = diag.parameters_at(self.series, .2, 0, self.beta)
        state = diag.balanced_state(self.x)
        q = diag.incidence_flows(state, p)
        expected = p.beta_f*state[7]*(state[0]+(1-p.eV)*state[1])
        self.assertAlmostEqual(q[0], expected)
        protected = diag.incidence_flows(state, replace(p, eV=1.))
        self.assertAlmostEqual(q[0]-protected[0], p.beta_f*state[7]*(1-p.eV)*state[1])
        assert_allclose(q[2:], [p.PL*state[2], p.PH*state[3], p.PrC*state[4]])

    # Comprueba fronteras vacunales y congelación de las tasas al cerrar 2023.
    def test_calendar_boundaries_and_no_2024(self):
        for year in range(8):
            for t in (float(year), year+.5, float(year+1)):
                p = diag.parameters_at(self.series, t, year, self.beta)
                self.assertEqual(p.k_f, self.schedule.k_f[year])
        self.assertEqual(diag.parameters_at(self.series, 7., 7, self.beta),
                         diag.parameters_at(self.series, 8., 7, self.beta))
        values = {k: np.r_[v, 9999.] if np.ndim(v) else v for k,v in self.series.values.items()}
        poisoned = replace(self.series, years=np.arange(2016, 2025), values=values)
        a, _ = diag.simulate(self.x, self.series, self.beta)
        b, _ = diag.simulate(self.x, poisoned, self.beta)
        assert_allclose(a, b, rtol=0, atol=0)

    # Contrasta acumulación anual contra una solución constante independiente.
    def test_accumulators_constant_state_and_explicit_options(self):
        state = diag.balanced_state(self.x)
        # Sustituye solo las derivadas para aislar la integración de eventos conocidos.
        def zero_derivatives(s, p, *, demography_mode):
            self.assertEqual(demography_mode, diag.MODE)
            return np.zeros(8)
        with patch.object(diag, "derivatives", side_effect=zero_derivatives):
            series = replace(self.series, values={k: float(v[0]) if np.ndim(v) and k != "k_f" else v
                                                 for k,v in self.series.values.items()})
            annual, check = diag.simulate(self.x, series, self.beta)
        expected = diag.incidence_flows(state, diag.parameters_at(series, 0., 0, self.beta))
        assert_allclose(annual, np.tile(expected, (8, 1)), rtol=1e-10, atol=1e-13)
        self.assertEqual(check["end_t"], 8.)
        self.assertEqual(check["method"], "LSODA")

    # Comprueba que las derivadas locales sean estables con pasos diferentes.
    def test_sensitivity_step_stability_and_immutable_parameters(self):
        before = {k: np.array(v, copy=True) for k,v in self.series.values.items()}
        j1 = diag.sensitivities(self.x, self.series, self.beta, step=.001)
        j2 = diag.sensitivities(self.x, self.series, self.beta, step=.002)
        for col in range(6):
            self.assertLess(np.linalg.norm(j1[:, :, col]-j2[:, :, col])/np.linalg.norm(j1[:, :, col]), .002)
        for k in before:
            assert_allclose(self.series.values[k], before[k], rtol=0, atol=0)


if __name__ == "__main__":
    unittest.main()
