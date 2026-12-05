"""Closed Tr4 orchestration; providers and numerical engines remain at their active locations."""
from __future__ import annotations
from importlib import import_module as _import_module

def _legacy():
    """Resolve original globals on use, avoiding import cycles and preserving mock destinations."""
    return _import_module('hpv.models.tr4.four_transmission_blocks_experiment_E')

def snapshot(output):
    excluded = {_legacy().Path(_legacy().__file__).resolve(), _legacy().REPORT.resolve(), _legacy().ROOT / 'src/hpv/models/tr4/four_transmission_blocks_experiment_E_report.py', _legacy().ROOT / 'tests/test_tr4_four_transmission_blocks_experiment_E.py', _legacy().ROOT / 'examples/audit_tr4_four_transmission_blocks_experiment_E.py'}
    before = {}
    for name in ('src', 'examples', 'tests', 'docs', 'results', 'MATLAB', 'Matlab'):
        folder = _legacy().ROOT / name
        if folder.exists():
            for p in folder.rglob('*'):
                if p.is_file() and '__pycache__' not in p.parts and (output not in p.parents) and (p.resolve() not in excluded):
                    before[p.relative_to(_legacy().ROOT).as_posix()] = _legacy().sha(p)
    return before
snapshot.__module__ = 'hpv.models.tr4.four_transmission_blocks_experiment_E'

def verify_preservation(output):
    before = _legacy().load(output / 'preservation_before.json')
    changed = [p for p, h in before.items() if not (_legacy().ROOT / p).is_file() or _legacy().sha(_legacy().ROOT / p) != h]
    for label, files in _legacy().load(output / 'reference_manifest.json').items():
        for name, h in files.items():
            if _legacy().sha(_legacy().REFERENCES[label] / name) != h or _legacy().sha(output / label / name) != h:
                changed.append(label + '/' + name)
    if changed:
        raise RuntimeError('Historical files changed: ' + repr(changed))
    return dict(all_unchanged=True, historical_files=len(before), references_refitted=False)
verify_preservation.__module__ = 'hpv.models.tr4.four_transmission_blocks_experiment_E'

def prepare_directory(output):
    output = _legacy().Path(output).resolve()
    output.mkdir(parents=True, exist_ok=False)
    _legacy().write_json(output / 'preservation_before.json', _legacy().snapshot(output))
    _legacy().shutil.copy2(_legacy().PROTOCOL, output / 'protocol_frozen.md')
    manifest = {}
    for label, source in _legacy().REFERENCES.items():
        target = output / label
        target.mkdir()
        manifest[label] = {}
        for p in source.iterdir():
            if p.is_file():
                _legacy().shutil.copy2(p, target / p.name)
                manifest[label][p.name] = _legacy().sha(p)
    _legacy().write_json(output / 'reference_manifest.json', manifest)
    inputs, central = _legacy().prepare_inputs()
    _legacy().write_json(output / 'execution_contract.json', dict(model='E1/E2: four beta blocks; shared progression b2 since 2019', names=_legacy().NAMES, free_parameters=12, conditioning=_legacy().asdict(inputs.conditioning), budget=_legacy().BUDGET, central_epidemiological_seed=central.fixed, central_full_seed_state=central.initial, seeds={a: [dict(label=l, theta=t) for l, t in _legacy().initializations(a)] for a in ('E1', 'E2')}, authorized_scenarios=['E1', 'E2'], E2_authorization=_legacy().E2_AUTHORIZATION, E2_If0_interval=[0.021, 0.028], R521_operational_equivalence_verified=False, E2_interpretation='Authorized conditional scenario for If outside lesions; not a deterministic confidence region', prevalence_residuals=0, selection_rule=_legacy().SELECTION, rate_encoding_scales=_legacy().RATE_SCALES, coordinate_scales=_legacy().COORDINATE_SCALES, rtol=1e-09, atol=1e-12, strict_rtol=1e-11, strict_atol=1e-14, max_step=0.2, optimizer=dict(method='TRF', loss='linear', ftol=1e-07, xtol=1e-07, gtol=1e-06), created_utc=_legacy().datetime.now(_legacy().timezone.utc).isoformat(), versions=dict(python=_legacy().platform.python_version(), numpy=_legacy().np.__version__, scipy=_legacy().scipy.__version__)))
    _legacy().write_json(output / 'central_seed_source.json', central.source)
    _legacy().write_json(output / 'historical_seed_sources.json', {str(p.relative_to(_legacy().ROOT)): _legacy().sha(p) for p in (_legacy().REFERENCES['reference_B'] / 'selected_solution.json', _legacy().REFERENCES['reference_D'] / 'selected_solution.json', _legacy().d.zero.REFERENCE_ROOT / 'common_configuration.json')})
    print(dict(event='prepared', output=str(output)), flush=True)
prepare_directory.__module__ = 'hpv.models.tr4.four_transmission_blocks_experiment_E'

def run_arm(output, scenario, inputs, starts, preflight):
    model = output / scenario
    model.mkdir(exist_ok=False)
    contract = _legacy().load(output / 'execution_contract.json')
    _legacy().write_json(model / 'configuration.json', dict(contract, scenario=scenario, If0_interval=[0.021, 0.028] if scenario == 'E2' else None, seeds=contract['seeds'][scenario]))
    budget = _legacy().m1.Budget(max_simulations=7800, seconds=1560.0)
    evaluator = _legacy().Evaluator(inputs, 'B_temporal', budget, scenario)
    records = []
    candidates = []
    for order, (label, seed) in enumerate(starts):
        before, started = (budget.simulations, _legacy().time.perf_counter())
        evaluator.start_limit = min(7800, before + 1300)
        current, final, blocks = (seed.copy(), None, [])
        print(dict(event='start', scenario=scenario, label=label, simulations=before), flush=True)
        for name, indices, nfev in zip(('CI', 'rates', 'joint'), (range(3), range(3, 12), range(12)), (10, 15, 80)):
            record, item = _legacy().optimize_block(evaluator, current, indices, name, nfev)
            blocks.append(record)
            if item is not None:
                current, final = (item['theta'], item)
            if record['numerical_failure'] or budget.simulations >= evaluator.start_limit or _legacy().time.perf_counter() - budget.started >= 1560:
                break
        record = dict(label=label, order=order, theta_initial=seed, theta=final['theta'] if final else None, J_bal=final['J'] if final else None, success=bool(blocks[-1]['label'] == 'joint' and blocks[-1]['success']), status=blocks[-1]['status'], message=blocks[-1]['message'], blocks=blocks, actual_simulations=budget.simulations - before, elapsed_seconds=_legacy().time.perf_counter() - started)
        records.append(record)
        _legacy().write_json(model / f'start_{label}.json', record)
        if final is not None:
            candidates.append((record, final))
        print(dict(event='end', scenario=scenario, label=label, J=record['J_bal'], converged=record['success'], simulations=record['actual_simulations']), flush=True)
        if budget.simulations >= 7800 or _legacy().time.perf_counter() - budget.started >= 1560:
            for j, (l, t) in enumerate(starts[order + 1:], order + 1):
                skipped = dict(label=l, order=j, theta_initial=t, theta=None, J_bal=None, success=False, status=0, message='Not started: global budget exhausted', blocks=[], actual_simulations=0, elapsed_seconds=0.0)
                records.append(skipped)
                _legacy().write_json(model / f'start_{l}.json', skipped)
            break
    _legacy().write_json(model / 'multistart.json', records)
    _legacy().write_json(model / 'evaluation_log.json', evaluator.log)
    _legacy().write_json(model / 'computational_budget.json', dict(actual_simulations=budget.simulations, elapsed_seconds=_legacy().time.perf_counter() - budget.started, failed_simulations=evaluator.failed_simulations, cache_hits=evaluator.cache_hits, completed_rhs_calls=evaluator.rhs_calls, completed_annual_intervals=evaluator.completed_annual_intervals, declared=_legacy().BUDGET))
    if not candidates:
        raise RuntimeError('No admissible candidate in ' + scenario)
    diagnostic = _legacy().m1.Budget(max_simulations=140 - preflight['actual_simulations'], seconds=60 - preflight['elapsed_seconds'])
    checked, precision = ([], [])
    folder = model / 'candidates'
    folder.mkdir()
    for record, item in sorted(candidates, key=lambda p: (not p[0]['success'], p[1]['J'], p[0]['order'])):
        try:
            diagnostic.reserve()
            strict = _legacy().simulate(item['theta'], inputs, rtol=1e-11, atol=1e-14, dense=True, check_quadrature=True, budget=diagnostic)
            delta = float(abs(strict['counts'] - item['result']['counts']).max())
            norm = float((abs(strict['counts'] - item['result']['counts']) / inputs.observations.scales).max())
            passed = norm <= 1e-05 and strict['checks']['max_quadrature_error_normalized'] <= 1e-08
            values = _legacy().objectives(strict['counts'], inputs.observations, 'B_temporal')
            precision.append(dict(label=record['label'], passed=passed, max_difference_cases=delta, max_difference_scale=norm, checks=strict['checks'], **values))
            if passed:
                destination = folder / record['label']
                destination.mkdir()
                _legacy()._save_outcome(destination, item['theta'], inputs, strict, 'B_temporal')
                _legacy().write_json(destination / 'candidate.json', dict(label=record['label'], theta=dict(zip(_legacy().NAMES, item['theta'])), converged=record['success'], **values))
                checked.append((record, item['theta'], strict, values))
        except (RuntimeError, ValueError, FloatingPointError, OverflowError) as exc:
            precision.append(dict(label=record['label'], passed=False, message=str(exc)))
    _legacy().write_json(model / 'candidate_precision_checks.json', precision)
    if not checked:
        raise RuntimeError('No strictly verified candidate in ' + scenario)
    checked.sort(key=lambda p: (not p[0]['success'], p[3]['J_bal'], p[0]['order']))
    record, theta, result, values = checked[0]
    _legacy().check_scenario(theta, scenario)
    selected = dict(model=scenario, theta=dict(zip(_legacy().NAMES, map(float, theta))), label=record['label'], converged=record['success'], provisional=not record['success'], selection_rule=_legacy().SELECTION, status='Exploratory numerical candidate; epidemiological acceptance not established', **values, frozen_utc=_legacy().datetime.now(_legacy().timezone.utc).isoformat())
    _legacy().write_json(model / 'selected_solution.json', selected)
    _legacy()._save_outcome(model, theta, inputs, result, 'B_temporal')
    _legacy().write_json(model / 'numerical_checks.json', result['checks'])
    try:
        ident = _legacy().focal_identifiability(theta, inputs, 'B_temporal', diagnostic, scenario)
    except (RuntimeError, ValueError, FloatingPointError, OverflowError) as exc:
        ident = dict(status='incomplete', message=str(exc))
    _legacy().write_json(model / 'identifiability.json', ident)
    _legacy().write_json(model / 'diagnostic_budget.json', dict(actual_simulations=diagnostic.simulations + preflight['actual_simulations'], elapsed_seconds=_legacy().time.perf_counter() - diagnostic.started + preflight['elapsed_seconds'], preflight=preflight, post_search_simulations=diagnostic.simulations, max_simulations=140, max_seconds=60.0, scope='Focused checks, six strict candidate trajectories and one 12-parameter local Jacobian; no broad sensitivity'))
    _legacy().write_csv(model / 'candidate_parameters.csv', ['label', 'converged', 'J_bal', *_legacy().NAMES], [[v['label'], v['success'], obj['J_bal'], *t] for v, t, _, obj in checked])
    _legacy().write_json(model / 'selection_freeze_manifest.json', {n: _legacy().sha(model / n) for n in ('configuration.json', 'selected_solution.json', 'annual_predictions_2016_2023.csv', 'initial_conditions.csv', 'numerical_checks.json')})
    return selected
run_arm.__module__ = 'hpv.models.tr4.four_transmission_blocks_experiment_E'

def run(output):
    output = _legacy().Path(output).resolve()
    expected = {'preservation_before.json', 'protocol_frozen.md', 'reference_manifest.json', 'execution_contract.json', 'central_seed_source.json', 'historical_seed_sources.json', 'focused_tests.txt', 'preflight_budget.json', *_legacy().REFERENCES}
    present = {p.name for p in output.iterdir()}
    optional = {'failed_attempt_preflight_budget.json', 'failed_attempt_focused_tests.txt'}
    if not expected <= present or not present <= expected | optional:
        raise FileExistsError('New prepared directory with passed focused tests required')
    preflight = _legacy().load(output / 'preflight_budget.json')
    if not preflight['tests_passed'] or preflight['elapsed_seconds'] >= 60:
        raise RuntimeError('Failed or over-budget preflight')
    inputs, central = _legacy().prepare_inputs()
    contract = _legacy().load(output / 'execution_contract.json')
    assert contract['names'] == list(_legacy().NAMES) and contract['conditioning'] == _legacy().asdict(inputs.conditioning)
    assert contract['E2_authorization'] == _legacy().E2_AUTHORIZATION and contract['authorized_scenarios'] == ['E1', 'E2']
    for scenario in ('E1', 'E2'):
        for (label, theta), row in zip(_legacy().initializations(scenario), contract['seeds'][scenario]):
            assert label == row['label']
            _legacy().np.testing.assert_array_equal(theta, row['theta'])
    for name in ('observations_all_fit.csv', 'scales.csv', 'external_input_nodes.csv', 'scientific_and_effective_weights.csv'):
        _legacy().shutil.copy2(_legacy().d.zero.REFERENCE_ROOT / name, output / name)
    files = [_legacy().Path(_legacy().__file__), _legacy().PROTOCOL, _legacy().ROOT / 'src/hpv/models/tr4/four_transmission_blocks_experiment_E_report.py', _legacy().ROOT / 'tests/test_tr4_four_transmission_blocks_experiment_E.py', _legacy().ROOT / 'src/hpv/models/tr4/time_varying_progression_calibration.py', _legacy().ROOT / 'src/hpv/models/tr4/epidemiological_seed_time_varying_progression_calibration.py', _legacy().ROOT / 'src/hpv/models/tr4/equations.py', _legacy().ROOT / 'src/hpv/parameters/initial_conditions.py']
    _legacy().write_json(output / 'source_hashes.json', {p.relative_to(_legacy().ROOT).as_posix(): _legacy().sha(p) for p in files})
    for scenario in ('E1', 'E2'):
        charge = preflight if scenario == 'E1' else dict(actual_simulations=0, elapsed_seconds=0.0, tests_passed=True, scope='Shared preflight charged entirely to E1; no repeated preflight simulation')
        _legacy().run_arm(output, scenario, inputs, _legacy().initializations(scenario), charge)
    from hpv.models.tr4.four_transmission_blocks_experiment_E_report import write_report
    write_report(output, _legacy().REPORT)
    _legacy().write_json(output / 'preservation_checks.json', _legacy().verify_preservation(output))
    print(dict(event='completed', output=str(output)), flush=True)
run.__module__ = 'hpv.models.tr4.four_transmission_blocks_experiment_E'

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
