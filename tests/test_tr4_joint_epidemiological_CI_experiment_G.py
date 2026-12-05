"""Focused G checks: five counted fixed trajectories, no calibration."""
from io import StringIO
from itertools import product
from pathlib import Path
from unittest.mock import patch
import argparse
import csv
import time
import unittest

import numpy as np
from numpy.testing import assert_allclose, assert_array_equal
from hpv.models.tr4 import joint_epidemiological_CI_experiment_G as g


class ExperimentGTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.started = time.perf_counter()
        cls.inputs, cls.central = g.prepare_inputs()
        cls.budget = g.m1.Budget(max_simulations=180, seconds=90.)
        cls.seed = g.initializations()[0][1]
        cls.mock_calls = 0
        cls.reproduction = {}
        def integrate(theta, provider=g.simulate, **kwargs):
            cls.budget.reserve()
            return provider(theta, cls.inputs, budget=cls.budget, **kwargs)
        with patch.object(g, 'least_squares', side_effect=AssertionError('No fit in preflight')):
            with patch.object(g.f, 'solve_ivp', wraps=g.f.solve_ivp) as spy:
                cls.normal = integrate(cls.seed, dense=True)
                cls.calls = list(spy.call_args_list)
            cls.strict = integrate(cls.seed, dense=True, rtol=1e-11, atol=1e-14, check_quadrature=True)
            cls.original_F = integrate(cls.seed, provider=g.f.simulate, dense=True)
            cls.changed = cls.seed.copy()
            cls.changed[:3] = g.LOWER + .75*g.WIDTH
            cls.changed[5:8] = [.9, .3, 1.4]
            cls.changed[11:] = [.8, .4, 1.6]
            cls.variable = integrate(cls.changed, dense=True, rtol=1e-11, atol=1e-14, check_quadrature=True)
            cls.reference = integrate(g.reference_theta('F2'), provider=g.f.simulate,
                                      rtol=1e-11, atol=1e-14, dense=True, check_quadrature=True)

    def test_fourteen_coordinates_domains_and_all_vertices(self):
        self.assertEqual(len(g.NAMES), 14)
        assert_allclose(self.central.fixed, [.024, .0062832, .0007176], rtol=0, atol=1e-18)
        for values in product(*zip(g.LOWER, g.UPPER)):
            t = self.seed.copy(); t[:3] = values
            state = g.initial_state(t, self.inputs.conditioning)
            self.assertGreaterEqual(state.min(), 0)
            assert_allclose([sum(state[:6]), sum(state[6:])], 1., atol=1e-15, rtol=0)
            assert_allclose(g.decode(g.encode(t)), t, rtol=1e-14, atol=1e-17)
        lo, hi = g.coordinate_bounds()
        assert_array_equal(lo, np.zeros(14)); assert_array_equal(hi[:3], np.ones(3))
        self.assertTrue(np.isinf(hi[3:]).all())
        for j in range(3):
            for value in (g.LOWER[j]-1e-8, g.UPPER[j]+1e-8):
                t=self.seed.copy(); t[j]=value
                with self.assertRaises(ValueError): g.validate_theta(t)

    def test_six_reproducible_feasible_seeds_and_fixed_conditions(self):
        starts=g.initializations(); self.assertEqual(len(starts), 6)
        for (name,a),(name2,b) in zip(starts,g.initializations()):
            self.assertEqual(name,name2); assert_array_equal(a,b); g.check_scenario(a)
        for _,t in starts[:4]: assert_array_equal(t[:3],self.central.fixed)
        for j,label in enumerate(('F2','F1','E2')):
            assert_array_equal(starts[j][1][3:],g.reference_theta(label)[3:])
        c=self.inputs.conditioning
        self.assertEqual((c.vf0,c.im0),(0.,.05)); self.assertAlmostEqual(c.cf0,.000318,places=18)
        assert_allclose(g.initial_state(self.seed,c),self.central.initial,rtol=0,atol=1e-15)

    def test_F_provider_and_same_observation_contract(self):
        assert_array_equal(self.normal['counts'],self.original_F['counts'])
        assert_array_equal(self.normal['boundary_states'],self.original_F['boundary_states'])
        original=g.f.prepare_inputs()[0]
        for k in ('counts','mask','denominators','scales'):
            assert_array_equal(getattr(self.inputs.observations,k),getattr(original.observations,k))
        r=g.residual_from_counts(self.strict['counts'],self.inputs.observations,'B_temporal')
        self.assertEqual(r.shape,(31,))
        altered=self.strict['counts'].copy(); altered[0,3]=1e30
        assert_array_equal(r,g.residual_from_counts(altered,self.inputs.observations,'B_temporal'))
        self.assertAlmostEqual(r@r,g.objectives(self.strict['counts'],self.inputs.observations,'B_temporal')['J_bal'],places=14)
        assert_array_equal(g.weights(self.inputs.observations,'B_temporal'),[1,1,1,1,.3,.3,1.5,1.5])

    def test_archived_F2_reproduction_without_refitting(self):
        with (g.REFERENCES['F2']/'annual_predictions_2016_2023.csv').open(encoding='utf-8') as h:
            rows=list(csv.DictReader(h))
        expected=np.array([[float(r['predicted']) for r in rows if int(r['year'])==y] for y in range(2016,2024)])
        delta=float(abs(expected-self.reference['counts']).max())
        self.assertLess(delta,1e-8)
        archived=g.load(g.REFERENCES['F2']/'selected_solution.json')['J_bal']
        actual=g.objectives(self.reference['counts'],self.inputs.observations,'B_temporal')['J_bal']
        self.assertAlmostEqual(actual,archived,places=11)
        type(self).reproduction=dict(max_difference_cases=delta,archived_J_bal=archived,reproduced_J_bal=actual)

    def test_original_flows_and_independent_four_blocks(self):
        state=g.initial_state(self.changed,self.inputs.conditioning)
        for year,a,b in ((2016,1,1),(2018,1,1),(2019,.9,.8),(2020,.3,.4),(2021,.3,.4),(2022,1.4,1.6),(2023,1.4,1.6)):
            for t in (float(year-2016),float(year-2015)):
                p=g.parameter_at(t,self.changed,self.inputs,annual_year=year)
                assert_array_equal([p.beta_f,p.beta_m],self.changed[3:5]*a)
                assert_array_equal([p.PL,p.PH,p.PrC],self.changed[8:11]*b)
                assert_allclose(g.incidence_flows(state,p),[
                    p.beta_f*state[7]/sum(state[6:])*(state[0]+(1-p.eV)*state[1]),
                    p.PL*state[2],p.PH*state[3],p.PrC*state[4]],rtol=1e-15,atol=1e-18)
                self.assertAlmostEqual(g.derivatives(state,p,demography_mode=g.MODE)[5],p.PrC*state[4]-p.J_d*state[5],places=16)

    def test_continuity_balance_and_annual_accumulators(self):
        self.assertEqual(len(self.calls),8)
        for i,call in enumerate(self.calls):
            assert_array_equal(call.args[2][:8],self.normal['boundary_states'][i])
            assert_array_equal(call.args[2][8:],np.zeros(4))
        for result in (self.strict,self.variable):
            assert_allclose(result['states'][::100],result['boundary_states'],rtol=0,atol=2e-14)
            assert_allclose(result['states'][:,:6].sum(axis=1),1,rtol=0,atol=1e-12)
            assert_allclose(result['states'][:,6:].sum(axis=1),1,rtol=0,atol=1e-12)
            self.assertGreaterEqual(result['states'].min(),-2e-13)
            self.assertEqual(result['states'][0,1],0); self.assertGreater(result['states'][1,1],0)
            for i,y in enumerate(range(2016,2024)):
                curve=np.array([r for r in result['annual_curves'] if r[0]==y])
                assert_array_equal(curve[0,2:],np.zeros(4)); assert_array_equal(curve[-1,2:],result['counts'][i])
                self.assertGreaterEqual(np.diff(curve[:,2:],axis=0).min(),-1e-7)

    def test_strict_precision_and_quadrature(self):
        self.assertLess((abs(self.normal['counts']-self.strict['counts'])/self.inputs.observations.scales).max(),1e-5)
        for result in (self.strict,self.variable,self.reference):
            self.assertLess(result['checks']['max_quadrature_error_normalized'],1e-8)
            self.assertEqual(result['checks']['state_continuity_2022_error'],0)

    def test_local_14_column_jacobian_at_both_CI_boundaries_with_analytic_map(self):
        matrix=np.random.default_rng(20261110).normal(size=(32,14))*50
        def fake(theta,inputs,**kwargs):
            g.validate_theta(theta)
            return dict(counts=(1e5+matrix@theta).reshape(8,4))
        for boundary in (g.LOWER,g.UPPER):
            t=self.seed.copy(); t[:3]=boundary
            with patch.object(g,'simulate',side_effect=fake) as spy:
                result=g.focal_identifiability(t,self.inputs,'B_temporal',g.m1.Budget(max_simulations=20,seconds=10.))
            type(self).mock_calls+=spy.call_count
            self.assertEqual(spy.call_count,15)
            jac=np.array(result['B_temporal']['jacobian_physical']);self.assertEqual(jac.shape,(31,14))
            center=g.residual_from_counts(np.full((8,4),1e5),self.inputs.observations,'B_temporal')
            expected=np.column_stack([g.residual_from_counts((1e5+matrix[:,j]).reshape(8,4),self.inputs.observations,'B_temporal')-center for j in range(14)])
            assert_allclose(jac,expected,rtol=1e-3,atol=1e-5)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--output',required=True)
    args=parser.parse_args();output=Path(args.output)
    if (output/'preflight_budget.json').exists():raise FileExistsError('Preflight already exists; do not repeat real trajectories')
    stream=StringIO()
    result=unittest.TextTestRunner(stream=stream,verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(ExperimentGTests))
    with (output/'focused_tests.txt').open('x',encoding='utf-8') as h:h.write(stream.getvalue())
    budget=getattr(ExperimentGTests,'budget',None)
    g.write_json(output/'preflight_budget.json',dict(tests_passed=result.wasSuccessful(),tests=result.testsRun,
        actual_simulations=budget.simulations if budget else 0,
        elapsed_seconds=time.perf_counter()-ExperimentGTests.started,
        archived_F2_reproduction=ExperimentGTests.reproduction,analytic_mock_calls=ExperimentGTests.mock_calls,
        scope='Five fixed full trajectories; all charged to G diagnostic allowance; no calibration'))
    print(stream.getvalue(),flush=True)
    if not result.wasSuccessful():raise SystemExit(1)
