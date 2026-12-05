"""Pruebas de reproducción, balances de flujos y atribución pasiva de Etapa 2A.1."""
from hpv.utils.result_paths import resolve_result_path
from copy import deepcopy
from pathlib import Path
import unittest
from unittest.mock import patch
import numpy as np
from numpy.testing import assert_allclose
from hpv.models.tr4 import stage2_discrepancy_diagnostics as diagnostic

SOURCE = resolve_result_path(Path(__file__).resolve().parents[1]/"results/tr4_stage2_initial_conditions/diagnostic_20261105", prefer_existing=True)


class Stage2DiscrepancyTests(unittest.TestCase):
    @classmethod
    # Recupera la configuración congelada y una trayectoria central para comprobaciones independientes.
    def setUpClass(cls):
        cls.config, cls.x, cls.series, cls.counts, cls.den = diagnostic.load_frozen(SOURCE)
        cls.specs = diagnostic.experiments(cls.x, cls.config)
        cls.central = cls.specs[0]
        cls.annual, cls.moments, cls.sols, cls.checks = diagnostic.integrate_experiment(
            cls.x, cls.series, cls.central, cls.config)

    # Impide recalcular progresión al cargar datos congelados y reproduce las cifras archivadas.
    def test_reproduction_without_progression_recalculation(self):
        with patch("hpv.parameters.progression.calculate_progression", side_effect=AssertionError("Forbidden recalculation")):
            config, x, series, counts, den = diagnostic.load_frozen(SOURCE)
            prediction, archived, checks = diagnostic.reproduce(SOURCE, config, x, series)
        assert_allclose(prediction, archived, rtol=1e-10, atol=1e-15)
        assert_allclose(self.annual, prediction, rtol=1e-12, atol=1e-15)
        self.assertAlmostEqual(prediction[0, 2]*den[0, 2], 260219.94413816603, places=5)
        self.assertAlmostEqual(prediction[7, 0]*den[7, 0], 19.075835234342644, places=7)

    # Rechaza interpretar resultados cuando la configuración no reproduce las predicciones previas.
    def test_reproduction_gate(self):
        changed = deepcopy(self.config)
        changed["betas"]["anchor2016"][0] *= 2
        with self.assertRaisesRegex(RuntimeError, "not reproduced"):
            diagnostic.reproduce(SOURCE, changed, self.x, self.series)

    # Comprueba la suma de infecciones vacunales y los ocho balances de flujos integrados.
    def test_flow_decomposition_and_all_stock_budgets(self):
        for year, sol in enumerate(self.sols):
            m = dict(zip(diagnostic.MOMENTS, self.moments[year]))
            self.assertAlmostEqual(m["q_Sf"]+m["q_Vf"], self.annual[year, 0], places=10)
            assert_allclose(diagnostic.budget_changes(self.moments[year]), sol.y[:8, -1]-sol.y[:8, 0], atol=1e-10, rtol=1e-7)
            self.assertEqual(self.checks[year]["end_t"], year+1)
        quad12 = diagnostic.integrate_moments(self.sols[0], self.series, 0, self.central, order=12)
        assert_allclose(quad12, self.moments[0], rtol=1e-10, atol=1e-12)

    # Verifica las cuatro fuentes pasivas y la cota necesaria independiente de betas no negativas.
    def test_passive_attribution_and_initial_infection_bound(self):
        contributions, checks = diagnostic.attribute_lsil(self.sols[0], self.series, self.central)
        self.assertTrue(np.all(contributions >= 0))
        self.assertAlmostEqual(sum(contributions), self.annual[0, 2], places=10)
        bound = diagnostic.lsil_initial_bound(self.series, self.counts[0, 2]/self.den[0, 2])
        self.assertLess(bound["coefficient"]*self.x[1], contributions[0])
        self.assertLess(bound["If0_max_necessary_for_LSIL2016"], .021)
        self.assertLess(checks["stock_reconstruction_max_error"], 1e-9)

    # Comprueba ventanas de tasas, cierre anual y conservación literal de la serie fuente.
    def test_local_counterfactuals_and_no_mutation(self):
        before = deepcopy(self.series.values)
        spec = next(s for s in self.specs if s["name"] == "PL_x0.8_2016")
        for t in (0., .5, 1.):
            base = diagnostic.experiment_parameters(self.series, t, 0, self.central)
            changed = diagnostic.experiment_parameters(self.series, t, 0, spec)
            self.assertEqual(changed.PL, .8*base.PL)
            self.assertEqual(changed.PH, base.PH)
        self.assertEqual(diagnostic.experiment_parameters(self.series, 1., 1, spec),
                         diagnostic.experiment_parameters(self.series, 1., 1, self.central))
        spec = next(s for s in self.specs if s["name"] == "no_new_vaccination")
        self.assertEqual(spec["CI"], self.central["CI"])
        self.assertGreater(spec["CI"][0], 0)
        self.assertEqual(diagnostic.experiment_parameters(self.series, 8., 7, spec).k_f, 0)
        self.assertEqual(diagnostic.experiment_parameters(self.series, 8., 7, spec).eV, .93)
        for name in before:
            assert_allclose(self.series.values[name], before[name], rtol=0, atol=0)

    # Comprueba la identidad multiplicativa anual sin atribuciones causales independientes.
    def test_male_effective_susceptibility_factorization(self):
        factors = []
        for year in (0, 7):
            m = dict(zip(diagnostic.MOMENTS, self.moments[year]))
            interaction = m["male_times_effective"]/(m["male_fraction"]*m["effective_susceptibility"])
            reconstructed = self.central["betas"][0]*m["male_fraction"]*m["effective_susceptibility"]*interaction
            self.assertAlmostEqual(reconstructed, self.annual[year, 0], places=12)
            factors.append([m["male_fraction"], m["effective_susceptibility"], interaction])
        ratio = np.prod(np.array(factors[1])/factors[0])
        self.assertAlmostEqual(ratio, self.annual[7, 0]/self.annual[0, 0], places=10)


if __name__ == "__main__":
    unittest.main()
