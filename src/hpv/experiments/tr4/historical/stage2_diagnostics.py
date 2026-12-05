"""Closed Tr4 orchestration; providers and numerical engines remain at their active locations."""
from __future__ import annotations
from importlib import import_module as _import_module

def _legacy():
    """Resolve original globals on use, avoiding import cycles and preserving mock destinations."""
    return _import_module('hpv.models.tr4.stage2_diagnostics')

def run(output):
    output = _legacy().Path(output)
    output.mkdir(parents=True, exist_ok=False)
    x, series, counts, den, beta, schedule = _legacy().references()
    targets = counts / den
    masks = {'female_registered': _legacy().np.ones((8, 5), bool)}
    masks['female_registered'][:, 1] = False
    masks['female_registered'][0, 4] = False
    masks['female_plus_CC2016'] = masks['female_registered'].copy()
    masks['female_plus_CC2016'][0, 4] = True
    beta_pairs = {'anchor2016': beta, 'half_anchor': _legacy().np.asarray(beta) * 0.5, 'double_anchor': _legacy().np.asarray(beta) * 2, 'unit_exploratory': (1.0, 1.0)}
    scenarios = {'central': (1.0, 1.0), 'Vf_half': (0.5, 1.0), 'Vf_double': (2.0, 1.0), 'Cf_half': (1.0, 0.5), 'Cf_double': (1.0, 2.0), 'both_half': (0.5, 0.5), 'both_double': (2.0, 2.0)}
    rows, summary, sensitivity_rows, matrices, checks = ([], [], [], {}, [])
    for bname, betas in beta_pairs.items():
        for scenario, (vf, cf) in scenarios.items():
            candidate = x.copy()
            candidate[0] *= vf
            candidate[4] *= cf
            prediction, check = _legacy().simulate(candidate, series, betas)
            checks.append(dict(beta=bname, scenario=scenario, **check))
            jac = _legacy().sensitivities(candidate, series, betas)
            scaled = jac * candidate / targets[:, :, None]
            relative = jac * candidate / prediction[:, :, None]
            for year in range(8):
                for k, indicator in enumerate(_legacy().INDICATORS):
                    rows.append([bname, scenario, 2016 + year, indicator, prediction[year, k], prediction[year, k] * 100000.0, prediction[year, k] * den[year, k], (prediction[year, k] - targets[year, k]) / targets[year, k]])
                    for j, name in enumerate(_legacy().NAMES):
                        sensitivity_rows.append([bname, scenario, 2016 + year, indicator, name, jac[year, k, j], scaled[year, k, j], relative[year, k, j]])
            for subset, mask in masks.items():
                matrix = scaled[mask]
                diagnostic = _legacy().matrix_diagnostics(matrix)
                matrices[f'{bname}/{scenario}/{subset}'] = diagnostic
                summary.append([bname, scenario, subset, len(matrix), diagnostic['rank_machine'], diagnostic['condition'], *diagnostic['singular_values']])
            male_constraint = (jac[:, 1, :] * den[:, 1, None] - 1.35 * jac[:, 0, :] * den[:, 0, None]) * candidate / counts[:, 1, None]
            matrices[f'{bname}/{scenario}/male_constraint_only'] = {'column_norms': _legacy().np.linalg.norm(male_constraint, axis=0).tolist()}
    stability = []
    for bname, betas in beta_pairs.items():
        baseline, _ = _legacy().simulate(x, series, betas)
        repeat, _ = _legacy().simulate(x, series, betas)
        tighter, _ = _legacy().simulate(x, series, betas, rtol=1e-11, atol=1e-14)
        js = [_legacy().sensitivities(x, series, betas, step=h) * x / targets[:, :, None] for h in (0.0005, 0.001, 0.002)]
        for j, name in enumerate(_legacy().NAMES):
            norm = _legacy().np.linalg.norm(js[1][:, :, j])
            stability.append([bname, name, _legacy().np.linalg.norm(js[0][:, :, j] - js[1][:, :, j]) / norm, _legacy().np.linalg.norm(js[2][:, :, j] - js[1][:, :, j]) / norm])
        checks.append({'beta': bname, 'repeat_max_abs': float(abs(baseline - repeat).max()), 'tight_tolerance_max_relative': float(_legacy().np.max(abs(tighter - baseline) / baseline))})
    observations = []
    for year in range(8):
        for k, name in enumerate(_legacy().INDICATORS):
            status = 'derived_factor_1.35' if k == 1 else 'reconstructed' if year == 0 and k == 4 else 'registered_female'
            observations.append([2016 + year, name, counts[year, k], den[year, k], targets[year, k], targets[year, k] * 100000.0, status])
    config = {'initial_reference': dict(zip(_legacy().NAMES, x.tolist())), 'betas': {k: list(map(float, v)) for k, v in beta_pairs.items()}, 'beta_provenance': 'anchor: incidence 2016 / force denominator at fixed central CI, computed once; half/double and unit: exploratory, not estimates', 'scenarios': scenarios, 'scenario_status': 'numerical exploratory factors, not confidence intervals', 'parameter_years': series.years.tolist(), 'parameters': {k: _legacy().np.asarray(v).tolist() for k, v in series.values.items()}, 'coverage_f': schedule.coverage_f.tolist(), 'rtol': 1e-09, 'atol': 1e-12, 'max_step': 0.05, 'finite_difference_relative_steps': [0.0005, 0.001, 0.002], 'method': 'LSODA', 'demography_mode': _legacy().MODE, 'closure': 'nonvaccinal at min(t,7); vaccination pinned per annual solve, including right endpoint', 'scaling': 'J_ij * local CI_j / observed normalized incidence_i; descriptive, not statistical weights', 'versions': {'python': _legacy().platform.python_version(), 'numpy': _legacy().np.__version__, 'scipy': _legacy().scipy.__version__}}
    _legacy().write_csv(output / 'observations.csv', ['year', 'indicator', 'count', 'denominator', 'normalized', 'per100k', 'status'], observations)
    _legacy().write_csv(output / 'predictions.csv', ['beta', 'scenario', 'year', 'indicator', 'normalized', 'per100k', 'equivalent_cases', 'relative_discrepancy'], rows)
    _legacy().write_csv(output / 'sensitivities.csv', ['beta', 'scenario', 'year', 'indicator', 'CI', 'absolute', 'target_scaled', 'elasticity'], sensitivity_rows)
    _legacy().write_csv(output / 'svd.csv', ['beta', 'scenario', 'subset', 'rows', 'rank_machine', 'condition', *[f's{i}' for i in range(1, 7)]], summary)
    _legacy().write_csv(output / 'step_stability.csv', ['beta', 'CI', 'half_step_relative_change', 'double_step_relative_change'], stability)
    for name, obj in (('configuration', config), ('diagnostics', matrices), ('numerical_checks', checks)):
        (output / f'{name}.json').write_text(_legacy().json.dumps(obj, indent=2, allow_nan=False), encoding='utf-8')
    return output
run.__module__ = 'hpv.models.tr4.stage2_diagnostics'

def _legacy_main():
    import argparse
    parser = argparse.ArgumentParser(description=_legacy().__doc__)
    parser.add_argument('--output', required=True)
    _legacy().run(parser.parse_args().output)

if __name__ == "__main__":
    _legacy_main()
