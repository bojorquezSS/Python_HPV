"""Check frozen D/A/B/C artifacts without optimization or ODE integration."""
import argparse
from pathlib import Path

import numpy as np
from numpy.testing import assert_allclose,assert_array_equal
from scipy.integrate import simpson
from PIL import Image

from hpv.models.tr4 import epidemiological_seed_time_varying_progression_calibration as d
from hpv.models.tr4 import epidemiological_seed_time_varying_progression_report as r


def audit(output):
    output=Path(output).resolve();model=output/r.ARMS[-1]
    inputs,central=d.prepare_inputs();selected=d.load(model/'selected_solution.json')
    theta=np.array([selected['theta'][k] for k in d.NAMES])
    assert len(theta)==10 and inputs.conditioning.vf0==0
    contract=d.load(output/'execution_contract.json')
    assert contract['free_parameters']==10 and contract['no_prevalence_residuals_or_priors']
    assert_array_equal(contract['seeds'][0]['theta'][:3],central.fixed)
    for seed,(label,physical) in zip(contract['seeds'],d.initializations()):
        assert seed['label']==label;assert_array_equal(seed['theta'],physical)
    initial=d.m3.initial_state(theta,inputs.conditioning)
    rows=r.read_csv(model/'initial_conditions.csv')
    assert_array_equal([float(v['initial']) for v in rows],initial)
    assert initial[1]==0 and initial[5]==inputs.conditioning.cf0 and initial[7]==.05
    assert_allclose([sum(initial[:6]),sum(initial[6:])],1,atol=2e-16,rtol=0)
    counts=np.array([[float(v['predicted']) for v in r.read_csv(model/'annual_predictions_2016_2023.csv')
                      if int(v['year'])==y] for y in range(2016,2024)])
    assert counts.shape==(8,4)
    assert d.w.residual_from_counts(counts,inputs.observations,'B_temporal').shape==(31,)
    values=d.w.objectives(counts,inputs.observations,'B_temporal')
    for k in ('J_bal','J_raw','J_uniform'):assert_allclose(values[k],selected[k],atol=2e-15,rtol=2e-14)
    assert sum(bool(v['observed']) for v in r.read_csv(model/'annual_predictions_2016_2023.csv'))==31
    assert not next(v for v in r.read_csv(model/'annual_predictions_2016_2023.csv')
                    if v['year']=='2016' and v['indicator']=='CC')['observed']
    before=d.m3.parameter_at(3.,theta,inputs,annual_year=2018)
    after=d.m3.parameter_at(3.,theta,inputs,annual_year=2019)
    assert_allclose([before.beta_f,before.beta_m,before.PL,before.PH,before.PrC],theta[[3,4,6,7,8]],rtol=0,atol=0)
    assert_allclose([after.beta_f,after.beta_m,after.PL,after.PH,after.PrC],theta[[3,4,6,7,8]]*theta[[5,5,9,9,9]],rtol=0,atol=0)
    saved_states=r.read_csv(model/'trajectories.csv')
    time=np.array([float(v['t']) for v in saved_states]);state=np.array([[float(v[k]) for k in r.STATES] for v in saved_states])
    assert state.shape==(801,8);assert_array_equal(state[0],initial)
    assert state.min()>=-2e-13 and time[0]==0 and time[-1]==8
    assert_allclose(state[:,:6].sum(axis=1),1,rtol=0,atol=1e-12)
    assert_allclose(state[:,6:].sum(axis=1),1,rtol=0,atol=1e-12)
    assert state[1,1]>0
    checks=d.load(model/'numerical_checks.json')
    assert checks['state_continuity_2022_error']==0 and checks['max_balance_error']<1e-12
    assert checks['max_quadrature_error_normalized']<1e-8
    # Independent quadrature on existing dense states: no new ODE solution.
    quadrature=[]
    for i,year in enumerate(range(2016,2024)):
        grid=np.linspace(i,i+1,101);points=state[100*i:100*i+101];flows=[]
        for t,x in zip(grid,points):
            p=d.m3.parameter_at(t,theta,inputs,annual_year=year)
            flows.append([p.beta_f*x[7]/sum(x[6:])*(x[0]+(1-p.eV)*x[1]),p.PL*x[2],p.PH*x[3],p.PrC*x[4]])
        prediction=simpson(np.array(flows),x=grid,axis=0)*inputs.observations.denominators[i]
        quadrature.append(float(abs(prediction-counts[i]).max()))
    assert max(quadrature)<.01,quadrature
    endpoint_checks=0
    for arm in r.ARMS:
        prediction={(int(v['year']),v['indicator']):float(v['predicted']) for v in r.read_csv(output/arm/'annual_predictions_2016_2023.csv')}
        curves=r.read_csv(output/arm/'annual_accumulation_curves.csv')
        for year in range(2016,2024):
            curve=[v for v in curves if int(v['year'])==year]
            assert len(curve)==101 and float(curve[0]['month'])==0 and float(curve[-1]['month'])==12
            for name in d.INDICATORS:
                y=np.array([float(v[name]) for v in curve])
                assert y[0]==0 and y[-1]==prediction[year,name] and np.diff(y).min()>=-1e-7
                endpoint_checks+=1
    risks=r.read_csv(output/'progression_competing_risks.csv');assert len(risks)==96
    for row in risks:
        assert_allclose(sum(float(row[k]) for k in ('probability_progression','probability_recovery_or_regression',
            'probability_demographic_exit','probability_no_exit')),1,rtol=0,atol=1e-12)
    starts=d.load(model/'multistart.json');assert len(starts)==6
    budget=d.load(model/'computational_budget.json');reserve=d.load(model/'diagnostic_budget.json')
    assert sum(v['actual_simulations'] for v in starts)==budget['actual_simulations']<=6600
    assert budget['elapsed_seconds']<=1320 and all(v['actual_simulations']<=1100 for v in starts)
    assert reserve['actual_simulations']<=120 and reserve['elapsed_seconds']<=60
    assert all(v['blocks'][-1]['label']=='joint' and v['blocks'][-1]['success'] for v in starts if v['success'])
    precision=d.load(model/'candidate_precision_checks.json');assert any(v['passed'] for v in precision)
    tests=d.load(output/'preflight_budget.json');assert tests['tests_passed'] and tests['tests']==8
    assert tests['reference_C_reproduction_error_cases']==0
    for name,h in d.load(model/'selection_freeze_manifest.json').items():assert d.sha(model/name)==h
    revision=d.load(output/'reporting_source_revision.json')
    for name,h in d.load(output/'source_hashes.json').items():
        if name==revision['path']:
            assert h==revision['original_sha256']
            assert d.sha(output/'reporting_attempt_01'/Path(name).name)==h
            assert d.sha(d.ROOT/name)==revision['reporting_only_corrected_sha256']
        else:assert d.sha(d.ROOT/name)==h
    inventory=r.read_csv(output/'figure_inventory.csv');assert len(inventory)==13
    assert {p.name for p in (output/'figures').glob('*.png')}=={v['filename'] for v in inventory}
    for v in inventory:
        with Image.open(output/'figures'/v['filename']) as image:image.verify()
    report=d.REPORT.read_text(encoding='utf-8');assert report.count('![')==13
    assert all(v['filename'] in report for v in inventory)
    preservation=d.verify_preservation(output)
    summary=dict(passed=True,scope='Saved artifacts only; no optimization, simulation or altered parameters',
        observations=31,free_parameters=10,focused_tests=8,endpoint_checks=endpoint_checks,
        existing_state_Simpson_error_cases=max(quadrature),risks_checked=96,png_files=len(inventory),
        parameter_sources_unchanged=True,selection_frozen=True,preservation=preservation,
        report_sha256=d.sha(d.REPORT),png_sha256={v['filename']:d.sha(output/'figures'/v['filename']) for v in inventory})
    d.write_json(output/'artifact_checks.json',summary)
    print({k:v for k,v in summary.items() if k!='png_sha256'},flush=True)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--output',required=True)
    audit(p.parse_args().output)
