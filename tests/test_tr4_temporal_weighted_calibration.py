"""Focused descriptive A/B contracts. Fits are blocked; only fixed candidates run."""
from contextlib import ExitStack
from copy import deepcopy
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import numpy as np
from numpy.testing import assert_allclose, assert_array_equal

from hpv.data import original_dataset
from hpv.models.tr4 import temporal_weighted_calibration as w
from hpv.models.tr4 import time_varying_beta_calibration as m1
from hpv.models.tr4 import joint_temporal_calibration as m0


class TemporalWeightedTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.guards = ExitStack()
        for module in (w, m0, m1):
            cls.guards.enter_context(patch.object(module, 'least_squares', side_effect=AssertionError('No fitting in tests')))
        cls.raw = original_dataset()
        cls.inputs = w.prepare_inputs(cls.raw)
        cls.theta = np.array([.024, .0062832, .0007176, .4, 1.5, .6, .1, .15, .02])

    @classmethod
    def tearDownClass(cls):
        cls.guards.close()

    def test_31_cells_and_full_period_scales(self):
        o = self.inputs.observations
        assert_array_equal(o.years, range(2016, 2024))
        assert_array_equal(o.sample_counts, [8, 8, 8, 7])
        assert_allclose(o.scales, [17180.125, 27568.5, 4144.875, 22098/7], rtol=0, atol=1e-10)
        self.assertEqual(int(o.mask.sum()), 31)
        self.assertFalse(o.mask[0, 3])
        self.assertTrue(np.all(o.mask[6:]))
        self.assertNotIn('validation_years', self.inputs.provenance)

    def test_unit_normalized_errors_equalize_nominal_indicator_weights(self):
        o = self.inputs.observations
        predicted = o.counts+o.scales
        for arm in w.ARMS:
            r = w.residual_from_counts(predicted, o, arm)
            self.assertEqual(r.shape, (31,))
            self.assertAlmostEqual(float(r@r), 4., places=13)
        raw = w.objectives(predicted, o, 'B_temporal')
        self.assertAlmostEqual(raw['J_raw'], 3*.95+6.6/7, places=13)

    def test_weights_are_sqrt_and_ratios_preserved(self):
        o = self.inputs.observations
        assert_array_equal(w.weights(o, 'B_temporal'), [1, 1, 1, 1, .3, .3, 1.5, 1.5])
        W = (w.weights(o, 'B_temporal')[:, None]*o.mask).sum(axis=0)
        assert_allclose(W, [7.6, 7.6, 7.6, 6.6], atol=1e-14)
        sums = []
        for i in (4, 6):
            predicted = o.counts.copy()
            predicted[i, 0] += o.scales[0]
            r = w.residual_from_counts(predicted, o, 'B_temporal')
            sums.append(float(r@r))
            self.assertAlmostEqual(sums[-1], w.weights(o, 'B_temporal')[i]/W[0], places=14)
        self.assertAlmostEqual(sums[1]/sums[0], 5., places=13)

    def test_uniform_matches_original_residual_formula_with_31_cells(self):
        o = self.inputs.observations
        predictions = np.full((8, 4), 1000.)
        assert_allclose(w.residual_from_counts(predictions, o, 'A_uniform'),
                        m0.residual_from_counts(predictions, o), rtol=1e-15, atol=1e-15)
        values = w.objectives(predictions, o, 'A_uniform')
        self.assertEqual(values['J_bal'], values['J_raw'])

    def test_absent_cc_and_no_extra_male_observation(self):
        o = self.inputs.observations
        predictions = np.ones((8, 4))
        a = w.residual_from_counts(predictions, o, 'B_temporal')
        predictions[0, 3] = 1e30
        assert_array_equal(a, w.residual_from_counts(predictions, o, 'B_temporal'))
        with self.assertRaises(ValueError):
            w.weights(o, 'M2')

    def test_2022_2023_are_used_in_scales_and_residuals(self):
        raw = deepcopy(self.raw)
        raw.original_data['sicam']['casos_HPV_f'][6:] = [100000, 200000]
        changed = w.prepare_inputs(raw)
        self.assertNotEqual(self.inputs.observations.scales[0], changed.observations.scales[0])
        self.assertNotEqual(w.objectives(np.ones((8, 4)), self.inputs.observations, 'A_uniform')['J_bal'],
                            w.objectives(np.ones((8, 4)), changed.observations, 'A_uniform')['J_bal'])
        for a, b in zip(self.inputs.segments, changed.segments):
            assert_array_equal(a.demographic, b.demographic)
            assert_array_equal(a.k_f, b.k_f)

    def test_external_providers_preserve_closures_and_vaccination(self):
        old = m0.prepare_inputs(self.raw)
        for a, b in zip(self.inputs.segments, (old.training, old.validation)):
            assert_array_equal(a.demographic, b.demographic)
            assert_array_equal(a.k_f, b.k_f)
        for time, year in ((5.75, 2021), (8., 2023)):
            p = w.parameter_at(time, self.theta, self.inputs, annual_year=year)
            segment = old.training if year == 2021 else old.validation
            assert_array_equal([p.J_df, p.J_dm, p.J_d], segment.demographic[-1])
            self.assertEqual(p.k_f, segment.k_f[-1])
        a = w.parameter_at(3., self.theta, self.inputs, annual_year=2018)
        b = w.parameter_at(3., self.theta, self.inputs, annual_year=2019)
        assert_allclose([a.beta_f, a.beta_m], self.theta[3:5], rtol=0, atol=0)
        assert_allclose([b.beta_f, b.beta_m], self.theta[3:5]*self.theta[5], rtol=0, atol=0)

    def test_fixed_trajectory_same_for_both_arms(self):
        a = w.Evaluator(self.inputs, 'A_uniform').physical(self.theta)
        b = w.Evaluator(self.inputs, 'B_temporal').physical(self.theta)
        assert_array_equal(a['result']['counts'], b['result']['counts'])
        assert_array_equal(a['result']['boundary_states'], b['result']['boundary_states'])
        self.assertNotEqual(a['J'], b['J'])

    def test_combined_simulation_is_exact_historical_continuation(self):
        out = w.simulate(self.theta, self.inputs, dense=True, check_quadrature=True)
        old0 = m1.simulate(self.theta, self.inputs.segments[0], self.inputs.conditioning)
        old1 = m1.simulate(self.theta, self.inputs.segments[1], self.inputs.conditioning, initial=old0['final_state'])
        assert_array_equal(out['counts'], np.vstack([old0['counts'], old1['counts']]))
        self.assertEqual(out['states'].shape, (801, 8))
        assert_array_equal(out['states'][300], out['boundary_states'][3])
        assert_array_equal(out['states'][600], out['boundary_states'][6])
        self.assertEqual(out['checks']['state_continuity_2022_error'], 0.)
        for i, year in enumerate(range(2016, 2024)):
            rows = np.array([r for r in out['annual_curves'] if r[0] == year])
            self.assertEqual(rows.shape, (101, 6))
            assert_array_equal(rows[0, 2:], np.zeros(4))
            assert_array_equal(rows[-1, 2:], out['counts'][i])
            self.assertTrue(np.all(np.diff(rows[:, 2:], axis=0) >= -1e-7))
        assert_allclose(out['states'][:, :6].sum(axis=1), 1., atol=1e-9, rtol=0)
        assert_allclose(out['states'][:, 6:].sum(axis=1), 1., atol=1e-9, rtol=0)
        self.assertGreaterEqual(out['states'].min(), -2e-11)
        self.assertLess(out['checks']['max_quadrature_error_normalized'], 1e-8)

    def test_a2_one_matches_m0_with_same_calendars(self):
        theta = self.theta.copy()
        theta[5] = 1.
        result = w.simulate(theta, self.inputs)
        base = np.delete(theta, 5)
        a = m0.simulate(base, self.inputs.segments[0], self.inputs.conditioning)
        b = m0.simulate(base, self.inputs.segments[1], self.inputs.conditioning, initial=a['final_state'])
        assert_array_equal(result['counts'], np.vstack([a['counts'], b['counts']]))

    def test_identical_deterministic_seeds_and_budget_domain(self):
        a, b = w.initializations(self.inputs), w.initializations(self.inputs)
        self.assertEqual(len(a), 6)
        for (la, ta), (lb, tb) in zip(a, b):
            self.assertEqual(la, lb)
            assert_array_equal(ta, tb)
            m1.validate_theta(ta, self.inputs.conditioning)
        self.assertEqual(w.BUDGET['block_nfev'], [10, 15, 80])
        budget = m1.Budget(max_simulations=1)
        evaluator = w.Evaluator(self.inputs, 'A_uniform', budget)
        evaluator.physical(self.theta)
        evaluator.physical(self.theta)
        self.assertEqual(budget.simulations, 1)
        changed = self.theta.copy()
        changed[5] += .1
        with self.assertRaises(m1.BudgetExhausted):
            evaluator.physical(changed)

    def test_previous_output_cannot_be_overwritten(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp)/'old'
            path.mkdir()
            (path/'historical.txt').write_text('preserve')
            with self.assertRaises(FileExistsError):
                w.run(path)
            self.assertEqual((path/'historical.txt').read_text(), 'preserve')


if __name__ == '__main__':
    unittest.main()
