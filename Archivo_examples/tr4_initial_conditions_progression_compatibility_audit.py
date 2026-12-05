"""Frozen-path compatibility audit. Scalar kernels only; no ODE solves or fitting."""
from hpv.utils.result_paths import resolve_result_path
from contextlib import ExitStack
from pathlib import Path
from unittest.mock import patch
import csv
import hashlib
import json
import uuid

import numpy as np
from scipy.integrate import quad, simpson
import scipy.integrate
import scipy.optimize

ROOT=Path(__file__).resolve().parents[1]
RUN=resolve_result_path(ROOT/'results/tr4_zero_initial_vaccination/run_20261110_72e9b4a6', prefer_existing=True)
MODEL=RUN/'M1_Vf0_zero'
STATES=('Sf','Vf','If','L','H','Cf','Sm','Im')
INDICATORS=('HPV_f','LSIL','HSIL','CC')


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def load(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))


def read_csv(path):
    with Path(path).open(encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))


def write_csv(path,rows):
    with Path(path).open('x',encoding='utf-8',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]))
        writer.writeheader();writer.writerows(rows)


def write_json(path,data):
    with Path(path).open('x',encoding='utf-8') as f:
        json.dump(data,f,indent=2,ensure_ascii=False,allow_nan=False)


def kernel(u,p,total0,slope):
    """Integrated progression after a single entry at time u; scalar quadrature."""
    return p*quad(lambda t:np.exp(-total0*(t-u)-.5*slope*(t*t-u*u)),u,1.,
                  epsabs=1e-13,epsrel=1e-12)[0]


def forbidden(*args,**kwargs):
    raise AssertionError('ODE integration, optimization and root finding are forbidden')


def main():
    historical=load(RUN/'preservation_before.json')
    for p in RUN.rglob('*'):
        if p.is_file():
            historical[p.relative_to(ROOT).as_posix()]=sha(p)
    assert all((ROOT/p).is_file() and sha(ROOT/p)==h for p,h in historical.items())
    out=resolve_result_path(ROOT/'results/tr4_initial_conditions_progression_compatibility'/('audit_20261110_'+uuid.uuid4().hex[:8]), prefer_existing=True)
    out.mkdir(parents=True,exist_ok=False)
    selection=load(MODEL/'selected_solution.json')
    theta=selection['theta']
    c=load(RUN/'common_configuration.json')['conditioning']
    ci={r['compartment']:float(r['initial']) for r in read_csv(MODEL/'initial_conditions.csv')}
    assert ci['Vf']==0 and c['vf0']==0
    trajectories=read_csv(MODEL/'trajectories.csv')
    t=np.array([float(r['t']) for r in trajectories])
    x=np.array([[float(r[k]) for k in STATES] for r in trajectories])
    annual=read_csv(MODEL/'annual_predictions_2016_2023.csv')
    prediction={(int(r['year']),r['indicator']):float(r['predicted']) for r in annual}
    observations={(int(r['year']),r['indicator']):(float(r['observed']) if r['observed'] else None) for r in annual}
    den={int(r['year']):float(r['denominator']) for r in read_csv(RUN/'observations_all_fit.csv')}
    nodes={int(r['year']):{k:float(v) for k,v in r.items()} for r in read_csv(RUN/'external_input_nodes.csv')}
    decomposed,risks,initial_flows=[],[],[]
    kernel_summary={}
    with ExitStack() as stack:
        for module,names in ((scipy.integrate,('solve_ivp','odeint')),
                             (scipy.optimize,('least_squares','minimize','root','root_scalar'))):
            for name in names:
                stack.enter_context(patch.object(module,name,forbidden))
        for iy,y in enumerate(range(2016,2024)):
            index=np.flatnonzero((t>=iy-1e-12)&(t<=iy+1+1e-12))
            assert len(index)==101
            u=t[index]-iy;state=x[index]
            df0=nodes[y]['df']
            slope=0. if y in (2021,2023) else nodes[y+1]['df']-df0
            bf=theta['beta_f1']*(1 if y<2019 else theta['a2'])
            lf=bf*state[:,7]/state[:,6:].sum(axis=1)
            qf=lf*(state[:,0]+(1-c['eV'])*state[:,1])
            regression=c['r_I']*state[:,3]
            qh=theta['PH']*state[:,3]
            for name,progression,competitor in (('If',theta['PL'],c['gamma_f']),('L',theta['PH'],c['r_I']),('H',theta['PrC'],c['r_L'])):
                total=progression+competitor+df0
                fp=kernel(0.,progression,total,slope)
                survival=np.exp(-total-.5*slope)
                integral=fp/progression
                fd=quad(lambda v:(df0+slope*v)*np.exp(-total*v-.5*slope*v*v),0,1,epsabs=1e-13)[0]
                assert abs(fp+competitor*integral+fd+survival-1)<1e-12
                risks.append(dict(year=y,state=name,progression_rate=progression,
                    competing_rate=competitor,df0=df0,df_slope=slope,first_progression_probability=fp,
                    recovery_or_regression_probability=competitor*integral,demographic_exit_probability=fd,
                    no_exit_probability=survival,local_mean_first_exit_years=1/total))
                kernel_summary[y,name]=(fp,survival)
                if name=='L':
                    continue
                k=np.array([kernel(float(v),progression,total,slope) for v in u])
                stock0=ci[name] if y==2016 else state[0,2 if name=='If' else 4]
                direct=stock0*k[0]*den[y]
                if name=='If':
                    from_acquisition=simpson(k*qf,x=u)*den[y]
                    from_regression=simpson(k*regression,x=u)*den[y]
                    coarse_acquisition=simpson((k*qf)[::2],x=u[::2])*den[y]
                    coarse_regression=simpson((k*regression)[::2],x=u[::2])*den[y]
                    total_cases=direct+from_acquisition+from_regression
                    coarse_cases=direct+coarse_acquisition+coarse_regression
                    endpoint=prediction[y,'LSIL']
                    observed=observations[y,'LSIL']
                    source_inflow=qf+regression
                    indicator='LSIL'
                    state_column=2
                else:
                    from_acquisition=0.
                    from_regression=simpson(k*qh,x=u)*den[y]
                    coarse_cases=direct+simpson((k*qh)[::2],x=u[::2])*den[y]
                    total_cases=direct+from_regression
                    endpoint=prediction[y,'CC']
                    observed=observations[y,'CC']
                    source_inflow=qh
                    indicator='CC'
                    state_column=4
                endpoint_from_variation=(stock0*np.exp(-total-.5*slope)+simpson(
                    source_inflow*np.exp(-total*(1-u)-.5*slope*(1-u*u)),x=u))
                actual_mean=endpoint/(den[y]*progression)
                decomposed.append(dict(year=y,indicator=indicator,initial_state=stock0,
                    initial_equivalent_persons=stock0*den[y],initial_first_progression_probability=k[0],
                    cases_direct_initial_stock=direct,cases_from_new_acquisition=from_acquisition,
                    cases_from_regression_if_LSIL_or_PH_L_if_CC=from_regression,
                    decomposition_total_cases=total_cases,archived_prediction=endpoint,observed=observed,
                    difference_from_archived_cases=total_cases-endpoint,
                    grid_101_vs_51_difference_cases=total_cases-coarse_cases,
                    endpoint_state_difference=endpoint_from_variation-state[-1,state_column],
                    annual_mean_state_from_archived_cases=actual_mean,
                    annual_mean_state_from_saved_grid=simpson(state[:,state_column],x=u)))
            if y==2016:
                z=ci
                l0=theta['beta_f1']*z['Im']/(z['Sm']+z['Im'])
                flows={'new_HPV':l0*(z['Sf']+(1-c['eV'])*z['Vf']),
                    'If_to_L':theta['PL']*z['If'],'L_to_H':theta['PH']*z['L'],
                    'H_to_CC':theta['PrC']*z['H'],'L_to_If':c['r_I']*z['L'],
                    'H_to_L':c['r_L']*z['H'],'If_recovery':c['gamma_f']*z['If'],
                    'vaccination':nodes[y]['k_effective']*z['Sf'],'CC_mortality':nodes[y]['d']*z['Cf'],
                    'If_demographic_exit':nodes[y]['df']*z['If'],
                    'L_demographic_exit':nodes[y]['df']*z['L'],'H_demographic_exit':nodes[y]['df']*z['H']}
                flows['If_derivative']=flows['new_HPV']+flows['L_to_If']-flows['If_to_L']-flows['If_recovery']-flows['If_demographic_exit']
                flows['L_derivative']=flows['If_to_L']+flows['H_to_L']-flows['L_to_If']-flows['L_to_H']-flows['L_demographic_exit']
                flows['H_derivative']=flows['L_to_H']-flows['H_to_L']-flows['H_to_CC']-flows['H_demographic_exit']
                flows['Cf_derivative']=flows['H_to_CC']-flows['CC_mortality']
                initial_flows=[dict(flow=name,normalized_fraction_per_year=value,
                    instantaneous_equivalent_PobF_persons_per_year=value*den[y]) for name,value in flows.items()]
    fi=kernel_summary[2016,'If'][0]
    fl=kernel_summary[2016,'L'][0]
    fh17=kernel_summary[2017,'H'][0]
    sh16=kernel_summary[2016,'H'][1]
    upper_i=observations[2016,'LSIL']/den[2016]/fi
    upper_l=observations[2016,'HSIL']/den[2016]/fl
    upper_h=observations[2017,'CC']/den[2017]/(sh16*fh17)
    B0=ci['If']+ci['L']+ci['H']
    bounds=dict(reference_prevalence=.024,reference_interpretation_not_selected=True,
        Bf0_archived=B0,reference_to_Bf0_ratio=.024/B0,
        initial_If_0024_LSIL_direct_lower_bound_cases=.024*den[2016]*fi,
        initial_If_0024_min_prediction_to_observed_ratio=.024/upper_i,
        allowed_first_progression_for_If_0024_without_exceeding_LSIL2016=observations[2016,'LSIL']/(den[2016]*.024),
        necessary_If0_upper_for_exact_LSIL2016=upper_i,
        necessary_L0_upper_for_exact_HSIL2016=upper_l,
        H_survival_no_exit_2016=sh16,H_progression_first_exit_2017=fh17,
        necessary_H0_upper_for_exact_CC2017=upper_h,
        necessary_Bf0_upper_from_three_observation_ceilings=upper_i+upper_l+upper_h,
        aggregate_0024_minimum_max_prediction_to_observation_ratio=.024/(upper_i+upper_l+upper_h),
        scope='Necessary bounds with fitted 2016/2017 progression/recovery/regression/demography and current count operator. No new bounds imposed; no claims about all alternative fits.')
    max_decomp=max(abs(r['difference_from_archived_cases']) for r in decomposed)
    max_endpoint=max(abs(r['endpoint_state_difference']) for r in decomposed)
    assert max_decomp<.05 and max_endpoint<1e-8,(max_decomp,max_endpoint)
    assert observations[2016,'CC'] is None
    for p,h in historical.items():
        assert sha(ROOT/p)==h,p
    write_csv(out/'initial_flows_2016.csv',initial_flows)
    write_csv(out/'annual_source_decomposition.csv',decomposed)
    write_csv(out/'competing_risks.csv',risks)
    write_csv(out/'initial_conditions.csv',[dict(compartment=k,fraction=v,per_100000_same_sex=v*1e5,
        equivalent_PobF2016=v*den[2016] if k in STATES[:6] else None) for k,v in ci.items()])
    write_json(out/'conditional_bounds.json',bounds)
    write_json(out/'source_sha256.json',historical)
    write_json(out/'checks.json',dict(historical_files_unchanged=len(historical),new_ODE_integrations=0,
        new_optimizations=0,parameter_sweeps=0,root_finding=0,figures_generated=0,
        prohibited_solver_guards_enabled=True,max_decomposition_difference_cases=max_decomp,
        max_state_variation_formula_difference=max_endpoint,CC2016_observation_absent=True,
        scalar_quadrature_only=True,source_script_sha256=sha(Path(__file__))))
    write_json(out/'provenance.json',dict(reference=str(RUN.relative_to(ROOT)),conditioning=c,theta=theta,
        design='Read-only compatibility audit of 2016-2023 frozen path; no alternative simulations',
        coarse_check='Composite Simpson on 101 vs 51 saved time nodes; not an independent ODE accuracy estimate',
        path_decomposition='Duhamel formula with scalar first-progression kernels; sources remain conditioned on the same coupled path'))
    print(json.dumps(dict(output=str(out),bounds=bounds,flows=initial_flows,
        decomposition_2016=[r for r in decomposed if r['year']==2016],
        max_decomposition_difference_cases=max_decomp,max_state_variation_difference=max_endpoint),indent=2,ensure_ascii=True))


if __name__=='__main__':
    main()
