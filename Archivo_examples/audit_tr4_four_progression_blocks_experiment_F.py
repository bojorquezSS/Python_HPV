"""Audit archived F1/F2 artifacts; no ODE integration or optimization."""
import argparse
from pathlib import Path

import numpy as np
from numpy.testing import assert_allclose,assert_array_equal
from scipy.integrate import simpson
from PIL import Image

from hpv.models.tr4 import four_progression_blocks_experiment_F as e
from hpv.models.tr4 import four_progression_blocks_experiment_F_report as r


def audit(output):
    output=Path(output).resolve();inputs,central=e.prepare_inputs();contract=e.load(output/'execution_contract.json')
    assert contract['names']==list(e.NAMES) and contract['free_parameters']==14
    assert contract['F2_authorization']==e.F2_AUTHORIZATION and not contract['R521_operational_equivalence_verified']
    for a in ('F1','F2'):
        for record,(label,theta) in zip(contract['seeds'][a],e.initializations(a)):
            assert record['label']==label;assert_array_equal(record['theta'],theta)
        assert_array_equal(contract['seeds'][a][1]['theta'][:3],central.fixed)
        source=e.load(e.REFERENCES['reference_E1' if a=='F1' else 'reference_E2']/'selected_solution.json')['theta']
        assert_array_equal(contract['seeds'][a][0]['theta'],e.from_E([source[k] for k in e.e.NAMES]))
    dense_quadratures=[];candidate_count=0;all_models={}
    for a in ('F1','F2'):
        model=output/a;selected=e.load(model/'selected_solution.json');theta=np.array([selected['theta'][k] for k in e.NAMES])
        e.check_scenario(theta,a);e.validate_theta(theta,inputs.conditioning)
        rows=r.read_csv(model/'annual_predictions_2016_2023.csv')
        counts=np.array([[float(v['predicted']) for v in rows if int(v['year'])==y] for y in range(2016,2024)])
        assert counts.shape==(8,4) and sum(bool(v['observed']) for v in rows)==31
        assert not next(v for v in rows if v['year']=='2016' and v['indicator']=='CC')['observed']
        residual=e.residual_from_counts(counts,inputs.observations,'B_temporal');assert residual.shape==(31,)
        objective=e.objectives(counts,inputs.observations,'B_temporal')
        for k in ('J_bal','J_raw','J_uniform'):assert_allclose(objective[k],selected[k],rtol=2e-14,atol=2e-15)
        embedded=e.load(model/'embedded_E_comparison.json')
        reference=e.load(output/('reference_E1' if a=='F1' else 'reference_E2')/'selected_solution.json')
        assert embedded['reference_J_bal']==reference['J_bal'] and embedded['F_J_bal']==selected['J_bal']
        assert_allclose(embedded['signed_J_difference'],selected['J_bal']-reference['J_bal'],rtol=0,atol=1e-15)
        assert embedded['F_search_loss_exceeds_E']==(selected['J_bal']>reference['J_bal']+1e-10)
        for i,y in enumerate(range(2016,2024)):
            for j,name in enumerate(e.INDICATORS):
                row=next(v for v in rows if int(v['year'])==y and v['indicator']==name)
                if inputs.observations.mask[i,j]:assert float(row['observed'])==inputs.observations.counts[i,j]
                assert float(row['scientific_weight'])==(1 if y<=2019 else .3 if y<=2021 else 1.5)
            factor=1. if y<=2018 else theta[5] if y==2019 else theta[6] if y<=2021 else theta[7]
            b=1. if y<=2018 else theta[11] if y==2019 else theta[12] if y<=2021 else theta[13]
            for t in (i,float(i+1)):
                p=e.parameter_at(t,theta,inputs,annual_year=y)
                assert_array_equal([p.beta_f,p.beta_m,p.PL,p.PH,p.PrC],theta[[3,4,8,9,10]]*np.array([factor,factor,b,b,b]))
        trajectory=r.read_csv(model/'trajectories.csv');x=np.array([[float(v[k]) for k in r.STATES] for v in trajectory])
        assert x.shape==(801,8);assert_array_equal(x[0],e.initial_state(theta,inputs.conditioning))
        assert x[0,1]==0 and x[1,1]>0 and x.min()>=-2e-13
        assert_allclose(x[:,:6].sum(axis=1),1.,rtol=0,atol=1e-12)
        assert_allclose(x[:,6:].sum(axis=1),1.,rtol=0,atol=1e-12)
        boundaries=e.load(model/'boundary_states.json')
        assert_array_equal(boundaries['years'],range(2016,2025));assert_allclose(x[::100],boundaries['states'],rtol=0,atol=2e-14)
        for i,y in enumerate(range(2016,2024)):
            grid=np.linspace(i,i+1,101);flows=[]
            for t,state in zip(grid,x[i*100:i*100+101]):
                p=e.parameter_at(t,theta,inputs,annual_year=y)
                flows.append(e.incidence_flows(state,p))
            error=abs(simpson(np.array(flows),x=grid,axis=0)*inputs.observations.denominators[i]-counts[i])
            for name,value in zip(e.INDICATORS,error):dense_quadratures.append([a,y,name,float(value)])
        check=e.load(model/'numerical_checks.json')
        assert check['state_continuity_2022_error']==0 and check['max_balance_error']<1e-12
        assert check['max_quadrature_error_normalized']<1e-8 and check['min_state']>=-2e-13
        starts=e.load(model/'multistart.json');budget=e.load(model/'computational_budget.json');reserve=e.load(model/'diagnostic_budget.json')
        assert len(starts)==6 and sum(v['actual_simulations'] for v in starts)==budget['actual_simulations']<=9000
        for v,seed in zip(starts,contract['seeds'][a]):
            assert v['label']==seed['label'];assert_array_equal(v['theta_initial'],seed['theta'])
        assert abs(starts[0]['J_bal_initial']-reference['J_bal'])<1e-6
        assert all(v['actual_simulations']<=1500 for v in starts) and budget['elapsed_seconds']<=1800
        assert reserve['actual_simulations']<=180 and reserve['elapsed_seconds']<=90
        for v in starts:
            if v['success']:assert v['blocks'][-1]['label']=='joint' and v['blocks'][-1]['success']
            if v['theta'] is not None:e.check_scenario(v['theta'],a)
        assert len(starts[0]['theta_initial'])==14
        local=e.load(model/'identifiability.json')
        if local['status']=='completed':assert np.array(local['B_temporal']['jacobian_physical']).shape==(31,14)
        for row in e.load(model/'candidate_precision_checks.json'):
            if row['passed']:
                folder=model/'candidates'/row['label'];record=e.load(folder/'candidate.json');e.check_scenario([record['theta'][k] for k in e.NAMES],a)
                candidate_count+=1;assert len(r.read_csv(folder/'trajectories.csv'))==801
        for name,h in e.load(model/'selection_freeze_manifest.json').items():assert e.sha(model/name)==h
        all_models[a]=dict(search_integrations=budget['actual_simulations'],search_seconds=budget['elapsed_seconds'],
            check_integrations=reserve['actual_simulations'],check_seconds=reserve['elapsed_seconds'],
            check_seconds_is_upper_bound=reserve.get('elapsed_seconds_is_upper_bound',False),
            local_identifiability_status=local['status'],converged=selected['converged'])
    endpoints=0
    for a in r.ARMS:
        prediction={(int(v['year']),v['indicator']):float(v['predicted']) for v in r.read_csv(output/a/'annual_predictions_2016_2023.csv')}
        curves=r.read_csv(output/a/'annual_accumulation_curves.csv')
        for y in range(2016,2024):
            curve=[v for v in curves if int(v['year'])==y]
            assert len(curve)==101 and float(curve[0]['month'])==0 and float(curve[-1]['month'])==12
            for name in e.INDICATORS:
                values=np.array([float(v[name]) for v in curve])
                assert values[0]==0 and values[-1]==prediction[y,name] and np.diff(values).min()>=-1e-7;endpoints+=1
    risks=r.read_csv(output/'progression_competing_risks.csv');assert len(risks)==96
    for row in risks:assert_allclose(sum(float(row[k]) for k in ('probability_progression','probability_recovery_or_regression',
        'probability_demographic_exit','probability_no_exit')),1,atol=1e-12,rtol=0)
    tests=e.load(output/'preflight_budget.json');assert tests['tests_passed'] and tests['tests']==11 and tests['actual_simulations']==6
    for name,h in e.load(output/'source_hashes.json').items():assert e.sha(e.ROOT/name)==h
    assert all(v['passed'] and v['max_difference_cases']==0 and v['absolute_J_difference']==0 for v in tests['E_reproduction'].values())
    assert tests['analytic_mock_calls']==30
    for name in ('observations_all_fit.csv','scales.csv','external_input_nodes.csv','scientific_and_effective_weights.csv'):
        assert e.sha(output/name)==e.sha(e.REFERENCE_ROOT/name)
    inventory=r.read_csv(output/'figure_inventory.csv');assert len(inventory)==13
    assert {p.name for p in (output/'figures').glob('*.png')}=={v['filename'] for v in inventory}
    for v in inventory:
        with Image.open(output/'figures'/v['filename']) as im:im.verify()
    report=e.REPORT.read_text(encoding='utf-8');assert report.count('![')==13
    assert all(v['filename'] in report for v in inventory)
    e.write_csv(output/'saved_state_Simpson_diagnostics.csv',['model','year','indicator','absolute_error_cases'],dense_quadratures)
    summary=dict(passed=True,scope='Frozen files only; no optimization or ODE integration',models=all_models,
        observations=31,free_parameters_per_variant=14,focused_tests=11,annual_endpoints=endpoints,
        retained_candidate_trajectories=candidate_count,competitive_risks=96,png_files=13,
        adaptive_quadrature_threshold_verified=1e-8,dense_grid_Simpson_max_error_cases=max(v[-1] for v in dense_quadratures),
        Simpson_note='Diagnostic on saved fixed grid; adaptive solver quadrature is the precision acceptance criterion',
        preservation=e.verify_preservation(output),report_sha256=e.sha(e.REPORT),
        png_sha256={v['filename']:e.sha(output/'figures'/v['filename']) for v in inventory})
    e.write_json(output/'artifact_checks.json',summary)
    print({k:v for k,v in summary.items() if k!='png_sha256'},flush=True)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--output',required=True);audit(p.parse_args().output)
