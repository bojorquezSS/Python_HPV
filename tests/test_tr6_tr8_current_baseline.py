"""Exact current-src regression; no snapshot imports and no expected-value writes."""
from dataclasses import replace
import json
import sys
import types
import unittest
from unittest.mock import patch
import numpy as np
from numpy.testing import assert_array_equal
import tr6_tr8_scientific_support as support


class CurrentBaselineTests(unittest.TestCase):
    def test_imports_are_current_and_foreign_modules_are_rejected(self):
        support.scenario('tr8_case0')
        self.assertTrue(support.assert_current_origins())
        foreign=types.ModuleType('hpv.foreign_diagnostic')
        foreign.__file__=str(support.ROOT/'tests/fixtures/foreign_source/foreign.py')
        with patch.dict(sys.modules,{'hpv.foreign_diagnostic':foreign}):
            with self.assertRaisesRegex(AssertionError,'Historical/foreign'):
                support.assert_current_origins()

    def test_immutable_in_memory_cache(self):
        key=support.run_id('tr6_case0','original',.1)
        first=support.execute(key)
        self.assertIs(first,support.execute(key))
        with self.assertRaises(ValueError): first.states[0,0]=0

    def test_shared_parameters_ci_and_zero_male_vaccination(self):
        for left,right in [('tr6_case0','tr8_case0'),('tr6_case1','tr8_case1'),('tr6_case1','tr8_case4')]:
            a,b=support.scenario(left),support.scenario(right)
            with self.subTest(pair=(left,right)):
                assert_array_equal(a[0].state,b[0].state[support.SHARED])
                self.assertEqual(b[0].state[7],0)
                for k,v in a[1].values.items(): assert_array_equal(v,b[1].values[k])
        for name in ('tr8_case0','tr8_case1'):
            self.assertTrue(np.all(support.scenario(name)[1].values['k_m']==0))

    def test_reduction_and_active_male_vaccination(self):
        for mode in support.MODES:
            for h in support.STEPS:
                with self.subTest(mode=mode,step=h):
                    for a,b in [('tr6_case0','tr8_case0'),('tr6_case1','tr8_case1')]:
                        left=support.execute(support.run_id(a,mode,h))
                        right=support.execute(support.run_id(b,mode,h))
                        assert_array_equal(left.states,right.states[:,support.SHARED])
                        assert_array_equal(right.states[:,7],np.zeros(len(right.t)))
                    active=support.execute(support.run_id('tr8_case4',mode,h))
                    control=support.execute(support.run_id('tr8_case1',mode,h))
                    assert_array_equal(active.states[active.t<=8],control.states[control.t<=8])
                    parameters=support.scenario('tr8_case4')[1]
                    equations=support.scenario('tr8_case4')[3]
                    self.assertEqual(parameters.at_time(float(np.nextafter(2024.,-np.inf)-2016.)).k_m,0)
                    self.assertEqual(parameters.at_time(8).k_m,-np.log(1-.2))
                    self.assertGreater(active.states[active.t>8,7].max(),0)
                    for t,x in zip(active.t,active.states):
                        p=parameters.at_time(float(t)); q=control.parameters.at_time(float(t))
                        self.assertEqual({k:v for k,v in vars(p).items() if k!='k_m'},
                                         {k:v for k,v in vars(q).items() if k!='k_m'})
                        delta=equations.derivatives(x,p,demography_mode=mode)-equations.derivatives(x,q,demography_mode=mode)
                        expected=np.zeros(9); expected[6]=-p.k_m*x[6]; expected[7]=p.k_m*x[6]
                        bound=64*np.finfo(float).eps*max(1,sum(abs(expected)))
                        self.assertLessEqual(abs(delta-expected).max(),bound)
                        infection=p.beta_m*(x[2]+x[3]+x[4])/sum(x[:6])
                        vm=p.k_m*x[6]-(infection*(1-p.eV)+p.omega+p.J_dm)*x[7]
                        self.assertLessEqual(abs(equations.derivatives(x,p,demography_mode=mode)[7]-vm),bound)


# Independent ID matrix gives each reference a discoverable test, even if a descriptor vanishes.
def regression_test(key):
    def test(self):
        support.compare_run(key)
    test.__doc__='Current src/hpv against archived reference '+key
    return test


for _key in support.expected_ids():
    setattr(CurrentBaselineTests,'test_regression_'+_key,regression_test(_key))


if __name__=='__main__': unittest.main()
