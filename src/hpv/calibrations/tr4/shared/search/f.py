"""Shared F/G evaluation cache; no optimizer is invoked on import."""
import numpy as np
from ..families import f as family

class Evaluator:

    def __init__(self, inputs, arm, budget=None, scenario='F1', *, adapter=None, simulate_fn=None):
        self.adapter = family if adapter is None else adapter
        self.simulate_fn = self.adapter.simulate if simulate_fn is None else simulate_fn
        self.scenario = scenario
        family.weights(inputs.observations, arm)
        self.inputs, self.arm, self.conditioning = (inputs, arm, inputs.conditioning)
        self.budget = budget or family.m1.Budget(max_simulations=9000, seconds=1800.0)
        self.cache, self.log = ({}, [])
        self.start_limit = np.inf
        self.failed_simulations = self.rhs_calls = self.completed_annual_intervals = 0
        self.cache_hits = 0

    def physical(self, theta):
        theta = self.adapter.validate_theta(theta, self.conditioning)
        self.adapter.check_scenario(theta, self.scenario)
        key = tuple(theta)
        if key in self.cache:
            self.cache_hits += 1
            return self.cache[key]
        if self.budget.simulations >= self.start_limit:
            raise family.m1.BudgetExhausted('Per-start full-trajectory integration limit')
        self.budget.reserve()
        try:
            outcome = self.simulate_fn(theta, self.inputs, budget=self.budget)
        except (RuntimeError, ValueError, FloatingPointError, OverflowError):
            self.failed_simulations += 1
            raise
        self.rhs_calls += outcome['checks']['rhs_calls']
        self.completed_annual_intervals += 8
        residual = family.residual_from_counts(outcome['counts'], self.inputs.observations, self.arm)
        item = dict(theta=theta.copy(), residual=residual, J=float(residual @ residual), result=outcome)
        self.cache[key] = item
        self.log.append(dict(evaluation=self.budget.simulations, theta=theta.tolist(), J_bal=item['J']))
        return item

Evaluator.__module__ = 'hpv.models.tr4.four_progression_blocks_experiment_F'


from hpv.calibrations.tr4._delegation import bind as _bind
__all__ = ('Evaluator', 'optimize_block', 'focal_identifiability', 'run_arm')
__getattr__, __dir__ = _bind(__name__, {n: ('hpv.models.tr4.four_progression_blocks_experiment_F', n) for n in ('optimize_block', 'focal_identifiability', 'run_arm')})

import time
from scipy.optimize import least_squares

def optimize_block(evaluator, theta, indices, label, max_nfev, *, adapter=None):
    strategy = family if adapter is None else adapter
    indices = np.asarray(indices, int)
    z = strategy.encode(theta, evaluator.conditioning)
    lower, upper = strategy.coordinate_bounds(evaluator.conditioning, evaluator.scenario)
    before, started = (evaluator.budget.simulations, time.perf_counter())
    best, result, error = (None, None, None)

    def assemble(part):
        full = z.copy()
        full[indices] = part
        return strategy.decode(full, evaluator.conditioning)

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
            h = 2e-05 * max(abs(part[col]), strategy.COORDINATE_SCALES[j])
            if part[col] + h > upper[j]:
                h = -h
            other = part.copy()
            other[col] += h
            matrix[:, col] = (residual(other) - center) / h
        return matrix
    try:
        result = least_squares(residual, z[indices], jac=jacobian, method='trf', bounds=(lower[indices], upper[indices]), x_scale=strategy.COORDINATE_SCALES[indices], loss='linear', ftol=1e-07, xtol=1e-07, gtol=1e-06, max_nfev=max_nfev)
        item = evaluator.physical(assemble(result.x))
    except (RuntimeError, ValueError, FloatingPointError, OverflowError) as exc:
        error, item = (exc, best)
    record = dict(label=label, indices=indices.tolist(), theta_initial=theta.tolist(), theta=item['theta'].tolist() if item else None, J=item['J'] if item else None, success=bool(result is not None and result.success and (error is None)), status=int(result.status) if result is not None else 0 if isinstance(error, family.m1.BudgetExhausted) else -2, message=str(error) if error is not None else str(result.message), nfev=int(result.nfev) if result is not None else None, njev=int(result.njev) if result is not None else None, optimality=float(result.optimality) if result is not None else None, active_mask=result.active_mask.tolist() if result is not None else None, actual_simulations=evaluator.budget.simulations - before, elapsed_seconds=time.perf_counter() - started, budget_exhausted=isinstance(error, family.m1.BudgetExhausted) or bool(result is not None and result.status == 0), numerical_failure=error is not None and (not isinstance(error, family.m1.BudgetExhausted)))
    return (record, item)
optimize_block.__module__ = 'hpv.models.tr4.four_progression_blocks_experiment_F'
