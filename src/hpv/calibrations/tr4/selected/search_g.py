"""Tr4 G search/evaluation policy; 31 observations and 14 coordinates remain explicit."""
import time
import numpy as np
from scipy.optimize import least_squares
from . import g as adapter

def focal_identifiability(theta, inputs, arm, budget, scenario='G'):
    adapter.check_scenario(theta, scenario)
    budget.reserve()
    center = adapter.simulate(theta, inputs, budget=budget)['counts']
    residuals = {a: adapter.residual_from_counts(center, inputs.observations, a) for a in adapter.ARMS}
    matrices = {a: np.empty((31, 14)) for a in adapter.ARMS}
    steps = []
    for j in range(14):
        h = 0.001 * (adapter.WIDTH[j] if j < 3 else max(abs(theta[j]), adapter.PHYSICAL_SCALES[j]))
        if j < 3 and theta[j] + h > adapter.UPPER[j]:
            h = -h
        other = theta.copy()
        other[j] += h
        adapter.validate_theta(other, inputs.conditioning)
        actual_h = other[j] - theta[j]
        budget.reserve()
        counts = adapter.simulate(other, inputs, budget=budget)['counts']
        for a in adapter.ARMS:
            matrices[a][:, j] = (adapter.residual_from_counts(counts, inputs.observations, a) - residuals[a]) / actual_h
        steps.append(float(actual_h))
    scales = np.r_[adapter.WIDTH, np.maximum(np.abs(theta[3:]), adapter.PHYSICAL_SCALES[3:])]
    result = dict(status='completed', parameter_names=adapter.NAMES, steps=steps, physical_scales=scales, interpretation='Local feasible finite differences; no confidence intervals or structural identification', broad_sensitivity=False, profiles=False, primary_arm=arm, scheme='CI: 0.001*domain width inward at upper bounds; rates: inherited physical scale')
    for a in adapter.ARMS:
        scaled = matrices[a] * scales
        _, singular, vh = np.linalg.svd(scaled, full_matrices=False)
        norms = np.linalg.norm(scaled, axis=0)
        product = np.outer(norms, norms)
        cosine = np.divide(scaled.T @ scaled, product, out=np.zeros((14, 14)), where=product > 0)
        result[a] = dict(singular_values=singular, rank_machine=int(np.linalg.matrix_rank(scaled)), condition=float(singular[0] / singular[-1]) if singular[-1] > 0 else None, column_cosines=cosine, weakest_direction=vh[-1], jacobian_physical=matrices[a])
    return result
focal_identifiability.__module__ = 'hpv.models.tr4.joint_epidemiological_CI_experiment_G'

class Evaluator:

    def __init__(self, inputs, arm, budget=None, scenario='G'):
        self.scenario = scenario
        adapter.weights(inputs.observations, arm)
        self.inputs, self.arm, self.conditioning = (inputs, arm, inputs.conditioning)
        self.budget = budget or adapter.m1.Budget(max_simulations=9000, seconds=1800.0)
        self.cache, self.log = ({}, [])
        self.start_limit = np.inf
        self.failed_simulations = self.rhs_calls = self.completed_annual_intervals = 0
        self.cache_hits = 0

    def physical(self, theta):
        theta = adapter.validate_theta(theta, self.conditioning)
        adapter.check_scenario(theta, self.scenario)
        key = tuple(theta)
        if key in self.cache:
            self.cache_hits += 1
            return self.cache[key]
        if self.budget.simulations >= self.start_limit:
            raise adapter.m1.BudgetExhausted('Per-start full-trajectory integration limit')
        self.budget.reserve()
        try:
            outcome = adapter.simulate(theta, self.inputs, budget=self.budget)
        except (RuntimeError, ValueError, FloatingPointError, OverflowError):
            self.failed_simulations += 1
            raise
        self.rhs_calls += outcome['checks']['rhs_calls']
        self.completed_annual_intervals += 8
        residual = adapter.residual_from_counts(outcome['counts'], self.inputs.observations, self.arm)
        item = dict(theta=theta.copy(), residual=residual, J=float(residual @ residual), result=outcome)
        self.cache[key] = item
        self.log.append(dict(evaluation=self.budget.simulations, theta=theta.tolist(), J_bal=item['J']))
        return item
Evaluator.__module__ = 'hpv.models.tr4.joint_epidemiological_CI_experiment_G'

def optimize_block(evaluator, theta, indices, label, max_nfev):
    indices = np.asarray(indices, int)
    z = adapter.encode(theta, evaluator.conditioning)
    lower, upper = adapter.coordinate_bounds(evaluator.conditioning, evaluator.scenario)
    before, started = (evaluator.budget.simulations, time.perf_counter())
    best, result, error = (None, None, None)

    def assemble(part):
        full = z.copy()
        full[indices] = part
        return adapter.decode(full, evaluator.conditioning)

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
            h = 2e-05 * max(abs(part[col]), adapter.COORDINATE_SCALES[j])
            if part[col] + h > upper[j]:
                h = -h
            other = part.copy()
            other[col] += h
            matrix[:, col] = (residual(other) - center) / h
        return matrix
    try:
        result = least_squares(residual, z[indices], jac=jacobian, method='trf', bounds=(lower[indices], upper[indices]), x_scale=adapter.COORDINATE_SCALES[indices], loss='linear', ftol=1e-07, xtol=1e-07, gtol=1e-06, max_nfev=max_nfev)
        item = evaluator.physical(assemble(result.x))
    except (RuntimeError, ValueError, FloatingPointError, OverflowError) as exc:
        error, item = (exc, best)
    record = dict(label=label, indices=indices.tolist(), theta_initial=theta.tolist(), theta=item['theta'].tolist() if item else None, J=item['J'] if item else None, success=bool(result is not None and result.success and (error is None)), status=int(result.status) if result is not None else 0 if isinstance(error, adapter.m1.BudgetExhausted) else -2, message=str(error) if error is not None else str(result.message), nfev=int(result.nfev) if result is not None else None, njev=int(result.njev) if result is not None else None, optimality=float(result.optimality) if result is not None else None, active_mask=result.active_mask.tolist() if result is not None else None, actual_simulations=evaluator.budget.simulations - before, elapsed_seconds=time.perf_counter() - started, budget_exhausted=isinstance(error, adapter.m1.BudgetExhausted) or bool(result is not None and result.status == 0), numerical_failure=error is not None and (not isinstance(error, adapter.m1.BudgetExhausted)))
    return (record, item)
optimize_block.__module__ = 'hpv.models.tr4.joint_epidemiological_CI_experiment_G'

from hpv.calibrations.tr4._delegation import bind as _bind
__all__ = ("Evaluator", "optimize_block", "focal_identifiability", "run_arm")
__getattr__, __dir__ = _bind(__name__, {"run_arm": ("hpv.models.tr4.joint_epidemiological_CI_experiment_G", "run_arm")})
