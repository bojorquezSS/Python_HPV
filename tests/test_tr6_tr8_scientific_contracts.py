"""Independent algebraic expectations; no production demographic helper as oracle."""
from copy import deepcopy
from dataclasses import replace
import importlib
import unittest
from unittest.mock import patch
import numpy as np
from numpy.testing import assert_array_equal, assert_allclose
import tr6_tr8_scientific_support as support


def expected_balance(x,p,mode):
    if mode=='original':
        return np.array([p.A_f-p.J_df*sum(x[:5])-p.J_d*x[5],p.A_m-p.J_dm*sum(x[6:])])
    return np.zeros(2)


class ScientificContractsTests(unittest.TestCase):
    def test_balances_recruitment_and_cancer_outflow(self):
        for model in ('tr6','tr8'):
            initial,parameters,sim,eq,_=support.scenario(model+'_case0')
            x=initial.state.copy(); x[:6]*=1.4; x[6:]*=.7; x[5]=.06
            if model=='tr8': x[7]=.12
            p=replace(parameters.at_time(9.3),A_f=.023,A_m=.031,J_df=.04,J_d=.13,J_dm=.05)
            for mode in support.MODES:
                with self.subTest(model=model,mode=mode):
                    dx=eq.derivatives(x,p,demography_mode=mode)
                    nf,nm=sum(x[:6]),sum(x[6:])
                    af=p.A_f if mode=='original' else p.J_df*nf if mode=='constant_population' else p.J_df*(nf-x[5])+p.J_d*x[5]
                    am=p.A_m if mode=='original' else p.J_dm*nm
                    cancer_rate=p.J_df if mode=='constant_population' else p.J_d
                    # Recover the actual demographic input from independently cancelled flows.
                    female_force=p.beta_f*x[-1]/nm
                    observed_af=dx[0]-p.omega*x[1]-p.gamma_f*x[2]+(female_force+p.k_f+p.J_df)*x[0]
                    male_force=p.beta_m*sum(x[2:5])/nf
                    vm=x[7] if model=='tr8' else 0
                    km=p.k_m if model=='tr8' else 0
                    observed_am=dx[6]-p.omega*vm-p.gamma_m*x[-1]+(male_force+km+p.J_dm)*x[6]
                    assert_allclose([observed_af,observed_am],[af,am],rtol=0,atol=64*np.finfo(float).eps)
                    self.assertEqual(dx[5],p.PrC*x[4]-cancer_rate*x[5])
                    assert_allclose([sum(dx[:6]),sum(dx[6:])],expected_balance(x,p,mode),rtol=0,atol=64*np.finfo(float).eps*max(1,sum(abs(dx))))

    def test_all_49_population_balances(self):
        for key in support.expected_ids():
            with self.subTest(reference=key):
                result=support.execute(key); eq=support.scenario(support.descriptor(key)['scenario'])[3]
                totals=np.column_stack((result.states[:,:6].sum(1),result.states[:,6:].sum(1)))
                for t,x in zip(result.t,result.states):
                    p=result.parameters.at_time(float(t)); dx=eq.derivatives(x,p,demography_mode=result.demography_mode)
                    bound=64*np.finfo(float).eps*max(1,sum(abs(dx)))
                    assert_allclose([sum(dx[:6]),sum(dx[6:])],expected_balance(x,p,result.demography_mode),rtol=0,atol=bound)
                if result.demography_mode!='original':
                    for sex in (0,1):
                        bound=32*np.finfo(float).eps*len(result.t)*max(1,abs(totals[0,sex]))
                        assert_allclose(totals[:,sex],totals[0,sex],rtol=0,atol=bound)

    def test_vm_in_male_denominator(self):
        _,series,_,eq,_=support.scenario('tr8_case0')
        p=replace(series.at_time(9),A_f=0,A_m=0,J_d=0,J_df=0,J_dm=0,k_f=0,k_m=0,
                  omega=0,gamma_f=0,gamma_m=0,PL=0,PH=0,PrC=0,r_I=0,r_L=0,beta_f=.8,beta_m=0)
        x=np.array([.4,.1,.02,.01,.01,.02,.3,.2,.1])
        dx=eq.derivatives(x,p)
        expected=.8*x[8]/(x[6]+x[7]+x[8])*(x[0]+(1-p.eV)*x[1])
        self.assertAlmostEqual(dx[2],expected,places=15)
        self.assertNotAlmostEqual(dx[2],.8*x[8]/(x[6]+x[8])*(x[0]+(1-p.eV)*x[1]),places=10)

    def test_nonunit_totals_and_rk4_current_states(self):
        for model in ('tr6','tr8'):
            initial,parameters,sim,eq,_=support.scenario(model+('_case1_diagnostic' if model=='tr6' else '_case4_diagnostic'))
            for mode in support.MODES[1:]:
                calls=[]
                original=sim.rhs
                def observed(t,x,series,**kwargs):
                    calls.append((float(t),x.copy(),series.at_time(t)))
                    return original(t,x,series,**kwargs)
                with patch.object(sim,'rhs',side_effect=observed):
                    result=sim.simulate(parameters,initial,step=.1,duration=.2,demography_mode=mode,method='rk4')
                self.assertGreaterEqual(len(calls),9)
                self.assertGreater(len({float(x[5]) for _,x,_ in calls}),2)
                for _,x,p in calls:
                    dx=eq.derivatives(x,p,demography_mode=mode)
                    nf,nm=sum(x[:6]),sum(x[6:])
                    af=p.J_df*nf if mode=='constant_population' else p.J_df*(nf-x[5])+p.J_d*x[5]
                    observed_af=dx[0]-p.omega*x[1]-p.gamma_f*x[2]+(p.beta_f*x[-1]/nm+p.k_f+p.J_df)*x[0]
                    self.assertAlmostEqual(observed_af,af,places=14)
                assert_allclose(result.states[:,:6].sum(1),sum(initial.state[:6]),rtol=0,atol=3e-15)
                assert_allclose(result.states[:,6:].sum(1),sum(initial.state[6:]),rtol=0,atol=3e-15)
                self.assertAlmostEqual(sum(initial.state[:6]),1.3)
                self.assertAlmostEqual(sum(initial.state[6:]),.7)

    def test_initial_policies_with_positive_vm(self):
        support.current_imports()
        model=importlib.import_module('hpv.models.tr8')
        data=deepcopy(support.central())
        data.initial_conditions.pm['CI_Vm']=.1
        for policy,total in [('matlab_original',1.1),('population_consistent',1.)]:
            initial=model.initial_conditions(data,male_policy=policy)
            nm=initial.N0M; vm=initial.state[7]; im=initial.state[8]
            self.assertEqual(initial.state[6],nm-im if policy=='matlab_original' else nm-(vm+im))
            self.assertAlmostEqual(sum(initial.state[6:]),total)
            _,parameters,sim,_,_=support.scenario('tr8_case4_diagnostic')
            for mode in support.MODES[1:]:
                result=sim.simulate(parameters,initial,step=.1,duration=.2,demography_mode=mode,method='rk4')
                assert_allclose(result.states[:,6:].sum(1),sum(initial.state[6:]),rtol=0,atol=3e-15)

    def test_original_default_at_all_public_interfaces(self):
        for model in ('tr6','tr8'):
            initial,p,sim,eq,_=support.scenario(model+'_case0')
            assert_array_equal(eq.derivatives(initial.state,p.at_time(0)),eq.derivatives(initial.state,p.at_time(0),demography_mode='original'))
            assert_array_equal(eq.rhs(0,initial.state,p),eq.rhs(0,initial.state,p,demography_mode='original'))
            a=sim.simulate(p,initial,step=.1,duration=.2)
            b=sim.simulate(p,initial,step=.1,duration=.2,demography_mode='original')
            self.assertEqual(a.demography_mode,'original')
            assert_array_equal(a.states,b.states)


if __name__=='__main__': unittest.main()
