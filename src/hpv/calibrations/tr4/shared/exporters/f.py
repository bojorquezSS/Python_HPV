"""Original fourteen-coordinate F/G export schema, one implementation."""
import numpy as np
from ..families import f as family

def _save_outcome(output, theta, inputs, result, arm):
    obs = inputs.observations
    w = family.weights(obs, arm)
    W = (w[:, None] * obs.mask).sum(axis=0)
    rows, contributions = ([], [])
    for i, year in enumerate(obs.years):
        for j, name in enumerate(family.INDICATORS):
            observed = float(obs.counts[i, j]) if obs.mask[i, j] else None
            predicted = float(result['counts'][i, j])
            error = predicted - observed if observed is not None else None
            rows.append([int(year), 'descriptive_fit', name, observed, predicted, error, abs(error) if error is not None else None, 100 * error / observed if error is not None else None, float(w[i])])
            if observed is not None:
                e2 = (error / obs.scales[j]) ** 2
                contributions.append([int(year), name, float(w[i] * e2 / W[j]), float(w[i] * e2 / obs.sample_counts[j])])
    family.write_csv(output / 'annual_predictions_2016_2023.csv', ['year', 'phase', 'indicator', 'observed', 'predicted', 'signed_error', 'absolute_error', 'percent_error', 'scientific_weight'], rows)
    family.write_csv(output / 'objective_contributions.csv', ['year', 'indicator', 'J_bal_contribution', 'J_raw_contribution'], contributions)
    family.write_csv(output / 'trajectories.csv', ['t', 'year', *family.COMPARTMENTS], [[float(t), float(t + 2016), *map(float, x)] for t, x in zip(result['times'], result['states'])])
    family.write_csv(output / 'annual_accumulation_curves.csv', ['year', 'month', *family.INDICATORS], result['annual_curves'])
    family.write_json(output / 'boundary_states.json', dict(years=list(range(2016, 2025)), states=result['boundary_states']))
    family.write_csv(output / 'estimated_parameters.csv', ['parameter', 'estimate', 'units'], [[name, float(v), 'normalized persons' if j < 3 else 'dimensionless' if j in (5, 6, 7, 11, 12, 13) else 'year^-1'] for j, (name, v) in enumerate(zip(family.NAMES, theta))])
    state = family.initial_state(theta, inputs.conditioning)
    family.write_csv(output / 'initial_conditions.csv', ['compartment', 'initial', 'status'], [[n, float(state[j]), 'estimated' if j in (2, 3, 4) else 'balance' if j in (0, 6) else 'conditioned'] for j, n in enumerate(family.COMPARTMENTS)])
    endpoint_errors = []
    for i, year in enumerate(obs.years):
        curve = np.asarray([r for r in result['annual_curves'] if r[0] == year])
        for j, name in enumerate(family.INDICATORS):
            error = float(abs(curve[-1, j + 2] - result['counts'][i, j]))
            if curve[0, j + 2] != 0 or error > 1e-08 * max(1, result['counts'][i, j]) or np.any(np.diff(curve[:, j + 2]) < -1e-07):
                raise RuntimeError('Annual accumulation check failed')
            endpoint_errors.append([int(year), name, float(curve[0, j + 2]), float(curve[-1, j + 2]), error, True])
    family.write_csv(output / 'accumulation_endpoint_checks.csv', ['year', 'indicator', 'start', 'endpoint', 'absolute_difference', 'passed'], endpoint_errors)

_save_outcome.__module__ = 'hpv.models.tr4.four_progression_blocks_experiment_F'

