"""Scientific contracts for the new four-period Tr0 calibration."""
from dataclasses import replace
from types import SimpleNamespace
from unittest.mock import patch
import numpy as np
import pytest
from numpy.testing import assert_allclose, assert_array_equal
from hpv.calibrations.Tr0.Tr0_eA import experiment as ea
from hpv.calibrations.Tr0 import selected_references as selected
from hpv.calibrations.Tr0.temporal_blocks import BlockExperiment, temporal_structure, comparison_figure
from hpv.calibrations.Tr0.annual_incidence import annual_incidence
from hpv.models.tr0.simulation import simulate, simulate_ensemble
from hpv.calibrations.tr4.shared.objectives import residual_from_counts


@pytest.fixture(scope='module')
def experiments():
    config=ea.Config(step=.05,seeds=(202200,202201),regularizations=(0.,),
        vaccination_formulation='weighted_coverage',max_nfev=2)
    return [BlockExperiment(name,config) for name in ('Tr0_eA','Tr0_eB','Tr0_eC')]


def test_selected_structure():
    s=temporal_structure()
    assert s['tr4_parameter_count']==14
    assert s['tr0_full_count']==15 and s['tr0_effective_count']==12 and s['observations']==15
    assert_array_equal(s['temporal_weights'],[1,1,1,1,.3,.3,1.5,1.5])
    assert s['selected_calibrated_values_used'] is False


@pytest.mark.parametrize('index',range(3))
def test_domain_coordinates_and_all_year_objective(experiments,index):
    e=experiments[index]
    assert e.observations.mask.sum()==15 and not e.observations.mask[0,1]
    assert_array_equal(e.block_index,[0,0,0,1,2,2,3,3])
    for _,theta in e.initializations():
        z=e.encode(theta)
        assert_allclose(e.decode(z),theta,rtol=4e-14,atol=1e-16)
        for coordinate in range(12):
            other=z.copy();other[coordinate]+=.02
            assert not np.array_equal(e.decode(other),e.decode(z))
        ci,p=e.model(theta)
        assert ci.S0F>.5 and ci.S0M>.5
        assert ci.V0F==ci.V0M==ci.R0F==ci.R0M==0
        assert_allclose([sum(ci.state[:5]),sum(ci.state[5:])],1,rtol=0,atol=3e-16)
        assert_allclose(e.rates(theta)[:,0]/e.rates(theta)[:,1],theta[3]/theta[4])
        assert p.sigma==.0003 and p.kM==0
    assert_array_equal(e.brownian,experiments[0].brownian)


def test_vectorized_integrator_reproduces_original_per_path(experiments):
    e=experiments[0];theta=e.initializations()[0][1]
    initial,p=e.model(theta)
    bank=e.brownian[:,:20]
    batch=simulate_ensemble(p,initial,np.repeat(initial.state[None,:],2,axis=0),
        step=.05,brownian_increments=bank,demography_mode=ea.MODE)
    for k in range(2):
        scalar=simulate(p,initial,step=.05,duration=1,brownian_increments=bank[k],demography_mode=ea.MODE)
        assert_array_equal(batch[k],scalar.states)
    pop=ea.population_diagnostics(batch,bank,.0003)
    assert pop['min_state']>=0 and pop['all_finite']
    assert pop['max_abs_Nm_minus_1']<1e-14
    assert pop['max_female_stochastic_balance_roundoff']<1e-15


def test_piecewise_annual_operator_holds_left_year_rate_at_boundary():
    t=np.arange(0,8.01,.5)
    x=np.zeros((2,len(t),9));x[...,0]=.8;x[...,1]=.1;x[...,2]=.01
    x[...,5]=.9;x[...,7]=.1
    annual=[SimpleNamespace(beta_f=float(y+1),prC=float(2*y+1),eV=.93) for y in range(8)]
    result=annual_incidence(t,x,annual)
    for y in range(8):
        assert_allclose(result[:,y,0],(y+1)*.1*(.8+.07*.1),rtol=2e-15)
        assert_allclose(result[:,y,1],(2*y+1)*.01,rtol=2e-15)
    constant=annual_incidence(t,x,annual[0])
    assert_array_equal(constant,annual_incidence(t,x,[annual[0]]*8))


def test_full_blocks_match_original_annual_integrations(experiments):
    e=experiments[2]
    theta=e.initializations()[1][1].copy()
    theta[5:8]=[1.1,.7,1.2];theta[9:]=[.8,1.2,.9]
    z=e.encode(theta);theta=e.decode(z)
    t,batch,inc=e.ensemble_batch([z])
    ci,p=e.model(theta);rates=e.rates(theta)
    names=('S0F','V0F','I0F','R0F','C0F','S0M','V0M','I0M','R0M')
    annual=[]
    for y,block in enumerate(e.block_index):
        annual.append(replace(p,beta_f=rates[block,0],beta_m=rates[block,1],prC=rates[block,2],
                              kF=float(e.vaccination['kF'][y]),kM=0.))
    for k in range(2):
        current=ci;parts=[]
        for y,parameters in enumerate(annual):
            segment=simulate(parameters,current,step=.05,duration=1,
                brownian_increments=e.brownian[k,y*20:(y+1)*20],demography_mode=ea.MODE)
            parts.append(segment.states if y==0 else segment.states[1:])
            current=replace(ci,**dict(zip(names,segment.states[-1])))
        assert_array_equal(batch[0,k],np.concatenate(parts))
    expected=annual_incidence(t,batch[0],annual)
    assert_array_equal(inc[0],expected)


def test_multicandidate_batch_residual_jacobian_and_continuity(experiments):
    e=experiments[2];theta=e.initializations()[0][1]
    theta[5:8]=[1.2,.8,1.1];theta[9:]=[1.1,.9,1.3]
    z=e.encode(theta)
    other=z.copy();other[5]+=.1
    t,states,inc=e.ensemble_batch([z,other])
    for k,coord in enumerate((z,other)):
        ts,xs,ys=e.ensemble_batch([coord])
        assert_array_equal(states[k],xs[0])
        assert_array_equal(inc[k],ys[0])
    prediction=inc[0].mean(axis=0)
    expected=residual_from_counts(prediction*e.annual_observations['denominators'][:,None],e.observations,'B_temporal')
    assert_array_equal(e.residual(z),expected)
    assert expected.shape==(15,) and e.jacobian(z).shape==(15,12)
    for col in (0,3,7,11):
        dz=np.zeros(12);dz[col]=2e-5
        fd=(e.residual(z+dz)-e.residual(z-dz))/(4e-5)
        assert_allclose(e.jacobian(z)[:,col],fd,rtol=4e-5,atol=1e-8)
    pop=ea.population_diagnostics(states[0],e.brownian,.0003)
    assert pop['all_finite'] and pop['min_state']>=0
    assert pop['max_abs_Nf_minus_1']>0 and pop['max_abs_Nm_minus_1']<1e-14
    assert pop['max_female_stochastic_balance_roundoff']<2e-15
    figure=comparison_figure(e,prediction)
    assert len(figure.axes)==2
    assert all(ax.lines[0].get_color()=='#0072B2' for ax in figure.axes)
    assert len(figure.axes[0].collections[0].get_offsets())==8
    assert len(figure.axes[1].collections[0].get_offsets())==7
    figure.clear()


def test_existing_launchers_explicit_block_option(tmp_path):
    target='hpv.calibrations.Tr0.temporal_blocks.execute'
    with patch(target) as execute:
        ea.main(['--temporal-blocks','--output-root',str(tmp_path)])
    assert execute.call_args.args[0]=='Tr0_eA'
    for candidate,name in [('F1','Tr0_eB'),('G','Tr0_eC')]:
        with patch(target) as execute:
            selected.main(candidate,['--temporal-blocks','--output-root',str(tmp_path)])
        assert execute.call_args.args[0]==name
        assert execute.call_args.args[1].vaccination_formulation=='weighted_coverage'
    with pytest.raises(ValueError,match='exclusively'):
        BlockExperiment(config=ea.Config())
