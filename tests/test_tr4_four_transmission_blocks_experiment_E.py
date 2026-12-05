"""Focused fixed-trajectory checks for E1/E2; never optimize during tests."""
from io import StringIO
from pathlib import Path
from unittest.mock import patch
import argparse
import time
import unittest

import numpy as np
from numpy.testing import assert_allclose,assert_array_equal

from hpv.models.tr4 import four_transmission_blocks_experiment_E as e


class ExperimentETests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.started=time.perf_counter();cls.inputs,cls.central=e.prepare_inputs()
        cls.seed=e.initializations('E1')[0][1];cls.budget=e.m1.Budget(max_simulations=140,seconds=60.)
        def integrate(theta,**kwargs):
            cls.budget.reserve();return e.simulate(theta,cls.inputs,budget=cls.budget,**kwargs)
        with patch.object(e,'least_squares',side_effect=AssertionError('No fitting in focused tests')):
            with patch.object(e,'solve_ivp',wraps=e.solve_ivp) as solver:
                cls.normal=integrate(cls.seed,dense=True);cls.annual_calls=list(solver.call_args_list)
            cls.budget.reserve();cls.D=e.d.simulate(e.as_D(cls.seed),cls.inputs,dense=True,budget=cls.budget)
            cls.strict=integrate(cls.seed,dense=True,rtol=1e-11,atol=1e-14,check_quadrature=True)
            cls.changed=cls.seed.copy();cls.changed[[5,6,7,11]]=[.9,.3,1.4,.8]
            cls.variable=integrate(cls.changed,dense=True,rtol=1e-11,atol=1e-14,check_quadrature=True)
            cls.E2seed=e.initializations('E2')[-1][1]
            cls.restricted=integrate(cls.E2seed,dense=True,rtol=1e-11,atol=1e-14,check_quadrature=True)
            selected=e.load(e.REFERENCES['reference_D']/'selected_solution.json')['theta']
            cls.frozen=e.from_D([selected[k] for k in e.m3.NAMES])
            cls.reproduction=integrate(cls.frozen,dense=True,rtol=1e-11,atol=1e-14,check_quadrature=True)

    def test_central_seeds_and_fixed_conditioning(self):
        assert_allclose(self.seed[:3],[.024,.0062832,.0007176],rtol=0,atol=1e-18)
        assert_array_equal(e.initial_state(self.seed,self.inputs.conditioning),self.central.initial)
        self.assertEqual(self.inputs.conditioning.vf0,0.);self.assertEqual(self.inputs.conditioning.im0,.05)
        self.assertGreater(e.w.prepare_inputs().conditioning.vf0,0.)

    def test_twelve_coordinates_roundtrip_and_no_new_L_H_bounds(self):
        for scenario in ('E1','E2'):
            for _,theta in e.initializations(scenario):
                assert_allclose(e.decode(e.encode(theta,self.inputs.conditioning),self.inputs.conditioning),theta,atol=1e-16,rtol=1e-14)
        self.assertEqual(len(e.NAMES),12)
        lo,hi=e.coordinate_bounds(self.inputs.conditioning,'E2')
        self.assertTrue(np.isinf(hi[3:]).all());assert_array_equal(lo[1:],np.zeros(11));assert_array_equal(hi[1:3],np.ones(2))
        trial=self.seed.copy();trial[1:3]=[.1,.2]
        e.validate_theta(trial,self.inputs.conditioning);e.check_scenario(trial,'E2')
        for j in range(12):
            other=self.seed.copy();other[j]*=1.01
            self.assertNotEqual(e.decode(e.encode(other,self.inputs.conditioning),self.inputs.conditioning)[j],self.seed[j])

    def test_E2_interval_in_transformed_coordinates(self):
        c=self.inputs.conditioning;lo,hi=e.coordinate_bounds(c,'E2');z=e.encode(self.seed,c)
        for bound,value in ((lo,.021),(hi,.028)):
            trial=z.copy();trial[0]=bound[0];physical=e.decode(trial,c)
            self.assertAlmostEqual(physical[0],value,places=16);e.check_scenario(physical,'E2')
        for value in (.02,.029):
            trial=self.seed.copy();trial[0]=value
            with self.assertRaises(ValueError):e.Evaluator(self.inputs,'B_temporal',scenario='E2').physical(trial)
            e.check_scenario(trial,'E1')
        self.assertGreaterEqual(self.restricted['states'][0,2],.021);self.assertLessEqual(self.restricted['states'][0,2],.028)

    def test_same_31_residuals_data_weights_scales(self):
        original=e.d.prepare_inputs()[0]
        for attr in ('counts','mask','denominators','scales'):
            assert_array_equal(getattr(self.inputs.observations,attr),getattr(original.observations,attr))
        counts=self.strict['counts'];r=e.residual_from_counts(counts,self.inputs.observations,'B_temporal')
        self.assertEqual(r.shape,(31,));self.assertFalse(self.inputs.observations.mask[0,3])
        changed=counts.copy();changed[0,3]=1e30
        assert_array_equal(r,e.residual_from_counts(changed,self.inputs.observations,'B_temporal'))
        assert_array_equal(e.weights(self.inputs.observations,'B_temporal'),[1,1,1,1,.3,.3,1.5,1.5])

    def test_exact_D_nesting_and_frozen_D_reproduction(self):
        assert_array_equal(self.normal['counts'],self.D['counts'])
        assert_array_equal(self.normal['boundary_states'],self.D['boundary_states'])
        import csv
        with (e.REFERENCES['reference_D']/'annual_predictions_2016_2023.csv').open(encoding='utf-8') as h:rows=list(csv.DictReader(h))
        original=np.array([[float(r['predicted']) for r in rows if int(r['year'])==y] for y in range(2016,2024)])
        assert_array_equal(self.reproduction['counts'],original)

    def test_block_factors_independent_and_left_limits(self):
        theta=self.changed
        for year,factor in ((2016,1.),(2018,1.),(2019,.9),(2020,.3),(2021,.3),(2022,1.4),(2023,1.4)):
            for t in (year-2016.,year-2015.):
                p=e.parameter_at(t,theta,self.inputs,annual_year=year)
                self.assertEqual(p.beta_f,theta[3]*factor);self.assertEqual(p.beta_m,theta[4]*factor)
                b=1. if year<2019 else theta[11]
                assert_array_equal([p.PL,p.PH,p.PrC],theta[8:11]*b)
        for year in (2019,2020,2022):
            left=e.parameter_at(year-2016.,theta,self.inputs,annual_year=year-1)
            right=e.parameter_at(year-2016.,theta,self.inputs,annual_year=year)
            self.assertNotEqual(left.beta_f,right.beta_f)
            if year!=2019:assert_array_equal([left.PL,left.PH,left.PrC],[right.PL,right.PH,right.PrC])

    def test_providers_apply_to_derivatives_and_accumulator_flows(self):
        state=e.initial_state(self.seed,self.inputs.conditioning)
        for year in (2018,2019,2020,2022):
            p=e.parameter_at(float(year-2016),self.changed,self.inputs,annual_year=year)
            flow=e.incidence_flows(state,p)
            expected=[p.beta_f*state[7]/sum(state[6:])*(state[0]+(1-p.eV)*state[1]),p.PL*state[2],p.PH*state[3],p.PrC*state[4]]
            assert_array_equal(flow,expected)
            rhs=e.derivatives(state,p,demography_mode=e.MODE)
            self.assertAlmostEqual(rhs[5],flow[3]-p.J_d*state[5],places=16)
            self.assertEqual(p.gamma_f,.72);self.assertEqual(p.gamma_m,1.36);self.assertEqual(p.r_I,.32);self.assertEqual(p.r_L,.22)

    def test_annual_state_continuity_and_only_accumulator_resets(self):
        self.assertEqual(len(self.annual_calls),8)
        for i,call in enumerate(self.annual_calls):
            self.assertEqual(call.args[1],(float(i),float(i+1)))
            assert_array_equal(call.args[2][:8],self.normal['boundary_states'][i])
            assert_array_equal(call.args[2][8:],np.zeros(4))
        for result in (self.strict,self.variable,self.restricted,self.reproduction):
            assert_allclose(result['states'][::100],result['boundary_states'],rtol=0,atol=2e-14)
            assert_allclose(result['states'][:,:6].sum(axis=1),1.,rtol=0,atol=1e-12)
            assert_allclose(result['states'][:,6:].sum(axis=1),1.,rtol=0,atol=1e-12)
            self.assertGreaterEqual(result['states'].min(),-2e-13)
            self.assertEqual(result['states'][0,1],0.);self.assertGreater(result['states'][1,1],0.)
            self.assertEqual(result['times'][0],0.);self.assertEqual(result['times'][-1],8.)

    def test_annual_integrals_precision_and_accumulator_resets(self):
        for result in (self.strict,self.variable,self.restricted,self.reproduction):
            for i,y in enumerate(range(2016,2024)):
                curve=np.array([v for v in result['annual_curves'] if v[0]==y])
                assert_array_equal(curve[0,2:],np.zeros(4));assert_array_equal(curve[-1,2:],result['counts'][i])
                self.assertGreaterEqual(np.diff(curve[:,2:],axis=0).min(),-1e-7)
            self.assertLess(result['checks']['max_quadrature_error_normalized'],1e-8)
        self.assertLess((abs(self.normal['counts']-self.strict['counts'])/self.inputs.observations.scales).max(),1e-5)

    def test_reproducibility_independent_seeds_and_caches(self):
        for scenario in ('E1','E2'):
            for (label,a),(other,b) in zip(e.initializations(scenario),e.initializations(scenario)):
                self.assertEqual(label,other);assert_array_equal(a,b)
        for (_,a),(_,b) in zip(e.initializations('E1'),e.initializations('E2')):assert_array_equal(a[1:],b[1:])
        def fake(theta,inputs,**kwargs):return dict(counts=np.ones((8,4)),checks=dict(rhs_calls=0))
        with patch.object(e,'simulate',side_effect=fake) as spy:
            a=e.Evaluator(self.inputs,'B_temporal',scenario='E1');b=e.Evaluator(self.inputs,'B_temporal',scenario='E2')
            x=a.physical(self.seed);y=b.physical(self.seed)
            self.assertIs(x,a.physical(self.seed));self.assertIsNot(x,y);self.assertEqual(spy.call_count,2)


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',required=True);args=p.parse_args()
    stream=StringIO();result=unittest.TextTestRunner(stream=stream,verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(ExperimentETests))
    output=Path(args.output)
    earlier=e.load(output/'failed_attempt_preflight_budget.json') if (output/'failed_attempt_preflight_budget.json').exists() else dict(actual_simulations=0,elapsed_seconds=0.)
    with (output/'focused_tests.txt').open('x',encoding='utf-8') as h:h.write(stream.getvalue())
    budget=getattr(ExperimentETests,'budget',None)
    e.write_json(output/'preflight_budget.json',dict(tests_passed=result.wasSuccessful(),tests=result.testsRun,
        actual_simulations=(budget.simulations if budget else 0)+earlier['actual_simulations'],
        elapsed_seconds=time.perf_counter()-ExperimentETests.started+earlier['elapsed_seconds'],
        earlier_attempt=earlier if earlier['actual_simulations'] else None,
        scope='Six fixed trajectories per attempt; includes failed-attempt checks; charged entirely to E1; no optimization'))
    print(stream.getvalue(),flush=True)
    if not result.wasSuccessful():raise SystemExit(1)
