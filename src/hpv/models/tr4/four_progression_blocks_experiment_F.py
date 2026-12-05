"""Independent F1/F2: E transmission unchanged, four shared progression blocks."""
from dataclasses import asdict,replace
from datetime import datetime,timezone
from pathlib import Path
import argparse
import platform
import shutil
import time
import traceback

import numpy as np
import scipy
from scipy.integrate import solve_ivp,quad
from scipy.optimize import least_squares

from . import four_transmission_blocks_experiment_E as e

from hpv.calibrations.tr4.shared.families.f import ROOT
from hpv.calibrations.tr4.shared.families.f import NAMES
from hpv.calibrations.tr4.shared.families.f import INDICATORS, COMPARTMENTS, MODE
from hpv.calibrations.tr4.shared.families.f import m0, m1
from hpv.calibrations.tr4.shared.families.f import derivatives, incidence_flows
from hpv.calibrations.tr4.shared.families.f import weights, residual_from_counts, objectives
from hpv.calibrations.tr4.shared.families.f import ARMS
from hpv.calibrations.tr4.shared.families.f import write_json, write_csv, load, sha
from hpv.calibrations.tr4.shared.families.f import RATE_SCALES
from hpv.calibrations.tr4.shared.families.f import COORDINATE_SCALES
from hpv.calibrations.tr4.shared.families.f import PHYSICAL_SCALES
BUDGET=dict(starts=6,block_nfev=[10,15,80],simulations_per_start=1500,max_simulations=9000,
    max_seconds=1800.,diagnostic_max_simulations=180,diagnostic_max_seconds=90.)
SELECTION=e.SELECTION
REFERENCE_ROOT=ROOT/'results/tr4_four_transmission_blocks_experiment_E/run_20261110_4f29c8d6'
REFERENCES={'reference_E1':REFERENCE_ROOT/'E1','reference_E2':REFERENCE_ROOT/'E2'}
PROTOCOL=ROOT/'docs/tr4_four_progression_blocks_experiment_F_protocol.md'
REPORT=ROOT/'docs/tr4_four_progression_blocks_experiment_F_results.md'
F2_AUTHORIZATION='User authorizes F2 with E2 interval solely as a conditional R521 scenario.'


from hpv.calibrations.tr4.shared._inputs_f import prepare_inputs as prepare_inputs


from hpv.calibrations.tr4.shared.families.f import from_E as from_E


from hpv.calibrations.tr4.shared.families.f import validate_theta as validate_theta


from hpv.calibrations.tr4.shared.families.f import initial_state as initial_state


from hpv.calibrations.tr4.shared.families.f import encode as encode


from hpv.calibrations.tr4.shared.families.f import decode as decode


from hpv.calibrations.tr4.shared.families.f import coordinate_bounds as coordinate_bounds


from hpv.calibrations.tr4.shared.families.f import check_scenario as check_scenario


from hpv.calibrations.tr4.shared.families.f import segment_parameter_at as segment_parameter_at


from hpv.calibrations.tr4.shared.families.f import parameter_at as parameter_at


def initializations(scenario):
    if scenario not in ('F1','F2'):raise ValueError('Only F1/F2 permitted')
    inputs,central=prepare_inputs();which='E1' if scenario=='F1' else 'E2'
    selected=load(REFERENCES['reference_'+which]/'selected_solution.json')['theta']
    primary=from_E([selected[k] for k in e.NAMES])
    central_rates=primary.copy();central_rates[:3]=central.fixed
    numeric=from_E(e.initializations(which)[1][1])
    transient=central_rates.copy();transient[12:]=[.5*primary[11],1.5*primary[11]]
    small=from_E(e.initializations(which)[3][1]);small[12:]=[.8,1.2]
    large=from_E(e.initializations(which)[5][1])
    result=list(zip(('nested_archived_'+which,'central_E_rates','central_numeric_rates',
        'central_transient_progressions','alternative_small_CI','alternative_large_CI'),
        (primary,central_rates,numeric,transient,small,large)))
    for _,theta in result:
        validate_theta(theta,inputs.conditioning);check_scenario(theta,scenario)
        np.testing.assert_allclose(decode(encode(theta,inputs.conditioning),inputs.conditioning),theta,rtol=1e-14,atol=1e-16)
    return result


from hpv.calibrations.tr4.shared.integration.f import simulate as simulate


# Independent copies of the archived M3 integration/optimizer/output helpers.
# They bind to this module's provider, dimension, scenarios and scales; no monkeypatch.
from hpv.calibrations.tr4.shared.integration.f import simulate_segment as simulate_segment


from hpv.calibrations.tr4.shared.integration.f import _simulate_raw as _simulate_raw


from hpv.calibrations.tr4.shared.search.f import Evaluator as Evaluator


from hpv.calibrations.tr4.shared.search.f import optimize_block as optimize_block


from hpv.calibrations.tr4.shared.diagnostics.f import focal_identifiability as focal_identifiability


from hpv.calibrations.tr4.shared.exporters.f import _save_outcome as _save_outcome


def snapshot(output):
    excluded={Path(__file__).resolve(),REPORT.resolve(),ROOT/'src/hpv/models/tr4/four_progression_blocks_experiment_F_report.py',
        ROOT/'tests/test_tr4_four_progression_blocks_experiment_F.py',ROOT/'examples/audit_tr4_four_progression_blocks_experiment_F.py'}
    before={}
    for name in ('src','examples','tests','docs','results','MATLAB','Matlab'):
        folder=ROOT/name
        if folder.exists():
            for p in folder.rglob('*'):
                if p.is_file() and '__pycache__' not in p.parts and output not in p.parents and p.resolve() not in excluded:
                    before[p.relative_to(ROOT).as_posix()]=sha(p)
    return before


def verify_preservation(output):
    changed=[name for name,h in load(output/'preservation_before.json').items() if not (ROOT/name).is_file() or sha(ROOT/name)!=h]
    for label,files in load(output/'reference_manifest.json').items():
        for name,h in files.items():
            if sha(REFERENCES[label]/name)!=h or sha(output/label/name)!=h:changed.append(label+'/'+name)
    if changed:raise RuntimeError('Historical files changed: '+repr(changed))
    return dict(all_unchanged=True,historical_files=len(load(output/'preservation_before.json')),references_refitted=False)


def prepare_directory(output):
    output=Path(output).resolve();output.mkdir(parents=True,exist_ok=False)
    write_json(output/'preservation_before.json',snapshot(output));shutil.copy2(PROTOCOL,output/'protocol_frozen.md')
    manifest={}
    for label,source in REFERENCES.items():
        target=output/label;target.mkdir();manifest[label]={}
        for p in source.iterdir():
            if p.is_file():shutil.copy2(p,target/p.name);manifest[label][p.name]=sha(p)
    write_json(output/'reference_manifest.json',manifest)
    inputs,central=prepare_inputs()
    write_json(output/'execution_contract.json',dict(model='F1/F2: E plus shared progression factors b3 and b4',
        names=NAMES,free_parameters=14,conditioning=asdict(inputs.conditioning),budget=BUDGET,
        seeds={a:[dict(label=l,theta=t) for l,t in initializations(a)] for a in ('F1','F2')},
        central_epidemiological_seed=central.fixed,central_full_seed_state=central.initial,
        authorized_scenarios=['F1','F2'],F2_authorization=F2_AUTHORIZATION,F2_If0_interval=[.021,.028],
        R521_operational_equivalence_verified=False,prevalence_residuals=0,selection_rule=SELECTION,
        coordinate_scales=COORDINATE_SCALES,rate_encoding_scales=RATE_SCALES,
        rtol=1e-9,atol=1e-12,strict_rtol=1e-11,strict_atol=1e-14,max_step=.2,
        optimizer=dict(method='TRF',loss='linear',ftol=1e-7,xtol=1e-7,gtol=1e-6),
        diagnostic='One local feasible 31x14 Jacobian per variant, no intervals/profiles/MCMC; finally-persisted counters',
        created_utc=datetime.now(timezone.utc).isoformat(),versions=dict(python=platform.python_version(),numpy=np.__version__,scipy=scipy.__version__)))
    write_json(output/'central_seed_source.json',central.source)
    write_json(output/'historical_seed_sources.json',{p.relative_to(ROOT).as_posix():sha(p) for p in
        (*[path/'selected_solution.json' for path in REFERENCES.values()],e.d.zero.REFERENCE_ROOT/'common_configuration.json')})
    print(dict(event='prepared',output=str(output)),flush=True)


def run_arm(output,scenario,inputs,starts,preflight):
    model=output/scenario;model.mkdir(exist_ok=False);contract=load(output/'execution_contract.json')
    write_json(model/'configuration.json',dict(contract,scenario=scenario,
        If0_interval=[.021,.028] if scenario=='F2' else None,seeds=contract['seeds'][scenario]))
    budget=m1.Budget(max_simulations=9000,seconds=1800.)
    evaluator=Evaluator(inputs,'B_temporal',budget,scenario);records=[];candidates=[]
    for order,(label,seed) in enumerate(starts):
        before,started=budget.simulations,time.perf_counter();evaluator.start_limit=min(9000,before+1500)
        current,final,blocks=seed.copy(),None,[];initial_objective=None
        print(dict(event='start',scenario=scenario,label=label,simulations=before),flush=True)
        try:initial_objective=evaluator.physical(seed)['J']
        except (RuntimeError,ValueError,FloatingPointError,OverflowError):pass
        for name,indices,nfev in zip(('CI','rates','joint'),(range(3),range(3,14),range(14)),(10,15,80)):
            record,item=optimize_block(evaluator,current,indices,name,nfev);blocks.append(record)
            if item is not None:current,final=item['theta'],item
            if record['numerical_failure'] or budget.simulations>=evaluator.start_limit or time.perf_counter()-budget.started>=1800:break
        record=dict(label=label,order=order,theta_initial=seed,J_bal_initial=initial_objective,
            theta=final['theta'] if final else None,J_bal=final['J'] if final else None,
            success=bool(blocks[-1]['label']=='joint' and blocks[-1]['success']),status=blocks[-1]['status'],
            message=blocks[-1]['message'],blocks=blocks,actual_simulations=budget.simulations-before,
            elapsed_seconds=time.perf_counter()-started)
        records.append(record);write_json(model/f'start_{label}.json',record)
        if final is not None:candidates.append((record,final))
        print(dict(event='end',scenario=scenario,label=label,J=record['J_bal'],converged=record['success'],simulations=record['actual_simulations']),flush=True)
        if budget.simulations>=9000 or time.perf_counter()-budget.started>=1800:
            for j,(l,t) in enumerate(starts[order+1:],order+1):
                skipped=dict(label=l,order=j,theta_initial=t,J_bal_initial=None,theta=None,J_bal=None,
                    success=False,status=0,message='Not started: global budget exhausted',blocks=[],actual_simulations=0,elapsed_seconds=0.)
                records.append(skipped);write_json(model/f'start_{l}.json',skipped)
            break
    write_json(model/'multistart.json',records);write_json(model/'evaluation_log.json',evaluator.log)
    write_json(model/'computational_budget.json',dict(actual_simulations=budget.simulations,elapsed_seconds=time.perf_counter()-budget.started,
        failed_simulations=evaluator.failed_simulations,cache_hits=evaluator.cache_hits,completed_rhs_calls=evaluator.rhs_calls,
        completed_annual_intervals=evaluator.completed_annual_intervals,declared=BUDGET))
    if not candidates:raise RuntimeError('No admissible search candidate in '+scenario)
    diagnostic=m1.Budget(max_simulations=180-preflight['actual_simulations'],seconds=90-preflight['elapsed_seconds'])
    checked,precision=[],[];folder=model/'candidates';folder.mkdir()
    try:
        for record,item in sorted(candidates,key=lambda p:(not p[0]['success'],p[1]['J'],p[0]['order'])):
            try:
                diagnostic.reserve();strict=simulate(item['theta'],inputs,rtol=1e-11,atol=1e-14,dense=True,check_quadrature=True,budget=diagnostic)
                delta=float(abs(strict['counts']-item['result']['counts']).max())
                norm=float((abs(strict['counts']-item['result']['counts'])/inputs.observations.scales).max())
                passed=norm<=1e-5 and strict['checks']['max_quadrature_error_normalized']<=1e-8
                values=objectives(strict['counts'],inputs.observations,'B_temporal')
                precision.append(dict(label=record['label'],passed=passed,max_difference_cases=delta,max_difference_scale=norm,checks=strict['checks'],**values))
                if passed:
                    destination=folder/record['label'];destination.mkdir()
                    _save_outcome(destination,item['theta'],inputs,strict,'B_temporal')
                    write_json(destination/'candidate.json',dict(label=record['label'],theta=dict(zip(NAMES,item['theta'])),converged=record['success'],**values))
                    checked.append((record,item['theta'],strict,values))
            except Exception as exc:
                precision.append(dict(label=record['label'],passed=False,error_type=type(exc).__name__,message=str(exc),traceback=traceback.format_exc()))
        write_json(model/'candidate_precision_checks.json',precision)
        if not checked:raise RuntimeError('No strictly verified candidate in '+scenario)
        checked.sort(key=lambda p:(not p[0]['success'],p[3]['J_bal'],p[0]['order']))
        record,theta,result,values=checked[0];check_scenario(theta,scenario)
        selected=dict(model=scenario,theta=dict(zip(NAMES,map(float,theta))),label=record['label'],
            converged=record['success'],provisional=not record['success'],selection_rule=SELECTION,
            status='Numerical descriptive candidate; epidemiological acceptance not established',**values,
            frozen_utc=datetime.now(timezone.utc).isoformat())
        write_json(model/'selected_solution.json',selected);_save_outcome(model,theta,inputs,result,'B_temporal')
        write_json(model/'numerical_checks.json',result['checks'])
        reference=load(output/('reference_E1' if scenario=='F1' else 'reference_E2')/'selected_solution.json')
        write_json(model/'embedded_E_comparison.json',dict(reference_J_bal=reference['J_bal'],F_J_bal=values['J_bal'],
            signed_J_difference=values['J_bal']-reference['J_bal'],F_search_loss_exceeds_E=values['J_bal']>reference['J_bal']+1e-10,
            interpretation='F contains E. Worse selected local loss would be a search/selection limitation, not inferior model capacity.',
            preflight_reproduction=load(output/'preflight_budget.json')['E_reproduction']))
        try:ident=focal_identifiability(theta,inputs,'B_temporal',diagnostic,scenario)
        except Exception as exc:ident=dict(status='incomplete',error_type=type(exc).__name__,message=str(exc),traceback=traceback.format_exc())
        write_json(model/'identifiability.json',ident)
        write_csv(model/'candidate_parameters.csv',['label','converged','J_bal',*NAMES],
            [[v['label'],v['success'],obj['J_bal'],*t] for v,t,_,obj in checked])
        write_json(model/'selection_freeze_manifest.json',{n:sha(model/n) for n in
            ('configuration.json','selected_solution.json','annual_predictions_2016_2023.csv','initial_conditions.csv','numerical_checks.json')})
        return selected
    finally:
        write_json(model/'diagnostic_budget.json',dict(actual_simulations=diagnostic.simulations+preflight['actual_simulations'],
            elapsed_seconds=time.perf_counter()-diagnostic.started+preflight['elapsed_seconds'],preflight=preflight,
            post_search_simulations=diagnostic.simulations,max_simulations=180,max_seconds=90.,
            scope='Focused fixed trajectories, strict candidates and one local 14-parameter Jacobian; counters persisted in finally'))


def run(output):
    output=Path(output).resolve()
    expected={'preservation_before.json','protocol_frozen.md','reference_manifest.json','execution_contract.json',
        'central_seed_source.json','historical_seed_sources.json','focused_tests.txt','preflight_budget.json',*REFERENCES}
    present={p.name for p in output.iterdir()};optional={'failed_attempt_preflight_budget.json','failed_attempt_focused_tests.txt','launch_preflight_failure.json'}
    if not expected<=present or not present<=expected|optional:raise FileExistsError('New prepared directory with passed tests required')
    preflight=load(output/'preflight_budget.json')
    if not preflight['tests_passed'] or preflight['elapsed_seconds']>=90:raise RuntimeError('Failed or over-budget preflight')
    inputs,_=prepare_inputs();contract=load(output/'execution_contract.json')
    assert contract['names']==list(NAMES) and contract['conditioning']==asdict(inputs.conditioning)
    for scenario in ('F1','F2'):
        for (label,theta),row in zip(initializations(scenario),contract['seeds'][scenario]):
            assert label==row['label'];np.testing.assert_array_equal(theta,row['theta'])
    for name in ('observations_all_fit.csv','scales.csv','external_input_nodes.csv','scientific_and_effective_weights.csv'):
        shutil.copy2(REFERENCE_ROOT/name,output/name)
    files=[Path(__file__),PROTOCOL,ROOT/'src/hpv/models/tr4/four_progression_blocks_experiment_F_report.py',
        ROOT/'tests/test_tr4_four_progression_blocks_experiment_F.py',Path(e.__file__),
        ROOT/'src/hpv/models/tr4/time_varying_progression_calibration.py',ROOT/'src/hpv/models/tr4/equations.py',ROOT/'src/hpv/parameters/initial_conditions.py']
    write_json(output/'source_hashes.json',{p.relative_to(ROOT).as_posix():sha(p) for p in files})
    for scenario in ('F1','F2'):
        charge=preflight if scenario=='F1' else dict(actual_simulations=0,elapsed_seconds=0.,tests_passed=True,scope='Shared preflight charged to F1; not repeated')
        run_arm(output,scenario,inputs,initializations(scenario),charge)
    from .four_progression_blocks_experiment_F_report import write_report
    write_report(output,REPORT)
    write_json(output/'preservation_checks.json',verify_preservation(output))
    print(dict(event='completed',output=str(output)),flush=True)








# BEGIN SHARED COMPATIBILITY
from hpv.calibrations.tr4.shared._compat import bind_legacy as _bind_shared_legacy
_bind_shared_legacy(__name__, {'prepare_inputs': ['hpv.calibrations.tr4.shared._inputs_f', 'prepare_inputs'], 'Evaluator': ['hpv.calibrations.tr4.shared.search.f', 'Evaluator'], 'simulate': ['hpv.calibrations.tr4.shared.integration.f', 'simulate'], 'simulate_segment': ['hpv.calibrations.tr4.shared.integration.f', 'simulate_segment'], '_simulate_raw': ['hpv.calibrations.tr4.shared.integration.f', '_simulate_raw'], 'solve_ivp': ['hpv.calibrations.tr4.shared.integration.f', 'solve_ivp'], 'quad': ['hpv.calibrations.tr4.shared.integration.f', 'quad'], '_save_outcome': ['hpv.calibrations.tr4.shared.exporters.f', '_save_outcome'], 'focal_identifiability': ['hpv.calibrations.tr4.shared.diagnostics.f', 'focal_identifiability'], 'ROOT': ['hpv.calibrations.tr4.shared.families.f', 'ROOT'], 'NAMES': ['hpv.calibrations.tr4.shared.families.f', 'NAMES'], 'INDICATORS': ['hpv.calibrations.tr4.shared.families.f', 'INDICATORS'], 'COMPARTMENTS': ['hpv.calibrations.tr4.shared.families.f', 'COMPARTMENTS'], 'MODE': ['hpv.calibrations.tr4.shared.families.f', 'MODE'], 'm0': ['hpv.calibrations.tr4.shared.families.f', 'm0'], 'm1': ['hpv.calibrations.tr4.shared.families.f', 'm1'], 'derivatives': ['hpv.calibrations.tr4.shared.families.f', 'derivatives'], 'incidence_flows': ['hpv.calibrations.tr4.shared.families.f', 'incidence_flows'], 'weights': ['hpv.calibrations.tr4.shared.families.f', 'weights'], 'residual_from_counts': ['hpv.calibrations.tr4.shared.families.f', 'residual_from_counts'], 'objectives': ['hpv.calibrations.tr4.shared.families.f', 'objectives'], 'ARMS': ['hpv.calibrations.tr4.shared.families.f', 'ARMS'], 'write_json': ['hpv.calibrations.tr4.shared.families.f', 'write_json'], 'write_csv': ['hpv.calibrations.tr4.shared.families.f', 'write_csv'], 'load': ['hpv.calibrations.tr4.shared.families.f', 'load'], 'sha': ['hpv.calibrations.tr4.shared.families.f', 'sha'], 'RATE_SCALES': ['hpv.calibrations.tr4.shared.families.f', 'RATE_SCALES'], 'COORDINATE_SCALES': ['hpv.calibrations.tr4.shared.families.f', 'COORDINATE_SCALES'], 'PHYSICAL_SCALES': ['hpv.calibrations.tr4.shared.families.f', 'PHYSICAL_SCALES'], 'from_E': ['hpv.calibrations.tr4.shared.families.f', 'from_E'], 'validate_theta': ['hpv.calibrations.tr4.shared.families.f', 'validate_theta'], 'initial_state': ['hpv.calibrations.tr4.shared.families.f', 'initial_state'], 'encode': ['hpv.calibrations.tr4.shared.families.f', 'encode'], 'decode': ['hpv.calibrations.tr4.shared.families.f', 'decode'], 'coordinate_bounds': ['hpv.calibrations.tr4.shared.families.f', 'coordinate_bounds'], 'check_scenario': ['hpv.calibrations.tr4.shared.families.f', 'check_scenario'], 'segment_parameter_at': ['hpv.calibrations.tr4.shared.families.f', 'segment_parameter_at'], 'parameter_at': ['hpv.calibrations.tr4.shared.families.f', 'parameter_at'], 'e': ['hpv.calibrations.tr4.shared.families.f', 'e'], 'optimize_block': ['hpv.calibrations.tr4.shared.search.f', 'optimize_block'], 'least_squares': ['hpv.calibrations.tr4.shared.search.f', 'least_squares']})
# END SHARED COMPATIBILITY

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--output',required=True);parser.add_argument('--prepare-only',action='store_true')
    args=parser.parse_args()
    if args.prepare_only:prepare_directory(args.output)
    else:run(args.output)




