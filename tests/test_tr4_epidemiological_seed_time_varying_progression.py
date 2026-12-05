"""Focused D contracts; five counted fixed trajectories, fitting blocked."""
from contextlib import ExitStack
from io import StringIO
from pathlib import Path
from unittest.mock import patch
import argparse
import csv
import time
import unittest

import numpy as np
from numpy.testing import assert_allclose,assert_array_equal
from hpv.models.tr4 import epidemiological_seed_time_varying_progression_calibration as d
from hpv.models.tr4 import time_varying_progression_calibration as m3
from hpv.models.tr4 import temporal_weighted_calibration as w
from hpv.models.tr4 import joint_temporal_calibration as m0
from hpv.models.tr4 import time_varying_beta_calibration as m1


class SeedProgressionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.started=time.perf_counter();cls.guards=ExitStack()
        for module in (m3,w,m0,m1,d.fixed):
            cls.guards.enter_context(patch.object(module,'least_squares',side_effect=AssertionError('No fitting in focused tests')))
        cls.inputs,cls.central=d.prepare_inputs();cls.starts=d.initializations();cls.theta=cls.starts[0][1]
        cls.budget=m1.Budget(max_simulations=120,seconds=60.)
        cls.budget.reserve()
        with patch.object(m3,'simulate_segment',wraps=m3.simulate_segment) as spy:
            cls.normal=d.simulate(cls.theta,cls.inputs,dense=True,budget=cls.budget);cls.segment_calls=spy.call_args_list
        cls.budget.reserve();cls.strict=d.simulate(cls.theta,cls.inputs,dense=True,rtol=1e-11,atol=1e-14,check_quadrature=True,budget=cls.budget)
        cls.budget.reserve();cls.M1=w.simulate(cls.theta[:9],cls.inputs,budget=cls.budget)
        cls.changed=cls.theta.copy();cls.changed[9]=1.3
        cls.budget.reserve();cls.variable=d.simulate(cls.changed,cls.inputs,dense=True,rtol=1e-11,atol=1e-14,check_quadrature=True,budget=cls.budget)
        fixed_inputs=d.fixed.prepare_inputs();s=d.load(d.REFERENCES['reference_C']/'selected_solution.json')
        rates=np.array([s['theta'][name] for name in d.fixed.NAMES])
        cls.budget.reserve();reference=d.fixed.simulate(rates,fixed_inputs,rtol=1e-11,atol=1e-14,budget=cls.budget)
        with (d.REFERENCES['reference_C']/'annual_predictions_2016_2023.csv').open(encoding='utf-8') as h:
            actual=np.array([float(v['predicted']) for v in csv.DictReader(h)]).reshape(8,4)
        cls.reference_C_error=float(abs(reference['counts']-actual).max())

    @classmethod
    def tearDownClass(cls): cls.guards.close()

    def test_central_primary_seed_and_no_global_default_change(self):
        assert_array_equal(self.theta[:3],self.central.fixed)
        assert_allclose(self.theta[:3],[.024,.0062832,.0007176],rtol=0,atol=1e-17)
        assert_array_equal(m3.initial_state(self.theta,self.inputs.conditioning),self.central.initial)
        self.assertEqual(self.inputs.conditioning.vf0,0.)
        self.assertEqual(w.prepare_inputs().conditioning.vf0,.027775595742206824)
        self.assertEqual(self.central.source['explicit_experiment_override'],{'coverage':0.})

    def test_ten_parameters_and_CI_are_free(self):
        self.assertEqual(len(d.NAMES),10)
        point=m3.encode(self.theta,self.inputs.conditioning)
        self.assertEqual(point.shape,(10,))
        assert_allclose(m3.decode(point,self.inputs.conditioning),self.theta,atol=1e-16,rtol=1e-14)
        changed=self.theta.copy();changed[0]*=.2;changed[1]*=.5;changed[2]*=2
        state=m3.initial_state(changed,self.inputs.conditioning)
        self.assertNotEqual(state[2],self.central.initial[2])
        assert_allclose([sum(state[:6]),sum(state[6:])],1.,atol=1e-15,rtol=0)
        self.assertGreaterEqual(state.min(),0.)
        with self.assertRaises(ValueError): m3.validate_theta(np.ones(9),self.inputs.conditioning)

    def test_same_31_data_scales_objective_and_no_prevalence_residual(self):
        old=w.prepare_inputs();o=self.inputs.observations
        for name in ('counts','mask','denominators','scales','sample_counts'):
            assert_array_equal(getattr(old.observations,name),getattr(o,name))
        r=w.residual_from_counts(self.normal['counts'],o,'B_temporal')
        self.assertEqual(r.shape,(31,));self.assertFalse(o.mask[0,3])
        changed=self.normal['counts'].copy();changed[0,3]=1e20
        assert_array_equal(r,w.residual_from_counts(changed,o,'B_temporal'))
        for before,after in zip(old.segments,self.inputs.segments):
            assert_array_equal(before.k_f,after.k_f);assert_array_equal(before.demographic,after.demographic)

    def test_exact_2019_switch_in_both_derivatives_and_flows(self):
        left=m3.parameter_at(3.,self.changed,self.inputs,annual_year=2018)
        right=m3.parameter_at(3.,self.changed,self.inputs,annual_year=2019)
        assert_allclose([left.beta_f,left.beta_m],self.theta[3:5],rtol=0,atol=0)
        assert_allclose([right.beta_f,right.beta_m],self.theta[3:5]*self.theta[5],rtol=0,atol=0)
        assert_allclose([left.PL,left.PH,left.PrC],self.theta[6:9],rtol=0,atol=0)
        assert_allclose([right.PL,right.PH,right.PrC],self.theta[6:9]*1.3,rtol=0,atol=0)
        x=m3.initial_state(self.theta,self.inputs.conditioning)
        flow=m3.incidence_flows(x,right)
        assert_allclose(flow[1:],[right.PL*x[2],right.PH*x[3],right.PrC*x[4]],rtol=0,atol=0)
        derivative=m3.derivatives(x,right,demography_mode=m3.MODE)
        self.assertAlmostEqual(derivative[5],flow[3]-right.J_d*x[5],places=16)
        self.assertEqual(left.gamma_f,right.gamma_f);self.assertEqual(left.r_I,right.r_I)
        assert_array_equal(self.variable['counts'][:3],self.strict['counts'][:3])
        assert_array_equal(self.variable['boundary_states'][:4],self.strict['boundary_states'][:4])
        self.assertGreater(abs(self.variable['counts'][3:]-self.strict['counts'][3:]).max(),1.)

    def test_b2_one_equals_M1_without_refitting(self):
        self.assertEqual(self.theta[9],1.)
        assert_array_equal(self.normal['counts'],self.M1['counts'])
        assert_array_equal(self.normal['boundary_states'],self.M1['boundary_states'])
        self.assertEqual(self.reference_C_error,0.)

    def test_continuity_population_and_vaccination(self):
        self.assertEqual(len(self.segment_calls),2)
        assert_array_equal(self.segment_calls[1].kwargs['initial'],self.normal['boundary_states'][6])
        for result in (self.strict,self.variable):
            assert_array_equal(result['states'][0],m3.initial_state(self.theta,self.inputs.conditioning))
            assert_allclose(result['states'][::100],result['boundary_states'],atol=2e-14,rtol=0)
            assert_allclose(result['states'][:,:6].sum(axis=1),1.,atol=1e-12,rtol=0)
            assert_allclose(result['states'][:,6:].sum(axis=1),1.,atol=1e-12,rtol=0)
            self.assertGreaterEqual(result['states'].min(),-2e-13)
            self.assertEqual(result['times'][0],0.);self.assertEqual(result['times'][-1],8.)
            self.assertEqual(result['states'][0,1],0.);self.assertGreater(result['states'][1,1],0.)
        self.assertEqual(m3.parameter_at(0.,self.theta,self.inputs,annual_year=2016).k_f,.6877762806122891)

    def test_reset_and_independent_integrals(self):
        for result in (self.strict,self.variable):
            for i,y in enumerate(range(2016,2024)):
                r=np.array([v for v in result['annual_curves'] if v[0]==y])
                assert_array_equal(r[0,2:],np.zeros(4));assert_array_equal(r[-1,2:],result['counts'][i])
                self.assertGreaterEqual(np.diff(r[:,2:],axis=0).min(),-1e-7)
            self.assertLess(result['checks']['max_quadrature_error_normalized'],1e-8)
        self.assertLess((abs(self.normal['counts']-self.strict['counts'])/self.inputs.observations.scales).max(),1e-5)

    def test_seeds_reproducible_and_cache_separate(self):
        for (l,a),(m,b) in zip(self.starts,d.initializations()):
            self.assertEqual(l,m);assert_array_equal(a,b);self.assertEqual(a.shape,(10,))
        self.assertEqual(d.BUDGET['block_nfev'],[10,15,80])
        def fake(theta,inputs,**kwargs):
            return {'counts':np.full((8,4),1.+inputs.conditioning.vf0),'checks':{'rhs_calls':0}}
        with patch.object(m3,'simulate',side_effect=fake) as spy:
            a=m3.Evaluator(self.inputs,'B_temporal');b=m3.Evaluator(w.prepare_inputs(),'B_temporal')
            p=a.physical(self.theta);q=b.physical(self.theta)
            self.assertIs(p,a.physical(self.theta));self.assertNotEqual(p['J'],q['J'])
            self.assertEqual(spy.call_count,2)


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--output',required=True);args=parser.parse_args()
    stream=StringIO();result=unittest.TextTestRunner(stream=stream,verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(SeedProgressionTests))
    output=Path(args.output)
    with (output/'focused_tests.txt').open('x',encoding='utf-8') as h: h.write(stream.getvalue())
    budget=getattr(SeedProgressionTests,'budget',None)
    d.write_json(output/'preflight_budget.json',dict(tests_passed=result.wasSuccessful(),tests=result.testsRun,
        actual_simulations=budget.simulations if budget else 0,elapsed_seconds=time.perf_counter()-SeedProgressionTests.started,
        reference_C_reproduction_error_cases=getattr(SeedProgressionTests,'reference_C_error',None),
        scope='Five fixed full trajectories incl M1 equivalence and C reproduction; no optimization'))
    print(stream.getvalue(),flush=True)
    if not result.wasSuccessful(): raise SystemExit(1)
