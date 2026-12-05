"""Read-only diagnostics of frozen M1-B/M3 paths, 2016-2023; never solves ODEs."""
from hpv.utils.result_paths import resolve_result_path
from contextlib import ExitStack
from dataclasses import asdict
from pathlib import Path
from unittest.mock import patch
import csv
import hashlib
import json
import sys
import uuid

import numpy as np
from scipy.integrate import quad, simpson

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))
from hpv.models.tr4 import joint_temporal_calibration as m0
from hpv.models.tr4 import time_varying_beta_calibration as m1
from hpv.models.tr4 import temporal_weighted_calibration as weighted
from hpv.models.tr4 import time_varying_progression_calibration as m3
from hpv.models.tr4.equations import derivatives

REF = resolve_result_path(ROOT / 'results/tr4_temporal_weighted_calibration/run_20261109_76b69df2', prefer_existing=True)
HIST3 = resolve_result_path(ROOT / 'results/tr4_time_varying_progression/run_20261109_5a73c9e1', prefer_existing=True)
MODELS = {'M1-B': REF / 'B_temporal', 'M3': HIST3 / 'M3'}
COMPARTMENTS = ('Sf', 'Vf', 'If', 'L', 'H', 'Cf', 'Sm', 'Im')
INDICATORS = ('HPV_f', 'LSIL', 'HSIL', 'CC')


def read_csv(path):
    with path.open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def read_json(path):
    return json.loads(path.read_text(encoding='utf-8'))


def write_csv(path, rows):
    with path.open('x', encoding='utf-8', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def write_json(path, obj):
    with path.open('x', encoding='utf-8') as f:
        json.dump(obj, f, indent=2, ensure_ascii=False, allow_nan=False)


def snapshot():
    paths = []
    for directory in (ROOT/'src', REF, HIST3):
        paths.extend(p for p in directory.rglob('*') if p.is_file() and '__pycache__' not in p.parts)
    return {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}


def forbidden(*args, **kwargs):
    raise AssertionError('No ODE integration or optimization is allowed in this audit')


def main():
    before = snapshot()
    out = resolve_result_path(ROOT / 'results/tr4_epidemiological_plausibility' / ('audit_20261109_' + uuid.uuid4().hex[:8]), prefer_existing=True)
    out.mkdir(parents=True, exist_ok=False)
    tables = {name: [] for name in ('initial_conditions', 'parameters', 'forces', 'first_exit_probabilities',
                                     'compartments', 'annual_flows', 'vaccination_aggregation', 'initial_diagnostics')}
    summary = {}
    checks = {}
    with ExitStack() as stack:
        for module in (m0, m1, weighted, m3):
            for name in ('simulate', 'simulate_segment', 'solve_ivp', 'least_squares'):
                if hasattr(module, name):
                    stack.enter_context(patch.object(module, name, forbidden))
        inputs = weighted.prepare_inputs()
        obs = read_csv(REF/'observations_all_fit.csv')
        assert len(obs) == 32 and sum(row['included'] == 'True' for row in obs) == 31
        for row in obs:
            iy = int(row['year']) - 2016
            j = INDICATORS.index(row['indicator'])
            assert float(row['denominator']) == inputs.observations.denominators[iy]
            if row['included'] == 'True':
                assert float(row['observed']) == inputs.observations.counts[iy, j]
        assert asdict(inputs.conditioning) == read_json(REF/'common_configuration.json')['conditioning']
        nodes = read_csv(REF/'external_input_nodes.csv')
        for segment in inputs.segments:
            md = segment.metadata
            for i, year in enumerate(segment.observations.years):
                c, omega = md['coverage'][i], md['vaccination_weights'][i]
                k = md['vaccination_original_rates'][i]*omega
                tables['vaccination_aggregation'].append(dict(year=int(year), coverage=c, omega=omega, k_eff=k,
                    homogeneous_hazard_probability=-np.expm1(-k), cohort_once_probability=omega*c))
        for model, directory in MODELS.items():
            selected = read_json(directory/'selected_solution.json')
            names = m3.NAMES if model == 'M3' else m1.NAMES
            theta = np.array([selected['theta'][name] for name in names])
            provider = m3.parameter_at if model == 'M3' else weighted.parameter_at
            trajectory = read_csv(directory/'trajectories.csv')
            t = np.array([float(r['t']) for r in trajectory])
            states = np.array([[float(r[n]) for n in COMPARTMENTS] for r in trajectory])
            assert len(t) == 801 and t[0] == 0 and t[-1] == 8
            assert np.isfinite(states).all() and states.min() >= 0
            expected_initial = m3.initial_state(theta, inputs.conditioning) if model == 'M3' else m1.initial_state(theta, inputs.conditioning)
            assert np.max(np.abs(states[0]-expected_initial)) < 1e-14
            population = float(inputs.observations.denominators[0])
            for j, name in enumerate(COMPARTMENTS):
                tables['initial_conditions'].append(dict(model=model, compartment=name, fraction=states[0,j],
                    per_100000_same_sex=states[0,j]*1e5,
                    female_equivalent_PobF2016=states[0,j]*population if j < 6 else '',
                    status='estimated' if name in ('If','L','H') else 'balance' if name in ('Sf','Sm') else 'conditioned'))
                k = np.argmax(states[:,j])
                tables['compartments'].append(dict(model=model, compartment=name, initial=states[0,j],
                    minimum=states[:,j].min(), maximum=states[k,j], year_at_grid_maximum=2016+t[k],
                    closing_2023=states[-1,j], delta=states[-1,j]-states[0,j]))
            for year in (2016, 2019, 2023):
                p = provider(float(year-2016), theta, inputs, annual_year=year)
                tables['parameters'].append(dict(model=model, year=year, beta_f=p.beta_f, beta_m=p.beta_m,
                    PL=p.PL, PH=p.PH, PrC=p.PrC, a2=theta[5], b2=theta[9] if model=='M3' else 1., **asdict(inputs.conditioning)))
            predictions = read_csv(directory/'annual_predictions_2016_2023.csv')
            pred = {(int(r['year']),r['indicator']): float(r['predicted']) for r in predictions}
            curves = read_csv(directory/'annual_accumulation_curves.csv')
            endpoint_error = max(abs(float(r[j])-pred[int(r['year']),j]) for r in curves
                                 if abs(float(r['month'])-12) < 1e-10 for j in INDICATORS)
            max_flow_error = max_delta_error = max_rhs_balance = max_bf_identity = 0.
            all_lf, all_lm = [], []
            first_diagnostic = {}
            for iy, year in enumerate(range(2016, 2024)):
                index = np.flatnonzero((t >= iy-1e-12) & (t <= iy+1+1e-12))
                times, x = t[index], states[index]
                assert len(index) == 101
                ps = [provider(float(ti), theta, inputs, annual_year=year) for ti in times]
                p0, p1 = ps[0], ps[-1]
                for key, field in (('df','J_df'),('dm','J_dm'),('d','J_d'),('k_eff','k_f')):
                    node = nodes[iy]
                    # Archived column names are inspected rather than inferred from scientific notation.
                    candidates = [key, field, {'df':'J_df','dm':'J_dm','d':'J_d','k_eff':'k_effective'}[key]]
                    matching = next((name for name in candidates if name in node), None)
                    assert matching is not None, (key, list(node))
                    assert abs(float(node[matching])-getattr(p0,field)) < 1e-13
                lf = np.array([p.beta_f*z[7]/sum(z[6:]) for p,z in zip(ps,x)])
                lm = np.array([p.beta_m*sum(z[2:5])/sum(z[:6]) for p,z in zip(ps,x)])
                all_lf.extend(lf); all_lm.extend(lm)
                for name, values in (('lambda_f',lf),('lambda_f_vaccinated',lf*(1-inputs.conditioning.eV)),('lambda_m',lm)):
                    tables['forces'].append(dict(model=model, year=year, force=name, start=values[0],
                        minimum=values.min(), maximum=values.max(), annual_integral=simpson(values,x=times), end_left=values[-1]))
                rhs = np.array([derivatives(z,p,demography_mode=m3.MODE) for z,p in zip(x,ps)])
                q = np.array([m1.incidence_flows(z,p) for z,p in zip(x,ps)])
                qint = simpson(q,x=times,axis=0)
                annual_denominator = inputs.observations.denominators[iy]
                for j,name in enumerate(INDICATORS):
                    error = qint[j]*annual_denominator-pred[year,name]
                    max_flow_error = max(max_flow_error,abs(error))
                    tables['annual_flows'].append(dict(model=model,year=year,flow=name,
                        integral_fraction=qint[j], cases_from_saved_grid=qint[j]*annual_denominator,
                        archived_cases=pred[year,name], difference_cases=error))
                df = np.array([p.J_df for p in ps]); dm = np.array([p.J_dm for p in ps])
                d = np.array([p.J_d for p in ps]); k = np.array([p.k_f for p in ps])
                extra = {'male_infections':lm*x[:,6], 'female_recovery':inputs.conditioning.gamma_f*x[:,2],
                    'male_recovery':inputs.conditioning.gamma_m*x[:,7], 'L_to_If':inputs.conditioning.r_I*x[:,3],
                    'H_to_L':inputs.conditioning.r_L*x[:,4], 'vaccination':k*x[:,0], 'CC_deaths':d*x[:,5],
                    'female_non_CC_demographic_exit':df*x[:,:5].sum(axis=1), 'male_demographic_exit':dm*x[:,6:].sum(axis=1)}
                for name,values in extra.items():
                    tables['annual_flows'].append(dict(model=model,year=year,flow=name,
                        integral_fraction=simpson(values,x=times),cases_from_saved_grid='',archived_cases='',difference_cases=''))
                max_delta_error = max(max_delta_error,float(np.max(np.abs(simpson(rhs,x=times,axis=0)-(x[-1]-x[0])))))
                max_rhs_balance = max(max_rhs_balance,float(max(abs(rhs[:,:6].sum(axis=1)).max(),abs(rhs[:,6:].sum(axis=1)).max())))
                identity = q[:,0]-inputs.conditioning.gamma_f*x[:,2]-df*x[:,2:5].sum(axis=1)-q[:,3]
                max_bf_identity = max(max_bf_identity,float(abs(rhs[:,2:5].sum(axis=1)-identity).max()))
                slope = p1.J_df-p0.J_df
                for state,progression,competitor in (('If',p0.PL,p0.gamma_f),('L',p0.PH,p0.r_I),('H',p0.PrC,p0.r_L)):
                    total0 = progression+competitor+p0.J_df
                    survival = lambda u: np.exp(-total0*u-.5*slope*u*u)
                    integral = quad(survival,0,1,epsabs=1e-13,epsrel=1e-12)[0]
                    fp, fc = progression*integral, competitor*integral
                    fd = quad(lambda u:(p0.J_df+slope*u)*survival(u),0,1,epsabs=1e-13)[0]
                    stay = survival(1.)
                    assert abs(fp+fc+fd+stay-1) < 1e-12
                    tables['first_exit_probabilities'].append(dict(model=model,year=year,state=state,
                        progression_rate=progression,competing_recovery_or_regression=competitor,
                        df_start=p0.J_df,df_end_left=p1.J_df,local_mean_first_exit_years=1/total0,
                        probability_progression=fp,probability_recovery_or_regression=fc,
                        probability_demographic_exit=fd,probability_no_exit=stay))
                    if year == 2016 and state == 'If':
                        first_diagnostic['initial_cohort_progression_probability_2016'] = fp
                if year == 2016:
                    first_diagnostic.update(model=model,qf_initial=q[0,0],regression_L_initial=extra['L_to_If'][0],
                        If_derivative_initial=rhs[0,2],LSIL_2016=pred[2016,'LSIL'],
                        LSIL_2016_observed=float(inputs.observations.counts[0,1]),
                        female_infectious_initial=sum(x[0,2:5]), female_infectious_end=sum(states[-1,2:5]),
                        male_female_infectious_ratio_end=states[-1,7]/sum(states[-1,2:5]))
            first_diagnostic['LSIL_lower_bound_from_If_ref_0024'] = .024*population*first_diagnostic['initial_cohort_progression_probability_2016']
            tables['initial_diagnostics'].append(first_diagnostic)
            checks[model] = dict(minimum_saved_state=float(states.min()),
                max_population_balance_error=float(max(abs(states[:,:6].sum(axis=1)-1).max(),abs(states[:,6:].sum(axis=1)-1).max())),
                max_pointwise_rhs_balance_error=max_rhs_balance, max_infectious_reservoir_identity_error=max_bf_identity,
                saved_annual_endpoint_error_cases=endpoint_error, max_grid_quadrature_error_cases=max_flow_error,
                max_grid_integrated_stock_balance_error=max_delta_error,
                archived_precision=read_json(directory/'numerical_checks.json'))
            assert endpoint_error < 1e-8 and checks[model]['max_population_balance_error'] < 1e-12
            assert max_rhs_balance < 1e-13 and max_bf_identity < 1e-13
            assert max_flow_error < 1 and max_delta_error < 1e-7
            summary[model] = dict(selected=selected, initial_diagnostic=first_diagnostic,
                lambda_f_range=[min(all_lf),max(all_lf)],lambda_m_range=[min(all_lm),max(all_lm)],
                identifiability=read_json(directory/'identifiability.json'))
    after = snapshot()
    assert before == after, 'Historical sources/results changed during audit'
    for name,rows in tables.items():
        write_csv(out/(name+'.csv'),rows)
    write_json(out/'numerical_checks.json',dict(models=checks, forbidden_ODE_and_optimization_guards=True,
        new_ODE_integrations=0,new_optimizations=0,unchanged_historical_files=len(before), historical_hashes_unchanged=before==after))
    write_json(out/'source_sha256.json',before)
    write_json(out/'summary.json',summary)
    write_json(out/'provenance.json',dict(period='2016-2023 (end of 2023 is closing time t=8)',
        models={k:str(v.relative_to(ROOT)) for k,v in MODELS.items()}, conditioning=asdict(inputs.conditioning),
        method='Saved 801 state points; archived 808 accumulator points; existing parameter providers and RHS; Simpson on saved grid; scalar quadrature of analytical first-exit survival, no ODE solver.',
        script_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest()))
    print(json.dumps(dict(output=str(out),checks=checks,
        initial_diagnostics=tables['initial_diagnostics'],compartments=tables['compartments'],
        vaccination_aggregation=tables['vaccination_aggregation']),indent=2,ensure_ascii=False))


if __name__ == '__main__':
    main()
