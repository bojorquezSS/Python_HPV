"""Closed Tr4 orchestration; providers and numerical engines remain at their active locations."""
from __future__ import annotations
from importlib import import_module as _import_module

def _legacy():
    """Resolve original globals on use, avoiding import cycles and preserving mock destinations."""
    return _import_module('hpv.models.tr4.zero_initial_vaccination_calibration')

def snapshot(output):
    excluded = {_legacy().REPORT.resolve(), _legacy().Path(_legacy().__file__).resolve(), (_legacy().ROOT / 'src/hpv/models/tr4/zero_initial_vaccination_report.py').resolve(), (_legacy().ROOT / 'tests/test_tr4_zero_initial_vaccination.py').resolve()}
    result = {}
    for name in ('src', 'examples', 'tests', 'docs', 'results', 'MATLAB', 'Matlab'):
        directory = _legacy().ROOT / name
        if not directory.exists():
            continue
        for p in directory.rglob('*'):
            if p.is_file() and '__pycache__' not in p.parts and (output not in p.parents) and (p.resolve() not in excluded):
                result[p.relative_to(_legacy().ROOT).as_posix()] = _legacy().sha(p)
    return result
snapshot.__module__ = 'hpv.models.tr4.zero_initial_vaccination_calibration'

def prepare_directory(output):
    output = _legacy().Path(output).resolve()
    output.mkdir(parents=True, exist_ok=False)
    _legacy().write_json(output / 'preservation_before.json', _legacy().snapshot(output))
    with (output / 'protocol_frozen.md').open('x', encoding='utf-8') as f:
        f.write(_legacy().CONTRACT.read_text(encoding='utf-8'))
    ref = output / 'M1_B_reference'
    ref.mkdir()
    manifest = {}
    for p in _legacy().REFERENCE.iterdir():
        if p.is_file():
            _legacy().shutil.copy2(p, ref / p.name)
            manifest[p.name] = _legacy().sha(p)
    _legacy().write_json(output / 'reference_manifest.json', manifest)
    print(_legacy().json.dumps(dict(event='prepared', output=str(output)), ensure_ascii=True), flush=True)
prepare_directory.__module__ = 'hpv.models.tr4.zero_initial_vaccination_calibration'

def verify_preservation(output):
    before = _legacy().load(output / 'preservation_before.json')
    changed = [p for p, h in before.items() if not (_legacy().ROOT / p).is_file() or _legacy().sha(_legacy().ROOT / p) != h]
    manifest = _legacy().load(output / 'reference_manifest.json')
    for p, h in manifest.items():
        if _legacy().sha(_legacy().REFERENCE / p) != h or _legacy().sha(output / 'M1_B_reference' / p) != h:
            changed.append('reference:' + p)
    if changed:
        raise RuntimeError('Historical files changed: ' + repr(changed))
    return dict(historical_files=len(before), all_unchanged=True, reference_files=len(manifest), reference_refitted=False)
verify_preservation.__module__ = 'hpv.models.tr4.zero_initial_vaccination_calibration'

def run_single(output, inputs, starts, preflight):
    _legacy().require_zero(inputs)
    output.mkdir(exist_ok=False)
    _legacy().write_json(output / 'configuration.json', dict(arm='B_temporal', variant='Vf0_zero', names=_legacy().NAMES, conditioning=_legacy().asdict(inputs.conditioning), budget=_legacy().BUDGET, seeds=[dict(label=l, theta=t) for l, t in starts], selection_rule=_legacy().w.SELECTION, rtol=1e-09, atol=1e-12, max_step=0.2, loss='linear', method='trf / LSODA', coordinate_scales=_legacy().m1.COORDINATE_SCALES, rate_encoding_scales=_legacy().m1.RATE_SCALES))
    budget = _legacy().m1.Budget(max_simulations=6000, seconds=1200.0)
    evaluator = _legacy().w.Evaluator(inputs, 'B_temporal', budget)
    records, candidates = ([], [])
    for order, (label, seed) in enumerate(starts):
        before, started = (budget.simulations, _legacy().time.perf_counter())
        evaluator.start_limit = min(budget.max_simulations, before + 1000)
        current, final, blocks = (seed.copy(), None, [])
        print(_legacy().json.dumps(dict(event='start', label=label, simulations=before)), flush=True)
        for name, indices, nfev in zip(('A_CI', 'B_rates', 'C_joint'), (range(3), range(3, 9), range(9)), (10, 15, 80)):
            record, item = _legacy().w.optimize_block(evaluator, current, indices, name, nfev)
            blocks.append(record)
            if item is not None:
                final, current = (item, item['theta'])
            if record['numerical_failure'] or budget.simulations >= evaluator.start_limit or _legacy().time.perf_counter() - budget.started >= budget.seconds:
                break
        joint = blocks[-1] if blocks[-1]['label'] == 'C_joint' else None
        record = dict(label=label, order=order, theta_initial=seed, theta=final['theta'] if final else None, J_bal=final['J'] if final else None, success=bool(joint and joint['success']), status=joint['status'] if joint else blocks[-1]['status'], message=joint['message'] if joint else blocks[-1]['message'], blocks=blocks, actual_simulations=budget.simulations - before, elapsed_seconds=_legacy().time.perf_counter() - started)
        records.append(record)
        if final is not None:
            candidates.append((record, final))
        _legacy().write_json(output / f'start_{label}.json', record)
        print(_legacy().json.dumps(dict(event='end', label=label, J=record['J_bal'], converged=record['success'], simulations=record['actual_simulations'])), flush=True)
        if budget.simulations >= 6000 or _legacy().time.perf_counter() - budget.started >= 1200:
            for remaining_order, (remaining_label, remaining_seed) in enumerate(starts[order + 1:], order + 1):
                records.append(dict(label=remaining_label, order=remaining_order, theta_initial=remaining_seed, theta=None, J_bal=None, success=False, status=0, message='Not started: global budget exhausted', blocks=[], actual_simulations=0, elapsed_seconds=0.0))
            break
    _legacy().write_json(output / 'multistart.json', records)
    _legacy().write_json(output / 'evaluation_log.json', evaluator.log)
    _legacy().write_json(output / 'computational_budget.json', dict(actual_simulations=budget.simulations, elapsed_seconds=_legacy().time.perf_counter() - budget.started, failed_simulations=evaluator.failed_simulations, completed_annual_intervals=evaluator.completed_annual_intervals, completed_rhs_calls=evaluator.rhs_calls, cache_hits=evaluator.cache_hits, declared=_legacy().BUDGET, accounting='One full eight-year trajectory; failed trajectories count'))
    if not candidates:
        raise RuntimeError('No admissible candidate; records retained')
    diagnostic = _legacy().m1.Budget(max_simulations=120 - preflight['actual_simulations'], seconds=60.0 - preflight['elapsed_seconds'])
    checked, precision = ([], [])
    for record, item in sorted(candidates, key=lambda p: (not p[0]['success'], p[1]['J'], p[0]['order'])):
        try:
            diagnostic.reserve()
            strict = _legacy().simulate(item['theta'], inputs, rtol=1e-11, atol=1e-14, dense=True, check_quadrature=True, budget=diagnostic)
            delta = float(_legacy().np.max(_legacy().np.abs(strict['counts'] - item['result']['counts']) / inputs.observations.scales))
            passed = delta <= 1e-05 and strict['checks']['max_quadrature_error_normalized'] <= 1e-08
            values = _legacy().w.objectives(strict['counts'], inputs.observations, 'B_temporal')
            precision.append(dict(label=record['label'], passed=passed, max_difference_scale=delta, max_difference_cases=float(_legacy().np.max(_legacy().np.abs(strict['counts'] - item['result']['counts']))), checks=strict['checks'], **values))
            if passed:
                checked.append((record, item['theta'], strict, values))
        except (RuntimeError, ValueError, FloatingPointError, OverflowError) as exc:
            precision.append(dict(label=record['label'], passed=False, message=str(exc)))
    _legacy().write_json(output / 'candidate_precision_checks.json', precision)
    if not checked:
        raise RuntimeError('No strictly verified candidate')
    checked.sort(key=lambda p: (not p[0]['success'], p[3]['J_bal'], p[0]['order']))
    record, theta, result, values = checked[0]
    selected = dict(arm='B_temporal', variant='Vf0_zero', label=record['label'], theta=dict(zip(_legacy().NAMES, map(float, theta))), converged=record['success'], status='Numerical candidate; epidemiological acceptance not established', provisional=not record['success'], selection_rule=_legacy().w.SELECTION, **values, frozen_utc=_legacy().datetime.now(_legacy().timezone.utc).isoformat())
    _legacy().write_json(output / 'selected_solution.json', selected)
    _legacy().w._save_outcome(output, theta, inputs, result, 'B_temporal')
    _legacy().write_json(output / 'numerical_checks.json', result['checks'])
    _legacy().write_json(output / 'scientific_diagnostics.json', _legacy().w.scientific_diagnostics(theta, inputs, result))
    try:
        ident = _legacy().w.focal_identifiability(theta, inputs, 'B_temporal', diagnostic)
    except (RuntimeError, ValueError, FloatingPointError, OverflowError) as exc:
        ident = dict(status='Local diagnostic incomplete', message=str(exc))
    _legacy().write_json(output / 'identifiability.json', ident)
    _legacy().write_csv(output / 'candidate_parameters.csv', ['label', 'joint_converged', 'J_bal', 'J_raw', 'J_uniform', *_legacy().NAMES], [[r['label'], r['success'], v['J_bal'], v['J_raw'], v['J_uniform'], *t] for r, t, _, v in checked])
    _legacy().write_json(output / 'diagnostic_budget.json', dict(actual_simulations=diagnostic.simulations + preflight['actual_simulations'], elapsed_seconds=_legacy().time.perf_counter() - diagnostic.started + preflight['elapsed_seconds'], preflight=preflight, post_search_simulations=diagnostic.simulations, max_simulations=120, max_seconds=60.0, scope='Focused tests, frozen-reference reproduction, strict checks and one local Jacobian; no refitting'))
    frozen = ('configuration.json', 'selected_solution.json', 'annual_predictions_2016_2023.csv', 'initial_conditions.csv', 'numerical_checks.json')
    _legacy().write_json(output / 'selection_freeze_manifest.json', {n: _legacy().sha(output / n) for n in frozen})
    return selected
run_single.__module__ = 'hpv.models.tr4.zero_initial_vaccination_calibration'

def run(output):
    output = _legacy().Path(output).resolve()
    required = {'preservation_before.json', 'protocol_frozen.md', 'reference_manifest.json', 'M1_B_reference', 'focused_tests.txt', 'preflight_budget.json'}
    if set((p.name for p in output.iterdir())) != required:
        raise FileExistsError('Prepared new directory and passed focused tests required; no overwriting')
    preflight = _legacy().load(output / 'preflight_budget.json')
    if not preflight['tests_passed'] or preflight['actual_simulations'] >= 120 or preflight['elapsed_seconds'] >= 60:
        raise RuntimeError('Focused tests failed or diagnostic reserve exhausted')
    inputs = _legacy().prepare_inputs()
    starts = _legacy().seeds(inputs)
    _legacy().write_json(output / 'common_configuration.json', dict(design='Descriptive 2016-2023; all 31 used; no independent validation', variant='Vf0_zero', names=_legacy().NAMES, conditioning=_legacy().asdict(inputs.conditioning), budget=_legacy().BUDGET, seeds=[dict(label=l, theta=t) for l, t in starts], rng_seed=20261110, normalization='J_bal', versions=dict(python=_legacy().platform.python_version(), numpy=_legacy().np.__version__, scipy=_legacy().scipy.__version__), reference=str(_legacy().REFERENCE.relative_to(_legacy().ROOT)), only_scientific_change='Vf0=0, Sf0 and simplex balance updated'))
    for name in ('observations_all_fit.csv', 'scales.csv', 'external_input_nodes.csv', 'scientific_and_effective_weights.csv'):
        _legacy().shutil.copy2(_legacy().REFERENCE_ROOT / name, output / name)
    _legacy().write_json(output / 'input_provenance.json', inputs.provenance)
    files = [_legacy().Path(_legacy().__file__), _legacy().ROOT / 'src/hpv/models/tr4/zero_initial_vaccination_report.py', _legacy().ROOT / 'tests/test_tr4_zero_initial_vaccination.py', _legacy().CONTRACT, _legacy().ROOT / 'src/hpv/models/tr4/temporal_weighted_calibration.py', _legacy().ROOT / 'src/hpv/models/tr4/time_varying_beta_calibration.py', _legacy().ROOT / 'src/hpv/models/tr4/equations.py']
    _legacy().write_json(output / 'source_hashes.json', {str(p.relative_to(_legacy().ROOT)): _legacy().sha(p) for p in files})
    selected = _legacy().run_single(output / 'M1_Vf0_zero', inputs, starts, preflight)
    from hpv.models.tr4.zero_initial_vaccination_report import write_report
    write_report(output, _legacy().REPORT)
    _legacy().write_json(output / 'preservation_checks.json', _legacy().verify_preservation(output))
    print(_legacy().json.dumps(dict(event='completed', output=str(output), selected=selected), ensure_ascii=True), flush=True)
    return selected
run.__module__ = 'hpv.models.tr4.zero_initial_vaccination_calibration'

def _legacy_main():
    import argparse
    parser = argparse.ArgumentParser(description=_legacy().__doc__)
    parser.add_argument('--output', required=True)
    parser.add_argument('--prepare-only', action='store_true')
    args = parser.parse_args()
    if args.prepare_only:
        _legacy().prepare_directory(_legacy().Path(args.output))
    else:
        _legacy().run(_legacy().Path(args.output))

if __name__ == "__main__":
    _legacy_main()
