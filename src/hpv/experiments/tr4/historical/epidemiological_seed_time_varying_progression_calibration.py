"""Closed Tr4 orchestration; providers and numerical engines remain at their active locations."""
from __future__ import annotations
from importlib import import_module as _import_module

def _legacy():
    """Resolve original globals on use, avoiding import cycles and preserving mock destinations."""
    return _import_module('hpv.models.tr4.epidemiological_seed_time_varying_progression_calibration')

def snapshot(output):
    excluded = {_legacy().Path(_legacy().__file__).resolve(), _legacy().REPORT.resolve(), (_legacy().ROOT / 'src/hpv/models/tr4/epidemiological_seed_time_varying_progression_report.py').resolve(), (_legacy().ROOT / 'tests/test_tr4_epidemiological_seed_time_varying_progression.py').resolve()}
    result = {}
    for name in ('src', 'examples', 'tests', 'docs', 'results', 'MATLAB', 'Matlab'):
        directory = _legacy().ROOT / name
        if directory.exists():
            for p in directory.rglob('*'):
                if p.is_file() and '__pycache__' not in p.parts and (output not in p.parents) and (p.resolve() not in excluded):
                    result[p.relative_to(_legacy().ROOT).as_posix()] = _legacy().sha(p)
    return result
snapshot.__module__ = 'hpv.models.tr4.epidemiological_seed_time_varying_progression_calibration'

def verify_preservation(output):
    before = _legacy().load(output / 'preservation_before.json')
    changed = [p for p, h in before.items() if not (_legacy().ROOT / p).is_file() or _legacy().sha(_legacy().ROOT / p) != h]
    for name, directory in _legacy().REFERENCES.items():
        for file, h in _legacy().load(output / 'reference_manifest.json')[name].items():
            if _legacy().sha(directory / file) != h or _legacy().sha(output / name / file) != h:
                changed.append(name + '/' + file)
    if changed:
        raise RuntimeError('Historical files changed: ' + repr(changed))
    return dict(historical_files=len(before), all_unchanged=True, references_refitted=False, historical_M3_refitted=False)
verify_preservation.__module__ = 'hpv.models.tr4.epidemiological_seed_time_varying_progression_calibration'

def prepare_directory(output):
    output = _legacy().Path(output).resolve()
    output.mkdir(parents=True, exist_ok=False)
    _legacy().write_json(output / 'preservation_before.json', _legacy().snapshot(output))
    _legacy().shutil.copy2(_legacy().PROTOCOL, output / 'protocol_frozen.md')
    manifest = {}
    for name, directory in _legacy().REFERENCES.items():
        destination = output / name
        destination.mkdir()
        manifest[name] = {}
        for p in directory.iterdir():
            if p.is_file():
                _legacy().shutil.copy2(p, destination / p.name)
                manifest[name][p.name] = _legacy().sha(p)
    _legacy().write_json(output / 'reference_manifest.json', manifest)
    inputs, central = _legacy().prepare_inputs()
    starts = _legacy().initializations()
    _legacy().write_json(output / 'execution_contract.json', dict(model='D_M3_zero_Vf0_epidemiological_seeds', names=_legacy().NAMES, free_parameters=10, conditioning=_legacy().asdict(inputs.conditioning), central_epidemiological_seed=central.fixed, central_full_seed_state=central.initial, seeds=[dict(label=l, theta=t) for l, t in starts], budget=_legacy().BUDGET, no_prevalence_residuals_or_priors=True, selection_rule=_legacy().m3.SELECTION, method='least_squares/trf, linear loss, LSODA', rtol=1e-09, atol=1e-12, max_step=0.2, optimizer=dict(ftol=1e-07, xtol=1e-07, gtol=1e-06), coordinate_scales=_legacy().m3.COORDINATE_SCALES, rate_encoding_scales=_legacy().m3.RATE_SCALES, created_utc=_legacy().datetime.now(_legacy().timezone.utc).isoformat(), versions=dict(python=_legacy().platform.python_version(), numpy=_legacy().np.__version__, scipy=_legacy().scipy.__version__)))
    _legacy().write_json(output / 'central_seed_source.json', central.source)
    _legacy().write_json(output / 'historical_rate_seed_sources.json', {str(p.relative_to(_legacy().ROOT)): _legacy().sha(p) for p in (_legacy().REFERENCES['reference_B'] / 'selected_solution.json', _legacy().REFERENCES['reference_C'] / 'selected_solution.json', _legacy().HISTORICAL_M3 / 'selected_solution.json', _legacy().zero.REFERENCE_ROOT / 'common_configuration.json')})
    print(dict(event='prepared', output=str(output)), flush=True)
prepare_directory.__module__ = 'hpv.models.tr4.epidemiological_seed_time_varying_progression_calibration'

def run(output):
    output = _legacy().Path(output).resolve()
    expected = {'preservation_before.json', 'protocol_frozen.md', 'reference_manifest.json', 'execution_contract.json', 'central_seed_source.json', 'historical_rate_seed_sources.json', 'focused_tests.txt', 'preflight_budget.json', *_legacy().REFERENCES}
    if {p.name for p in output.iterdir()} != expected:
        raise FileExistsError('Prepared directory with passed tests required; no overwrite')
    preflight = _legacy().load(output / 'preflight_budget.json')
    if not preflight['tests_passed'] or preflight['elapsed_seconds'] >= 60:
        raise RuntimeError('Focused tests failed or reserve exhausted')
    inputs, central = _legacy().prepare_inputs()
    starts = _legacy().initializations()
    frozen = _legacy().load(output / 'execution_contract.json')
    assert frozen['names'] == list(_legacy().NAMES) and frozen['conditioning'] == _legacy().asdict(inputs.conditioning)
    for (label, theta), row in zip(starts, frozen['seeds']):
        assert label == row['label']
        _legacy().np.testing.assert_array_equal(theta, row['theta'])
    for name in ('observations_all_fit.csv', 'scales.csv', 'external_input_nodes.csv', 'scientific_and_effective_weights.csv'):
        _legacy().shutil.copy2(_legacy().zero.REFERENCE_ROOT / name, output / name)
    source_files = [_legacy().Path(_legacy().__file__), _legacy().PROTOCOL, _legacy().ROOT / 'src/hpv/models/tr4/epidemiological_seed_time_varying_progression_report.py', _legacy().ROOT / 'tests/test_tr4_epidemiological_seed_time_varying_progression.py', _legacy().ROOT / 'src/hpv/models/tr4/time_varying_progression_calibration.py', _legacy().ROOT / 'src/hpv/models/tr4/equations.py', _legacy().ROOT / 'src/hpv/parameters/initial_conditions.py']
    _legacy().write_json(output / 'source_hashes.json', {p.relative_to(_legacy().ROOT).as_posix(): _legacy().sha(p) for p in source_files})
    model = output / 'D_epidemiological_seed_M3'
    model.mkdir(exist_ok=False)
    _legacy().write_json(model / 'configuration.json', frozen)
    budget = _legacy().m3.m1.Budget(max_simulations=6600, seconds=1320.0)
    evaluator = _legacy().m3.Evaluator(inputs, 'B_temporal', budget)
    records = []
    candidates = []
    for order, (label, seed) in enumerate(starts):
        before, started = (budget.simulations, _legacy().time.perf_counter())
        evaluator.start_limit = min(6600, before + 1100)
        current, final, blocks = (seed.copy(), None, [])
        print(dict(event='start', label=label, simulations=before), flush=True)
        for name, indices, nfev in zip(('CI', 'rates', 'joint'), (range(3), range(3, 10), range(10)), (10, 15, 80)):
            record, item = _legacy().m3.optimize_block(evaluator, current, indices, name, nfev)
            blocks.append(record)
            if item is not None:
                current, final = (item['theta'], item)
            if record['numerical_failure'] or budget.simulations >= evaluator.start_limit or _legacy().time.perf_counter() - budget.started >= 1320:
                break
        record = dict(label=label, order=order, theta_initial=seed, theta=final['theta'] if final else None, J_bal=final['J'] if final else None, success=bool(blocks[-1]['label'] == 'joint' and blocks[-1]['success']), status=blocks[-1]['status'], message=blocks[-1]['message'], blocks=blocks, actual_simulations=budget.simulations - before, elapsed_seconds=_legacy().time.perf_counter() - started)
        records.append(record)
        _legacy().write_json(model / f'start_{label}.json', record)
        if final is not None:
            candidates.append((record, final))
        print(dict(event='end', label=label, J=record['J_bal'], converged=record['success'], simulations=record['actual_simulations']), flush=True)
        if budget.simulations >= 6600 or _legacy().time.perf_counter() - budget.started >= 1320:
            for j, (l, t) in enumerate(starts[order + 1:], order + 1):
                records.append(dict(label=l, order=j, theta_initial=t, theta=None, J_bal=None, success=False, status=0, message='Not started: global budget exhausted', blocks=[], actual_simulations=0, elapsed_seconds=0.0))
            break
    _legacy().write_json(model / 'multistart.json', records)
    _legacy().write_json(model / 'evaluation_log.json', evaluator.log)
    _legacy().write_json(model / 'computational_budget.json', dict(actual_simulations=budget.simulations, elapsed_seconds=_legacy().time.perf_counter() - budget.started, failed_simulations=evaluator.failed_simulations, cache_hits=evaluator.cache_hits, completed_rhs_calls=evaluator.rhs_calls, completed_annual_intervals=evaluator.completed_annual_intervals, declared=_legacy().BUDGET))
    if not candidates:
        raise RuntimeError('No admissible candidate')
    diagnostic = _legacy().m3.m1.Budget(max_simulations=120 - preflight['actual_simulations'], seconds=60 - preflight['elapsed_seconds'])
    checked, precision = ([], [])
    for record, item in sorted(candidates, key=lambda p: (not p[0]['success'], p[1]['J'], p[0]['order'])):
        try:
            diagnostic.reserve()
            strict = _legacy().simulate(item['theta'], inputs, rtol=1e-11, atol=1e-14, dense=True, check_quadrature=True, budget=diagnostic)
            delta = float(abs(strict['counts'] - item['result']['counts']).max())
            norm = float((abs(strict['counts'] - item['result']['counts']) / inputs.observations.scales).max())
            passed = norm <= 1e-05 and strict['checks']['max_quadrature_error_normalized'] <= 1e-08
            values = _legacy().w.objectives(strict['counts'], inputs.observations, 'B_temporal')
            precision.append(dict(label=record['label'], passed=passed, max_difference_cases=delta, max_difference_scale=norm, checks=strict['checks'], **values))
            if passed:
                checked.append((record, item['theta'], strict, values))
        except (RuntimeError, ValueError, FloatingPointError, OverflowError) as exc:
            precision.append(dict(label=record['label'], passed=False, message=str(exc)))
    _legacy().write_json(model / 'candidate_precision_checks.json', precision)
    if not checked:
        raise RuntimeError('No strictly verified candidate')
    checked.sort(key=lambda p: (not p[0]['success'], p[3]['J_bal'], p[0]['order']))
    record, theta, result, values = checked[0]
    selected = dict(model='D_M3_zero_Vf0_epidemiological_seeds', theta=dict(zip(_legacy().NAMES, map(float, theta))), label=record['label'], converged=record['success'], provisional=not record['success'], selection_rule=_legacy().m3.SELECTION, status='Numerical descriptive candidate; epidemiological acceptance not established', **values, frozen_utc=_legacy().datetime.now(_legacy().timezone.utc).isoformat())
    _legacy().write_json(model / 'selected_solution.json', selected)
    _legacy().m3._save_outcome(model, theta, inputs, result, 'B_temporal')
    _legacy().write_json(model / 'numerical_checks.json', result['checks'])
    _legacy().write_json(model / 'scientific_diagnostics.json', _legacy().m3.scientific_diagnostics(theta, inputs, result))
    try:
        ident = _legacy().m3.focal_identifiability(theta, inputs, 'B_temporal', diagnostic)
    except (RuntimeError, ValueError, FloatingPointError, OverflowError) as exc:
        ident = dict(status='incomplete', message=str(exc))
    _legacy().write_json(model / 'identifiability.json', ident)
    _legacy().write_json(model / 'diagnostic_budget.json', dict(actual_simulations=diagnostic.simulations + preflight['actual_simulations'], elapsed_seconds=_legacy().time.perf_counter() - diagnostic.started + preflight['elapsed_seconds'], preflight=preflight, post_search_simulations=diagnostic.simulations, max_simulations=120, max_seconds=60.0, scope='Focused fixed-trajectory checks, strict candidates and one local 10-parameter Jacobian; no broad sensitivity'))
    _legacy().write_csv(model / 'candidate_parameters.csv', ['label', 'converged', 'J_bal', *_legacy().NAMES], [[r['label'], r['success'], v['J_bal'], *t] for r, t, _, v in checked])
    _legacy().write_json(model / 'selection_freeze_manifest.json', {n: _legacy().sha(model / n) for n in ('configuration.json', 'selected_solution.json', 'annual_predictions_2016_2023.csv', 'initial_conditions.csv', 'numerical_checks.json')})
    from hpv.models.tr4.epidemiological_seed_time_varying_progression_report import write_report
    write_report(output, _legacy().REPORT)
    _legacy().write_json(output / 'preservation_checks.json', _legacy().verify_preservation(output))
    print(dict(event='completed', output=str(output), selected=selected), flush=True)
run.__module__ = 'hpv.models.tr4.epidemiological_seed_time_varying_progression_calibration'

def _legacy_main():
    p = _legacy().argparse.ArgumentParser(description=_legacy().__doc__)
    p.add_argument('--output', required=True)
    p.add_argument('--prepare-only', action='store_true')
    args = p.parse_args()
    if args.prepare_only:
        _legacy().prepare_directory(args.output)
    else:
        _legacy().run(args.output)

if __name__ == "__main__":
    _legacy_main()
