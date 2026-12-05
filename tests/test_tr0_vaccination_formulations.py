"""Conversión y sensibilidad a parámetros fijos; ninguna prueba ejecuta un ajuste."""
from dataclasses import fields
import json
from pathlib import Path
from unittest.mock import patch
import numpy as np
import pytest
from numpy.testing import assert_array_equal, assert_allclose

from hpv.data import original_dataset, recalculate
from hpv.models.tr0.vaccination import female_coverage_and_rate, with_vaccination_formulation
from hpv.models.tr0.parameters import parameters_2022
from hpv.models.tr0.initial_conditions import initial_conditions
from hpv.models.tr0.simulation import simulate_scenarios
from hpv.models.tr0.main import RunConfig, _parser, run
from hpv.utils.vaccination import coverage_to_rate
from hpv.calibrations.Tr0.Tr0_eA.experiment import Config, Experiment, write_json
from hpv.experiments.tr0.vaccination_sensitivity import (
    VaccinationSensitivity, simulate_pair, load_source, yearly_rows, execute,
)


@pytest.fixture(scope="module")
def general():
    return recalculate(original_dataset())


def test_exact_weighted_coverage_and_single_conversion():
    c=np.array([0., .9836, .9921, .4801, .5775])
    w=np.array([.1673, .1673228659169086, .1660245177324428, .1577056215025227, .15661396223500773])
    effective,k=female_coverage_and_rate(c,w,formulation="weighted_coverage")
    assert_array_equal(effective,c*w)
    assert_array_equal(k,coverage_to_rate(c*w))
    assert np.all((effective>=0)&(effective<1))
    assert k[0]==0
    assert not np.allclose(k[1:],coverage_to_rate(c*w)[1:]*w[1:])
    effective2,k2=female_coverage_and_rate(c,w,2.,formulation="weighted_coverage")
    assert_array_equal(effective2,effective)
    assert_array_equal(k2,k/2)


def test_old_conversion_is_explicit_and_unchanged():
    c=np.array([0.,.9836,.9921,.4801]);w=np.array([.1673,.1673,.166,.1577])
    effective,k=female_coverage_and_rate(c,w,formulation="weighted_rate")
    assert_array_equal(k,coverage_to_rate(c)*w)
    assert_array_equal(effective,-np.expm1(-k))
    total,rate=female_coverage_and_rate(c,1.,formulation="weighted_rate")
    assert_array_equal(total,c)
    assert_array_equal(rate,coverage_to_rate(c))


@pytest.mark.parametrize("c,w,t,mode", [(.4,.2,1,"bad"),(1,.2,1,"weighted_coverage"),
    (.4,-.2,1,"weighted_coverage"),(.4,1.1,1,"weighted_coverage"),(.4,.2,0,"weighted_coverage"),
    (np.nan,.2,1,"weighted_coverage"),(.4,np.inf,1,"weighted_rate")])
def test_invalid_conversion_fails(c,w,t,mode):
    with pytest.raises(ValueError):
        female_coverage_and_rate(c,w,t,formulation=mode)


@pytest.mark.parametrize("case", range(7))
def test_new_scenarios_preserve_every_other_parameter(general,case):
    initial=initial_conditions(general)
    a=parameters_2022(general,initial,case=case,vaccination_formulation="weighted_rate")
    b=parameters_2022(general,initial,case=case,vaccination_formulation="weighted_coverage")
    s=b.scenario
    assert s.effective_coverage_f==s.coverage_f*s.population_weight
    assert b.kF==float(coverage_to_rate(s.coverage_f*s.population_weight))
    assert s.vaccination_formulation=="weighted_coverage"
    for field in fields(a):
        if field.name not in ("kF","scenario","metadata"):
            assert getattr(a,field.name)==getattr(b,field.name)
    assert initial.V0F==initial.V0M==0


def test_historical_2022_and_cli_selection(general):
    initial=initial_conditions(general)
    p=parameters_2022(general,initial,case=1,coverage_source="historical_2022",vaccination_formulation="weighted_coverage")
    assert p.scenario.coverage_f==.4801
    assert p.scenario.population_weight==5571193/35326534
    assert p.scenario.effective_coverage_f==.4801*(5571193/35326534)
    assert p.kM==0 and p.eV==.93
    assert RunConfig().vaccination_formulation=="weighted_rate"
    args=_parser().parse_args(["--vaccination-formulation","weighted_coverage"])
    assert args.vaccination_formulation=="weighted_coverage"
    with patch("hpv.models.tr0.main.recalculate",return_value=general), \
         patch("hpv.models.tr0.main.simulate",side_effect=RuntimeError("disabled")) as solver:
        with pytest.raises(RuntimeError,match="disabled"):
            run(RunConfig(scenario=1,mode="deterministic",figures=False,coverage_source="historical_2022",
                          vaccination_formulation="weighted_coverage"))
    assert solver.call_args.args[0].kF==p.kF


def test_seven_scenario_dispatch_supports_new_option(general):
    with patch("hpv.models.tr0.simulation.simulate",side_effect=lambda p,ci,**kw:p):
        scenarios=simulate_scenarios(general,vaccination_formulation="weighted_coverage")
    assert len(scenarios)==7
    assert all(p.scenario.vaccination_formulation=="weighted_coverage" for p in scenarios.values())


@pytest.fixture(scope="module")
def small_source():
    config=Config(step=.1,seeds=(202200,202201),max_nfev=1)
    e=VaccinationSensitivity(config,vaccination_formulation="weighted_rate")
    theta=np.array([.024,.05,.000318,1.659,1.645,.02894])
    t,states=e.ensemble(theta)
    fixed={n:getattr(e.parameters,n) for n in ("bF","bM","dF","dM","dc","gamma_f","gamma_m","eV","sigma","kM")}
    return dict(config=config,theta=theta,t=t,states=states,brownian_increments=e.brownian.copy(),
        fine_brownian_increments=e.fine_brownian.copy(),path=Path("test-source"),
        configuration=dict(fixed_parameters=fixed,vaccine=e.vaccination))


def test_annual_coverages_and_weights_are_preserved(small_source):
    e=VaccinationSensitivity(small_source["config"],vaccination_formulation="weighted_coverage")
    original=small_source["configuration"]["vaccine"]
    v=e.vaccination
    assert_array_equal(v["coverage_f"],original["coverage_f"])
    assert_array_equal(v["population_weight"],original["population_weight"])
    assert_array_equal(v["effective_coverage_f"],v["coverage_f"]*v["population_weight"])
    assert_array_equal(v["kF"],coverage_to_rate(v["coverage_f"]*v["population_weight"]))
    assert len(set(v["kF"]))==8 and np.all(v["kM"]==0)
    again=with_vaccination_formulation(v,formulation="weighted_coverage")
    assert_array_equal(again["kF"],v["kF"])


def test_paired_fixed_parameter_replay_and_population(small_source):
    before=small_source["states"].copy()
    with patch.object(Experiment,"fit",side_effect=AssertionError("Calibration forbidden")):
        variants=simulate_pair(small_source)
    assert variants["weighted_rate"]["legacy_replay"] is True
    for r in variants.values():
        x=r["states"];p=r["parameters"];pop=r["population"]
        assert_array_equal(x[:,0],small_source["states"][:,0])
        assert_array_equal(x[:,0,[1,3,6,8]],np.zeros((2,4)))
        assert_array_equal([p.beta_f,p.beta_m,p.prC],small_source["theta"][3:])
        assert p.sigma==.0003 and p.eV==.93 and p.kM==0
        assert pop["all_finite"] and pop["min_state"]>=0
        assert pop["max_abs_Nm_minus_1"]<1e-14
        assert pop["max_abs_Nf_minus_1"]>0
        assert pop["max_female_stochastic_balance_roundoff"]<3e-15
        assert r["incidence"].shape==(2,8,2)
    assert not np.array_equal(variants["weighted_rate"]["states"],variants["weighted_coverage"]["states"])
    assert len(yearly_rows("test",variants))==16
    assert_array_equal(small_source["states"],before)


def test_saved_source_loading_and_output_without_fit(tmp_path,small_source):
    from dataclasses import asdict
    p=tmp_path/"source";p.mkdir();s=p/"unregularized";s.mkdir()
    cfg=dict(small_source["configuration"],methodology_version="constraints_only_multistart_v2",
        start="2016-01-01T00:00:00",end="2024-01-01T00:00:00",sigma=.0003,
        demography_mode="constant_population_differentiated",config=asdict(small_source["config"]),
        scientific_restrictions=dict(aggregate_If0_domain=None))
    write_json(p/"experiment.json",cfg)
    write_json(s/"fit_metrics.json",dict(theta=small_source["theta"],strength=0))
    np.savez_compressed(s/"ensemble.npz",**{n:small_source[n] for n in ("t","states","brownian_increments","fine_brownian_increments")})
    loaded=load_source(s)
    assert_array_equal(loaded["theta"],small_source["theta"])
    with patch.object(Experiment,"fit",side_effect=AssertionError("Calibration forbidden")):
        result=execute({"test":s},tmp_path/"new",progress=lambda *a,**kw:None)
    for f in ("comparison.csv","annual_comparison.csv","vaccination_rates.csv","fixed_parameters.csv","seeds.csv"):
        assert (result/f).is_file()
    assert (result/"test/vaccination_sensitivity.png").is_file()
    assert (result/"test/ensemble.npz").is_file()
