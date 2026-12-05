"""Contratos focalizados: nueva calibración solo weighted_coverage y lambda=0."""
from dataclasses import replace
import csv
import json
from unittest.mock import patch
import numpy as np
import pytest
from numpy.testing import assert_array_equal, assert_allclose

from hpv.calibrations.Tr0.Tr0_eA import experiment as ea
from hpv.calibrations.Tr0 import selected_references as selected
from hpv.calibrations.Tr0.independent_fit import initializations
from hpv.calibrations.Tr0.annual_incidence import annual_incidence
from hpv.calibrations.Tr0.Tr0_eA.plotting import comparison_figure
from hpv.utils.vaccination import coverage_to_rate


@pytest.fixture(scope="module")
def experiments():
    c=ea.Config(step=.05,seeds=(202200,202201),regularizations=(0.,),
                selected_regularization=0.,max_nfev=2,vaccination_formulation="weighted_coverage")
    return [ea.Experiment(c),selected.ReferenceExperiment("F1",c),selected.ReferenceExperiment("G",c)]


@pytest.mark.parametrize("index",range(3))
def test_exclusive_annual_coverage_weighting(experiments,index):
    e=experiments[index];v=e.vaccination
    assert e.config.regularizations==(0.,)
    assert v["vaccination_formulation"]=="weighted_coverage"
    assert e.parameters.scenario.vaccination_formulation=="weighted_coverage"
    assert_array_equal(v["effective_coverage_f"],v["coverage_f"]*v["population_weight"])
    assert_array_equal(v["kF"],coverage_to_rate(v["coverage_f"]*v["population_weight"]))
    assert_array_equal(v["kM"],np.zeros(8))
    assert e.parameters.kF==v["kF"][6]
    assert len(set(v["kF"]))==8


@pytest.mark.parametrize("index",range(3))
def test_six_free_coordinates_and_valid_starts(experiments,index):
    e=experiments[index]
    assert len(initializations(e))==6
    for _,theta in initializations(e):
        ci,p=e.model(theta)
        assert ci.V0F==ci.V0M==ci.R0F==ci.R0M==0
        assert ci.S0F>.5 and ci.S0M>.5
        assert_allclose([sum(ci.state[:5]),sum(ci.state[5:])],1,atol=2e-16,rtol=0)
        assert p.sigma==.0003 and p.eV==.93 and p.kM==0
        if e.aggregate_domain is not None:
            assert e.aggregate_domain[0]<=theta[0]<=e.aggregate_domain[1]
    for j in range(6):
        z=e.z_reference.copy();z[j]+=.1
        assert e.decode(z)[j]!=e.reference[j]


@pytest.mark.parametrize("index",range(3))
def test_only_two_2022_incidence_residuals_with_fixed_noise(experiments,index):
    e=experiments[index];theta=e.decode(e.z_reference)
    t,x=e.ensemble(theta)
    p=e.model(theta)[1]
    pred=annual_incidence(t,x,p)[:,6].mean(axis=0)
    assert_array_equal(e.prediction(e.z_reference),pred)
    residual=e.residual(e.z_reference,0)
    assert residual.shape==(2,)
    assert_allclose(residual,(pred-e.observations["normalized"])/e.observations["normalized"],rtol=0,atol=0)
    assert e.annual_observations["used_in_objective"].sum()==2
    assert_array_equal(np.flatnonzero(e.annual_observations["used_in_objective"][:,0]),[6])
    assert t[0]==0 and t[-1]==8
    pop=ea.population_diagnostics(x,e.brownian,.0003)
    assert pop["all_finite"] and pop["min_state"]>=0
    assert pop["max_abs_Nm_minus_1"]<1e-14
    assert pop["max_abs_Nf_minus_1"]>0
    assert pop["max_female_stochastic_balance_roundoff"]<3e-15
    assert_array_equal(e.brownian,experiments[0].brownian)
    figure=comparison_figure(annual_incidence(t,x,p).mean(axis=0),e.annual_observations,e.config)
    assert len(figure.axes)==2
    assert all(ax.lines[0].get_color()=="#0072B2" for ax in figure.axes)
    assert all(ax.collections[1].get_offsets()[0,0]==2022 for ax in figure.axes)
    figure.clear()


def test_root_layout_lambda_zero_and_csv_outputs(tmp_path):
    config=ea.Config(step=.1,seeds=(202200,202201),regularizations=(0.,),
        selected_regularization=0.,max_nfev=1,vaccination_formulation="weighted_coverage")
    original=ea.Experiment.fit
    calls=[]
    def checked(e,strength,*args,**kwargs):
        calls.append(strength)
        assert strength==0 and e.config.vaccination_formulation=="weighted_coverage"
        return original(e,strength,*args,**kwargs)
    with patch.object(ea.Experiment,"fit",checked):
        output=ea.execute(config,tmp_path,progress=lambda *a,**kw:None,flat_results=True)
    assert calls==[0]*6
    for filename in ("parameters.csv","annual_observations_predictions.csv","observations_predictions.csv",
                     "residuals.csv","metrics.csv","optimization_starts.csv","ensemble.npz"):
        assert (output/filename).is_file()
    assert (output/"figuras/Tr0_eA_vs_SICAM_2016_2023.png").is_file()
    assert not list(output.glob("*.png"))
    assert not (output/"unregularized").exists()
    assert not (output/"regularization_sensitivity.csv").exists()
    cfg=json.loads((output/"experiment.json").read_text(encoding="utf-8"))
    assert cfg["vaccination_formulation"]=="weighted_coverage"
    assert cfg["optional_regularization"] is None
    with (output/"residuals.csv").open(encoding="utf-8",newline="") as stream:
        rows=list(csv.DictReader(stream))
    assert len(rows)==2 and all(r["year"]=="2022" for r in rows)


def test_existing_cli_selects_new_formulation_without_sensitivity(tmp_path):
    with patch.object(ea,"execute") as execute:
        ea.main(["--output-root",str(tmp_path)])
    c=execute.call_args.args[0]
    assert c.vaccination_formulation=="weighted_coverage" and c.regularizations==(0.,)
    assert execute.call_args.kwargs["flat_results"] is True
    for candidate in ("F1","G"):
        with patch.object(selected,"execute") as execute:
            selected.main(candidate,["--output-root",str(tmp_path)])
        assert execute.call_args.args[0]==candidate
        c=execute.call_args.args[1]
        assert c.vaccination_formulation=="weighted_coverage" and c.regularizations==(0.,)
        assert execute.call_args.kwargs["flat_results"] is True


def test_invalid_formulation_fails_before_simulation():
    with pytest.raises(ValueError,match="vaccination_formulation"):
        ea.Config(vaccination_formulation="bad").validate()
