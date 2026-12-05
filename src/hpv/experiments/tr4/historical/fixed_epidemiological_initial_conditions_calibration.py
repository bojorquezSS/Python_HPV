"""Closed Tr4 orchestration; providers and numerical engines remain at their active locations."""
from __future__ import annotations
from importlib import import_module as _import_module

def _legacy():
    """Resolve original globals on use, avoiding import cycles and preserving mock destinations."""
    return _import_module('hpv.models.tr4.fixed_epidemiological_initial_conditions_calibration')

def snapshot(output):
    excluded = {_legacy().Path(_legacy().__file__).resolve(), _legacy().REPORT.resolve(), (_legacy().ROOT / 'src/hpv/models/tr4/fixed_epidemiological_initial_conditions_report.py').resolve(), (_legacy().ROOT / 'tests/test_tr4_fixed_epidemiological_initial_conditions.py').resolve()}
    result = {}
    for name in ('src', 'examples', 'tests', 'docs', 'results', 'MATLAB', 'Matlab'):
        directory = _legacy().ROOT / name
        if directory.exists():
            for p in directory.rglob('*'):
                if p.is_file() and '__pycache__' not in p.parts and (output not in p.parents) and (p.resolve() not in excluded):
                    result[p.relative_to(_legacy().ROOT).as_posix()] = _legacy().sha(p)
    return result
snapshot.__module__ = 'hpv.models.tr4.fixed_epidemiological_initial_conditions_calibration'

def verify_preservation(output):
    before = _legacy().load(output / 'preservation_before.json')
    changed = [p for p, h in before.items() if not (_legacy().ROOT / p).is_file() or _legacy().sha(_legacy().ROOT / p) != h]
    for name, directory in (('reference_A', _legacy().REFERENCE_A), ('reference_B', _legacy().REFERENCE_B)):
        for file, h in _legacy().load(output / 'reference_manifest.json')[name].items():
            if _legacy().sha(directory / file) != h or _legacy().sha(output / name / file) != h:
                changed.append(name + '/' + file)
    if changed:
        raise RuntimeError('Historical changes: ' + repr(changed))
    return dict(all_unchanged=True, historical_files=len(before), references_refitted=False)
verify_preservation.__module__ = 'hpv.models.tr4.fixed_epidemiological_initial_conditions_calibration'

def prepare_directory(output):
    output = _legacy().Path(output).resolve()
    output.mkdir(parents=True, exist_ok=False)
    _legacy().write_json(output / 'preservation_before.json', _legacy().snapshot(output))
    _legacy().shutil.copy2(_legacy().PROTOCOL, output / 'protocol_frozen.md')
    manifests = {}
    for name, directory in (('reference_A', _legacy().REFERENCE_A), ('reference_B', _legacy().REFERENCE_B)):
        dest = output / name
        dest.mkdir()
        manifests[name] = {}
        for p in directory.iterdir():
            if p.is_file():
                _legacy().shutil.copy2(p, dest / p.name)
                manifests[name][p.name] = _legacy().sha(p)
    _legacy().write_json(output / 'reference_manifest.json', manifests)
    inputs = _legacy().prepare_inputs()
    starts = _legacy().initializations()
    _legacy().write_json(output / 'execution_contract.json', dict(names=_legacy().NAMES, free_parameters=6, all_initial_conditions_fixed=True, initial_state=inputs.initial, conditioning=_legacy().asdict(inputs.conditioning), budget=_legacy().BUDGET, seeds=[dict(label=l, theta=t) for l, t in starts], selection_rule=_legacy().w.SELECTION, method='least_squares/trf, linear loss, LSODA', rtol=1e-09, atol=1e-12, max_step=0.2, optimizer=dict(ftol=1e-07, xtol=1e-07, gtol=1e-06), coordinate_scales=_legacy().COORDINATE_SCALES, rate_encoding_scales=_legacy().RATE_SCALES, created_utc=_legacy().datetime.now(_legacy().timezone.utc).isoformat(), versions=dict(python=_legacy().platform.python_version(), numpy=_legacy().np.__version__, scipy=_legacy().scipy.__version__)))
    _legacy().write_json(output / 'central_initial_conditions_source.json', inputs.source)
    print(_legacy().json.dumps(dict(event='prepared', output=str(output)), ensure_ascii=True), flush=True)
prepare_directory.__module__ = 'hpv.models.tr4.fixed_epidemiological_initial_conditions_calibration'

def run(output):
    output = _legacy().Path(output).resolve()
    allowed = {'preservation_before.json', 'protocol_frozen.md', 'reference_A', 'reference_B', 'reference_manifest.json', 'execution_contract.json', 'central_initial_conditions_source.json', 'focused_tests.txt', 'preflight_budget.json'}
    optional = {'focused_tests_initial_attempt.txt', 'preflight_budget_initial_attempt.json'}
    present = set((p.name for p in output.iterdir()))
    if not allowed.issubset(present) or present - allowed - optional:
        raise FileExistsError('New prepared directory with passed tests required')
    preflight = _legacy().load(output / 'preflight_budget.json')
    if not preflight['tests_passed'] or preflight['elapsed_seconds'] >= 60:
        raise RuntimeError('Focused checks failed or reserve exhausted')
    inputs = _legacy().prepare_inputs()
    starts = _legacy().initializations()
    assert _legacy().load(output / 'execution_contract.json')['initial_state'] == list(inputs.initial)
    for file in ('observations_all_fit.csv', 'scales.csv', 'scientific_and_effective_weights.csv', 'external_input_nodes.csv'):
        _legacy().shutil.copy2(_legacy().zero.REFERENCE_ROOT / file, output / file)
    source_files = [_legacy().Path(_legacy().__file__), _legacy().PROTOCOL, _legacy().ROOT / 'src/hpv/models/tr4/fixed_epidemiological_initial_conditions_report.py', _legacy().ROOT / 'tests/test_tr4_fixed_epidemiological_initial_conditions.py', _legacy().Path(_legacy().central_ci.__file__), _legacy().ROOT / 'src/hpv/models/tr4/equations.py', _legacy().ROOT / 'src/hpv/models/tr4/temporal_weighted_calibration.py']
    _legacy().write_json(output / 'source_hashes.json', {p.relative_to(_legacy().ROOT).as_posix(): _legacy().sha(p) for p in source_files})
    model = output / 'fixed_CI_M1'
    model.mkdir(exist_ok=False)
    _legacy().write_json(model / 'configuration.json', _legacy().load(output / 'execution_contract.json'))
    budget = _legacy().m1.Budget(max_simulations=6000, seconds=1200.0)
    evaluator = _legacy().Evaluator(inputs, budget)
    records = []
    candidates = []
    for order, (label, seed) in enumerate(starts):
        before, started = (budget.simulations, _legacy().time.perf_counter())
        evaluator.start_limit = min(6000, before + 1000)
        current = seed.copy()
        final = None
        blocks = []
        print(_legacy().json.dumps(dict(event='start', label=label, simulations=before)), flush=True)
        for block, nfev in zip(('rates', 'joint_six_rates'), (15, 80)):
            record, item = _legacy().optimize_block(evaluator, current, block, nfev)
            blocks.append(record)
            if item is not None:
                current, final = (item['theta'], item)
            if record['numerical_failure'] or budget.simulations >= evaluator.start_limit or _legacy().time.perf_counter() - budget.started >= 1200:
                break
        record = dict(label=label, order=order, theta_initial=seed, theta=final['theta'] if final else None, J_bal=final['J'] if final else None, success=bool(blocks[-1]['label'] == 'joint_six_rates' and blocks[-1]['success']), message=blocks[-1]['message'], status=blocks[-1]['status'], blocks=blocks, actual_simulations=budget.simulations - before, elapsed_seconds=_legacy().time.perf_counter() - started)
        records.append(record)
        _legacy().write_json(model / f'start_{label}.json', record)
        if final is not None:
            candidates.append((record, final))
        print(_legacy().json.dumps(dict(event='end', label=label, J=record['J_bal'], converged=record['success'], simulations=record['actual_simulations'])), flush=True)
        if budget.simulations >= 6000 or _legacy().time.perf_counter() - budget.started >= 1200:
            for j, (l, t) in enumerate(starts[order + 1:], order + 1):
                records.append(dict(label=l, order=j, theta_initial=t, theta=None, J_bal=None, success=False, message='Not started: global budget exhausted', status=0, blocks=[], actual_simulations=0, elapsed_seconds=0.0))
            break
    _legacy().write_json(model / 'multistart.json', records)
    _legacy().write_json(model / 'evaluation_log.json', evaluator.log)
    _legacy().write_json(model / 'computational_budget.json', dict(actual_simulations=budget.simulations, elapsed_seconds=_legacy().time.perf_counter() - budget.started, failed_simulations=evaluator.failed, cache_hits=evaluator.cache_hits, initial_state_verifications=evaluator.initial_checks, declared=_legacy().BUDGET))
    if not candidates:
        raise RuntimeError('No admissible candidate')
    diagnostic = _legacy().m1.Budget(max_simulations=120 - preflight['actual_simulations'], seconds=60 - preflight['elapsed_seconds'])
    checked = []
    precision = []
    for record, item in sorted(candidates, key=lambda p: (not p[0]['success'], p[1]['J'], p[0]['order'])):
        try:
            diagnostic.reserve()
            strict = _legacy().simulate(item['theta'], inputs, rtol=1e-11, atol=1e-14, dense=True, check_quadrature=True, budget=diagnostic)
            delta = float(abs(strict['counts'] - item['result']['counts']).max())
            relative = float((abs(strict['counts'] - item['result']['counts']) / inputs.observations.scales).max())
            passed = relative <= 1e-05 and strict['checks']['max_quadrature_error_normalized'] <= 1e-08
            values = _legacy().w.objectives(strict['counts'], inputs.observations, 'B_temporal')
            precision.append(dict(label=record['label'], passed=passed, max_difference_cases=delta, max_difference_scale=relative, checks=strict['checks'], **values))
            if passed:
                checked.append((record, item['theta'], strict, values))
        except (RuntimeError, ValueError, FloatingPointError, OverflowError) as exc:
            precision.append(dict(label=record['label'], passed=False, message=str(exc)))
    _legacy().write_json(model / 'candidate_precision_checks.json', precision)
    if not checked:
        raise RuntimeError('No strictly verified candidate')
    checked.sort(key=lambda p: (not p[0]['success'], p[3]['J_bal'], p[0]['order']))
    record, theta, result, values = checked[0]
    selected = dict(model='M1_fixed_epidemiological_CI', theta=dict(zip(_legacy().NAMES, map(float, theta))), label=record['label'], converged=record['success'], provisional=not record['success'], selection_rule=_legacy().w.SELECTION, status='Numerical candidate conditional on fixed CI; scientific plausibility not established', **values, frozen_utc=_legacy().datetime.now(_legacy().timezone.utc).isoformat())
    _legacy().write_json(model / 'selected_solution.json', selected)
    _legacy().save_outcome(model, theta, inputs, result)
    _legacy().write_json(model / 'numerical_checks.json', result['checks'])
    science = _legacy().w.scientific_diagnostics(_legacy().expand(theta, inputs), inputs.base, result)
    science.update(all_CI_fixed=True, free_parameter_names=_legacy().NAMES, numerical_boundary_flags={n: bool(theta[j] <= 1e-08) for j, n in enumerate(_legacy().NAMES)})
    _legacy().write_json(model / 'scientific_diagnostics.json', science)
    try:
        ident = _legacy().local_identifiability(theta, inputs, diagnostic)
    except (RuntimeError, ValueError, FloatingPointError, OverflowError) as exc:
        ident = dict(status='incomplete', message=str(exc))
    _legacy().write_json(model / 'identifiability.json', ident)
    _legacy().write_json(model / 'diagnostic_budget.json', dict(actual_simulations=diagnostic.simulations + preflight['actual_simulations'], elapsed_seconds=_legacy().time.perf_counter() - diagnostic.started + preflight['elapsed_seconds'], preflight=preflight, post_search_simulations=diagnostic.simulations, max_simulations=120, max_seconds=60.0, scope='Focused tests, frozen-reference reproductions, strict checks, one local six-rate Jacobian; no CI perturbations'))
    _legacy().write_csv(model / 'candidate_parameters.csv', ['label', 'converged', 'J_bal', *_legacy().NAMES], [[r['label'], r['success'], v['J_bal'], *t] for r, t, _, v in checked])
    _legacy().write_json(model / 'selection_freeze_manifest.json', {n: _legacy().sha(model / n) for n in ('selected_solution.json', 'configuration.json', 'initial_conditions.csv', 'annual_predictions_2016_2023.csv', 'numerical_checks.json')})
    from hpv.models.tr4.fixed_epidemiological_initial_conditions_report import write_report
    write_report(output, _legacy().REPORT)
    _legacy().write_json(output / 'preservation_checks.json', _legacy().verify_preservation(output))
    print(_legacy().json.dumps(dict(event='completed', output=str(output), selected=selected), ensure_ascii=True), flush=True)
run.__module__ = 'hpv.models.tr4.fixed_epidemiological_initial_conditions_calibration'

def _legacy_main():
    parser = _legacy().argparse.ArgumentParser(description=_legacy().__doc__)
    parser.add_argument('--output', required=True)
    parser.add_argument('--prepare-only', action='store_true')
    args = parser.parse_args()
    if args.prepare_only:
        _legacy().prepare_directory(args.output)
    else:
        _legacy().run(args.output)

if __name__ == "__main__":
    _legacy_main()
