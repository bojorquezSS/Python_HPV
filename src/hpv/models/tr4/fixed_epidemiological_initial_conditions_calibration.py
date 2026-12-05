"""Six-rate M1 fit with centrally constructed fixed epidemiological CI."""
from hpv.utils.result_paths import resolve_result_path
from dataclasses import asdict, dataclass, replace
from datetime import datetime, timezone
from pathlib import Path
import argparse
import hashlib
import inspect
import json
import platform
import shutil
import time

import numpy as np
import scipy
from scipy.optimize import least_squares

from hpv.parameters import initial_conditions as central_ci
from . import temporal_weighted_calibration as w
from . import zero_initial_vaccination_calibration as zero
from . import time_varying_beta_calibration as m1

ROOT=w.ROOT
NAMES=('beta_f1','beta_m1','a2','PL','PH','PrC')
INDICATORS=w.INDICATORS
REFERENCE_A=zero.REFERENCE
REFERENCE_B=resolve_result_path(ROOT/'results/tr4_zero_initial_vaccination/run_20261110_72e9b4a6/M1_Vf0_zero', prefer_existing=True)
PROTOCOL=ROOT/'docs/tr4_fixed_epidemiological_initial_conditions_protocol.md'
REPORT=ROOT/'docs/tr4_fixed_epidemiological_initial_conditions_results.md'
BUDGET=dict(starts=6,block_nfev=[15,80],CI_block='absent; all eight states fixed',
    simulations_per_start=1000,max_simulations=6000,max_seconds=1200.,
    diagnostic_max_simulations=120,diagnostic_max_seconds=60.)
RATE_SCALES=m1.RATE_SCALES.copy()
COORDINATE_SCALES=m1.COORDINATE_SCALES[3:].copy()
PHYSICAL_SCALES=m1.PHYSICAL_SCALES[3:].copy()
write_json,write_csv,load,sha=w.write_json,w.write_csv,zero.load,zero.sha


from hpv.calibrations.tr4.shared._contracts_fixed import Inputs as Inputs


from hpv.calibrations.tr4.shared._inputs_fixed import prepare_inputs as prepare_inputs


def validate(theta):
    theta=np.asarray(theta,float)
    if theta.shape!=(6,) or not np.isfinite(theta).all() or np.any(theta<0):
        raise ValueError('Exactly six finite nonnegative rates/factor required')
    return theta


def expand(theta,inputs):
    return np.r_[inputs.fixed,validate(theta)]


def encode(theta):
    return np.log1p(validate(theta)/RATE_SCALES)


def decode(coordinates):
    coordinates=np.asarray(coordinates,float)
    if coordinates.shape!=(6,) or not np.isfinite(coordinates).all() or np.any(coordinates<0):
        raise ValueError('Six nonnegative finite encoded coordinates required')
    with np.errstate(over='raise',invalid='raise'):
        return validate(RATE_SCALES*np.expm1(coordinates))


def simulate(theta,inputs,**kwargs):
    full=expand(theta,inputs)
    np.testing.assert_array_equal(m1.initial_state(full,inputs.conditioning),inputs.initial)
    result=w.simulate(full,inputs.base,**kwargs)
    np.testing.assert_array_equal(result['boundary_states'][0],inputs.initial)
    if kwargs.get('dense'):
        np.testing.assert_allclose(result['states'][0],inputs.initial,rtol=0,atol=1e-14)
        # Export the exact prescribed point, preserving every later saved state.
        result['states'][0]=inputs.initial
    return result


def initializations():
    a,b=load(REFERENCE_A/'selected_solution.json'),load(REFERENCE_B/'selected_solution.json')
    common=load(zero.REFERENCE_ROOT/'common_configuration.json')['seeds']
    rates=[('reference_A_rates',np.array([a['theta'][n] for n in NAMES])),
           ('reference_B_rates',np.array([b['theta'][n] for n in NAMES]))]
    for r in common[2:]:
        label='numeric_rates_reference' if r['label']=='bibliographic_CI_numeric_rates' else r['label']
        rates.append((label,np.array(r['theta'][3:],float)))
    assert len(rates)==6
    for _,v in rates: validate(v)
    return rates


class Evaluator:
    def __init__(self,inputs,budget):
        self.inputs,self.budget=inputs,budget
        self.cache,self.log={},[]
        self.start_limit=np.inf
        self.failed=0
        self.initial_checks=0
        self.cache_hits=0

    def physical(self,theta):
        theta=validate(theta)
        key=tuple(theta)
        if key in self.cache:
            self.cache_hits+=1
            return self.cache[key]
        if self.budget.simulations>=self.start_limit:
            raise m1.BudgetExhausted('Per-start integration limit')
        self.budget.reserve()
        try:
            result=simulate(theta,self.inputs,budget=self.budget)
        except (RuntimeError,ValueError,FloatingPointError,OverflowError):
            self.failed+=1
            raise
        self.initial_checks+=1
        residual=w.residual_from_counts(result['counts'],self.inputs.observations,'B_temporal')
        item=dict(theta=theta.copy(),result=result,residual=residual,J=float(residual@residual))
        self.cache[key]=item
        self.log.append(dict(integration=self.budget.simulations,theta=theta,J_bal=item['J'],fixed_initial_verified=True))
        return item


def optimize_block(evaluator,theta,label,max_nfev):
    coordinates=encode(theta)
    before,started=evaluator.budget.simulations,time.perf_counter()
    best=result=error=None
    def residual(point):
        nonlocal best
        item=evaluator.physical(decode(point))
        if best is None or item['J']<best['J']: best=item
        return item['residual']
    def jacobian(point):
        center=residual(point)
        matrix=np.empty((31,6))
        for j in range(6):
            h=2e-5*max(abs(point[j]),COORDINATE_SCALES[j])
            other=point.copy();other[j]+=h
            matrix[:,j]=(residual(other)-center)/h
        return matrix
    try:
        result=least_squares(residual,coordinates,jac=jacobian,method='trf',bounds=(np.zeros(6),np.full(6,np.inf)),
            x_scale=COORDINATE_SCALES,loss='linear',ftol=1e-7,xtol=1e-7,gtol=1e-6,max_nfev=max_nfev)
        item=evaluator.physical(decode(result.x))
    except (RuntimeError,ValueError,FloatingPointError,OverflowError) as exc:
        error,item=exc,best
    record=dict(label=label,theta_initial=theta,theta=item['theta'] if item else None,J_bal=item['J'] if item else None,
        success=bool(result is not None and result.success and error is None),
        status=int(result.status) if result is not None else 0 if isinstance(error,m1.BudgetExhausted) else -2,
        message=str(error) if error is not None else str(result.message),nfev=int(result.nfev) if result is not None else None,
        njev=int(result.njev) if result is not None else None,optimality=float(result.optimality) if result is not None else None,
        active_mask=result.active_mask.tolist() if result is not None else None,
        actual_simulations=evaluator.budget.simulations-before,elapsed_seconds=time.perf_counter()-started,
        budget_exhausted=isinstance(error,m1.BudgetExhausted) or bool(result is not None and result.status==0),
        numerical_failure=error is not None and not isinstance(error,m1.BudgetExhausted))
    return record,item


def local_identifiability(theta,inputs,budget):
    budget.reserve();center=simulate(theta,inputs,budget=budget)
    residual=w.residual_from_counts(center['counts'],inputs.observations,'B_temporal')
    matrix=np.empty((31,6));steps=[]
    for j in range(6):
        step=1e-3*max(abs(theta[j]),PHYSICAL_SCALES[j]);other=theta.copy();other[j]+=step
        budget.reserve();counts=simulate(other,inputs,budget=budget)['counts']
        matrix[:,j]=(w.residual_from_counts(counts,inputs.observations,'B_temporal')-residual)/step
        steps.append(step)
    scales=np.maximum(abs(theta),PHYSICAL_SCALES);scaled=matrix*scales
    _,singular,vh=np.linalg.svd(scaled,full_matrices=False)
    norm=np.linalg.norm(scaled,axis=0);den=np.outer(norm,norm)
    return dict(status='completed',parameter_names=NAMES,steps=steps,physical_scales=scales,jacobian_physical=matrix,
        rank_machine=int(np.linalg.matrix_rank(scaled)),singular_values=singular,
        condition=float(singular[0]/singular[-1]) if singular[-1]>0 else None,
        column_cosines=np.divide(scaled.T@scaled,den,out=np.zeros((6,6)),where=den>0),weakest_direction=vh[-1],
        interpretation='Local scaled finite differences only; not structural identification or confidence intervals',
        CI_perturbed=False,profiles=False,broad_sensitivity=False)


def save_outcome(output,theta,inputs,result):
    obs=inputs.observations;weights=w.weights(obs,'B_temporal');W=(weights[:,None]*obs.mask).sum(axis=0)
    predictions,contributions,endpoints=[],[],[]
    for i,y in enumerate(obs.years):
        curve=np.array([r for r in result['annual_curves'] if r[0]==y])
        for j,name in enumerate(INDICATORS):
            observed=float(obs.counts[i,j]) if obs.mask[i,j] else None
            predicted=float(result['counts'][i,j]);error=predicted-observed if observed is not None else None
            predictions.append([int(y),'descriptive_fit',name,observed,predicted,error,abs(error) if error is not None else None,
                100*error/observed if observed is not None else None,float(weights[i])])
            if observed is not None:
                e2=(error/obs.scales[j])**2
                contributions.append([int(y),name,float(weights[i]*e2/W[j]),float(weights[i]*e2/obs.sample_counts[j])])
            delta=float(abs(curve[-1,j+2]-predicted))
            assert curve[0,j+2]==0 and delta<1e-8 and np.diff(curve[:,j+2]).min()>=-1e-7
            endpoints.append([int(y),name,delta])
    write_csv(output/'annual_predictions_2016_2023.csv',['year','phase','indicator','observed','predicted','signed_error','absolute_error','percent_error','scientific_weight'],predictions)
    write_csv(output/'objective_contributions.csv',['year','indicator','J_bal_contribution','J_raw_contribution'],contributions)
    write_csv(output/'trajectories.csv',['t','year',*w.COMPARTMENTS],[[float(t),2016+float(t),*x] for t,x in zip(result['times'],result['states'])])
    write_csv(output/'annual_accumulation_curves.csv',['year','month',*INDICATORS],result['annual_curves'])
    write_json(output/'boundary_states.json',dict(years=list(range(2016,2025)),states=result['boundary_states']))
    write_csv(output/'estimated_parameters.csv',['parameter','estimate','units'],[[n,float(v),'dimensionless' if j==2 else 'year^-1'] for j,(n,v) in enumerate(zip(NAMES,theta))])
    write_csv(output/'initial_conditions.csv',['compartment','initial','status'],[[n,float(v),'fixed_balance' if n in ('Sf','Sm') else 'fixed_zero_vaccination' if n=='Vf' else 'fixed_epidemiological'] for n,v in zip(w.COMPARTMENTS,inputs.initial)])
    write_csv(output/'accumulation_endpoint_checks.csv',['year','indicator','absolute_error_cases'],endpoints)














# BEGIN SHARED COMPATIBILITY
from hpv.calibrations.tr4.shared._compat import bind_legacy as _bind_shared_legacy
_bind_shared_legacy(__name__, {'Inputs': ['hpv.calibrations.tr4.shared._contracts_fixed', 'Inputs'], 'prepare_inputs': ['hpv.calibrations.tr4.shared._inputs_fixed', 'prepare_inputs'], 'sha': ['hpv.calibrations.tr4.shared._inputs_fixed', 'sha']})
# END SHARED COMPATIBILITY


# BEGIN HISTORICAL ORCHESTRATION COMPATIBILITY
from hpv.calibrations.tr4.shared._compat import bind_legacy as _bind_historical_legacy
_bind_historical_legacy(__name__, {'snapshot': ('hpv.experiments.tr4.historical.fixed_epidemiological_initial_conditions_calibration', 'snapshot'), 'verify_preservation': ('hpv.experiments.tr4.historical.fixed_epidemiological_initial_conditions_calibration', 'verify_preservation'), 'prepare_directory': ('hpv.experiments.tr4.historical.fixed_epidemiological_initial_conditions_calibration', 'prepare_directory'), 'run': ('hpv.experiments.tr4.historical.fixed_epidemiological_initial_conditions_calibration', 'run')})
# END HISTORICAL ORCHESTRATION COMPATIBILITY

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--output',required=True);parser.add_argument('--prepare-only',action='store_true')
    args=parser.parse_args()
    if args.prepare_only: prepare_directory(args.output)
    else: run(args.output)
