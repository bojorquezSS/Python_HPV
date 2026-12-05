"""Only selected F1/G constraints are transferred, with independent Tr0 fitting."""
from copy import deepcopy
import json
import numpy as np
import pytest
from numpy.testing import assert_array_equal, assert_allclose
from hpv.calibrations.Tr0 import selected_references as selected
from hpv.calibrations.Tr0.selected_references import selected_reference, ReferenceExperiment
from hpv.calibrations.Tr0.Tr0_eA.experiment import Config, Experiment
from hpv.calibrations.Tr0.independent_fit import initializations, temporal_metrics, compare_runs, execute
from hpv.calibrations.Tr0.annual_incidence import annual_incidence


@pytest.fixture(scope="module")
def experiments():
    config = Config(step=.02, seeds=(202200,202201), max_nfev=1)
    return {n: ReferenceExperiment(n,config) for n in ("F1","G")}


@pytest.mark.parametrize("candidate", ["F1","G"])
def test_only_constraints_are_returned(candidate):
    policy=selected_reference(candidate)
    for name in ("selected_parameters_used","selected_initial_state_used","regularization_centers_used"):
        assert policy[name] is False
    assert "selected_tr4_parameters" not in policy and "mapped_If0" not in policy
    assert "NOT transferred" in policy["transferred_restrictions"]["incompatible_fixed_coordinates"]


def test_selected_calibrated_values_cannot_change_Tr0_initialization(tmp_path, monkeypatch):
    original=json.loads(selected.SCIENTIFIC_CONFIGURATION.read_text(encoding="utf-8"))
    previous={n:ReferenceExperiment(n).reference.copy() for n in ("F1","G")}
    for candidate in original["candidates"].values():
        candidate["parameters"]={"irrelevant":999999}
        candidate["initial_state"]=[999999]*8
    altered=tmp_path/"scientific_configuration.json"
    altered.write_text(json.dumps(original),encoding="utf-8")
    monkeypatch.setattr(selected,"SCIENTIFIC_CONFIGURATION",altered)
    monkeypatch.setattr(selected,"ROOT",tmp_path)
    for name in ("F1","G"):
        assert_array_equal(previous[name],ReferenceExperiment(name).reference)


def test_G_sum_domain_and_midpoint_initialization(experiments):
    g=experiments["G"]
    policy=g.transfer["original_initial_policy"]
    box=policy["conditional_domains"]
    assert_array_equal(g.aggregate_domain,np.sum([box[n] for n in ("If0","L0","H0")],axis=0))
    assert_allclose(g.aggregate_domain,[.0269767,.0360892],atol=1e-17,rtol=0)
    assert g.reference[0]==np.mean(g.aggregate_domain)
    assert policy["domain_interpretation"]["joint_95_percent_region"] is False


def test_F1_domain_and_initialization_equal_Tr0(experiments):
    b=experiments["F1"]
    a=Experiment(b.config)
    assert b.aggregate_domain is None
    assert_array_equal(a.reference,b.reference)
    for delta in (-1,0,1):
        assert_array_equal(a.decode(a.z_reference+delta),b.decode(b.z_reference+delta))


@pytest.mark.parametrize("candidate", ["F1","G"])
def test_all_six_coordinates_free_and_fixed_parameters_preserved(experiments,candidate):
    e=experiments[candidate]
    fixed=deepcopy(e.parameters)
    for index in range(6):
        z=e.z_reference.copy()
        z[index]+=.1
        theta=e.decode(z)
        assert theta[index]!=e.reference[index]
        ci,p=e.model(theta)
        assert ci.S0F>.5 and ci.S0M>.5
        assert ci.V0F==ci.V0M==ci.R0F==ci.R0M==0
        assert_allclose([sum(ci.state[:5]),sum(ci.state[5:])],1,atol=2e-16,rtol=0)
        for n in ("dF","dM","dc","gamma_f","gamma_m","eV","sigma","kM"):
            assert getattr(p,n)==getattr(fixed,n)
    assert_allclose(e.decode(e.z_reference),e.reference,rtol=2e-14)


@pytest.mark.parametrize("candidate", ["F1","G"])
def test_extreme_parameter_proposals_are_admissible(experiments,candidate):
    e=experiments[candidate]
    for shift in (-1000.,1000.):
        theta=e.decode(np.full(6,shift))
        ci,p=e.model(theta)
        assert ci.S0F>.5 and ci.S0M>.5 and theta.min()>0
        assert np.all(theta[3:]<e.rate_ceilings)
    if candidate=="G":
        theta=e.reference.copy()
        theta[0]=e.aggregate_domain[0]/2
        with pytest.raises(ValueError,match="dominio agregado"):
            e.model(theta)


@pytest.mark.parametrize("candidate", ["F1","G"])
def test_six_multistarts_are_feasible_diverse_and_not_constraints(experiments,candidate):
    e=experiments[candidate]
    starts=initializations(e)
    assert len(starts)==6
    assert len(set(tuple(theta[3:]) for _,theta in starts))==6
    for label,theta in starts:
        e.model(theta)
        e.encode(theta)
        if label.startswith("neutral_ratio"):
            ci,p=e.model(theta)
            assert p.beta_f*p.beta_m*ci.S0F*ci.S0M==pytest.approx((p.prC+p.gamma_f+p.dF)*(p.gamma_m+p.dM))


@pytest.mark.parametrize("candidate", ["F1","G"])
def test_no_rate_penalty_or_reference_center(experiments,candidate):
    e=experiments[candidate]
    z=e.z_reference.copy()
    original=e.residual(z,.01)
    z[3:]+=1
    altered=e.residual(z,.01)
    assert_array_equal(original[2:],altered[2:])
    assert_allclose(original[2:],np.sqrt(.01)*e.decode(e.z_reference)[:3]/.5)
    assert e.residual(z,0).shape==(2,)
    saved=e.reference.copy()
    try:
        e.reference[:]*=2
        assert_array_equal(e.residual(z,.01),altered)
    finally:
        e.reference[:]=saved


@pytest.mark.parametrize("candidate", ["F1","G"])
def test_common_noise_vaccination_and_2022_incidence(experiments,candidate):
    e=experiments[candidate]
    a=Experiment(e.config)
    assert_array_equal(e.brownian,a.brownian)
    assert_array_equal(e.fine_brownian,a.fine_brownian)
    assert_array_equal(e.vaccination["kF"],a.vaccination["kF"])
    theta=e.decode(e.z_reference)
    t,states=e.ensemble(theta)
    expected=annual_incidence(t,states,e.model(theta)[1])[:,6].mean(axis=0)
    assert_array_equal(e.prediction(e.z_reference),expected)
    assert np.isfinite(states).all() and states.min()>=0


def test_comparison_excludes_calibration_and_missing():
    rows=[dict(flow="q_I",year=2021,observed=True,relative_residual=2.),
          dict(flow="q_I",year=2022,observed=True,relative_residual=999.),
          dict(flow="q_C",year=2016,observed=False,relative_residual=None),
          dict(flow="q_C",year=2023,observed=True,relative_residual=-3.)]
    metrics=temporal_metrics(rows)
    assert metrics["nonfit_relative_rmse_q_I"]==2
    assert metrics["nonfit_relative_rmse_q_C"]==3


def test_comparison_rejects_old_operator(tmp_path):
    (tmp_path/"experiment.json").write_text('{"objective":"endpoint"}',encoding="utf-8")
    with pytest.raises(ValueError,match="existencias con incidencias"):
        compare_runs(tmp_path,tmp_path,tmp_path,tmp_path)


def test_both_modes_export_actual_incidence_and_starts(tmp_path):
    e=Experiment(Config(step=.1,seeds=(202200,202201),max_nfev=1))
    output=execute(e,tmp_path,lambda *a,**kw:None)
    for mode,weight in (("unregularized",0),("regularized_lambda_0p01",.01)):
        p=output/mode
        metrics=json.loads((p/"fit_metrics.json").read_text(encoding="utf-8"))
        assert metrics["strength"]==weight
        assert len(metrics["theta"])==len(metrics["initial_theta"])==6
        with np.load(p/"ensemble.npz") as bank:
            assert bank["annual_incidence_per_path"].shape==(2,8,2)
            assert_array_equal(bank["annual_incidence_per_path"][:,6].mean(axis=0),metrics["prediction"])
            assert_array_equal(bank["brownian_increments"],e.brownian)
        assert (p/"Tr0_eA_vs_SICAM_2016_2023.png").is_file()
    assert (output/"initializations.csv").is_file()
