"""Independent M3 descriptive fit, 2016-2023; imports never run fits.

Historical modules and M1-B outputs are unchanged. The two shared temporal
factors act through the original equations and the same annual gross flows.
"""
from dataclasses import asdict, dataclass, replace
from datetime import datetime, timezone
from pathlib import Path
import hashlib
import json
import platform
import time

import numpy as np
import scipy
from scipy.optimize import least_squares
from scipy.integrate import solve_ivp, quad

from . import joint_temporal_calibration as m0
from . import time_varying_beta_calibration as m1
from .initial_conditions import COMPARTMENTS
from .equations import derivatives
from . import temporal_weighted_calibration as weighted

ROOT = Path(__file__).resolve().parents[4]
NAMES, INDICATORS = m1.NAMES + ('b2',), m1.INDICATORS
COORDINATE_SCALES = np.r_[m1.COORDINATE_SCALES, 1.]
RATE_SCALES = np.r_[m1.RATE_SCALES, 1.]
PHYSICAL_SCALES = np.r_[m1.PHYSICAL_SCALES, 1.]
MODE = m1.MODE
incidence_flows = m1.incidence_flows
REFERENCE_ROOT = ROOT/'results/tr4_temporal_weighted_calibration/run_20261109_76b69df2'
REFERENCE = REFERENCE_ROOT/'B_temporal' 
ARMS = ('A_uniform', 'B_temporal')
PROTOCOL = ROOT/'docs/tr4_time_varying_progression_protocol.md'
HISTORY_M1 = ROOT/'results/tr4_time_varying_beta/run_20261109_96a35f13'
BUDGET = dict(starts=6, max_simulations=6600, max_seconds=1320.,
              simulations_per_start=1100, block_nfev=[10, 15, 80],
              diagnostic_max_simulations=120, strict_seconds=60.)
SEED = 20261110
write_json, write_csv = m0.write_json, m0.write_csv
SELECTION = ('Numerically admissible and strictly verified candidates; joint solver convergence '
             'preferred, then lowest J_bal in that category; otherwise lowest J_bal provisional. '
             'Seed order breaks ties. J_raw is descriptive only. No clinical acceptance is implied.')


# These exact helpers preserve the 31 observations, scales, weights and calendars.
Inputs = weighted.Inputs
prepare_inputs = weighted.prepare_inputs
weights = weighted.weights
residual_from_counts = weighted.residual_from_counts
objectives = weighted.objectives


def validate_theta(theta, conditioning=None):
    theta = np.asarray(theta, float)
    if theta.shape != (10,) or not np.all(np.isfinite(theta)) or np.any(theta < 0):
        raise ValueError('M3 requires ten nonnegative finite coordinates')
    m1.validate_theta(theta[:9], conditioning)
    return theta


def initial_state(theta, conditioning=None):
    return m1.initial_state(validate_theta(theta, conditioning)[:9], conditioning)


def encode(theta, conditioning=None):
    theta = validate_theta(theta, conditioning)
    return np.r_[m1.encode(theta[:9], conditioning), np.log1p(theta[9])]


def decode(z, conditioning=None):
    z = np.asarray(z, float)
    if z.shape != (10,) or not np.isfinite(z).all() or z[9] < 0:
        raise ValueError('M3 coordinates outside domain')
    with np.errstate(over='raise', invalid='raise'):
        theta = np.r_[m1.decode(z[:9], conditioning), np.expm1(z[9])]
    return validate_theta(theta, conditioning)


def segment_parameter_at(t, theta, phase_inputs, conditioning=None, year_index=None):
    p = m1.parameter_at(t, theta[:9], phase_inputs, conditioning, year_index)
    year = (int(phase_inputs.observations.years[year_index]) if year_index is not None
            else 2016+float(t))
    factor = float(theta[9]) if year >= 2019 else 1.
    return replace(p, PL=p.PL*factor, PH=p.PH*factor, PrC=p.PrC*factor)


def parameter_at(t, theta, inputs, *, annual_year=None):
    year = min(2023, int(2016+t)) if annual_year is None else int(annual_year)
    segment = inputs.segments[0 if year < 2022 else 1]
    return segment_parameter_at(t, theta, segment, inputs.conditioning,
                           year_index=year-int(segment.observations.years[0]))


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


def simulate(theta, inputs, *, rtol=1e-9, atol=1e-12, dense=False,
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


def initializations(inputs):
    config = json.loads((REFERENCE_ROOT/'common_configuration.json').read_text(encoding='utf-8'))
    if config['names'] != list(m1.NAMES) or config['conditioning'] != asdict(inputs.conditioning):
        raise ValueError('Archived seed/conditioning contract changed')
    seeds = [(row['label'], np.r_[np.asarray(row['theta'], float), 1.]) for row in config['seeds']]
    if len(seeds) != 6:
        raise ValueError('Exactly six archived base seeds required')
    for _, theta in seeds:
        validate_theta(theta, inputs.conditioning)
    return seeds


class Evaluator:
    def __init__(self, inputs, arm, budget=None):
        weights(inputs.observations, arm)
        self.inputs, self.arm, self.conditioning = inputs, arm, inputs.conditioning
        self.budget = budget or m1.Budget(max_simulations=6600, seconds=1320.)
        self.cache, self.log = {}, []
        self.start_limit = np.inf
        self.failed_simulations = self.rhs_calls = self.completed_annual_intervals = 0
        self.cache_hits = 0

    def physical(self, theta):
        theta = validate_theta(theta, self.conditioning)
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
            if j < 3 and part[col]+h > 1:
                h = -h
            other = part.copy()
            other[col] += h
            matrix[:, col] = (residual(other)-center)/h
        return matrix

    try:
        result = least_squares(residual, z[indices], jac=jacobian, method='trf',
                               bounds=(np.zeros(len(indices)), [1. if j < 3 else np.inf for j in indices]),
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


def focal_identifiability(theta, inputs, arm, budget):
    budget.reserve()
    center = simulate(theta, inputs, budget=budget)['counts']
    residuals = {a: residual_from_counts(center, inputs.observations, a) for a in ARMS}
    matrices = {a: np.empty((31, 10)) for a in ARMS}
    steps = []
    for j in range(10):
        h = 1e-3*max(abs(theta[j]), PHYSICAL_SCALES[j])
        if j < 3 and sum(theta[:3])+h > 1-inputs.conditioning.vf0-inputs.conditioning.cf0:
            h = -min(h, theta[j]/2)
        if h == 0:
            return dict(status='Unresolved probe at simplex boundary', parameter_names=list(NAMES))
        other = theta.copy()
        other[j] += h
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
        cosine = np.divide(scaled.T@scaled, product, out=np.zeros((10, 10)), where=product > 0)
        result[a] = dict(singular_values=singular.tolist(), rank_machine=int(np.linalg.matrix_rank(scaled)),
                         condition=float(singular[0]/singular[-1]) if singular[-1] > 0 else None,
                         column_cosines=cosine.tolist(), weakest_direction=vh[-1].tolist(),
                         jacobian_physical=matrices[a].tolist())
    result['primary_arm'] = arm
    return result


def scientific_diagnostics(theta, inputs, outcome):
    result = m1.scientific_diagnostics(theta[:9], inputs.segments[0], inputs.conditioning)
    x = outcome['states']
    p = [parameter_at(t, theta, inputs) for t in outcome['times']]
    lf = np.array([v.beta_f*s[7]/sum(s[6:]) for v, s in zip(p, x)])
    lm = np.array([v.beta_m*sum(s[2:5])/sum(s[:6]) for v, s in zip(p, x)])
    result.update(beta_f2=float(theta[3]*theta[5]), beta_m2=float(theta[4]*theta[5]),
                  a2=float(theta[5]), Im_range=[float(x[:, 7].min()), float(x[:, 7].max())],
                  Vf_range=[float(x[:, 1].min()), float(x[:, 1].max())],
                  lambda_f_range=[float(lf.min()), float(lf.max())], lambda_m_range=[float(lm.min()), float(lm.max())],
                  numerical_boundary_flags={n: bool(theta[i] <= 1e-8) for i, n in enumerate(NAMES)},
                  boundary_flag_note='Numerical reporting threshold only; not a clinical cutoff',
                  epidemiological_acceptance='Not established by this experiment; explicit scientific review required',
                  clinical_success_not_implied=True)
    result['b2'] = float(theta[9])
    result['progression_by_period'] = {}
    for label, t, year in (('2016-2018', 0., 2016), ('2019-2023', 3., 2019)):
        v = parameter_at(t, theta, inputs, annual_year=year)
        hazards = np.array([v.PL+v.gamma_f+v.J_df, v.PH+v.r_I+v.J_df, v.PrC+v.r_L+v.J_df])
        rates = np.array([v.PL, v.PH, v.PrC])
        result['progression_by_period'][label] = dict(PL=v.PL, PH=v.PH, PrC=v.PrC,
            reference_year=year, df=v.J_df,
            sojourn_times_years=dict(zip(('If', 'L', 'H'), map(float, 1/hazards))),
            first_exit_progression_1y=dict(zip(('If', 'L', 'H'), map(float, rates/hazards*(-np.expm1(-hazards))))))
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
              [[name, float(v), 'normalized persons' if j < 3 else 'dimensionless' if j in (5, 9) else 'year^-1']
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









# BEGIN HISTORICAL ORCHESTRATION COMPATIBILITY
from hpv.calibrations.tr4.shared._compat import bind_legacy as _bind_historical_legacy
_bind_historical_legacy(__name__, {'run_arm': ('hpv.experiments.tr4.historical.time_varying_progression_calibration', 'run_arm'), 'prepare_directory': ('hpv.experiments.tr4.historical.time_varying_progression_calibration', 'prepare_directory'), 'run': ('hpv.experiments.tr4.historical.time_varying_progression_calibration', 'run')})
# END HISTORICAL ORCHESTRATION COMPATIBILITY

if __name__ == '__main__':
    import argparse
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', required=True)
    parser.add_argument('--prepare-only',action='store_true')
    args=parser.parse_args()
    if args.prepare_only:
        prepare_directory(Path(args.output).resolve())
        print(args.output, flush=True)
    else:
        run(args.output)
