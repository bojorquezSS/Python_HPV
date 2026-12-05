"""Focused fixed-CI contract checks; four counted fixed trajectories, no fits."""
from contextlib import ExitStack
from io import StringIO
from pathlib import Path
from unittest.mock import patch
import argparse
import csv
import inspect
import time
import unittest

import numpy as np
from numpy.testing import assert_allclose,assert_array_equal
from hpv.models.tr4 import fixed_epidemiological_initial_conditions_calibration as f
from hpv.models.tr4 import temporal_weighted_calibration as w
from hpv.models.tr4 import joint_temporal_calibration as m0
from hpv.models.tr4 import time_varying_beta_calibration as m1
from hpv.models.tr4.equations import derivatives


class FixedCITests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.started=time.perf_counter();cls.guards=ExitStack()
        for module in (f,w,m0,m1):
            cls.guards.enter_context(patch.object(module,'least_squares',side_effect=AssertionError('No optimization in tests')))
        # original_dataset introspects this constructor's real signature.
        # Inspect its recorded inputs instead of replacing it by a Mock.
        cls.inputs=f.prepare_inputs()
        cls.theta=f.initializations()[2][1]
        cls.budget=m1.Budget(max_simulations=120,seconds=60.)
        cls.budget.reserve()
        with patch.object(m1,'simulate',wraps=m1.simulate) as spy:
            cls.normal=f.simulate(cls.theta,cls.inputs,dense=True,budget=cls.budget)
            cls.segment_calls=spy.call_args_list
        cls.budget.reserve()
        cls.strict=f.simulate(cls.theta,cls.inputs,dense=True,check_quadrature=True,rtol=1e-11,atol=1e-14,budget=cls.budget)
        cls.reference_errors={}
        for name,directory,vf0 in (('A',f.REFERENCE_A,.027775595742206824),('B',f.REFERENCE_B,0.)):
            base=w.prepare_inputs()
            from dataclasses import replace
            base=replace(base,conditioning=replace(base.conditioning,vf0=vf0))
            s=f.load(directory/'selected_solution.json')
            full=np.array([s['theta'][n] for n in w.NAMES])
            cls.budget.reserve();result=w.simulate(full,base,rtol=1e-11,atol=1e-14,budget=cls.budget)
            with (directory/'annual_predictions_2016_2023.csv').open(encoding='utf-8') as h:
                counts=np.array([float(r['predicted']) for r in csv.DictReader(h)]).reshape(8,4)
            cls.reference_errors[name]=float(abs(result['counts']-counts).max())

    @classmethod
    def tearDownClass(cls): cls.guards.close()

    def test_central_source_and_expected_state(self):
        self.assertEqual(self.inputs.source['explicit_experiment_override'],{'coverage':0.})
        assert_allclose(self.inputs.initial,(.9686812,0.,.024,.0062832,.0007176,.000318,.95,.05),atol=2e-16,rtol=0)
        assert_allclose([sum(self.inputs.initial[:6]),sum(self.inputs.initial[6:])],1.,atol=1e-15,rtol=0)
        self.assertEqual(self.inputs.source['original_defaults']['CI_If'],.024)
        self.assertEqual(self.inputs.source['original_defaults']['hpv16_L'],.119)
        self.assertEqual(inspect.signature(f.central_ci.calculate_initial_conditions).parameters['coverage'].default,.83)
        self.assertEqual(m0.Conditioning().vf0,.027775595742206824)

    def test_six_parameters_and_fixed_state_under_rate_changes(self):
        self.assertEqual(len(f.NAMES),6)
        for theta in (self.theta,self.theta*.7,self.theta*2,np.zeros(6)):
            full=f.expand(theta,self.inputs)
            assert_array_equal(m1.initial_state(full,self.inputs.conditioning),self.inputs.initial)
            assert_allclose(f.decode(f.encode(theta)),theta,rtol=1e-14,atol=1e-16)
        with self.assertRaises(ValueError): f.validate(np.ones(9))
        with self.assertRaises(ValueError): f.validate(-np.ones(6))

    def test_initial_state_is_unchanged_in_evaluator_and_cache(self):
        original=f.simulate
        seen=[]
        def fake(theta,inputs,**kwargs):
            seen.append(tuple(m1.initial_state(f.expand(theta,inputs),inputs.conditioning)))
            return {'counts':np.full((8,4),1000.+sum(theta))}
        with patch.object(f,'simulate',side_effect=fake):
            e=f.Evaluator(self.inputs,m1.Budget(max_simulations=10,seconds=10))
            a=e.physical(self.theta)
            self.assertIs(a,e.physical(self.theta))
            e.physical(self.theta*2)
            other=f.Evaluator(self.inputs,m1.Budget(max_simulations=10,seconds=10))
            other.physical(self.theta)
            self.assertEqual(e.budget.simulations,2)
        self.assertTrue(all(x==self.inputs.initial for x in seen))
        self.assertIs(f.simulate,original)

    def test_same_observations_weights_scales_and_31_residuals(self):
        old=w.prepare_inputs();new=self.inputs.observations
        for name in ('counts','mask','denominators','scales','sample_counts'):
            assert_array_equal(getattr(old.observations,name),getattr(new,name))
        assert_array_equal(w.weights(new,'B_temporal'),[1,1,1,1,.3,.3,1.5,1.5])
        residual=w.residual_from_counts(self.normal['counts'],new,'B_temporal')
        self.assertEqual(residual.shape,(31,));self.assertFalse(new.mask[0,3])
        altered=self.normal['counts'].copy();altered[0,3]=1e12
        assert_array_equal(residual,w.residual_from_counts(altered,new,'B_temporal'))

    def test_continuity_population_and_vaccination(self):
        assert_array_equal(self.strict['states'][0],self.inputs.initial)
        self.assertEqual(len(self.segment_calls),2)
        assert_array_equal(self.segment_calls[1].kwargs['initial'],self.normal['boundary_states'][6])
        assert_allclose(self.strict['states'][::100],self.strict['boundary_states'],rtol=0,atol=2e-14)
        assert_allclose(self.strict['states'][:,:6].sum(axis=1),1,rtol=0,atol=1e-12)
        assert_allclose(self.strict['states'][:,6:].sum(axis=1),1,rtol=0,atol=1e-12)
        self.assertGreaterEqual(self.strict['states'].min(),-2e-13)
        p=w.parameter_at(0.,f.expand(self.theta,self.inputs),self.inputs.base,annual_year=2016)
        self.assertEqual(p.k_f,.6877762806122891)
        self.assertGreater(derivatives(self.inputs.initial,p,demography_mode=m1.MODE)[1],0)
        self.assertGreater(self.strict['states'][1,1],0)
        self.assertEqual(self.strict['times'][0],0)
        self.assertEqual(self.strict['times'][-1],8)

    def test_accumulators_and_precision(self):
        for i,y in enumerate(range(2016,2024)):
            rows=np.array([r for r in self.strict['annual_curves'] if r[0]==y])
            assert_array_equal(rows[0,2:],np.zeros(4))
            assert_array_equal(rows[-1,2:],self.strict['counts'][i])
            self.assertGreaterEqual(np.diff(rows[:,2:],axis=0).min(),-1e-7)
        self.assertLess(self.strict['checks']['max_quadrature_error_normalized'],1e-8)
        self.assertLess((abs(self.strict['counts']-self.normal['counts'])/self.inputs.observations.scales).max(),1e-5)
        self.assertEqual(self.reference_errors,{'A':0.,'B':0.})

    def test_reproducible_six_rate_starts_and_budget(self):
        for (l,a),(m,b) in zip(f.initializations(),f.initializations()):
            self.assertEqual(l,m);assert_array_equal(a,b);self.assertEqual(a.shape,(6,))
        self.assertEqual(f.BUDGET['block_nfev'],[15,80])
        self.assertEqual(f.BUDGET['max_simulations'],6000)


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',required=True);args=p.parse_args()
    stream=StringIO();result=unittest.TextTestRunner(stream=stream,verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(FixedCITests))
    output=Path(args.output)
    with (output/'focused_tests.txt').open('x',encoding='utf-8') as h: h.write(stream.getvalue())
    b=getattr(FixedCITests,'budget',None)
    previous=f.load(output/'preflight_budget_initial_attempt.json') if (output/'preflight_budget_initial_attempt.json').exists() else {}
    f.write_json(output/'preflight_budget.json',dict(tests_passed=result.wasSuccessful(),tests=result.testsRun,
        actual_simulations=(b.simulations if b else 0)+previous.get('actual_simulations',0),
        elapsed_seconds=time.perf_counter()-FixedCITests.started+previous.get('elapsed_seconds',0.),
        earlier_failed_attempt_recorded=bool(previous),
        reference_reproduction_errors=getattr(FixedCITests,'reference_errors',{}),
        scope='Four full fixed trajectories: new normal/strict and A/B frozen reproductions; no fitting'))
    print(stream.getvalue(),flush=True)
    if not result.wasSuccessful(): raise SystemExit(1)
