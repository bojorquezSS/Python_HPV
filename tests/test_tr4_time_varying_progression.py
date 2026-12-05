"""M3 fixed-candidate contracts; all optimizers blocked during these tests."""
from contextlib import ExitStack
from dataclasses import replace
from pathlib import Path
import csv
import json
import tempfile
import unittest
from unittest.mock import patch

import numpy as np
from numpy.testing import assert_allclose, assert_array_equal

from hpv.models.tr4 import time_varying_progression_calibration as m3
from hpv.models.tr4 import temporal_weighted_calibration as m1w
from hpv.models.tr4 import time_varying_beta_calibration as m1
from hpv.models.tr4.equations import derivatives


class TimeVaryingProgressionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.guards = ExitStack()
        for module in (m3, m1w, m1):
            cls.guards.enter_context(patch.object(module, 'least_squares', side_effect=AssertionError('No test fitting')))
        cls.inputs = m3.prepare_inputs()
        cls.c = cls.inputs.conditioning
        cls.theta = np.array([.024, .0062832, .0007176, .4, 1.5, .6, .1, .15, .02, 1.7])

    @classmethod
    def tearDownClass(cls):
        cls.guards.close()

    def test_b2_one_is_bitwise_M1_at_two_tolerances(self):
        theta = self.theta.copy()
        theta[9] = 1.
        for rtol, atol in ((1e-9, 1e-12), (1e-11, 1e-14)):
            a = m3.simulate(theta, self.inputs, dense=True, rtol=rtol, atol=atol)
            b = m1w.simulate(theta[:9], self.inputs, dense=True, rtol=rtol, atol=atol)
            assert_array_equal(a['counts'], b['counts'])
            assert_array_equal(a['states'], b['states'])
            assert_array_equal(a['boundary_states'], b['boundary_states'])

    def test_archived_M1_B_is_reproduced_at_b2_one(self):
        selected = json.loads((m3.REFERENCE/'selected_solution.json').read_text(encoding='utf-8'))
        theta = np.r_[[selected['theta'][n] for n in m1.NAMES], 1.]
        outcome = m3.simulate(theta, self.inputs, rtol=1e-11, atol=1e-14, dense=True, check_quadrature=True)
        with (m3.REFERENCE/'annual_predictions_2016_2023.csv').open(encoding='utf-8') as h:
            saved = list(csv.DictReader(h))
        expected = np.array([float(r['predicted']) for r in saved]).reshape(8, 4)
        assert_array_equal(outcome['counts'], expected)
        self.assertLess(outcome['checks']['max_quadrature_error_normalized'], 1e-8)

    def test_exact_2019_switch_same_coefficients_in_equations_and_flows(self):
        state = m3.initial_state(self.theta, self.c)
        left = m3.segment_parameter_at(3., self.theta, self.inputs.segments[0], self.c, 2)
        right = m3.segment_parameter_at(3., self.theta, self.inputs.segments[0], self.c, 3)
        assert_array_equal([left.PL, left.PH, left.PrC], self.theta[6:9])
        assert_allclose([right.PL, right.PH, right.PrC], self.theta[6:9]*self.theta[9], rtol=0, atol=0)
        assert_allclose([right.beta_f, right.beta_m], self.theta[3:5]*self.theta[5], rtol=0, atol=0)
        # Hold betas, vaccination and demography equal to isolate progression terms.
        base = replace(right, PL=left.PL, PH=left.PH, PrC=left.PrC)
        delta = np.array([right.PL-base.PL, right.PH-base.PH, right.PrC-base.PrC])*state[2:5]
        dx = derivatives(state, right, demography_mode=m3.MODE)-derivatives(state, base, demography_mode=m3.MODE)
        expected = np.array([0., 0., -delta[0], delta[0]-delta[1], delta[1]-delta[2], delta[2], 0., 0.])
        assert_allclose(dx, expected, rtol=1e-12, atol=1e-14)
        flows = m3.incidence_flows(state, right)
        assert_allclose(flows[1:], m3.incidence_flows(state, base)[1:]*self.theta[9], rtol=1e-14)
        self.assertEqual(flows[0], m3.incidence_flows(state, base)[0])

    def test_later_progression_cannot_affect_pre_2019(self):
        other = self.theta.copy()
        other[9] = .3
        a, b = m3.simulate(self.theta, self.inputs), m3.simulate(other, self.inputs)
        assert_array_equal(a['counts'][:3], b['counts'][:3])
        assert_array_equal(a['boundary_states'][:4], b['boundary_states'][:4])
        self.assertGreater(np.max(np.abs(a['counts'][3:]-b['counts'][3:])), 1.)

    def test_continuity_balance_nonnegativity_and_all_annual_integrals(self):
        out = m3.simulate(self.theta, self.inputs, dense=True, check_quadrature=True, rtol=1e-11, atol=1e-14)
        self.assertEqual(out['states'].shape, (801, 8))
        for index in (300, 600):
            assert_allclose(out['states'][index], out['boundary_states'][index//100], atol=2e-13, rtol=0)
        self.assertEqual(out['checks']['state_continuity_2022_error'], 0.)
        assert_allclose(out['states'][:, :6].sum(axis=1), 1., rtol=0, atol=1e-9)
        assert_allclose(out['states'][:, 6:].sum(axis=1), 1., rtol=0, atol=1e-9)
        self.assertGreaterEqual(out['states'].min(), -2e-13)
        for i, year in enumerate(range(2016, 2024)):
            curve = np.array([r for r in out['annual_curves'] if r[0] == year])
            self.assertEqual(curve.shape, (101, 6))
            assert_array_equal(curve[0, 2:], np.zeros(4))
            assert_array_equal(curve[-1, 2:], out['counts'][i])
            self.assertTrue(np.all(np.diff(curve[:, 2:], axis=0) >= -1e-7))
        self.assertLess(out['checks']['max_quadrature_error_normalized'], 1e-8)

    def test_same_31_observations_scales_weights_and_objective(self):
        o = self.inputs.observations
        assert_array_equal(o.sample_counts, [8, 8, 8, 7])
        assert_allclose(o.scales, [17180.125, 27568.5, 4144.875, 22098/7], rtol=0, atol=1e-10)
        self.assertEqual(int(o.mask.sum()), 31)
        counts = np.full((8, 4), 1000.)
        assert_array_equal(m3.residual_from_counts(counts, o, 'B_temporal'), m1w.residual_from_counts(counts, o, 'B_temporal'))
        self.assertEqual(m3.objectives(counts, o, 'B_temporal'), m1w.objectives(counts, o, 'B_temporal'))
        changed = counts.copy()
        changed[0, 3] = 1e30
        assert_array_equal(m3.residual_from_counts(counts, o, 'B_temporal'), m3.residual_from_counts(changed, o, 'B_temporal'))

    def test_six_exact_archived_base_seeds_plus_one(self):
        config = json.loads((m3.REFERENCE_ROOT/'common_configuration.json').read_text(encoding='utf-8'))
        seeds = m3.initializations(self.inputs)
        self.assertEqual(len(seeds), 6)
        for (label, theta), archived in zip(seeds, config['seeds']):
            self.assertEqual(label, archived['label'])
            assert_array_equal(theta[:9], archived['theta'])
            self.assertEqual(theta[9], 1.)
            m3.validate_theta(theta, self.c)

    def test_ten_coordinate_round_trip_domain_and_zero_factor(self):
        for theta in (self.theta, np.zeros(10), np.r_[.1, .1, .1, np.full(7, 1e5)]):
            assert_allclose(m3.decode(m3.encode(theta, self.c), self.c), theta, rtol=1e-12, atol=1e-12)
        for invalid in (np.ones(9), np.ones(12), -self.theta, np.full(10, np.nan)):
            with self.assertRaises(ValueError):
                m3.validate_theta(invalid, self.c)
        theta = self.theta.copy()
        theta[9] = 0.
        p = m3.parameter_at(4., theta, self.inputs)
        assert_array_equal([p.PL, p.PH, p.PrC], [0, 0, 0])

    def test_vaccination_closures_and_no_third_period(self):
        for t, year in ((5.75, 2021), (8., 2023)):
            p = m3.parameter_at(t, self.theta, self.inputs, annual_year=year)
            reference = m1w.parameter_at(t, self.theta[:9], self.inputs, annual_year=year)
            assert_array_equal([p.J_df, p.J_dm, p.J_d, p.k_f], [reference.J_df, reference.J_dm, reference.J_d, reference.k_f])
            assert_array_equal([p.PL, p.PH, p.PrC], self.theta[6:9]*self.theta[9])

    def test_budget_accounting_and_overwrite_protection(self):
        self.assertEqual(m3.BUDGET['max_simulations'], 6600)
        self.assertEqual(m3.BUDGET['max_seconds'], 1320.)
        self.assertEqual(m3.BUDGET['simulations_per_start'], 1100)
        self.assertEqual(m3.BUDGET['block_nfev'], [10, 15, 80])
        budget = m1.Budget(max_simulations=1)
        evaluator = m3.Evaluator(self.inputs, 'B_temporal', budget)
        evaluator.physical(self.theta)
        evaluator.physical(self.theta)
        self.assertEqual(budget.simulations, 1)
        theta = self.theta.copy()
        theta[9] += .1
        with self.assertRaises(m1.BudgetExhausted):
            evaluator.physical(theta)
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp)
            (path/'historical.txt').write_text('preserve')
            with self.assertRaises(FileExistsError):
                m3.run(path)
            self.assertEqual((path/'historical.txt').read_text(), 'preserve')


if __name__ == '__main__':
    unittest.main()
