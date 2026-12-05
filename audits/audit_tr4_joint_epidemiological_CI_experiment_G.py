"""Arithmetic, artifacts and preservation audit of frozen G; never integrates ODE."""
from pathlib import Path
import argparse
import csv
import hashlib
import json
import math

import numpy as np
from PIL import Image
from scipy.integrate import simpson
from hpv.models.tr4 import joint_epidemiological_CI_experiment_G as g


def read(path):
    with Path(path).open(encoding='utf-8-sig',newline='') as h:return list(csv.DictReader(h))


def close(a,b):
    assert math.isclose(float(a),float(b),rel_tol=1e-11,abs_tol=1e-9),(a,b)


def audit(output):
    output=Path(output).resolve()
    contract=g.load(output/'execution_contract.json')
    assert contract['free_parameters']==14 and contract['names']==list(g.NAMES)
    assert contract['domains_interpretation']==g.INTERPRETATION
    assert contract['domains']=={n:[float(lo),float(hi)] for n,lo,hi in zip(g.NAMES[:3],g.LOWER,g.UPPER)}
    for name,digest in contract['source_hashes'].items():assert g.sha(g.ROOT/name)==digest,name
    for seed,(label,theta) in zip(contract['seeds']['G'],g.initializations()):
        assert label==seed['label'];np.testing.assert_array_equal(seed['theta'],theta)
    inputs,central=g.prepare_inputs()
    selected=g.load(output/'G/selected_solution.json')
    theta=np.array([selected['theta'][k] for k in g.NAMES]);g.validate_theta(theta,inputs.conditioning)
    budget=g.load(output/'G/computational_budget.json')
    reserve=g.load(output/'G/diagnostic_budget.json')
    preflight=g.load(output/'preflight_budget.json')
    assert preflight['tests_passed'] and preflight['tests']==8 and preflight['actual_simulations']==5
    assert preflight['analytic_mock_calls']==30
    assert preflight['archived_F2_reproduction']['max_difference_cases']<=1e-8
    starts=g.load(output/'G/multistart.json')
    assert len(starts)==6
    assert sum(r['actual_simulations'] for r in starts)==budget['actual_simulations']<=9000
    assert all(r['actual_simulations']<=1500 for r in starts)
    assert budget['elapsed_seconds']<=1800 and reserve['actual_simulations']<=180 and reserve['elapsed_seconds']<=90
    assert reserve['actual_simulations']==reserve['post_search_simulations']+preflight['actual_simulations']
    for r,seed in zip(starts,contract['seeds']['G']):
        np.testing.assert_array_equal(r['theta_initial'],seed['theta'])
        if r['theta'] is not None:g.validate_theta(r['theta'])
    for name,digest in g.load(output/'G/selection_freeze_manifest.json').items():assert g.sha(output/'G'/name)==digest
    numerical=g.load(output/'G/numerical_checks.json')
    assert numerical['max_balance_error']<1e-12 and numerical['min_state']>=-2e-13
    assert numerical['state_continuity_2022_error']==0 and numerical['max_quadrature_error_normalized']<=1e-8
    inventory=read(output/'figure_inventory.csv');assert len(inventory)==13
    assert {r['filename'] for r in inventory}=={p.name for p in (output/'figures').glob('*.png')}
    for r in inventory:
        with Image.open(output/'figures'/r['filename']) as im:im.verify()
    report=g.REPORT.read_text(encoding='utf-8')
    assert report.count('![')==13 and all(r['filename'] in report for r in inventory)
    all_annual={};simpson_errors=[];endpoints=0;totals={}
    for model in ('F1','F2','E2','G'):
        folder=output/model
        solution=g.load(folder/'selected_solution.json')
        annual=read(folder/'annual_predictions_2016_2023.csv')
        assert len(annual)==32 and sum(bool(r['observed']) for r in annual)==31
        indexed={(int(r['year']),r['indicator']):r for r in annual};all_annual[model]=indexed
        total=0.
        for j,name in enumerate(g.INDICATORS):
            rows=[indexed[y,name] for y in range(2016,2024) if indexed[y,name]['observed']]
            W=math.fsum(float(r['scientific_weight']) for r in rows)
            errors=[float(r['predicted'])-float(r['observed']) for r in rows]
            contribution=math.fsum(float(r['scientific_weight'])*(e/inputs.observations.scales[j])**2/W for r,e in zip(rows,errors))
            total+=contribution
            metric=next(r for r in read(output/'metrics_by_indicator_period.csv') if r['model']==model and r['period']=='2016-2023' and r['indicator']==name)
            close(metric['RMSE_cases'],math.sqrt(math.fsum(e*e for e in errors)/len(errors)))
            close(metric['MAE_cases'],math.fsum(abs(e) for e in errors)/len(errors))
            close(metric['MAPE_percent'],100*math.fsum(abs(e/float(r['observed'])) for r,e in zip(rows,errors))/len(errors))
            close(metric['J_bal_contribution'],contribution)
        close(total,solution['J_bal']);totals[model]=total
        assert not indexed[2016,'CC']['observed']
        curves=read(folder/'annual_accumulation_curves.csv')
        for y in range(2016,2024):
            points=[r for r in curves if int(r['year'])==y];assert len(points)==101
            for name in g.INDICATORS:
                values=np.array([float(r[name]) for r in points])
                assert values[0]==0 and np.diff(values).min()>=-1e-7
                close(values[-1],indexed[y,name]['predicted']);endpoints+=1
        trajectory=read(folder/'trajectories.csv')
        x=np.array([[float(r[k]) for k in g.COMPARTMENTS] for r in trajectory]);assert x.shape==(801,8)
        np.testing.assert_allclose(x[:,:6].sum(axis=1),1.,rtol=0,atol=1e-12)
        np.testing.assert_allclose(x[:,6:].sum(axis=1),1.,rtol=0,atol=1e-12)
        assert x.min()>=-2e-13 and x[0,1]==0 and x[1,1]>0
        if model=='G':np.testing.assert_array_equal(x[0],g.initial_state(theta,inputs.conditioning))
        physical=g.f.from_E([solution['theta'][k] for k in g.f.e.NAMES]) if model=='E2' else np.array([solution['theta'][k] for k in g.NAMES])
        for i,y in enumerate(range(2016,2024)):
            grid=np.linspace(i,i+1,101)
            flows=[g.incidence_flows(s,g.parameter_at(t,physical,inputs,annual_year=y)) for t,s in zip(grid,x[i*100:i*100+101])]
            estimates=simpson(np.array(flows),x=grid,axis=0)*inputs.observations.denominators[i]
            for name,v in zip(g.INDICATORS,estimates):simpson_errors.append([model,y,name,abs(float(v)-float(indexed[y,name]['predicted']))])
    for model,index in all_annual.items():
        for key,row in index.items():assert row['observed']==all_annual['F2'][key]['observed']
    trends=read(output/'interannual_changes.csv');assert len(trends)==108
    resolution=g.load(output/'comparison_summary.json')['direction_resolution_cases']
    for r in trends:
        y=int(r['year']);j=r['indicator'];index=all_annual[r['model']]
        assert not(j=='CC' and y<2018)
        before,after=index[y-1,j],index[y,j]
        do=float(after['observed'])-float(before['observed']);dp=float(after['predicted'])-float(before['predicted'])
        close(r['observed_change_cases'],do);close(r['predicted_change_cases'],dp)
        expected='' if abs(dp)<=resolution else str(bool(np.sign(do)==np.sign(dp)))
        assert r['direction_agrees']==expected
    risks=read(output/'progression_competing_risks.csv');assert len(risks)==96
    for r in risks:
        probabilities=[float(r[k]) for k in ('probability_progression','probability_recovery_or_regression','probability_demographic_exit','probability_no_exit')]
        assert min(probabilities)>=0 and max(probabilities)<=1;close(sum(probabilities),1)
    rates=read(output/'rates_by_year.csv');assert len(rates)==32
    for r in rates:
        sol=g.load(output/r['model']/'selected_solution.json')['theta'];year=int(r['year'])
        a=1 if year<2019 else sol['a2'] if year<2020 else sol['a3'] if year<2022 else sol['a4']
        b=1 if year<2019 else sol['b2'] if r['model']=='E2' or year<2020 else sol['b3'] if year<2022 else sol['b4']
        for key in ('beta_f','beta_m'):close(r[key],sol[key+'1']*a)
        for key in ('PL','PH','PrC'):close(r[key],sol[key+'1']*b)
    local=g.load(output/'G/identifiability.json')
    assert local['status']=='completed' and np.array(local['B_temporal']['jacobian_physical']).shape==(31,14)
    for j,step in enumerate(local['steps']):
        t=theta.copy();t[j]+=step;g.validate_theta(t)
    for name in ('observations_all_fit.csv','scales.csv','external_input_nodes.csv','scientific_and_effective_weights.csv'):
        assert g.sha(output/name)==g.sha(g.F_ROOT/name)
    precision=g.load(output/'G/candidate_precision_checks.json')
    assert any(r['passed'] for r in precision)
    for r in precision:
        if r['passed']:
            candidate=g.load(output/'G/candidates'/r['label']/'candidate.json')
            g.validate_theta([candidate['theta'][n] for n in g.NAMES])
    g.write_csv(output/'saved_state_Simpson_diagnostics.csv',['model','year','indicator','absolute_error_cases'],simpson_errors)
    print('Arithmetic and PNG checks passed; checking all historical SHA-256 values',flush=True)
    preservation=g.verify_preservation(output)
    g.write_json(output/'preservation_checks.json',preservation)
    checks=dict(passed=True,scope='Frozen artifacts; no optimization or ODE integration',
        focused_tests=8,observations=31,free_parameters=14,annual_accumulation_endpoints=endpoints,
        interannual_rows=108,competitive_risks=96,figures=13,objectives_reproduced=totals,
        search_simulations=budget['actual_simulations'],diagnostic_simulations=reserve['actual_simulations'],
        strict_candidate_count=sum(r['passed'] for r in precision),historical_preservation=preservation,
        local_identifiability_completed=True,dense_Simpson_max_error_cases=max(r[-1] for r in simpson_errors),
        Simpson_note='Fixed saved-grid diagnostic; adaptive quadrature determines acceptance',
        report_sha256=g.sha(g.REPORT),audit_script_sha256=g.sha(Path(__file__)),
        report_source_sha256=g.sha(g.ROOT/'src/hpv/models/tr4/joint_epidemiological_CI_experiment_G_report.py'),
        figure_sha256={r['filename']:g.sha(output/'figures'/r['filename']) for r in inventory})
    g.write_json(output/'artifact_checks.json',checks)
    print({k:v for k,v in checks.items() if k!='figure_sha256'},flush=True)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--output',required=True)
    audit(p.parse_args().output)
