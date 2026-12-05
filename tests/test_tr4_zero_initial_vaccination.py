"""Focused checks with three counted fixed trajectories; optimization blocked."""
from contextlib import ExitStack
from io import StringIO
from pathlib import Path
from unittest.mock import patch
import argparse
import json
import time
import unittest

import numpy as np
from numpy.testing import assert_allclose, assert_array_equal
from hpv.models.tr4 import zero_initial_vaccination_calibration as z
from hpv.models.tr4 import temporal_weighted_calibration as w
from hpv.models.tr4 import time_varying_beta_calibration as m1
from hpv.models.tr4 import joint_temporal_calibration as m0
from hpv.models.tr4.equations import derivatives


class ZeroVaccinationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.started=time.perf_counter()
        cls.guards=ExitStack()
        for module in (w,m0,m1):
            cls.guards.enter_context(patch.object(module,'least_squares',side_effect=AssertionError('Fits forbidden in tests')))
        cls.inputs=z.prepare_inputs()
        cls.starts=z.seeds(cls.inputs)
        cls.theta=cls.starts[2][1]
        cls.budget=m1.Budget(max_simulations=120,seconds=60.)
        cls.budget.reserve()
        with patch.object(m1,'simulate',wraps=m1.simulate) as spy:
            cls.normal=z.simulate(cls.theta,cls.inputs,dense=True,budget=cls.budget)
            cls.segment_calls=spy.call_args_list
        cls.budget.reserve()
        cls.strict=z.simulate(cls.theta,cls.inputs,dense=True,check_quadrature=True,rtol=1e-11,atol=1e-14,budget=cls.budget)
        old=w.prepare_inputs()
        archived=z.load(z.REFERENCE/'selected_solution.json')
        ref_theta=np.array([archived['theta'][n] for n in z.NAMES])
        cls.budget.reserve()
        reference=w.simulate(ref_theta,old,rtol=1e-11,atol=1e-14,budget=cls.budget)
        import csv
        with (z.REFERENCE/'annual_predictions_2016_2023.csv').open() as f:
            rows=list(csv.DictReader(f))
        archived_counts=np.array([float(r['predicted']) for r in rows]).reshape(8,4)
        cls.reference_error=float(np.max(np.abs(reference['counts']-archived_counts)))

    @classmethod
    def tearDownClass(cls):
        cls.guards.close()

    def test_exact_zero_and_defaults_preserved(self):
        self.assertEqual(self.inputs.conditioning.vf0,0.)
        self.assertEqual(z.initial_state(self.theta,self.inputs)[1],0.)
        self.assertEqual(self.strict['states'][0,1],0.)
        self.assertEqual(m0.Conditioning().vf0,.027775595742206824)
        self.assertEqual(m1.Conditioning().vf0,.027775595742206824)
        with self.assertRaises(ValueError):
            z.require_zero(w.prepare_inputs())

    def test_physical_seeds_and_new_simplex(self):
        archived=z.load(z.REFERENCE_ROOT/'common_configuration.json')
        for (label,theta),r in zip(self.starts,archived['seeds']):
            self.assertEqual(label,r['label'])
            assert_array_equal(theta,r['theta'])
            decoded=m1.decode(m1.encode(theta,self.inputs.conditioning),self.inputs.conditioning)
            assert_allclose(decoded,theta,rtol=1e-14,atol=1e-16)
            state=z.initial_state(theta,self.inputs)
            assert_allclose([sum(state[:6]),sum(state[6:])],1,atol=1e-15,rtol=0)

    def test_same_data_objective_and_calendar(self):
        old=w.prepare_inputs()
        a,b=old.observations,self.inputs.observations
        for n in ('counts','mask','denominators','scales','sample_counts'):
            assert_array_equal(getattr(a,n),getattr(b,n))
        self.assertEqual(b.mask.sum(),31)
        self.assertFalse(b.mask[0,3])
        r=w.residual_from_counts(self.normal['counts'],b,'B_temporal')
        self.assertEqual(r.shape,(31,))
        self.assertEqual(float(r@r),w.objectives(self.normal['counts'],b,'B_temporal')['J_bal'])
        for a,b in zip(old.segments,self.inputs.segments):
            assert_array_equal(a.k_f,b.k_f)
            assert_array_equal(a.demographic,b.demographic)

    def test_vaccination_starts_inside_2016(self):
        p=w.parameter_at(0.,self.theta,self.inputs,annual_year=2016)
        self.assertEqual(p.k_f,.6877762806122891)
        x=z.initial_state(self.theta,self.inputs)
        self.assertGreater(derivatives(x,p,demography_mode=m1.MODE)[1],0)
        self.assertGreater(self.strict['states'][1,1],0)
        self.assertEqual(self.strict['times'][0],0)
        self.assertEqual(self.strict['boundary_states'][0,1],0)

    def test_continuity_and_population(self):
        self.assertEqual(len(self.segment_calls),2)
        assert_array_equal(self.segment_calls[1].kwargs['initial'],self.normal['boundary_states'][6])
        for i in range(9):
            assert_allclose(self.strict['states'][100*i],self.strict['boundary_states'][i],atol=2e-14,rtol=0)
        self.assertEqual(self.strict['checks']['state_continuity_2022_error'],0.)
        self.assertGreaterEqual(self.strict['states'].min(),-2e-13)
        assert_allclose(self.strict['states'][:,:6].sum(axis=1),1,atol=1e-12,rtol=0)
        assert_allclose(self.strict['states'][:,6:].sum(axis=1),1,atol=1e-12,rtol=0)

    def test_accumulator_reset_and_quadrature_precision(self):
        for i,y in enumerate(range(2016,2024)):
            rows=np.array([r for r in self.strict['annual_curves'] if r[0]==y])
            assert_array_equal(rows[0,2:],np.zeros(4))
            assert_array_equal(rows[-1,2:],self.strict['counts'][i])
            self.assertTrue((np.diff(rows[:,2:],axis=0)>=-1e-7).all())
        self.assertLess(self.strict['checks']['max_quadrature_error_normalized'],1e-8)
        self.assertLess(float(np.max(np.abs(self.strict['counts']-self.normal['counts'])/self.inputs.observations.scales)),1e-5)
        self.assertLess(self.reference_error,.01)

    def test_cache_isolation(self):
        def fake(theta,inputs,**kwargs):
            return {'counts':np.full((8,4),1.+inputs.conditioning.vf0),
                    'checks':{'rhs_calls':0}}
        with patch.object(w,'simulate',side_effect=fake) as spy:
            zero=w.Evaluator(self.inputs,'B_temporal')
            old=w.Evaluator(w.prepare_inputs(),'B_temporal')
            a=zero.physical(self.theta)
            b=old.physical(self.theta)
            self.assertIs(a,zero.physical(self.theta))
            self.assertNotEqual(a['J'],b['J'])
            self.assertEqual(spy.call_count,2)


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--output',required=True)
    args=parser.parse_args()
    stream=StringIO()
    result=unittest.TextTestRunner(stream=stream,verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(ZeroVaccinationTests))
    output=Path(args.output)
    with (output/'focused_tests.txt').open('x',encoding='utf-8') as f:
        f.write(stream.getvalue())
    budget=getattr(ZeroVaccinationTests,'budget',None)
    z.write_json(output/'preflight_budget.json',dict(tests_passed=result.wasSuccessful(),tests=result.testsRun,
        actual_simulations=budget.simulations if budget else 0,
        elapsed_seconds=time.perf_counter()-ZeroVaccinationTests.started,
        reference_reproduction_error_cases=getattr(ZeroVaccinationTests,'reference_error',None),
        scope='Three fixed full trajectories incl archived M1-B, no fitting; mock cache checks use no integration'))
    print(stream.getvalue(),flush=True)
    if not result.wasSuccessful():
        raise SystemExit(1)
