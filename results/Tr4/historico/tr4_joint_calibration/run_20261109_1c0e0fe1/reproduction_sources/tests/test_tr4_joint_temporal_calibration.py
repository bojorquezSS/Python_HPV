"""Focused contracts for the independent training/validation experiment.

These tests integrate fixed numerical candidates; they never optimize SICAM.
"""
from contextlib import ExitStack
from copy import deepcopy
from dataclasses import replace
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import numpy as np
from numpy.testing import assert_allclose, assert_array_equal

from hpv.data import original_dataset
from hpv.models.tr4 import joint_temporal_calibration as temporal
from hpv.models.tr4.equations import derivatives
from hpv.utils.vaccination import HISTORICAL_FEMALE


class JointTemporalCalibrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.guards = ExitStack()
        failure = AssertionError("The focused tests must not optimize SICAM")
        cls.guards.enter_context(patch("scipy.optimize.least_squares", side_effect=failure))
        if hasattr(temporal, "least_squares"):
            cls.guards.enter_context(patch.object(temporal, "least_squares", side_effect=failure))
        cls.raw = original_dataset()
        cls.prepared = temporal.prepare_inputs(cls.raw)
        cls.theta = np.array([.024, .0062832, .0007176, .4, 1.5, .1, .15, .02])

    @classmethod
    def tearDownClass(cls):
        cls.guards.close()

    def test_exact_partition_and_training_only_scales(self):
        train = self.prepared.training.observations
        valid = self.prepared.validation.observations
        assert_array_equal(train.years, np.arange(2016, 2022))
        assert_array_equal(valid.years, np.arange(2022, 2024))
        self.assertEqual(train.counts.shape, (6, 4))
        self.assertEqual(valid.counts.shape, (2, 4))
        self.assertEqual(int(train.mask.sum()), 23)
        self.assertEqual(int(valid.mask.sum()), 8)
        self.assertFalse(train.mask[0, 3])
        self.assertTrue(np.isnan(train.counts[0, 3]))
        assert_array_equal(train.sample_counts, [6, 6, 6, 5])
        expected = [17903.833333333332, 25783.833333333332,
                    3803.1666666666665, 2797.2]
        assert_allclose(train.scales, expected, rtol=0, atol=1e-10)
        assert_array_equal(valid.scales, train.scales)
        self.assertFalse(np.shares_memory(train.counts, valid.counts))

    def test_residuals_give_equal_total_indicator_weight(self):
        obs = self.prepared.training.observations
        predicted = obs.counts + .25 * obs.scales
        predicted[0, 3] = 1e12  # The reconstructed/absent CC cell must not enter.
        residual = temporal.residual_from_counts(predicted, obs)
        self.assertEqual(residual.shape, (23,))
        self.assertAlmostEqual(float(residual @ residual), 4 * .25**2, places=13)
        for j, count in enumerate(obs.sample_counts):
            selected = obs.mask[:, j]
            expected = np.full(int(count), .25 / np.sqrt(count))
            assert_allclose(((predicted[:, j] - obs.counts[:, j]) /
                             obs.scales[j] / np.sqrt(count))[selected], expected,
                            rtol=1e-13, atol=1e-14)

    def test_heldout_counts_do_not_change_training_or_seeds(self):
        poisoned = deepcopy(self.raw)
        source = poisoned.original_data
        source["sicam"]["casos_HPV_f"][6:] = [123456789, 234567890]
        source["lesions"]["casos_LSIL"][6:] = [345678901, 456789012]
        source["lesions"]["casos_HSIL"][6:] = [567890123, 678901234]
        source["lesions"]["casos_CC"][5:] = [789012345, 890123456]
        changed = temporal.prepare_inputs(poisoned)
        for name in ("counts", "denominators", "mask", "scales", "sample_counts"):
            assert_array_equal(getattr(self.prepared.training.observations, name),
                               getattr(changed.training.observations, name))
        assert_array_equal(self.prepared.training.demographic, changed.training.demographic)
        assert_array_equal(self.prepared.training.k_f, changed.training.k_f)
        original = temporal.Evaluator(self.prepared.training,
                                      self.prepared.conditioning).physical(self.theta)
        altered = temporal.Evaluator(changed.training,
                                     changed.conditioning).physical(self.theta)
        assert_allclose(original["prediction"], altered["prediction"], rtol=0, atol=0)
        assert_allclose(original["residual"], altered["residual"], rtol=0, atol=0)
        self.assertEqual(original["J"], altered["J"])
        first = temporal.initializations(self.prepared.conditioning)
        second = temporal.initializations(changed.conditioning)
        self.assertEqual([label for label, _ in first], [label for label, _ in second])
        for (_, theta_a), (_, theta_b) in zip(first, second):
            assert_array_equal(theta_a, theta_b)

    def test_post_cut_demography_cannot_change_training(self):
        poisoned = deepcopy(self.raw)
        demographic = poisoned.original_data["demography"]
        for name in ("Def_CC_15_49", "Def_CC_15mas"):
            demographic[name][5:] *= 100
        for name in ("Def_f_15_49", "Def_m_15_49", "Def_f_15mas"):
            demographic[name][6:] *= 20
        demographic["P45_49_f"][6:] *= 2
        demographic["P45_49_m"][6:] *= 2
        changed = temporal.prepare_inputs(poisoned)
        assert_array_equal(self.prepared.training.demographic, changed.training.demographic)
        p_original = temporal.parameter_at(5.75, self.theta, self.prepared.training,
                                            self.prepared.conditioning)
        p_changed = temporal.parameter_at(5.75, self.theta, changed.training,
                                           changed.conditioning)
        assert_array_equal([p_original.J_df, p_original.J_dm, p_original.J_d],
                           [p_changed.J_df, p_changed.J_dm, p_changed.J_d])

    def test_demographic_cc_averages_use_only_2017_through_2021(self):
        raw = self.raw.original_data["demography"]
        mu = self.raw.constants["demography"]["muertes_CC_GLOBOCAN"] / \
            self.raw.constants["demography"]["prevalencia5_CC"]
        mc = raw["Def_CC_15_49"][:5].sum() / raw["Nf_datos"][1:6].sum()
        mc_as = raw["Def_CC_15mas"][:5].sum() / raw["Nf_15mas"][1:6].sum()
        for phase in (self.prepared.training, self.prepared.validation):
            for row, year in enumerate(phase.observations.years):
                i = int(year) - 2016
                df = (raw["P45_49_f"][i] / 5 + raw["Def_f_15_49"][i]) / raw["Nf_datos"][i] - mc
                dm = (raw["P45_49_m"][i] / 5 + raw["Def_m_15_49"][i]) / raw["Nm_datos"][i]
                d = raw["Def_f_15mas"][i] / raw["Nf_15mas"][i] - mc_as + mu
                assert_allclose(phase.demographic[row], [df, dm, d], rtol=1e-14, atol=1e-15)

    def test_post_2023_projection_poison_is_irrelevant(self):
        poisoned = deepcopy(self.raw)
        demographic = poisoned.original_data["demography"]
        for name in ("Def_f_15_49", "Def_m_15_49", "Def_f_15mas"):
            demographic[name][8:] *= 100
        demographic["Nf_datos"][8:] *= 2
        demographic["Nm_datos"][8:] *= 2
        changed = temporal.prepare_inputs(poisoned)
        for left, right in ((self.prepared.training, changed.training),
                            (self.prepared.validation, changed.validation)):
            assert_array_equal(left.demographic, right.demographic)
            assert_array_equal(left.k_f, right.k_f)
        p_a = temporal.parameter_at(8., self.theta, self.prepared.validation,
                                    self.prepared.conditioning, year_index=1)
        p_b = temporal.parameter_at(8., self.theta, changed.validation,
                                    changed.conditioning, year_index=1)
        assert_array_equal([p_a.J_df, p_a.J_dm, p_a.J_d, p_a.k_f],
                           [p_b.J_df, p_b.J_dm, p_b.J_d, p_b.k_f])

    def test_prepare_does_not_build_historical_fits_or_annual_rates(self):
        with patch("hpv.parameters.transmission.calculate_transmission", side_effect=AssertionError("No derived male data")), \
             patch("hpv.parameters.progression.calculate_progression", side_effect=AssertionError("No SICAM ratios")), \
             patch("hpv.models.tr4.parameters.calculate_beta_for_tr4", side_effect=AssertionError("No annual betas")), \
             patch("hpv.models.tr4.central_inputs.central_inputs", side_effect=AssertionError("No full historical pipeline")):
            prepared = temporal.prepare_inputs(self.raw)
        self.assertEqual(int(prepared.training.observations.mask.sum()), 23)

    def test_round_trip_initial_state_and_both_population_balances(self):
        rng = np.random.default_rng(42)
        fixed = self.prepared.conditioning
        remaining = 1 - fixed.vf0 - fixed.cf0
        for _ in range(12):
            female = rng.dirichlet(np.ones(4)) * remaining
            theta = np.r_[female[:3], rng.uniform(0, 10, 5)]
            recovered = temporal.decode(temporal.encode(theta, fixed), fixed)
            assert_allclose(recovered, theta, rtol=1e-12, atol=1e-14)
            state = temporal.initial_state(recovered, fixed)
            self.assertEqual(state.shape, (8,))
            self.assertTrue(np.all(state >= -1e-15))
            assert_allclose([state[:6].sum(), state[6:].sum()], [1, 1], atol=1e-14)
            self.assertEqual(state[1], fixed.vf0)
            self.assertEqual(state[5], fixed.cf0)
            self.assertEqual(state[7], fixed.im0)
            self.assertAlmostEqual(state[0], remaining - theta[:3].sum(), places=13)

    def test_zero_boundaries_and_rates_have_no_invented_clinical_ceiling(self):
        fixed = self.prepared.conditioning
        zero = np.zeros(8)
        assert_allclose(temporal.decode(temporal.encode(zero, fixed), fixed), zero, atol=0)
        boundary = np.r_[1 - fixed.vf0 - fixed.cf0, 0., 0., np.full(5, 1e6)]
        assert_allclose(temporal.decode(temporal.encode(boundary, fixed), fixed),
                        boundary, atol=1e-12, rtol=1e-12)
        for invalid in (np.full(8, np.nan), -self.theta,
                        np.r_[1., 1., 1., np.ones(5)]):
            with self.assertRaises(ValueError):
                temporal.validate_theta(invalid, fixed)

    def test_constant_candidate_rates_and_last_node_closures(self):
        for phase, last in ((self.prepared.training, 5), (self.prepared.validation, 7)):
            for time in (last, last + .25, last + .75, last + 1.):
                p = temporal.parameter_at(time, self.theta, phase,
                                           self.prepared.conditioning,
                                           year_index=len(phase.k_f) - 1)
                assert_array_equal([p.beta_f, p.beta_m, p.PL, p.PH, p.PrC], self.theta[3:])
                assert_allclose([p.J_df, p.J_dm, p.J_d], phase.demographic[-1], rtol=0, atol=0)
                self.assertEqual(p.k_f, phase.k_f[-1])

    def test_quinquennial_weight_is_applied_once_and_endpoint_uses_left_year(self):
        demographic = self.raw.original_data["demography"]
        for phase in (self.prepared.training, self.prepared.validation):
            for i, year in enumerate(phase.observations.years):
                offset = int(year) - 2016
                expected = -np.log1p(-HISTORICAL_FEMALE[offset]) * \
                    demographic["P15_19_f"][offset] / demographic["Nf_datos"][offset]
                self.assertAlmostEqual(phase.k_f[i], expected, places=14)
                for time in (offset + .3, offset + 1.):
                    p = temporal.parameter_at(time, self.theta, phase,
                                               self.prepared.conditioning, year_index=i)
                    self.assertEqual(p.k_f, phase.k_f[i])

    def test_incidence_counts_gross_flows_and_breakthrough_vaccinated_infections(self):
        state = temporal.initial_state(self.theta, self.prepared.conditioning)
        p = temporal.parameter_at(.25, self.theta, self.prepared.training,
                                   self.prepared.conditioning, year_index=0)
        expected = np.array([p.beta_f * state[7] / state[6:].sum() *
                             (state[0] + (1 - p.eV) * state[1]),
                             p.PL * state[2], p.PH * state[3], p.PrC * state[4]])
        assert_allclose(temporal.incidence_flows(state, p), expected, rtol=0, atol=0)
        vaccinated = state.copy()
        vaccinated[1] += vaccinated[0]
        vaccinated[0] = 0.
        self.assertGreater(temporal.incidence_flows(vaccinated, p)[0], 0.)
        dx = derivatives(state, p, demography_mode="constant_population_differentiated")
        for name, src, dest, flow in (("PL", 2, 3, 1), ("PH", 3, 4, 2), ("PrC", 4, 5, 3)):
            modified = replace(p, **{name: getattr(p, name) + .03})
            expected_dx = np.zeros(8)
            expected_dx[src] = -.03 * state[src]
            expected_dx[dest] = .03 * state[src]
            assert_allclose(derivatives(state, modified, demography_mode="constant_population_differentiated") - dx,
                            expected_dx, atol=1e-14, rtol=1e-12)
            delta = temporal.incidence_flows(state, modified) - temporal.incidence_flows(state, p)
            expected_delta = np.zeros(4)
            expected_delta[flow] = .03 * state[src]
            assert_allclose(delta, expected_delta, atol=1e-14, rtol=1e-12)

    def test_fixed_candidate_simulation_and_validation_continuation(self):
        theta = self.theta.copy()
        training = temporal.simulate(theta, self.prepared.training,
                                       self.prepared.conditioning)
        final = training["final_state"].copy()
        with self.assertRaises(ValueError):
            temporal.simulate(theta, self.prepared.validation,
                                self.prepared.conditioning)
        validation = temporal.simulate(theta, self.prepared.validation,
                                         self.prepared.conditioning, initial=final)
        assert_array_equal(validation["boundary_states"][0], final)
        assert_array_equal(training["final_state"], final)
        assert_array_equal(self.theta, theta)
        self.assertEqual(training["counts"].shape, (6, 4))
        self.assertEqual(validation["counts"].shape, (2, 4))
        assert_allclose(training["counts"], training["annual_normalized"] *
                        self.prepared.training.observations.denominators[:, None], rtol=1e-14)
        for result in (training, validation):
            self.assertTrue(np.isfinite(result["states"]).all())
            self.assertTrue(np.all(result["states"] >= -2e-11))
            states = result["boundary_states"]
            assert_allclose(states[:, :6].sum(axis=1), 1., rtol=0, atol=1e-10)
            assert_allclose(states[:, 6:].sum(axis=1), 1., rtol=0, atol=1e-10)

    def test_training_evaluator_has_only_23_residuals(self):
        item = temporal.Evaluator(self.prepared.training,
                                   self.prepared.conditioning).physical(self.theta)
        self.assertEqual(item["prediction"].shape, (6, 4))
        self.assertEqual(item["residual"].shape, (23,))
        assert_allclose(item["residual"], temporal.residual_from_counts(
            item["prediction"], self.prepared.training.observations), rtol=0, atol=0)
        self.assertAlmostEqual(item["J"], float(item["residual"] @ item["residual"]), places=14)

    def test_six_new_initializations_are_deterministic_and_admissible(self):
        first = temporal.initializations(self.prepared.conditioning)
        second = temporal.initializations(self.prepared.conditioning)
        self.assertEqual(len(first), 6)
        self.assertEqual(len({label for label, _ in first}), 6)
        for (label_a, theta_a), (label_b, theta_b) in zip(first, second):
            self.assertEqual(label_a, label_b)
            self.assertEqual(theta_a.shape, (8,))
            temporal.validate_theta(theta_a, self.prepared.conditioning)
            assert_array_equal(theta_a, theta_b)
        self.assertGreater(np.ptp([theta[4] for _, theta in first]), 0.)

    def test_output_creation_cannot_overwrite_a_previous_run(self):
        with tempfile.TemporaryDirectory() as temporary:
            destination = Path(temporary) / "new_run"
            temporal.create_output(destination)
            marker = destination / "historical.txt"
            marker.write_text("preserve", encoding="utf-8")
            with self.assertRaises(FileExistsError):
                temporal.create_output(destination)
            self.assertEqual(marker.read_text(encoding="utf-8"), "preserve")


if __name__ == "__main__":
    unittest.main()
