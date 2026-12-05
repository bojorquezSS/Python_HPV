"""Focused F1/F2 trajectory and analytic-diagnostic checks; never fit."""
from io import StringIO
from pathlib import Path
from unittest.mock import patch
import argparse
import csv
import time
import unittest

import numpy as np
from numpy.testing import assert_allclose,assert_array_equal

from hpv.models.tr4 import four_progression_blocks_experiment_F as f


class ExperimentFTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.started=time.perf_counter();cls.inputs,cls.central=f.prepare_inputs()
        cls.seed=f.initializations('F1')[0][1];cls.F2seed=f.initializations('F2')[0][1]
        cls.budget=f.m1.Budget(max_simulations=180,seconds=90.);cls.reproduction={};cls.mock_calls=0
        def integrate(theta,**kwargs):
            cls.budget.reserve();return f.simulate(theta,cls.inputs,budget=cls.budget,**kwargs)
        with patch.object(f,'least_squares',side_effect=AssertionError('No fitting during focused tests')):
            with patch.object(f,'solve_ivp',wraps=f.solve_ivp) as solver:
                cls.normal=integrate(cls.seed,dense=True);cls.annual_calls=list(solver.call_args_list)
            cls.budget.reserve();cls.E=f.e.simulate(cls.seed[:12],cls.inputs,dense=True,budget=cls.budget)
            cls.strict=integrate(cls.seed,dense=True,rtol=1e-11,atol=1e-14,check_quadrature=True)
            cls.restricted=integrate(cls.F2seed,dense=True,rtol=1e-11,atol=1e-14,check_quadrature=True)
            cls.changed=f.initializations('F1')[1][1].copy();cls.changed[5:8]=[.9,.3,1.4];cls.changed[11:]=[.8,.4,1.6]
            cls.variable=integrate(cls.changed,dense=True,rtol=1e-11,atol=1e-14,check_quadrature=True)
            cls.centralF2seed=f.initializations('F2')[3][1]
            cls.centralF2=integrate(cls.centralF2seed,dense=True,rtol=1e-11,atol=1e-14,check_quadrature=True)

    def test_fourteen_parameters_and_inherited_domains(self):
        self.assertEqual(len(f.NAMES),14)
        for scenario in ('F1','F2'):
            for _,theta in f.initializations(scenario):
                assert_allclose(f.decode(f.encode(theta,self.inputs.conditioning),self.inputs.conditioning),theta,atol=1e-16,rtol=1e-14)
            lo,hi=f.coordinate_bounds(self.inputs.conditioning,scenario)
            self.assertEqual(lo.shape,(14,));self.assertTrue(np.isinf(hi[3:]).all())
            assert_array_equal(lo[1:],np.zeros(13));assert_array_equal(hi[1:3],np.ones(2))
        with self.assertRaises(ValueError):f.validate_theta(self.seed[:12],self.inputs.conditioning)

    def test_primary_E_seeds_and_central_alternatives(self):
        for scenario,reference in (('F1','reference_E1'),('F2','reference_E2')):
            starts=f.initializations(scenario);source=f.load(f.REFERENCES[reference]/'selected_solution.json')['theta']
            assert_array_equal(starts[0][1][:12],[source[k] for k in f.e.NAMES])
            self.assertEqual(starts[0][1][12],source['b2']);self.assertEqual(starts[0][1][13],source['b2'])
            assert_array_equal(starts[1][1][:3],self.central.fixed)
            assert_allclose(starts[1][1][:3],[.024,.0062832,.0007176],rtol=0,atol=1e-18)
        assert_array_equal(f.initial_state(f.initializations('F1')[1][1],self.inputs.conditioning),self.central.initial)
        self.assertEqual(self.inputs.conditioning.vf0,0.);self.assertEqual(self.inputs.conditioning.im0,.05)

    def test_F2_If0_interval_without_lesion_bounds(self):
        lo,hi=f.coordinate_bounds(self.inputs.conditioning,'F2');z=f.encode(self.F2seed,self.inputs.conditioning)
        for bound,value in ((lo,.021),(hi,.028)):
            trial=z.copy();trial[0]=bound[0];physical=f.decode(trial,self.inputs.conditioning)
            self.assertAlmostEqual(physical[0],value,places=16);f.check_scenario(physical,'F2')
        trial=self.F2seed.copy();trial[1:3]=[.1,.2]
        f.validate_theta(trial,self.inputs.conditioning);f.check_scenario(trial,'F2')
        for value in (.02,.029):
            trial=self.F2seed.copy();trial[0]=value
            with self.assertRaises(ValueError):f.Evaluator(self.inputs,'B_temporal',scenario='F2').physical(trial)
            f.check_scenario(trial,'F1')

    def test_same_31_residuals_and_exact_objective(self):
        old=f.e.prepare_inputs()[0]
        for key in ('counts','mask','denominators','scales'):assert_array_equal(getattr(self.inputs.observations,key),getattr(old.observations,key))
        r=f.residual_from_counts(self.strict['counts'],self.inputs.observations,'B_temporal');self.assertEqual(r.shape,(31,))
        changed=self.strict['counts'].copy();changed[0,3]=1e30
        assert_array_equal(r,f.residual_from_counts(changed,self.inputs.observations,'B_temporal'))
        assert_array_equal(f.weights(self.inputs.observations,'B_temporal'),[1,1,1,1,.3,.3,1.5,1.5])
        self.assertAlmostEqual(r@r,f.objectives(self.strict['counts'],self.inputs.observations,'B_temporal')['J_bal'],places=15)

    def test_nested_E1_E2_archived_counts_and_objectives(self):
        assert_allclose(self.normal['counts'],self.E['counts'],rtol=1e-12,atol=1e-8)
        assert_allclose(self.normal['boundary_states'],self.E['boundary_states'],rtol=1e-12,atol=1e-13)
        for reference,result in (('reference_E1',self.strict),('reference_E2',self.restricted)):
            with (f.REFERENCES[reference]/'annual_predictions_2016_2023.csv').open(encoding='utf-8') as h:rows=list(csv.DictReader(h))
            counts=np.array([[float(v['predicted']) for v in rows if int(v['year'])==year] for year in range(2016,2024)])
            delta=float(abs(counts-result['counts']).max());self.assertLessEqual(delta,1e-8)
            original=f.load(f.REFERENCES[reference]/'selected_solution.json')['J_bal']
            value=f.objectives(result['counts'],self.inputs.observations,'B_temporal')['J_bal']
            self.assertAlmostEqual(value,original,places=11)
            self.reproduction[reference]=dict(max_difference_cases=delta,archived_J_bal=original,reproduced_J_bal=value,
                absolute_J_difference=abs(original-value),passed=True)

    def test_beta_unchanged_and_progressions_independent_by_year(self):
        for year,a,b in ((2016,1.,1.),(2018,1.,1.),(2019,.9,.8),(2020,.3,.4),(2021,.3,.4),(2022,1.4,1.6),(2023,1.4,1.6)):
            for t in (float(year-2016),float(year-2015)):
                p=f.parameter_at(t,self.changed,self.inputs,annual_year=year)
                old=f.e.parameter_at(t,self.changed[:12],self.inputs,annual_year=year)
                assert_array_equal([p.beta_f,p.beta_m],[old.beta_f,old.beta_m])
                assert_array_equal([p.beta_f,p.beta_m],self.changed[3:5]*a)
                assert_array_equal([p.PL,p.PH,p.PrC],self.changed[8:11]*b)
                assert_array_equal([p.gamma_f,p.gamma_m,p.r_I,p.r_L],[.72,1.36,.32,.22])
        for year in (2019,2020,2022):
            left=f.parameter_at(year-2016.,self.changed,self.inputs,annual_year=year-1)
            right=f.parameter_at(year-2016.,self.changed,self.inputs,annual_year=year)
            self.assertNotEqual(left.PL,right.PL);self.assertNotEqual(left.beta_f,right.beta_f)

    def test_progression_applies_to_original_derivatives_and_flows(self):
        state=f.initial_state(self.changed,self.inputs.conditioning)
        for year in (2018,2019,2020,2022):
            p=f.parameter_at(float(year-2016),self.changed,self.inputs,annual_year=year)
            flow=f.incidence_flows(state,p);rhs=f.derivatives(state,p,demography_mode=f.MODE)
            assert_allclose(flow,[p.beta_f*state[7]/sum(state[6:])*(state[0]+(1-p.eV)*state[1]),p.PL*state[2],p.PH*state[3],p.PrC*state[4]],rtol=1e-15,atol=1e-18)
            self.assertAlmostEqual(rhs[5],flow[3]-p.J_d*state[5],places=16)

    def test_annual_state_continuity_population_and_vaccination(self):
        self.assertEqual(len(self.annual_calls),8)
        for i,call in enumerate(self.annual_calls):
            assert_array_equal(call.args[2][:8],self.normal['boundary_states'][i]);assert_array_equal(call.args[2][8:],np.zeros(4))
        for result in (self.strict,self.restricted,self.variable,self.centralF2):
            assert_allclose(result['states'][::100],result['boundary_states'],rtol=0,atol=2e-14)
            assert_allclose(result['states'][:,:6].sum(axis=1),1.,rtol=0,atol=1e-12)
            assert_allclose(result['states'][:,6:].sum(axis=1),1.,rtol=0,atol=1e-12)
            self.assertGreaterEqual(result['states'].min(),-2e-13)
            self.assertEqual(result['states'][0,1],0.);self.assertGreater(result['states'][1,1],0.)
            self.assertEqual(result['times'][0],0.);self.assertEqual(result['times'][-1],8.)

    def test_accumulators_quadrature_and_precision(self):
        for result in (self.strict,self.restricted,self.variable,self.centralF2):
            for i,year in enumerate(range(2016,2024)):
                curve=np.array([v for v in result['annual_curves'] if v[0]==year])
                assert_array_equal(curve[0,2:],np.zeros(4));assert_array_equal(curve[-1,2:],result['counts'][i])
                self.assertGreaterEqual(np.diff(curve[:,2:],axis=0).min(),-1e-7)
            self.assertLess(result['checks']['max_quadrature_error_normalized'],1e-8)
        self.assertLess((abs(self.normal['counts']-self.strict['counts'])/self.inputs.observations.scales).max(),1e-5)

    def test_local_jacobian_14_columns_against_analytic_mock(self):
        matrix=np.random.default_rng(20261110).normal(size=(32,14))*50
        def fake(theta,inputs,**kwargs):return dict(counts=(1e5+matrix@theta).reshape(8,4))
        for scenario in ('F1','F2'):
            theta=f.initializations(scenario)[1][1]
            with patch.object(f,'simulate',side_effect=fake) as spy:
                value=f.focal_identifiability(theta,self.inputs,'B_temporal',f.m1.Budget(max_simulations=20,seconds=10.),scenario)
            self.assertEqual(spy.call_count,15);type(self).mock_calls+=spy.call_count
            jac=np.array(value['B_temporal']['jacobian_physical']);self.assertEqual(jac.shape,(31,14))
            center=f.residual_from_counts(np.full((8,4),1e5),self.inputs.observations,'B_temporal')
            expected=np.column_stack([f.residual_from_counts((1e5+matrix[:,j]).reshape(8,4),self.inputs.observations,'B_temporal')-center for j in range(14)])
            assert_allclose(jac,expected,rtol=1e-5,atol=1e-8)

    def test_seed_reproducibility_and_separate_caches(self):
        for scenario in ('F1','F2'):
            for (label,a),(other,b) in zip(f.initializations(scenario),f.initializations(scenario)):
                self.assertEqual(label,other);assert_array_equal(a,b)
        theta=f.initializations('F2')[1][1]
        with patch.object(f,'simulate',return_value=dict(counts=np.ones((8,4)),checks=dict(rhs_calls=0))) as spy:
            a=f.Evaluator(self.inputs,'B_temporal',scenario='F1');b=f.Evaluator(self.inputs,'B_temporal',scenario='F2')
            first=a.physical(theta);second=b.physical(theta)
            self.assertIs(first,a.physical(theta));self.assertIsNot(first,second);self.assertEqual(spy.call_count,2)


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--output',required=True);args=parser.parse_args()
    stream=StringIO();result=unittest.TextTestRunner(stream=stream,verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(ExperimentFTests))
    output=Path(args.output);earlier=f.load(output/'failed_attempt_preflight_budget.json') if (output/'failed_attempt_preflight_budget.json').exists() else dict(actual_simulations=0,elapsed_seconds=0.)
    with (output/'focused_tests.txt').open('x',encoding='utf-8') as h:h.write(stream.getvalue())
    budget=getattr(ExperimentFTests,'budget',None)
    f.write_json(output/'preflight_budget.json',dict(tests_passed=result.wasSuccessful(),tests=result.testsRun,
        actual_simulations=(budget.simulations if budget else 0)+earlier['actual_simulations'],
        elapsed_seconds=time.perf_counter()-ExperimentFTests.started+earlier['elapsed_seconds'],
        E_reproduction=ExperimentFTests.reproduction,analytic_mock_calls=ExperimentFTests.mock_calls,
        scope='Six real fixed trajectories including both E archives; analytic mock Jacobians add no ODE integrations; charged to F1'))
    print(stream.getvalue(),flush=True)
    if not result.wasSuccessful():raise SystemExit(1)
