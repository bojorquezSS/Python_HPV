"""The single original F/G augmented LSODA engine; no alternate formulation."""
import numpy as np
from scipy.integrate import solve_ivp, quad
from ..families import f as family

def simulate(theta, inputs, **kwargs):
    if inputs.conditioning.vf0 != 0.0:
        raise ValueError('F requires Vf0=0')
    result = _simulate_raw(theta, inputs, **kwargs)
    expected_initial = kwargs.get('initial_vector')
    if expected_initial is None:
        expected_initial = family.initial_state(theta, inputs.conditioning)
    np.testing.assert_array_equal(result['boundary_states'][0], expected_initial)
    if kwargs.get('dense'):
        np.testing.assert_allclose(result['states'][0], result['boundary_states'][0], rtol=0, atol=1e-14)
        result['states'][0] = result['boundary_states'][0]
    return result

simulate.__module__ = 'hpv.models.tr4.four_progression_blocks_experiment_F'

def simulate_segment(theta, phase_inputs, conditioning=None, initial=None, *, rtol=1e-09, atol=1e-12, dense=False, budget=None, check_quadrature=False, parameter_provider=None, derivative_function=None, incidence_function=None):
    # Explicit callbacks allow selected Tr6 transfer; Tr4 defaults stay unchanged.
    parameter_provider = family.segment_parameter_at if parameter_provider is None else parameter_provider
    derivative_function = family.derivatives if derivative_function is None else derivative_function
    incidence_function = family.incidence_flows if incidence_function is None else incidence_function
    c = conditioning or family.m0.Conditioning()
    theta = family.validate_theta(theta, c)
    years = phase_inputs.observations.years
    if initial is None:
        if int(years[0]) != 2016:
            raise ValueError("Continuation requires the preceding segment's final state")
        state = family.initial_state(theta, c)
    else:
        state = np.asarray(initial, float).copy()
    if state.shape not in ((8,), (9,)) or not np.all(np.isfinite(state)) or np.any(state < -20 * atol):
        raise ValueError('Finite admissible eight- or nine-state initial condition required')
    state_size = state.size
    if not np.allclose([sum(state[:6]), sum(state[6:])], 1.0, rtol=0, atol=1e-09):
        raise ValueError('Initial population balances must equal one')
    annual, boundaries, output_times, output_states = ([], [state.copy()], [], [])
    annual_curves = []
    minimum_state, minimum_accumulator, balance_error, max_quadrature_error = (float(state.min()), 0.0, 0.0, 0.0)
    rhs_calls = 0
    for index, year in enumerate(years):
        start, end = (float(year - 2016), float(year - 2015))

        def augmented(t, z):
            nonlocal rhs_calls
            rhs_calls += 1
            if budget is not None and rhs_calls % 64 == 0:
                budget.check()
            p = parameter_provider(t, theta, phase_inputs, c, year_index=index)
            return np.r_[derivative_function(z[:state_size], p, demography_mode=family.MODE), incidence_function(z[:state_size], p)]
        sol = solve_ivp(augmented, (start, end), np.r_[state, np.zeros(4)], method='LSODA', rtol=rtol, atol=atol, max_step=0.2, dense_output=bool(dense or check_quadrature))
        if not sol.success or sol.t[-1] != end:
            raise RuntimeError('LSODA failed or returned an incomplete annual interval: ' + sol.message)
        sampled = sol.y.T
        if not np.all(np.isfinite(sampled)):
            raise RuntimeError('Nonfinite LSODA states/accumulators')
        minimum_state = min(minimum_state, float(sampled[:, :state_size].min()))
        minimum_accumulator = min(minimum_accumulator, float(sampled[:, state_size:].min()))
        totals = np.column_stack([sampled[:, :6].sum(axis=1), sampled[:, 6:state_size].sum(axis=1)])
        balance_error = max(balance_error, float(np.max(np.abs(totals - 1))))
        if minimum_state < -20 * atol or minimum_accumulator < -20 * atol or balance_error > 1e-09:
            raise RuntimeError('Population conservation or nonnegativity verification failed')
        annual.append(sol.y[state_size:, -1].copy())
        state = sol.y[:state_size, -1].copy()
        boundaries.append(state.copy())
        if dense:
            times = np.linspace(start, end, 101)
            dense_points = sol.sol(times).T
            dense_points[0, state_size:] = 0.0
            dense_points[-1, state_size:] = sol.y[state_size:, -1]
            points = dense_points[:, :state_size]
            for ti, row in zip(times, dense_points):
                annual_curves.append([int(year), float((ti - start) * 12), *map(float, row[state_size:] * phase_inputs.observations.denominators[index])])
            if not np.all(np.isfinite(points)) or points.min() < -20 * atol:
                raise RuntimeError('Dense trajectory verification failed')
            offset = 0 if not output_times else 1
            output_times.extend(times[offset:])
            output_states.extend(points[offset:])
        if check_quadrature:
            for indicator in range(4):

                def flow(t):
                    if budget is not None:
                        budget.check()
                    return incidence_function(sol.sol(t)[:state_size], parameter_provider(t, theta, phase_inputs, c, index))[indicator]
                integral, _ = quad(flow, start, end, epsabs=1e-12, epsrel=1e-08, limit=100)
                max_quadrature_error = max(max_quadrature_error, abs(integral - annual[-1][indicator]))
        if budget is not None:
            budget.check()
    annual = np.asarray(annual)
    return {'annual_normalized': annual, 'counts': annual * phase_inputs.observations.denominators[:, None], 'final_state': state, 'boundary_states': np.asarray(boundaries), 'times': np.asarray(output_times), 'states': np.asarray(output_states), 'annual_curves': annual_curves, 'checks': {'finite': True, 'nonnegative_within_tolerance': True, 'min_state': minimum_state, 'min_accumulator': minimum_accumulator, 'max_balance_error': balance_error, 'negative_tolerance': 20 * atol, 'max_quadrature_error_normalized': max_quadrature_error, 'rtol': rtol, 'atol': atol, 'rhs_calls': rhs_calls, 'method': 'LSODA', 'demography_mode': family.MODE, 'start_year': int(years[0]), 'end_year_exclusive': int(years[-1]) + 1}}

simulate_segment.__module__ = 'hpv.models.tr4.four_progression_blocks_experiment_F'

def _simulate_raw(theta, inputs, *, rtol=1e-09, atol=1e-12, dense=False, check_quadrature=False, budget=None, parameter_provider=None, derivative_function=None, initial_vector=None, incidence_function=None):
    c = inputs.conditioning
    first = simulate_segment(theta, inputs.segments[0], c, initial=initial_vector, rtol=rtol, atol=atol, dense=dense, check_quadrature=check_quadrature, budget=budget, parameter_provider=parameter_provider, derivative_function=derivative_function, incidence_function=incidence_function)
    second = simulate_segment(theta, inputs.segments[1], c, initial=first['final_state'], rtol=rtol, atol=atol, dense=dense, check_quadrature=check_quadrature, budget=budget, parameter_provider=parameter_provider, derivative_function=derivative_function, incidence_function=incidence_function)
    checks = dict(first['checks'])
    for key in ('max_balance_error', 'max_quadrature_error_normalized'):
        checks[key] = max((p['checks'][key] for p in (first, second)))
    for key in ('min_state', 'min_accumulator'):
        checks[key] = min((p['checks'][key] for p in (first, second)))
    checks.update(rhs_calls=sum((p['checks']['rhs_calls'] for p in (first, second))), complete_annual_intervals=8, end_year_exclusive=2024, state_continuity_2022_error=float(np.max(np.abs(first['final_state'] - second['boundary_states'][0]))))
    return dict(counts=np.vstack([first['counts'], second['counts']]), annual_normalized=np.vstack([first['annual_normalized'], second['annual_normalized']]), boundary_states=np.vstack([first['boundary_states'], second['boundary_states'][1:]]), times=np.r_[first['times'], second['times'][1:]], states=np.vstack([first['states'], second['states'][1:]]) if dense else np.empty((0, len(first['final_state']))), annual_curves=first['annual_curves'] + second['annual_curves'], checks=checks)

_simulate_raw.__module__ = 'hpv.models.tr4.four_progression_blocks_experiment_F'

