"""Original F finite-difference diagnostic; no optimization or seeds."""
import numpy as np
from ..families import f as family

def focal_identifiability(theta, inputs, arm, budget, scenario='F1'):
    budget.reserve()
    center = family.simulate(theta, inputs, budget=budget)['counts']
    residuals = {a: family.residual_from_counts(center, inputs.observations, a) for a in family.ARMS}
    matrices = {a: np.empty((31, 14)) for a in family.ARMS}
    steps = []
    for j in range(14):
        h = 0.001 * max(abs(theta[j]), family.PHYSICAL_SCALES[j])
        if j < 3 and sum(theta[:3]) + h > 1 - inputs.conditioning.vf0 - inputs.conditioning.cf0:
            h = -min(h, theta[j] / 2)
        if j == 0 and scenario == 'F2' and (theta[0] + h > 0.028):
            h = -min(h, theta[0] - 0.021)
        if h == 0:
            return dict(status='Unresolved probe at simplex boundary', parameter_names=list(family.NAMES))
        other = theta.copy()
        other[j] += h
        family.check_scenario(other, scenario)
        budget.reserve()
        counts = family.simulate(other, inputs, budget=budget)['counts']
        for a in family.ARMS:
            matrices[a][:, j] = (family.residual_from_counts(counts, inputs.observations, a) - residuals[a]) / h
        steps.append(float(h))
    scales = np.maximum(np.abs(theta), family.PHYSICAL_SCALES)
    result = dict(status='completed', parameter_names=list(family.NAMES), steps=steps, physical_scales=scales.tolist(), interpretation='Local finite differences only; no intervals or structural identification', broad_sensitivity=False, profiles=False, scheme='physical forward/backward; 0.001*max(abs(theta),scale)')
    for a in family.ARMS:
        scaled = matrices[a] * scales
        _, singular, vh = np.linalg.svd(scaled, full_matrices=False)
        norms = np.linalg.norm(scaled, axis=0)
        product = np.outer(norms, norms)
        cosine = np.divide(scaled.T @ scaled, product, out=np.zeros((14, 14)), where=product > 0)
        result[a] = dict(singular_values=singular.tolist(), rank_machine=int(np.linalg.matrix_rank(scaled)), condition=float(singular[0] / singular[-1]) if singular[-1] > 0 else None, column_cosines=cosine.tolist(), weakest_direction=vh[-1].tolist(), jacobian_physical=matrices[a].tolist())
    result['primary_arm'] = arm
    return result

focal_identifiability.__module__ = 'hpv.models.tr4.four_progression_blocks_experiment_F'

