"""Contrafactual pareado de Tr0: vacunación, ruido común y continuidad histórica."""

from dataclasses import replace
import hashlib
import unittest
from unittest.mock import patch

import numpy as np
from numpy.testing import assert_allclose, assert_array_equal

from hpv.data import original_dataset, recalculate
from hpv.experiments.contrafactual import tr0_historical as experiment
from hpv.models.tr0.simulation import simulate_ensemble


class HistoricalCounterfactualTests(unittest.TestCase):
    # Recupera eA y ejecuta la comparación histórica corta una sola vez para las pruebas.
    @classmethod
    def setUpClass(cls):
        cls.setup = experiment.prepare_experiment()
        cls.result = experiment.simulate_pair(cls.setup)

    # Comprueba las ocho tasas históricas y las proporciones de población de referencia.
    def test_vaccination_preflight_is_exact(self):
        rows = self.setup.vaccination_check
        self.assertEqual(len(rows), 8)
        # Compara cada año con los valores archivados y con la razón de población correspondiente.
        for row in rows:
            saved = self.setup.source.vaccination[row["year"]]
            self.assertEqual(row["kF"], saved.kF)
            self.assertEqual(row["kM"], 0)
            self.assertEqual(row["population_weight"], row["P15_19_f"] / row["P15_49_f"])
            self.assertEqual(row["effective_coverage_f"], row["coverage_f"] * row["population_weight"])

    # Rechaza una tasa discordante antes de poder invocar el integrador.
    def test_vaccination_discrepancy_stops_execution(self):
        vaccination = dict(self.setup.source.vaccination)
        vaccination[2022] = replace(vaccination[2022], kF=2 * vaccination[2022].kF)
        source = replace(self.setup.source, vaccination=vaccination)
        with patch.object(experiment, "load_ea_source", return_value=source), \
             patch.object(experiment, "simulate_ensemble", side_effect=AssertionError("No integrar")) as integrator:
            with self.assertRaises(ValueError):
                experiment.prepare_experiment()
            integrator.assert_not_called()

    # Comprueba periodo, paso, semillas y número de estados de ambas ramas.
    def test_original_configuration_and_horizon(self):
        self.assertEqual(self.setup.config.step, 0.01)
        self.assertEqual(self.setup.config.seeds, tuple(range(202200, 202216)))
        self.assertEqual(self.setup.source.fixed_parameters["sigma"], 0.0003)
        self.assertEqual(self.setup.source.demography_mode, "constant_population_differentiated")
        self.assertEqual(self.result["historical"].shape, (16, 801, 9))
        self.assertEqual(self.result["no_vaccination"].shape, (16, 801, 9))
        self.assertEqual(self.result["times"][0], 0)
        self.assertEqual(self.result["times"][-1], 8)

    # Verifica las mismas CI calibradas para todas las parejas.
    def test_initial_conditions_are_identical_and_calibrated(self):
        expected = np.repeat(self.setup.source.initial_conditions.state[None, :], 16, axis=0)
        assert_array_equal(self.result["historical"][:, 0], expected)
        assert_array_equal(self.result["no_vaccination"][:, 0], expected)

    # Contrasta las tasas de cada bloque y la ausencia total de vacunación contrafactual.
    def test_only_vaccination_differs_between_scenarios(self):
        # Comprueba los parámetros que realmente se utilizaron en cada tramo anual.
        for row in self.result["annual_parameters"]:
            rates = self.setup.source.rates_at_year(row["year"])
            self.assertEqual({name: row[name] for name in rates}, rates)
            self.assertEqual(row["historical_kF"], self.setup.source.vaccination[row["year"]].kF)
            self.assertEqual(row["historical_kM"], 0)
            self.assertEqual(row["no_vaccination_kF"], 0)
            self.assertEqual(row["no_vaccination_kM"], 0)

    # Inspecciona los incrementos y estados entregados efectivamente al integrador.
    def test_paired_noise_continuity_and_reproducible_replay(self):
        previous = None
        calls = []

        # Comprueba cada llamada anual sin sustituir la implementación del integrador.
        def record(parameters, initial, states, *, step, brownian_increments, demography_mode):
            nonlocal previous
            assert_array_equal(brownian_increments[:16], brownian_increments[16:])
            assert_array_equal(parameters.kF[16:], np.zeros(16))
            assert_array_equal(parameters.kM, np.zeros(32))
            # Contrasta la frontera con el final real de la llamada anterior.
            if previous is not None:
                assert_array_equal(states, previous)
            result = simulate_ensemble(parameters, initial, states, step=step,
                brownian_increments=brownian_increments, demography_mode=demography_mode)
            previous = result[:, -1].copy()
            calls.append(brownian_increments.copy())
            return result

        with patch.object(experiment, "simulate_ensemble", side_effect=record):
            replay = experiment.simulate_pair(self.setup)
        self.assertEqual(len(calls), 8)
        assert_array_equal(replay["historical"], self.result["historical"])
        assert_array_equal(replay["no_vaccination"], self.result["no_vaccination"])
        # Reconstruye el banco usado a partir de las llamadas registradas.
        assert_array_equal(np.concatenate([call[:16] for call in calls], axis=1), self.setup.brownian)

    # Comprueba que las semillas regeneran el mismo banco fino/grueso que archivó eA.
    def test_original_seed_bank_is_recovered(self):
        self.assertTrue(self.setup.regenerated_brownian_identical)
        self.assertFalse(self.setup.brownian.flags.writeable)
        with np.load(self.setup.source.run_directory / "ensemble.npz", allow_pickle=False) as archive:
            assert_array_equal(self.setup.brownian, archive["brownian_increments"])

    # Comprueba finitud, no negatividad y los balances demográficos estocásticos.
    def test_numerical_admissibility(self):
        # No exige población femenina exactamente constante cuando sigma es distinto de cero.
        for name in ("historical", "no_vaccination"):
            self.assertTrue(np.isfinite(self.result[name]).all())
            self.assertGreaterEqual(self.result[name].min(), 0)
            self.assertLess(self.result["numerical"][name]["maximum_male_population_error"], 1e-11)
            self.assertLess(self.result["numerical"][name]["maximum_stochastic_balance_residual"], 1e-12)

    # Contrasta la rama histórica con eA sin requerir igualdad bit a bit de sus estados.
    def test_historical_reproduction_matches_archived_ea(self):
        self.assertTrue(self.result["historical_matches_archive"])
        assert_allclose(self.result["historical"], self.setup.archived_states, rtol=1e-9, atol=1e-12)

    # Verifica las unidades y los denominadores de la comparación final.
    def test_endpoint_summary_denominators_and_units(self):
        rows = experiment.summarize(self.result)
        self.assertEqual([row["variable"] for row in rows], ["If", "Im", "Cf"])
        # Comprueba cada diferencia sin interpretar los estados como incidencias acumuladas.
        for row in rows:
            h, n = row["historical_mean_normalized"], row["no_vaccination_mean_normalized"]
            self.assertEqual(row["absolute_no_minus_historical_per100000"], (n-h)*1e5)
            self.assertEqual(row["percent_reduction_vs_no_vaccination"], 100*(n-h)/n)
            self.assertEqual(row["percent_excess_vs_historical"], 100*(n-h)/h)
            self.assertEqual(row["endpoint"], "2024-01-01")

    # Confirma que ni las simulaciones ni la preparación alteraron los resultados originales.
    def test_source_files_are_unchanged(self):
        self.assertEqual(experiment.source_hashes(self.setup.source.run_directory), self.setup.original_hashes)
        self.assertEqual(hashlib.sha256(self.setup.brownian.tobytes()).hexdigest(),
                         hashlib.sha256(self.setup.brownian.copy().tobytes()).hexdigest())
