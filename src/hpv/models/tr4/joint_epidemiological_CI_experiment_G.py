"""G: the unchanged F equations with three approved conditional CI domains."""
from dataclasses import asdict, replace
from datetime import datetime, timezone
from pathlib import Path
import argparse
import platform
import shutil
import time
import traceback

import numpy as np
import scipy
from scipy.optimize import least_squares

from . import four_progression_blocks_experiment_F as f

from hpv.calibrations.tr4.selected.g import ROOT
from hpv.calibrations.tr4.selected.g import NAMES, INDICATORS, COMPARTMENTS, MODE
from hpv.calibrations.tr4.selected.g import m0, m1, ARMS
from hpv.calibrations.tr4.selected.g import write_json, write_csv, load, sha
from hpv.calibrations.tr4.selected.g import weights, residual_from_counts, objectives
from hpv.calibrations.tr4.selected.g import parameter_at, derivatives, incidence_flows
from hpv.calibrations.tr4.selected.g import RATE_SCALES
from hpv.calibrations.tr4.selected.g import COORDINATE_SCALES
from hpv.calibrations.tr4.selected.g import LOWER
from hpv.calibrations.tr4.selected.g import UPPER
from hpv.calibrations.tr4.selected.g import WIDTH
from hpv.calibrations.tr4.selected.g import PHYSICAL_SCALES
BUDGET = dict(f.BUDGET)
SELECTION = f.SELECTION
PROTOCOL = ROOT / 'docs/tr4_joint_epidemiological_CI_experiment_G_protocol.md'
REPORT = ROOT / 'docs/tr4_joint_epidemiological_CI_experiment_G_results.md'
F_ROOT = ROOT / 'results/tr4_four_progression_blocks_experiment_F/run_20261110_9d6a31f4'
REFERENCES = {'F1': F_ROOT / 'F1', 'F2': F_ROOT / 'F2',
              'E2': f.REFERENCE_ROOT / 'E2'}
AUTHORIZATION = ('User explicitly approved all three domains and execution of G with fourteen '
                 'estimated parameters, frozen F equations and budgets; stop after G.')
from hpv.calibrations.tr4.selected.g import INTERPRETATION


from hpv.calibrations.tr4.shared._inputs_g import prepare_inputs as prepare_inputs


from hpv.calibrations.tr4.selected.g import validate_theta as validate_theta


from hpv.calibrations.tr4.selected.g import check_scenario as check_scenario


from hpv.calibrations.tr4.selected.g import initial_state as initial_state


from hpv.calibrations.tr4.selected.g import encode as encode


from hpv.calibrations.tr4.selected.g import decode as decode


from hpv.calibrations.tr4.selected.g import coordinate_bounds as coordinate_bounds


def reference_theta(label):
    values = load(REFERENCES[label] / 'selected_solution.json')['theta']
    if label == 'E2':
        return f.from_E([values[n] for n in f.e.NAMES])
    return np.array([values[n] for n in NAMES])


def initializations(scenario='G'):
    if scenario != 'G':
        raise ValueError('Only G is authorized here')
    inputs, central = prepare_inputs()
    starts = []
    for label in ('F2', 'F1', 'E2'):
        theta = reference_theta(label).copy()
        theta[:3] = central.fixed
        starts.append(('central_' + label + '_rates', theta))
    numeric = np.r_[central.fixed, .1, 1., 1., 1., 1., .1, .1, .05, 1., 1., 1.]
    starts.append(('central_numeric_rates', numeric))
    for label, fraction in (('lower_quartile_F2_rates', .25), ('upper_quartile_F2_rates', .75)):
        theta = reference_theta('F2').copy()
        theta[:3] = LOWER + fraction*WIDTH
        starts.append((label, theta))
    for _, theta in starts:
        validate_theta(theta, inputs.conditioning)
        np.testing.assert_allclose(decode(encode(theta)), theta, rtol=1e-14, atol=1e-17)
    return starts


from hpv.calibrations.tr4.selected.g import simulate as simulate


from hpv.calibrations.tr4.selected.search_g import focal_identifiability as focal_identifiability


_save_outcome = f._save_outcome

# Static copies of F's search bookkeeping are inserted below; numerical globals
# bind to G's approved coordinates. F and every historical source remain untouched.
from hpv.calibrations.tr4.selected.search_g import Evaluator as Evaluator


from hpv.calibrations.tr4.selected.search_g import optimize_block as optimize_block


def run_arm(output,scenario,inputs,starts,preflight):
    model=output/scenario;model.mkdir(exist_ok=False);contract=load(output/'execution_contract.json')
    write_json(model/'configuration.json',dict(contract,scenario=scenario,
        If0_interval=[.021,.028], CI_domains=contract['domains'], domains_interpretation=INTERPRETATION,seeds=contract['seeds'][scenario]))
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


def snapshot(output):
    excluded = {Path(__file__).resolve(), REPORT.resolve(),
                ROOT/'tests/test_tr4_joint_epidemiological_CI_experiment_G.py',
                ROOT/'examples/audit_tr4_joint_epidemiological_CI_experiment_G.py',
                ROOT/'src/hpv/models/tr4/joint_epidemiological_CI_experiment_G_report.py'}
    before = {}
    for name in ('src', 'examples', 'tests', 'docs', 'results', 'MATLAB', 'Matlab'):
        folder = ROOT/name
        if folder.exists():
            for p in folder.rglob('*'):
                if p.is_file() and '__pycache__' not in p.parts and output not in p.parents and p.resolve() not in excluded:
                    before[p.relative_to(ROOT).as_posix()] = sha(p)
    return before


def verify_preservation(output):
    before = load(output/'preservation_before.json')
    changed = [n for n, h in before.items() if not (ROOT/n).is_file() or sha(ROOT/n) != h]
    for label, files in load(output/'reference_manifest.json').items():
        for n, h in files.items():
            if sha(REFERENCES[label]/n) != h or sha(output/label/n) != h:
                changed.append(label+'/'+n)
    if changed:
        raise RuntimeError('Historical files changed: '+repr(changed))
    return dict(all_unchanged=True, historical_files=len(before), references_refitted=False)


def prepare_directory(output):
    output = Path(output).resolve()
    output.mkdir(parents=True, exist_ok=False)
    write_json(output/'preservation_before.json', snapshot(output))
    shutil.copy2(PROTOCOL, output/'protocol_frozen.md')
    manifest = {}
    for label, source in REFERENCES.items():
        target = output/label
        target.mkdir()
        manifest[label] = {}
        for p in source.iterdir():
            if p.is_file():
                shutil.copy2(p, target/p.name)
                manifest[label][p.name] = sha(p)
    write_json(output/'reference_manifest.json', manifest)
    inputs, central = prepare_inputs()
    contract = dict(model='G: F with three jointly bounded conditional CI', names=NAMES,
        free_parameters=14, conditioning=asdict(inputs.conditioning), budget=BUDGET,
        domains={n: [float(lo), float(hi)] for n, lo, hi in zip(NAMES[:3], LOWER, UPPER)},
        domains_interpretation=INTERPRETATION, authorization=AUTHORIZATION, authorized_scenarios=['G'],
        seeds={'G': [dict(label=l, theta=t) for l,t in initializations()]},
        seed_rule='First four use exact central CI with F2/F1/embedded E2/numeric rates; last two use 25%/75% box positions and F2 rates. All fourteen coordinates subsequently free.',
        central_epidemiological_seed=central.fixed, central_full_seed_state=central.initial,
        coordinate_transform='Three affine unit-box CI; eleven scaled log1p rates/factors',
        coordinate_scales=COORDINATE_SCALES, rate_encoding_scales=RATE_SCALES,
        optimizer=dict(method='TRF', loss='linear', ftol=1e-7, xtol=1e-7, gtol=1e-6,
                       finite_difference='2e-5*max(abs(z),1), feasible forward/backward'),
        selection_rule=SELECTION, rtol=1e-9, atol=1e-12, strict_rtol=1e-11, strict_atol=1e-14,
        max_step=.2, prevalence_residuals=0, references_refitted=False,
        source_hashes={p.relative_to(ROOT).as_posix(): sha(p) for p in
            (Path(__file__), Path(f.__file__), ROOT/'src/hpv/models/tr4/equations.py',
             ROOT/'src/hpv/parameters/initial_conditions.py',
             ROOT/'tests/test_tr4_joint_epidemiological_CI_experiment_G.py', PROTOCOL)},
        created_utc=datetime.now(timezone.utc).isoformat(),
        versions=dict(python=platform.python_version(), numpy=np.__version__, scipy=scipy.__version__))
    write_json(output/'execution_contract.json', contract)
    write_json(output/'central_seed_source.json', central.source)
    for name in ('observations_all_fit.csv', 'scales.csv', 'external_input_nodes.csv', 'scientific_and_effective_weights.csv'):
        shutil.copy2(F_ROOT/name, output/name)
    write_json(output/'source_hashes.json', contract['source_hashes'])
    print(dict(event='prepared', output=str(output)), flush=True)


def run(output):
    output = Path(output).resolve()
    contract = load(output/'execution_contract.json')
    for name, h in contract['source_hashes'].items():
        if sha(ROOT/name) != h:
            raise RuntimeError('Source drift after preparation: '+name)
    preflight = load(output/'preflight_budget.json')
    if not preflight['tests_passed'] or preflight['elapsed_seconds'] >= 90:
        raise RuntimeError('Failed or over-budget preflight')
    inputs, _ = prepare_inputs()
    assert contract['conditioning'] == asdict(inputs.conditioning)
    starts = initializations()
    for (label, theta), record in zip(starts, contract['seeds']['G']):
        assert label == record['label']
        np.testing.assert_array_equal(theta, record['theta'])
    run_arm(output, 'G', inputs, starts, preflight)
    print(dict(event='G_fit_frozen', output=str(output)), flush=True)








# BEGIN SHARED COMPATIBILITY
from hpv.calibrations.tr4.shared._compat import bind_legacy as _bind_shared_legacy
_bind_shared_legacy(__name__, {'prepare_inputs': ['hpv.calibrations.tr4.shared._inputs_g', 'prepare_inputs'], 'ROOT': ['hpv.calibrations.tr4.selected.g', 'ROOT'], 'NAMES': ['hpv.calibrations.tr4.selected.g', 'NAMES'], 'INDICATORS': ['hpv.calibrations.tr4.selected.g', 'INDICATORS'], 'COMPARTMENTS': ['hpv.calibrations.tr4.selected.g', 'COMPARTMENTS'], 'MODE': ['hpv.calibrations.tr4.selected.g', 'MODE'], 'm0': ['hpv.calibrations.tr4.selected.g', 'm0'], 'm1': ['hpv.calibrations.tr4.selected.g', 'm1'], 'ARMS': ['hpv.calibrations.tr4.selected.g', 'ARMS'], 'write_json': ['hpv.calibrations.tr4.selected.g', 'write_json'], 'write_csv': ['hpv.calibrations.tr4.selected.g', 'write_csv'], 'load': ['hpv.calibrations.tr4.selected.g', 'load'], 'sha': ['hpv.calibrations.tr4.selected.g', 'sha'], 'weights': ['hpv.calibrations.tr4.selected.g', 'weights'], 'residual_from_counts': ['hpv.calibrations.tr4.selected.g', 'residual_from_counts'], 'objectives': ['hpv.calibrations.tr4.selected.g', 'objectives'], 'parameter_at': ['hpv.calibrations.tr4.selected.g', 'parameter_at'], 'derivatives': ['hpv.calibrations.tr4.selected.g', 'derivatives'], 'incidence_flows': ['hpv.calibrations.tr4.selected.g', 'incidence_flows'], 'RATE_SCALES': ['hpv.calibrations.tr4.selected.g', 'RATE_SCALES'], 'COORDINATE_SCALES': ['hpv.calibrations.tr4.selected.g', 'COORDINATE_SCALES'], 'LOWER': ['hpv.calibrations.tr4.selected.g', 'LOWER'], 'UPPER': ['hpv.calibrations.tr4.selected.g', 'UPPER'], 'WIDTH': ['hpv.calibrations.tr4.selected.g', 'WIDTH'], 'PHYSICAL_SCALES': ['hpv.calibrations.tr4.selected.g', 'PHYSICAL_SCALES'], 'INTERPRETATION': ['hpv.calibrations.tr4.selected.g', 'INTERPRETATION'], 'validate_theta': ['hpv.calibrations.tr4.selected.g', 'validate_theta'], 'check_scenario': ['hpv.calibrations.tr4.selected.g', 'check_scenario'], 'initial_state': ['hpv.calibrations.tr4.selected.g', 'initial_state'], 'encode': ['hpv.calibrations.tr4.selected.g', 'encode'], 'decode': ['hpv.calibrations.tr4.selected.g', 'decode'], 'coordinate_bounds': ['hpv.calibrations.tr4.selected.g', 'coordinate_bounds'], 'simulate': ['hpv.calibrations.tr4.selected.g', 'simulate'], 'f': ['hpv.calibrations.tr4.selected.g', 'f'], 'focal_identifiability': ['hpv.calibrations.tr4.selected.search_g', 'focal_identifiability'], 'Evaluator': ['hpv.calibrations.tr4.selected.search_g', 'Evaluator'], 'optimize_block': ['hpv.calibrations.tr4.selected.search_g', 'optimize_block'], 'least_squares': ['hpv.calibrations.tr4.selected.search_g', 'least_squares']})
# END SHARED COMPATIBILITY

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', required=True)
    parser.add_argument('--prepare-only', action='store_true')
    args = parser.parse_args()
    if args.prepare_only:
        prepare_directory(args.output)
    else:
        run(args.output)
