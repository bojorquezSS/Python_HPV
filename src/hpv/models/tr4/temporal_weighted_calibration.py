"""Independent descriptive M1 A/B fits, 2016-2023; imports never run fits.

Only residual weights differ between arms. Historical M0/M1 modules, equations,
observations, vaccination and demographic calendars are reused without edits.
"""
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path
import hashlib
import json
import platform
import time

import numpy as np
import scipy
from scipy.optimize import least_squares
from hpv.utils.result_paths import bind_tr4_result_references

from . import joint_temporal_calibration as m0
from . import time_varying_beta_calibration as m1
from .initial_conditions import COMPARTMENTS

ROOT = Path(__file__).resolve().parents[4]
NAMES, INDICATORS = m1.NAMES, m1.INDICATORS
ARMS = ('A_uniform', 'B_temporal')
PROTOCOL = ROOT/'docs/tr4_temporal_weighted_calibration_protocol.md'
HISTORY_M1 = ROOT/'results/tr4_time_varying_beta/run_20261109_96a35f13'
BUDGET = dict(starts=6, max_simulations=6000, max_seconds=1200.,
              simulations_per_start=1000, block_nfev=[10, 15, 80],
              diagnostic_max_simulations=120, strict_seconds=60.)
SEED = 20261110
write_json, write_csv = m0.write_json, m0.write_csv
SELECTION = ('Numerically admissible and strictly verified candidates; joint solver convergence '
             'preferred, then lowest J_bal in that category; otherwise lowest J_bal provisional. '
             'Seed order breaks ties. J_raw is descriptive only. No clinical acceptance is implied.')


from hpv.calibrations.tr4.shared.contracts import Inputs as Inputs


from hpv.calibrations.tr4.shared._inputs_weighted import prepare_inputs as prepare_inputs


from hpv.calibrations.tr4.shared.objectives import weights as weights


from hpv.calibrations.tr4.shared.objectives import residual_from_counts as residual_from_counts


from hpv.calibrations.tr4.shared.objectives import objectives as objectives


def parameter_at(t, theta, inputs, *, annual_year=None):
    year = min(2023, int(2016+t)) if annual_year is None else int(annual_year)
    segment = inputs.segments[0 if year < 2022 else 1]
    return m1.parameter_at(t, theta, segment, inputs.conditioning,
                           year_index=year-int(segment.observations.years[0]))


def simulate(theta, inputs, *, rtol=1e-9, atol=1e-12, dense=False,
             check_quadrature=False, budget=None):
    # Reserve once outside this function: one counted integration is the full eight years.
    c = inputs.conditioning
    first = m1.simulate(theta, inputs.segments[0], c, rtol=rtol, atol=atol,
                        dense=dense, check_quadrature=check_quadrature, budget=budget)
    second = m1.simulate(theta, inputs.segments[1], c, initial=first['final_state'],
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
    old0 = json.loads((m1.BASELINE/'selected_solution.json').read_text(encoding='utf-8'))
    old1 = json.loads((HISTORY_M1/'selected_solution.json').read_text(encoding='utf-8'))
    ref = np.array([.024, .0062832, .0007176])
    seeds = [('M0_embedded', np.insert(np.array([old0['theta'][n] for n in m0.NAMES]), 5, 1.)),
             ('historical_M1_provisional', np.array([old1['theta'][n] for n in NAMES])),
             ('bibliographic_CI_numeric_rates', np.r_[ref, .1, 1., 1., .1, .1, .05])]
    boxes = np.array([[.03, 1.], [.1, 30.], [.3, 3.], [.01, .5], [.03, .5], [.01, .4]])
    rng = np.random.default_rng(SEED)
    for i in range(3):
        ci = ref*np.exp(rng.uniform(np.log(.1), np.log(1.5), 3))
        rates = np.exp(rng.uniform(np.log(boxes[:, 0]), np.log(boxes[:, 1])))
        seeds.append((f'independent_{i+1}', np.r_[ci, rates]))
    for _, theta in seeds:
        m1.validate_theta(theta, inputs.conditioning)
    return seeds


class Evaluator:
    def __init__(self, inputs, arm, budget=None):
        weights(inputs.observations, arm)
        self.inputs, self.arm, self.conditioning = inputs, arm, inputs.conditioning
        self.budget = budget or m1.Budget(max_simulations=6000, seconds=1200.)
        self.cache, self.log = {}, []
        self.start_limit = np.inf
        self.failed_simulations = self.rhs_calls = self.completed_annual_intervals = 0
        self.cache_hits = 0

    def physical(self, theta):
        theta = m1.validate_theta(theta, self.conditioning)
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
    z = m1.encode(theta, evaluator.conditioning)
    before, started = evaluator.budget.simulations, time.perf_counter()
    best, result, error = None, None, None

    def assemble(part):
        full = z.copy()
        full[indices] = part
        return m1.decode(full, evaluator.conditioning)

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
            h = 2e-5*max(abs(part[col]), m1.COORDINATE_SCALES[j])
            if j < 3 and part[col]+h > 1:
                h = -h
            other = part.copy()
            other[col] += h
            matrix[:, col] = (residual(other)-center)/h
        return matrix

    try:
        result = least_squares(residual, z[indices], jac=jacobian, method='trf',
                               bounds=(np.zeros(len(indices)), [1. if j < 3 else np.inf for j in indices]),
                               x_scale=m1.COORDINATE_SCALES[indices], loss='linear',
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
    matrices = {a: np.empty((31, 9)) for a in ARMS}
    steps = []
    for j in range(9):
        h = 1e-3*max(abs(theta[j]), m1.PHYSICAL_SCALES[j])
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
    scales = np.maximum(np.abs(theta), m1.PHYSICAL_SCALES)
    result = dict(status='completed', parameter_names=list(NAMES), steps=steps,
                  physical_scales=scales.tolist(), interpretation='Local finite differences only; no intervals or structural identification',
                  broad_sensitivity=False, profiles=False, scheme='physical forward/backward; 0.001*max(abs(theta),scale)')
    for a in ARMS:
        scaled = matrices[a]*scales
        _, singular, vh = np.linalg.svd(scaled, full_matrices=False)
        norms = np.linalg.norm(scaled, axis=0)
        product = np.outer(norms, norms)
        cosine = np.divide(scaled.T@scaled, product, out=np.zeros((9, 9)), where=product > 0)
        result[a] = dict(singular_values=singular.tolist(), rank_machine=int(np.linalg.matrix_rank(scaled)),
                         condition=float(singular[0]/singular[-1]) if singular[-1] > 0 else None,
                         column_cosines=cosine.tolist(), weakest_direction=vh[-1].tolist(),
                         jacobian_physical=matrices[a].tolist())
    result['primary_arm'] = arm
    return result


def scientific_diagnostics(theta, inputs, outcome):
    result = m1.scientific_diagnostics(theta, inputs.segments[0], inputs.conditioning)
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
              [[name, float(v), 'normalized persons' if j < 3 else 'dimensionless' if j == 5 else 'year^-1']
               for j, (name, v) in enumerate(zip(NAMES, theta))])
    state = m1.initial_state(theta, inputs.conditioning)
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












# BEGIN SHARED COMPATIBILITY
from hpv.calibrations.tr4.shared._compat import bind_legacy as _bind_shared_legacy
_bind_shared_legacy(__name__, {'Inputs': ['hpv.calibrations.tr4.shared.contracts', 'Inputs'], 'prepare_inputs': ['hpv.calibrations.tr4.shared._inputs_weighted', 'prepare_inputs'], 'bind_tr4_result_references': ['hpv.calibrations.tr4.shared._inputs_weighted', 'bind_tr4_result_references'], 'weights': ['hpv.calibrations.tr4.shared.objectives', 'weights'], 'residual_from_counts': ['hpv.calibrations.tr4.shared.objectives', 'residual_from_counts'], 'objectives': ['hpv.calibrations.tr4.shared.objectives', 'objectives'], 'ARMS': ['hpv.calibrations.tr4.shared.objectives', 'ARMS']})
# END SHARED COMPATIBILITY


# BEGIN HISTORICAL ORCHESTRATION COMPATIBILITY
from hpv.calibrations.tr4.shared._compat import bind_legacy as _bind_historical_legacy
_bind_historical_legacy(__name__, {'run_arm': ('hpv.experiments.tr4.historical.temporal_weighted_calibration', 'run_arm'), 'prepare_directory': ('hpv.experiments.tr4.historical.temporal_weighted_calibration', 'prepare_directory'), 'run': ('hpv.experiments.tr4.historical.temporal_weighted_calibration', 'run')})
# END HISTORICAL ORCHESTRATION COMPATIBILITY

if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', required=True)
    parser.add_argument('--prepare-only', action='store_true')
    args = parser.parse_args()
    if args.prepare_only:
        prepare_directory(Path(args.output).resolve())
        print(args.output, flush=True)
    else:
        run(args.output)
