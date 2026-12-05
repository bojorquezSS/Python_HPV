"""Isolated E1/E2: twelve parameters, four beta blocks, unchanged Tr4 ODE."""
from dataclasses import asdict,replace
from datetime import datetime,timezone
from pathlib import Path
import argparse
import platform
import shutil
import time

import numpy as np
import scipy
from scipy.integrate import solve_ivp,quad
from scipy.optimize import least_squares

from . import epidemiological_seed_time_varying_progression_calibration as d
from . import time_varying_progression_calibration as m3
from . import temporal_weighted_calibration as w

ROOT=d.ROOT
NAMES=('If0','L0','H0','beta_f1','beta_m1','a2','a3','a4','PL1','PH1','PrC1','b2')
INDICATORS,COMPARTMENTS,MODE=m3.INDICATORS,m3.COMPARTMENTS,m3.MODE
m0,m1=m3.m0,m3.m1
derivatives,incidence_flows=m3.derivatives,m3.incidence_flows
weights,residual_from_counts,objectives=w.weights,w.residual_from_counts,w.objectives
write_json,write_csv,load,sha=d.write_json,d.write_csv,d.load,d.sha
RATE_SCALES=m3.RATE_SCALES[[0,1,2,2,2,3,4,5,6]].copy()
COORDINATE_SCALES=m3.COORDINATE_SCALES[[0,1,2,3,4,5,5,5,6,7,8,9]].copy()
PHYSICAL_SCALES=m3.PHYSICAL_SCALES[[0,1,2,3,4,5,5,5,6,7,8,9]].copy()
BUDGET=dict(starts=6,block_nfev=[10,15,80],simulations_per_start=1300,max_simulations=7800,
    max_seconds=1560.,diagnostic_max_simulations=140,diagnostic_max_seconds=60.)
SELECTION=m3.SELECTION
REFERENCES={'reference_B':d.REFERENCES['reference_B'],
    'reference_D':ROOT/'results/tr4_epidemiological_seed_time_varying_progression/run_20261110_b73e60a2/D_epidemiological_seed_M3'}
PROTOCOL=ROOT/'docs/tr4_four_transmission_blocks_experiment_E_protocol.md'
REPORT=ROOT/'docs/tr4_four_transmission_blocks_experiment_E_results.md'
E2_AUTHORIZATION='Sí: autorizar E2 como escenario condicionado a esa interpretación.'


def prepare_inputs():
    inputs,central=d.prepare_inputs()
    return replace(inputs,provenance=dict(inputs.provenance,variant='E: four independent beta blocks')),central


def as_D(theta):
    return np.r_[np.asarray(theta)[:6],np.asarray(theta)[8:12]]


def from_D(theta):
    t=np.asarray(theta,float)
    return np.r_[t[:6],t[5],t[5],t[6:]]


def validate_theta(theta,conditioning=None):
    theta=np.asarray(theta,float)
    if theta.shape!=(12,) or not np.all(np.isfinite(theta)) or np.any(theta<0):
        raise ValueError('E requires twelve nonnegative finite coordinates')
    m3.validate_theta(as_D(theta),conditioning)
    return theta


def initial_state(theta,conditioning=None):
    return m3.initial_state(as_D(validate_theta(theta,conditioning)),conditioning)


def encode(theta,conditioning=None):
    theta=validate_theta(theta,conditioning);c=conditioning or m0.Conditioning();z=theta.copy()
    remaining=1-c.vf0-c.cf0
    for j in range(3):
        z[j]=theta[j]/remaining if remaining>0 else 0.;remaining-=theta[j]
    z[3:]=np.log1p(theta[3:]/RATE_SCALES)
    return z


def decode(z,conditioning=None):
    z=np.asarray(z,float);c=conditioning or m0.Conditioning()
    if z.shape!=(12,) or not np.isfinite(z).all() or np.any(z<0) or np.any(z[:3]>1):
        raise ValueError('E coordinates outside simplex/nonnegative rate domain')
    theta=z.copy();remaining=1-c.vf0-c.cf0
    for j in range(3):theta[j]=z[j]*remaining;remaining-=theta[j]
    with np.errstate(over='raise',invalid='raise'):theta[3:]=RATE_SCALES*np.expm1(z[3:])
    return validate_theta(theta,c)


def coordinate_bounds(conditioning,scenario):
    lower=np.zeros(12);upper=np.r_[np.ones(3),np.full(9,np.inf)]
    if scenario=='E2':lower[0],upper[0]=np.array([.021,.028])/(1-conditioning.vf0-conditioning.cf0)
    elif scenario!='E1':raise ValueError('Only E1 and E2 permitted')
    return lower,upper


def check_scenario(theta,scenario):
    if scenario=='E2' and not .021<=theta[0]<=.028:raise ValueError('E2 physical If0 outside scenario interval')
    if scenario not in ('E1','E2'):raise ValueError('Unknown scenario')


def segment_parameter_at(t,theta,phase_inputs,conditioning=None,year_index=None):
    p=m3.segment_parameter_at(t,as_D(theta),phase_inputs,conditioning,year_index)
    year=int(phase_inputs.observations.years[year_index]) if year_index is not None else 2016+float(t)
    factor=1. if year<2019 else theta[5] if year<2020 else theta[6] if year<2022 else theta[7]
    return replace(p,beta_f=float(theta[3]*factor),beta_m=float(theta[4]*factor))


def parameter_at(t,theta,inputs,*,annual_year=None):
    year=min(2023,int(2016+t)) if annual_year is None else int(annual_year)
    segment=inputs.segments[0 if year<2022 else 1]
    return segment_parameter_at(t,theta,segment,inputs.conditioning,year-int(segment.observations.years[0]))


def initializations(scenario):
    inputs,central=prepare_inputs();ci=np.array(central.fixed)
    common=load(d.zero.REFERENCE_ROOT/'common_configuration.json')['seeds']
    td=np.array([load(REFERENCES['reference_D']/'selected_solution.json')['theta'][k] for k in m3.NAMES])
    tb=np.array([load(REFERENCES['reference_B']/'selected_solution.json')['theta'][k] for k in w.NAMES])
    primary=from_D(td);primary[:3]=ci
    numeric=from_D(np.r_[ci,common[2]['theta'][3:],1.])
    reference=from_D(np.r_[tb,1.]);reference[:3]=ci
    small=from_D(np.r_[ci*.1,common[3]['theta'][3:],.8]);small[6:8]=[.8,1.2]
    half=from_D(np.r_[ci*.5,common[4]['theta'][3:],1.2]);half[6:8]=[.5,1.5]
    large=from_D(td);large[:3]=ci*1.5
    result=list(zip(('central_D_rates','central_numeric_rates','central_B_rates','alternative_small_CI',
        'alternative_half_CI','alternative_large_CI_D_rates'),(primary,numeric,reference,small,half,large)))
    if scenario=='E2':
        for (_,theta),infected in zip(result,(.024,.024,.024,.0215,.025,.0275)):theta[0]=infected
    for _,theta in result:
        validate_theta(theta,inputs.conditioning);check_scenario(theta,scenario)
        np.testing.assert_allclose(decode(encode(theta,inputs.conditioning),inputs.conditioning),theta,rtol=1e-14,atol=1e-16)
    return result


def simulate(theta,inputs,**kwargs):
    if inputs.conditioning.vf0!=0.:raise ValueError('E requires Vf0=0')
    outcome=_simulate_raw(theta,inputs,**kwargs)
    np.testing.assert_array_equal(outcome['boundary_states'][0],initial_state(theta,inputs.conditioning))
    if kwargs.get('dense'):
        np.testing.assert_allclose(outcome['states'][0],outcome['boundary_states'][0],rtol=0,atol=1e-14)
        outcome['states'][0]=outcome['boundary_states'][0]
    return outcome


def snapshot(output):
    excluded={Path(__file__).resolve(),REPORT.resolve(),
        ROOT/'src/hpv/models/tr4/four_transmission_blocks_experiment_E_report.py',
        ROOT/'tests/test_tr4_four_transmission_blocks_experiment_E.py',
        ROOT/'examples/audit_tr4_four_transmission_blocks_experiment_E.py'}
    before={}
    for name in ('src','examples','tests','docs','results','MATLAB','Matlab'):
        folder=ROOT/name
        if folder.exists():
            for p in folder.rglob('*'):
                if p.is_file() and '__pycache__' not in p.parts and output not in p.parents and p.resolve() not in excluded:
                    before[p.relative_to(ROOT).as_posix()]=sha(p)
    return before


def verify_preservation(output):
    before=load(output/'preservation_before.json')
    changed=[p for p,h in before.items() if not (ROOT/p).is_file() or sha(ROOT/p)!=h]
    for label,files in load(output/'reference_manifest.json').items():
        for name,h in files.items():
            if sha(REFERENCES[label]/name)!=h or sha(output/label/name)!=h:changed.append(label+'/'+name)
    if changed:raise RuntimeError('Historical files changed: '+repr(changed))
    return dict(all_unchanged=True,historical_files=len(before),references_refitted=False)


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
    write_json(output/'execution_contract.json',dict(model='E1/E2: four beta blocks; shared progression b2 since 2019',
        names=NAMES,free_parameters=12,conditioning=asdict(inputs.conditioning),budget=BUDGET,
        central_epidemiological_seed=central.fixed,central_full_seed_state=central.initial,
        seeds={a:[dict(label=l,theta=t) for l,t in initializations(a)] for a in ('E1','E2')},
        authorized_scenarios=['E1','E2'],E2_authorization=E2_AUTHORIZATION,E2_If0_interval=[.021,.028],
        R521_operational_equivalence_verified=False,E2_interpretation='Authorized conditional scenario for If outside lesions; not a deterministic confidence region',
        prevalence_residuals=0,selection_rule=SELECTION,rate_encoding_scales=RATE_SCALES,coordinate_scales=COORDINATE_SCALES,
        rtol=1e-9,atol=1e-12,strict_rtol=1e-11,strict_atol=1e-14,max_step=.2,
        optimizer=dict(method='TRF',loss='linear',ftol=1e-7,xtol=1e-7,gtol=1e-6),
        created_utc=datetime.now(timezone.utc).isoformat(),versions=dict(python=platform.python_version(),numpy=np.__version__,scipy=scipy.__version__)))
    write_json(output/'central_seed_source.json',central.source)
    write_json(output/'historical_seed_sources.json',{str(p.relative_to(ROOT)):sha(p) for p in (
        REFERENCES['reference_B']/'selected_solution.json',REFERENCES['reference_D']/'selected_solution.json',
        d.zero.REFERENCE_ROOT/'common_configuration.json')})
    print(dict(event='prepared',output=str(output)),flush=True)


def run_arm(output,scenario,inputs,starts,preflight):
    model=output/scenario;model.mkdir(exist_ok=False)
    contract=load(output/'execution_contract.json')
    write_json(model/'configuration.json',dict(contract,scenario=scenario,
        If0_interval=[.021,.028] if scenario=='E2' else None,seeds=contract['seeds'][scenario]))
    budget=m1.Budget(max_simulations=7800,seconds=1560.)
    evaluator=Evaluator(inputs,'B_temporal',budget,scenario);records=[];candidates=[]
    for order,(label,seed) in enumerate(starts):
        before,started=budget.simulations,time.perf_counter();evaluator.start_limit=min(7800,before+1300)
        current,final,blocks=seed.copy(),None,[]
        print(dict(event='start',scenario=scenario,label=label,simulations=before),flush=True)
        for name,indices,nfev in zip(('CI','rates','joint'),(range(3),range(3,12),range(12)),(10,15,80)):
            record,item=optimize_block(evaluator,current,indices,name,nfev);blocks.append(record)
            if item is not None:current,final=item['theta'],item
            if record['numerical_failure'] or budget.simulations>=evaluator.start_limit or time.perf_counter()-budget.started>=1560:break
        record=dict(label=label,order=order,theta_initial=seed,theta=final['theta'] if final else None,
            J_bal=final['J'] if final else None,success=bool(blocks[-1]['label']=='joint' and blocks[-1]['success']),
            status=blocks[-1]['status'],message=blocks[-1]['message'],blocks=blocks,
            actual_simulations=budget.simulations-before,elapsed_seconds=time.perf_counter()-started)
        records.append(record);write_json(model/f'start_{label}.json',record)
        if final is not None:candidates.append((record,final))
        print(dict(event='end',scenario=scenario,label=label,J=record['J_bal'],converged=record['success'],simulations=record['actual_simulations']),flush=True)
        if budget.simulations>=7800 or time.perf_counter()-budget.started>=1560:
            for j,(l,t) in enumerate(starts[order+1:],order+1):
                skipped=dict(label=l,order=j,theta_initial=t,theta=None,J_bal=None,success=False,status=0,
                    message='Not started: global budget exhausted',blocks=[],actual_simulations=0,elapsed_seconds=0.)
                records.append(skipped);write_json(model/f'start_{l}.json',skipped)
            break
    write_json(model/'multistart.json',records);write_json(model/'evaluation_log.json',evaluator.log)
    write_json(model/'computational_budget.json',dict(actual_simulations=budget.simulations,
        elapsed_seconds=time.perf_counter()-budget.started,failed_simulations=evaluator.failed_simulations,
        cache_hits=evaluator.cache_hits,completed_rhs_calls=evaluator.rhs_calls,
        completed_annual_intervals=evaluator.completed_annual_intervals,declared=BUDGET))
    if not candidates:raise RuntimeError('No admissible candidate in '+scenario)
    diagnostic=m1.Budget(max_simulations=140-preflight['actual_simulations'],seconds=60-preflight['elapsed_seconds'])
    checked,precision=[],[];folder=model/'candidates';folder.mkdir()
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
                write_json(destination/'candidate.json',dict(label=record['label'],theta=dict(zip(NAMES,item['theta'])),
                    converged=record['success'],**values))
                checked.append((record,item['theta'],strict,values))
        except (RuntimeError,ValueError,FloatingPointError,OverflowError) as exc:
            precision.append(dict(label=record['label'],passed=False,message=str(exc)))
    write_json(model/'candidate_precision_checks.json',precision)
    if not checked:raise RuntimeError('No strictly verified candidate in '+scenario)
    checked.sort(key=lambda p:(not p[0]['success'],p[3]['J_bal'],p[0]['order']))
    record,theta,result,values=checked[0];check_scenario(theta,scenario)
    selected=dict(model=scenario,theta=dict(zip(NAMES,map(float,theta))),label=record['label'],converged=record['success'],
        provisional=not record['success'],selection_rule=SELECTION,status='Exploratory numerical candidate; epidemiological acceptance not established',
        **values,frozen_utc=datetime.now(timezone.utc).isoformat())
    write_json(model/'selected_solution.json',selected);_save_outcome(model,theta,inputs,result,'B_temporal')
    write_json(model/'numerical_checks.json',result['checks'])
    try:ident=focal_identifiability(theta,inputs,'B_temporal',diagnostic,scenario)
    except (RuntimeError,ValueError,FloatingPointError,OverflowError) as exc:ident=dict(status='incomplete',message=str(exc))
    write_json(model/'identifiability.json',ident)
    write_json(model/'diagnostic_budget.json',dict(actual_simulations=diagnostic.simulations+preflight['actual_simulations'],
        elapsed_seconds=time.perf_counter()-diagnostic.started+preflight['elapsed_seconds'],preflight=preflight,
        post_search_simulations=diagnostic.simulations,max_simulations=140,max_seconds=60.,
        scope='Focused checks, six strict candidate trajectories and one 12-parameter local Jacobian; no broad sensitivity'))
    write_csv(model/'candidate_parameters.csv',['label','converged','J_bal',*NAMES],
        [[v['label'],v['success'],obj['J_bal'],*t] for v,t,_,obj in checked])
    write_json(model/'selection_freeze_manifest.json',{n:sha(model/n) for n in
        ('configuration.json','selected_solution.json','annual_predictions_2016_2023.csv','initial_conditions.csv','numerical_checks.json')})
    return selected


def run(output):
    output=Path(output).resolve()
    expected={'preservation_before.json','protocol_frozen.md','reference_manifest.json','execution_contract.json',
        'central_seed_source.json','historical_seed_sources.json','focused_tests.txt','preflight_budget.json',*REFERENCES}
    present={p.name for p in output.iterdir()}
    optional={'failed_attempt_preflight_budget.json','failed_attempt_focused_tests.txt'}
    if not expected<=present or not present<=expected|optional:raise FileExistsError('New prepared directory with passed focused tests required')
    preflight=load(output/'preflight_budget.json')
    if not preflight['tests_passed'] or preflight['elapsed_seconds']>=60:raise RuntimeError('Failed or over-budget preflight')
    inputs,central=prepare_inputs();contract=load(output/'execution_contract.json')
    assert contract['names']==list(NAMES) and contract['conditioning']==asdict(inputs.conditioning)
    assert contract['E2_authorization']==E2_AUTHORIZATION and contract['authorized_scenarios']==['E1','E2']
    for scenario in ('E1','E2'):
        for (label,theta),row in zip(initializations(scenario),contract['seeds'][scenario]):
            assert label==row['label'];np.testing.assert_array_equal(theta,row['theta'])
    for name in ('observations_all_fit.csv','scales.csv','external_input_nodes.csv','scientific_and_effective_weights.csv'):
        shutil.copy2(d.zero.REFERENCE_ROOT/name,output/name)
    files=[Path(__file__),PROTOCOL,ROOT/'src/hpv/models/tr4/four_transmission_blocks_experiment_E_report.py',
        ROOT/'tests/test_tr4_four_transmission_blocks_experiment_E.py',
        ROOT/'src/hpv/models/tr4/time_varying_progression_calibration.py',
        ROOT/'src/hpv/models/tr4/epidemiological_seed_time_varying_progression_calibration.py',
        ROOT/'src/hpv/models/tr4/equations.py',ROOT/'src/hpv/parameters/initial_conditions.py']
    write_json(output/'source_hashes.json',{p.relative_to(ROOT).as_posix():sha(p) for p in files})
    for scenario in ('E1','E2'):
        charge=preflight if scenario=='E1' else dict(actual_simulations=0,elapsed_seconds=0.,tests_passed=True,
            scope='Shared preflight charged entirely to E1; no repeated preflight simulation')
        run_arm(output,scenario,inputs,initializations(scenario),charge)
    from .four_transmission_blocks_experiment_E_report import write_report
    write_report(output,REPORT)
    write_json(output/'preservation_checks.json',verify_preservation(output))
    print(dict(event='completed',output=str(output)),flush=True)


# Independent copies of the archived M3 integration/optimizer/output helpers.
# They bind to this module's provider, dimension, scenarios and scales; no monkeypatch.
def simulate_segment(theta, phase_inputs, conditioning=None, initial=None, *, rtol=1e-9, atol=1e-12,
             dense=False, budget=None, check_quadrature=False):
    c = conditioning or m0.Conditioning()
    theta = validate_theta(theta, c)
    years = phase_inputs.observations.years
    if initial is None:
        if int(years[0]) != 2016:
            raise ValueError("Continuation requires the preceding segment's final state")
        state = initial_state(theta, c)
    else:
        state = np.asarray(initial, float).copy()
    if state.shape != (8,) or not np.all(np.isfinite(state)) or np.any(state < -20*atol):
        raise ValueError("Finite admissible eight-state initial condition required")
    if not np.allclose([sum(state[:6]), sum(state[6:])], 1., rtol=0, atol=1e-9):
        raise ValueError("Initial population balances must equal one")
    annual, boundaries, output_times, output_states = [], [state.copy()], [], []
    annual_curves = []
    minimum_state, minimum_accumulator, balance_error, max_quadrature_error = float(state.min()), 0., 0., 0.
    rhs_calls = 0
    for index, year in enumerate(years):
        start, end = float(year-2016), float(year-2015)
        def augmented(t, z):
            nonlocal rhs_calls
            rhs_calls += 1
            if budget is not None and rhs_calls % 64 == 0:
                budget.check()
            p = segment_parameter_at(t, theta, phase_inputs, c, year_index=index)
            return np.r_[derivatives(z[:8], p, demography_mode=MODE), incidence_flows(z[:8], p)]
        sol = solve_ivp(augmented, (start, end), np.r_[state, np.zeros(4)],
                        method="LSODA", rtol=rtol, atol=atol, max_step=.2,
                        dense_output=bool(dense or check_quadrature))
        if not sol.success or sol.t[-1] != end:
            raise RuntimeError("LSODA failed or returned an incomplete annual interval: "+sol.message)
        sampled = sol.y.T
        if not np.all(np.isfinite(sampled)):
            raise RuntimeError("Nonfinite LSODA states/accumulators")
        minimum_state = min(minimum_state, float(sampled[:, :8].min()))
        minimum_accumulator = min(minimum_accumulator, float(sampled[:, 8:].min()))
        totals = np.column_stack([sampled[:, :6].sum(axis=1), sampled[:, 6:8].sum(axis=1)])
        balance_error = max(balance_error, float(np.max(np.abs(totals-1))))
        if minimum_state < -20*atol or minimum_accumulator < -20*atol or balance_error > 1e-9:
            raise RuntimeError("Population conservation or nonnegativity verification failed")
        annual.append(sol.y[8:, -1].copy())
        state = sol.y[:8, -1].copy()
        boundaries.append(state.copy())
        if dense:
            times = np.linspace(start, end, 101)
            dense_points = sol.sol(times).T
            # The dense interpolant can differ by roundoff at known endpoints.
            # Export the actual augmented initial/final values for accumulators.
            dense_points[0, 8:] = 0.
            dense_points[-1, 8:] = sol.y[8:, -1]
            points = dense_points[:, :8]
            for ti, row in zip(times, dense_points):
                annual_curves.append([int(year), float((ti-start)*12), *map(float, row[8:]*phase_inputs.observations.denominators[index])])
            if not np.all(np.isfinite(points)) or points.min() < -20*atol:
                raise RuntimeError("Dense trajectory verification failed")
            offset = 0 if not output_times else 1
            output_times.extend(times[offset:])
            output_states.extend(points[offset:])
        if check_quadrature:
            for indicator in range(4):
                def flow(t):
                    if budget is not None:
                        budget.check()
                    return incidence_flows(sol.sol(t)[:8], segment_parameter_at(t, theta, phase_inputs, c, index))[indicator]
                integral, _ = quad(flow, start, end, epsabs=1e-12, epsrel=1e-8, limit=100)
                max_quadrature_error = max(max_quadrature_error, abs(integral-annual[-1][indicator]))
        if budget is not None:
            budget.check()
    annual = np.asarray(annual)
    return {"annual_normalized": annual,
            "counts": annual*phase_inputs.observations.denominators[:, None],
            "final_state": state, "boundary_states": np.asarray(boundaries),
            "times": np.asarray(output_times), "states": np.asarray(output_states),
            "annual_curves": annual_curves,
            "checks": {"finite": True, "nonnegative_within_tolerance": True,
                       "min_state": minimum_state, "min_accumulator": minimum_accumulator,
                       "max_balance_error": balance_error, "negative_tolerance": 20*atol,
                       "max_quadrature_error_normalized": max_quadrature_error,
                       "rtol": rtol, "atol": atol, "rhs_calls": rhs_calls,
                       "method": "LSODA", "demography_mode": MODE,
                       "start_year": int(years[0]), "end_year_exclusive": int(years[-1])+1}}


def _simulate_raw(theta, inputs, *, rtol=1e-9, atol=1e-12, dense=False,
             check_quadrature=False, budget=None):
    # Reserve once outside this function: one counted integration is the full eight years.
    c = inputs.conditioning
    first = simulate_segment(theta, inputs.segments[0], c, rtol=rtol, atol=atol,
                        dense=dense, check_quadrature=check_quadrature, budget=budget)
    second = simulate_segment(theta, inputs.segments[1], c, initial=first['final_state'],
                         rtol=rtol, atol=atol, dense=dense,
                         check_quadrature=check_quadrature, budget=budget)
    checks = dict(first['checks'])
    for key in ('max_balance_error', 'max_quadrature_error_normalized'):
        checks[key] = max(p['checks'][key] for p in (first, second))
    for key in ('min_state', 'min_accumulator'):
        checks[key] = min(p['checks'][key] for p in (first, second))
    checks.update(rhs_calls=sum(p['checks']['rhs_calls'] for p in (first, second)),
                  complete_annual_intervals=8, end_year_exclusive=2024,
                  state_continuity_2022_error=float(np.max(np.abs(first['final_state']-second['boundary_states'][0]))))
    return dict(counts=np.vstack([first['counts'], second['counts']]),
                annual_normalized=np.vstack([first['annual_normalized'], second['annual_normalized']]),
                boundary_states=np.vstack([first['boundary_states'], second['boundary_states'][1:]]),
                times=np.r_[first['times'], second['times'][1:]],
                states=np.vstack([first['states'], second['states'][1:]]) if dense else np.empty((0, 8)),
                annual_curves=first['annual_curves']+second['annual_curves'], checks=checks)


class Evaluator:
    def __init__(self, inputs, arm, budget=None, scenario="E1"):
        self.scenario = scenario
        weights(inputs.observations, arm)
        self.inputs, self.arm, self.conditioning = inputs, arm, inputs.conditioning
        self.budget = budget or m1.Budget(max_simulations=7800, seconds=1560.)
        self.cache, self.log = {}, []
        self.start_limit = np.inf
        self.failed_simulations = self.rhs_calls = self.completed_annual_intervals = 0
        self.cache_hits = 0

    def physical(self, theta):
        theta = validate_theta(theta, self.conditioning)
        check_scenario(theta, self.scenario)
        key = tuple(theta)
        if key in self.cache:
            self.cache_hits += 1
            return self.cache[key]
        if self.budget.simulations >= self.start_limit:
            raise m1.BudgetExhausted('Per-start full-trajectory integration limit')
        self.budget.reserve()
        try:
            outcome = simulate(theta, self.inputs, budget=self.budget)
        except (RuntimeError, ValueError, FloatingPointError, OverflowError):
            self.failed_simulations += 1
            raise
        self.rhs_calls += outcome['checks']['rhs_calls']
        self.completed_annual_intervals += 8
        residual = residual_from_counts(outcome['counts'], self.inputs.observations, self.arm)
        item = dict(theta=theta.copy(), residual=residual, J=float(residual@residual), result=outcome)
        self.cache[key] = item
        self.log.append(dict(evaluation=self.budget.simulations, theta=theta.tolist(), J_bal=item['J']))
        return item


def optimize_block(evaluator, theta, indices, label, max_nfev):
    indices = np.asarray(indices, int)
    z = encode(theta, evaluator.conditioning)
    lower, upper = coordinate_bounds(evaluator.conditioning, evaluator.scenario)
    before, started = evaluator.budget.simulations, time.perf_counter()
    best, result, error = None, None, None

    def assemble(part):
        full = z.copy()
        full[indices] = part
        return decode(full, evaluator.conditioning)

    def residual(part):
        nonlocal best
        item = evaluator.physical(assemble(part))
        if best is None or item['J'] < best['J']:
            best = item
        return item['residual']

    def jacobian(part):
        center = residual(part)
        matrix = np.empty((len(center), len(indices)))
        for col, j in enumerate(indices):
            h = 2e-5*max(abs(part[col]), COORDINATE_SCALES[j])
            if part[col]+h > upper[j]:
                h = -h
            other = part.copy()
            other[col] += h
            matrix[:, col] = (residual(other)-center)/h
        return matrix

    try:
        result = least_squares(residual, z[indices], jac=jacobian, method='trf',
                               bounds=(lower[indices], upper[indices]),
                               x_scale=COORDINATE_SCALES[indices], loss='linear',
                               ftol=1e-7, xtol=1e-7, gtol=1e-6, max_nfev=max_nfev)
        item = evaluator.physical(assemble(result.x))
    except (RuntimeError, ValueError, FloatingPointError, OverflowError) as exc:
        error, item = exc, best
    record = dict(label=label, indices=indices.tolist(), theta_initial=theta.tolist(),
                  theta=item['theta'].tolist() if item else None, J=item['J'] if item else None,
                  success=bool(result is not None and result.success and error is None),
                  status=int(result.status) if result is not None else 0 if isinstance(error, m1.BudgetExhausted) else -2,
                  message=str(error) if error is not None else str(result.message),
                  nfev=int(result.nfev) if result is not None else None,
                  njev=int(result.njev) if result is not None else None,
                  optimality=float(result.optimality) if result is not None else None,
                  active_mask=result.active_mask.tolist() if result is not None else None,
                  actual_simulations=evaluator.budget.simulations-before,
                  elapsed_seconds=time.perf_counter()-started,
                  budget_exhausted=isinstance(error, m1.BudgetExhausted) or bool(result is not None and result.status == 0),
                  numerical_failure=error is not None and not isinstance(error, m1.BudgetExhausted))
    return record, item


def focal_identifiability(theta, inputs, arm, budget, scenario="E1"):
    budget.reserve()
    center = simulate(theta, inputs, budget=budget)['counts']
    residuals = {a: residual_from_counts(center, inputs.observations, a) for a in ARMS}
    matrices = {a: np.empty((31, 12)) for a in ARMS}
    steps = []
    for j in range(12):
        h = 1e-3*max(abs(theta[j]), PHYSICAL_SCALES[j])
        if j < 3 and sum(theta[:3])+h > 1-inputs.conditioning.vf0-inputs.conditioning.cf0:
            h = -min(h, theta[j]/2)
        if j == 0 and scenario == "E2" and theta[0]+h > .028:
            h = -min(h, theta[0]-.021)
        if h == 0:
            return dict(status='Unresolved probe at simplex boundary', parameter_names=list(NAMES))
        other = theta.copy()
        other[j] += h
        check_scenario(other, scenario)
        budget.reserve()
        counts = simulate(other, inputs, budget=budget)['counts']
        for a in ARMS:
            matrices[a][:, j] = (residual_from_counts(counts, inputs.observations, a)-residuals[a])/h
        steps.append(float(h))
    scales = np.maximum(np.abs(theta), PHYSICAL_SCALES)
    result = dict(status='completed', parameter_names=list(NAMES), steps=steps,
                  physical_scales=scales.tolist(), interpretation='Local finite differences only; no intervals or structural identification',
                  broad_sensitivity=False, profiles=False, scheme='physical forward/backward; 0.001*max(abs(theta),scale)')
    for a in ARMS:
        scaled = matrices[a]*scales
        _, singular, vh = np.linalg.svd(scaled, full_matrices=False)
        norms = np.linalg.norm(scaled, axis=0)
        product = np.outer(norms, norms)
        cosine = np.divide(scaled.T@scaled, product, out=np.zeros((12, 12)), where=product > 0)
        result[a] = dict(singular_values=singular.tolist(), rank_machine=int(np.linalg.matrix_rank(scaled)),
                         condition=float(singular[0]/singular[-1]) if singular[-1] > 0 else None,
                         column_cosines=cosine.tolist(), weakest_direction=vh[-1].tolist(),
                         jacobian_physical=matrices[a].tolist())
    result['primary_arm'] = arm
    return result


def _save_outcome(output, theta, inputs, result, arm):
    obs = inputs.observations
    w = weights(obs, arm)
    W = (w[:, None]*obs.mask).sum(axis=0)
    rows, contributions = [], []
    for i, year in enumerate(obs.years):
        for j, name in enumerate(INDICATORS):
            observed = float(obs.counts[i, j]) if obs.mask[i, j] else None
            predicted = float(result['counts'][i, j])
            error = predicted-observed if observed is not None else None
            rows.append([int(year), 'descriptive_fit', name, observed, predicted, error,
                         abs(error) if error is not None else None,
                         100*error/observed if error is not None else None, float(w[i])])
            if observed is not None:
                e2 = (error/obs.scales[j])**2
                contributions.append([int(year), name, float(w[i]*e2/W[j]), float(w[i]*e2/obs.sample_counts[j])])
    write_csv(output/'annual_predictions_2016_2023.csv',
              ['year', 'phase', 'indicator', 'observed', 'predicted', 'signed_error', 'absolute_error', 'percent_error', 'scientific_weight'], rows)
    write_csv(output/'objective_contributions.csv', ['year', 'indicator', 'J_bal_contribution', 'J_raw_contribution'], contributions)
    write_csv(output/'trajectories.csv', ['t', 'year', *COMPARTMENTS],
              [[float(t), float(t+2016), *map(float, x)] for t, x in zip(result['times'], result['states'])])
    write_csv(output/'annual_accumulation_curves.csv', ['year', 'month', *INDICATORS], result['annual_curves'])
    write_json(output/'boundary_states.json', dict(years=list(range(2016, 2025)), states=result['boundary_states']))
    write_csv(output/'estimated_parameters.csv', ['parameter', 'estimate', 'units'],
              [[name, float(v), 'normalized persons' if j < 3 else 'dimensionless' if j in (5, 6, 7, 11) else 'year^-1']
               for j, (name, v) in enumerate(zip(NAMES, theta))])
    state = initial_state(theta, inputs.conditioning)
    write_csv(output/'initial_conditions.csv', ['compartment', 'initial', 'status'],
              [[n, float(state[j]), 'estimated' if j in (2, 3, 4) else 'balance' if j in (0, 6) else 'conditioned']
               for j, n in enumerate(COMPARTMENTS)])
    endpoint_errors = []
    for i, year in enumerate(obs.years):
        curve = np.asarray([r for r in result['annual_curves'] if r[0] == year])
        for j, name in enumerate(INDICATORS):
            error = float(abs(curve[-1, j+2]-result['counts'][i, j]))
            if curve[0, j+2] != 0 or error > 1e-8*max(1, result['counts'][i, j]) or np.any(np.diff(curve[:, j+2]) < -1e-7):
                raise RuntimeError('Annual accumulation check failed')
            endpoint_errors.append([int(year), name, float(curve[0, j+2]), float(curve[-1, j+2]), error, True])
    write_csv(output/'accumulation_endpoint_checks.csv', ['year', 'indicator', 'start', 'endpoint', 'absolute_difference', 'passed'], endpoint_errors)




if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--output',required=True)
    parser.add_argument('--prepare-only',action='store_true');args=parser.parse_args()
    if args.prepare_only:prepare_directory(args.output)
    else:run(args.output)


