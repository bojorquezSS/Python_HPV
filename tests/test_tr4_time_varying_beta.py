"""M1 contracts: fixed candidates only; optimizers are blocked in these tests."""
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
from hpv.models.tr4 import joint_temporal_calibration as m0
from hpv.models.tr4 import time_varying_beta_calibration as m1


class TimeVaryingBetaTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.guards = ExitStack()
        for target in (m0, m1):
            cls.guards.enter_context(patch.object(target, 'least_squares', side_effect=AssertionError('No fit in tests')))
        cls.guards.enter_context(patch('scipy.optimize.least_squares', side_effect=AssertionError('No fit in tests')))
        cls.raw = original_dataset()
        cls.inputs = m1.prepare_inputs(cls.raw)
        cls.c = cls.inputs.conditioning
        cls.theta = np.array([.024, .0062832, .0007176, .4, 1.5, .6, .1, .15, .02])

    @classmethod
    def tearDownClass(cls):
        cls.guards.close()

    def test_nested_m0_same_inputs_all_years(self):
        theta = self.theta.copy()
        theta[5] = 1.
        base = np.delete(theta, 5)
        for rtol, atol in ((1e-9, 1e-12), (1e-11, 1e-14)):
            a = m0.simulate(base, self.inputs.training, self.c, dense=True, rtol=rtol, atol=atol)
            b = m1.simulate(theta, self.inputs.training, self.c, dense=True, rtol=rtol, atol=atol)
            assert_array_equal(a['counts'], b['counts'])
            assert_array_equal(a['states'], b['states'])
            av = m0.simulate(base, self.inputs.validation, self.c, initial=a['final_state'], rtol=rtol, atol=atol)
            bv = m1.simulate(theta, self.inputs.validation, self.c, initial=b['final_state'], rtol=rtol, atol=atol)
            assert_array_equal(av['counts'], bv['counts'])

    def test_exact_break_left_limit_and_shared_factor(self):
        phase = self.inputs.training
        for t, index, factor in ((2.999999, 2, 1.), (3., 2, 1.), (3., 3, .6), (3.000001, 3, .6)):
            p = m1.parameter_at(t, self.theta, phase, self.c, index)
            assert_allclose([p.beta_f, p.beta_m], self.theta[3:5]*factor, rtol=0, atol=0)
            assert_array_equal([p.PL, p.PH, p.PrC], self.theta[6:])
        self.assertEqual(m1.parameter_at(3., self.theta, phase, self.c).beta_f, self.theta[3]*.6)

    def test_factor_cannot_change_pre_2019(self):
        other = self.theta.copy()
        other[5] = 2.1
        a = m1.simulate(self.theta, self.inputs.training, self.c)
        b = m1.simulate(other, self.inputs.training, self.c)
        assert_array_equal(a['counts'][:3], b['counts'][:3])
        assert_array_equal(a['boundary_states'][:4], b['boundary_states'][:4])
        self.assertGreater(np.max(np.abs(a['counts'][3:]-b['counts'][3:])), 1.)

    def test_single_state_continuation_and_no_third_beta_block(self):
        tr = m1.simulate(self.theta, self.inputs.training, self.c, dense=True)
        with self.assertRaises(ValueError):
            m1.simulate(self.theta, self.inputs.validation, self.c)
        va = m1.simulate(self.theta, self.inputs.validation, self.c, initial=tr['final_state'])
        assert_array_equal(va['boundary_states'][0], tr['final_state'])
        assert_array_equal(tr['states'][300], tr['boundary_states'][3])
        for i, t in ((0, 6.), (1, 8.)):
            p = m1.parameter_at(t, self.theta, self.inputs.validation, self.c, i)
            assert_allclose([p.beta_f, p.beta_m], self.theta[3:5]*self.theta[5], atol=0, rtol=0)

    def test_same_23_observations_scales_external_inputs_and_objective(self):
        old = m0.prepare_inputs(self.raw)
        for name in ('counts', 'mask', 'scales', 'sample_counts', 'denominators'):
            assert_array_equal(getattr(old.training.observations, name), getattr(self.inputs.training.observations, name))
        assert_array_equal(old.training.k_f, self.inputs.training.k_f)
        assert_array_equal(old.training.demographic, self.inputs.training.demographic)
        self.assertEqual(int(self.inputs.training.observations.mask.sum()), 23)
        self.assertEqual(int(self.inputs.validation.observations.mask.sum()), 8)
        counts = np.ones((6, 4))
        assert_array_equal(m0.residual_from_counts(counts, old.training.observations), m1.residual_from_counts(counts, self.inputs.training.observations))
        with self.assertRaises(ValueError):
            m1.Evaluator(self.inputs.validation, self.c)

    def test_heldout_poison_invariance(self):
        raw = deepcopy(self.raw)
        raw.original_data['sicam']['casos_HPV_f'][6:] = [1e9, 2e9]
        for name in ('casos_LSIL', 'casos_HSIL'):
            raw.original_data['lesions'][name][6:] = [3e9, 4e9]
        raw.original_data['lesions']['casos_CC'][5:] = [5e9, 6e9]
        changed = m1.prepare_inputs(raw)
        a = m1.Evaluator(self.inputs.training, self.c).physical(self.theta)
        b = m1.Evaluator(changed.training, changed.conditioning).physical(self.theta)
        assert_array_equal(a['residual'], b['residual'])
        self.assertEqual(a['J'], b['J'])
        for x, y in zip(m1.initializations(self.c), m1.initializations(changed.conditioning)):
            assert_array_equal(x[1], y[1])

    def test_integral_accumulators_reset_and_match_endpoints(self):
        out = m1.simulate(self.theta, self.inputs.training, self.c, dense=True, check_quadrature=True)
        curves = np.asarray(out['annual_curves'])
        for i, year in enumerate(range(2016, 2022)):
            rows = curves[curves[:, 0] == year]
            self.assertEqual(rows.shape, (101, 6))
            assert_array_equal(rows[0, 2:], np.zeros(4))
            assert_array_equal(rows[-1, 2:], out['counts'][i])
            self.assertTrue(np.all(np.diff(rows[:, 2:], axis=0) >= -1e-7))
        self.assertLess(out['checks']['max_quadrature_error_normalized'], 1e-8)
        states = out['states']
        assert_allclose(states[:, :6].sum(axis=1), 1., atol=1e-9, rtol=0)
        assert_allclose(states[:, 6:].sum(axis=1), 1., atol=1e-9, rtol=0)
        self.assertGreaterEqual(states.min(), -2e-11)

    def test_coordinates_and_nonnegative_domain_without_ceiling(self):
        for theta in (self.theta, np.zeros(9), np.r_[.1, .1, .1, np.full(6, 1e6)]):
            assert_allclose(m1.decode(m1.encode(theta, self.c), self.c), theta, rtol=1e-12, atol=1e-12)
            x = m1.initial_state(theta, self.c)
            assert_allclose([x[:6].sum(), x[6:].sum()], 1., atol=1e-14)
        for invalid in (np.ones(8), -self.theta, np.r_[1., 1., 1., np.ones(6)]):
            with self.assertRaises(ValueError):
                m1.validate_theta(invalid, self.c)

    def test_deterministic_seeds_and_embedded_m0(self):
        a, b = m1.initializations(self.c), m1.initializations(self.c)
        self.assertEqual(len(a), 6)
        self.assertEqual(a[0][0], 'embedded_M0_a2_1')
        self.assertEqual(a[0][1][5], 1.)
        for x, y in zip(a, b):
            assert_array_equal(x[1], y[1])
            self.assertEqual(x[1].shape, (9,))
            m1.validate_theta(x[1], self.c)

    def test_overwrite_rejected_and_budget_enforced(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp)/'run'
            m1.create_output(path)
            (path/'configuration.json').write_text('preserve')
            with self.assertRaises(FileExistsError):
                m1.run(path)
            self.assertEqual((path/'configuration.json').read_text(), 'preserve')
        budget = m1.Budget(max_simulations=0)
        with self.assertRaises(m1.BudgetExhausted):
            m1.Evaluator(self.inputs.training, self.c, budget).physical(self.theta)


if __name__ == '__main__':
    unittest.main()
