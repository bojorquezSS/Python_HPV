"""Closed Tr4 orchestration; providers and numerical engines remain at their active locations."""
from __future__ import annotations
from importlib import import_module as _import_module

def _legacy():
    """Resolve original globals on use, avoiding import cycles and preserving mock destinations."""
    return _import_module('hpv.models.tr4.time_varying_progression_calibration')

def run_arm(output, inputs, arm, seeds):
    output.mkdir(exist_ok=False)
    _legacy().write_json(output / 'configuration.json', dict(model='M3', arm=arm, design='descriptive fit 2016-2023; no held-out years', names=list(_legacy().NAMES), conditioning=_legacy().asdict(inputs.conditioning), budget=_legacy().BUDGET, objective='J_bal; sum_j sum_y(w_y*((pred-obs)/s_j)^2)/sum_y(w_y)', J_raw_role='descriptive only; never selection', scientific_weights=_legacy().weights(inputs.observations, arm), selection_rule=_legacy().SELECTION, seeds=[dict(label=l, theta=t) for l, t in seeds], method='least_squares/trf, linear loss; LSODA', rtol=1e-09, atol=1e-12, coordinate_scales=_legacy().COORDINATE_SCALES, rate_encoding_scales=_legacy().RATE_SCALES, created_utc=_legacy().datetime.now(_legacy().timezone.utc).isoformat()))
    budget = _legacy().m1.Budget(max_simulations=6600, seconds=1320.0)
    evaluator = _legacy().Evaluator(inputs, arm, budget)
    records, candidates = ([], [])
    for order, (label, seed) in enumerate(seeds):
        before, started = (budget.simulations, _legacy().time.perf_counter())
        evaluator.start_limit = min(budget.max_simulations, before + 1100)
        current, final, blocks = (seed.copy(), None, [])
        print(_legacy().json.dumps(dict(event='start', arm=arm, label=label, simulations=before)), flush=True)
        for name, indices, nfev in zip(('A_CI', 'B_rates', 'C_joint'), (range(3), range(3, 10), range(10)), (10, 15, 80)):
            record, item = _legacy().optimize_block(evaluator, current, indices, name, nfev)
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
        print(_legacy().json.dumps(dict(event='end', arm=arm, label=label, J=record['J_bal'], converged=record['success'], simulations=record['actual_simulations'])), flush=True)
        if budget.simulations >= budget.max_simulations or _legacy().time.perf_counter() - budget.started >= budget.seconds:
            break
    _legacy().write_json(output / 'multistart.json', records)
    _legacy().write_json(output / 'evaluation_log.json', evaluator.log)
    _legacy().write_json(output / 'computational_budget.json', dict(actual_simulations=budget.simulations, elapsed_seconds=_legacy().time.perf_counter() - budget.started, failed_simulations=evaluator.failed_simulations, completed_annual_intervals=evaluator.completed_annual_intervals, completed_rhs_calls=evaluator.rhs_calls, cache_hits=evaluator.cache_hits, declared=_legacy().BUDGET, accounting='Failed full trajectories count; internal RHS of aborted solver calls unavailable'))
    if not candidates:
        raise RuntimeError(f'No admissible candidate in {arm}; records retained')
    diagnostic = _legacy().m1.Budget(max_simulations=120, seconds=60.0)
    checked, precision = ([], [])
    for record, item in sorted(candidates, key=lambda p: (not p[0]['success'], p[1]['J'], p[0]['order'])):
        try:
            diagnostic.reserve()
            strict = _legacy().simulate(item['theta'], inputs, rtol=1e-11, atol=1e-14, dense=True, check_quadrature=True, budget=diagnostic)
            delta = float(_legacy().np.max(_legacy().np.abs(strict['counts'] - item['result']['counts']) / inputs.observations.scales))
            passed = delta <= 1e-05 and strict['checks']['max_quadrature_error_normalized'] <= 1e-08
            values = _legacy().objectives(strict['counts'], inputs.observations, arm)
            precision.append(dict(label=record['label'], passed=passed, max_difference_scale=delta, max_difference_cases=float(_legacy().np.max(_legacy().np.abs(strict['counts'] - item['result']['counts']))), checks=strict['checks'], **values))
            if passed:
                checked.append((record, item['theta'], strict, values))
        except (RuntimeError, ValueError, FloatingPointError, OverflowError) as exc:
            precision.append(dict(label=record['label'], passed=False, message=str(exc)))
    _legacy().write_json(output / 'candidate_precision_checks.json', precision)
    if not checked:
        raise RuntimeError(f'No strictly verified candidate in {arm}')
    checked.sort(key=lambda p: (not p[0]['success'], p[3]['J_bal'], p[0]['order']))
    record, theta, result, values = checked[0]
    scientific = _legacy().scientific_diagnostics(theta, inputs, result)
    _legacy().write_json(output / 'scientific_diagnostics.json', scientific)
    try:
        ident = _legacy().focal_identifiability(theta, inputs, arm, diagnostic)
    except (RuntimeError, ValueError, FloatingPointError, OverflowError) as exc:
        ident = dict(status='Local diagnostic incomplete', message=str(exc))
    _legacy().write_json(output / 'identifiability.json', ident)
    _legacy().write_json(output / 'diagnostic_budget.json', dict(actual_simulations=diagnostic.simulations, elapsed_seconds=_legacy().time.perf_counter() - diagnostic.started, max_simulations=120, max_seconds=60.0, scope='Strict reevaluation and local Jacobian only; no profiles, refitting or broad sensitivity'))
    selected = dict(model='M3', arm=arm, label=record['label'], theta=dict(zip(_legacy().NAMES, map(float, theta))), converged=record['success'], status='numerical candidate; scientific acceptance not established', provisional=not record['success'], selection_rule=_legacy().SELECTION, **values, frozen_utc=_legacy().datetime.now(_legacy().timezone.utc).isoformat())
    _legacy().write_json(output / 'selected_solution.json', selected)
    _legacy().write_csv(output / 'candidate_parameters.csv', ['label', 'joint_converged', 'J_bal', 'J_raw', 'J_uniform', *_legacy().NAMES], [[r['label'], r['success'], v['J_bal'], v['J_raw'], v['J_uniform'], *t] for r, t, _, v in checked])
    _legacy()._save_outcome(output, theta, inputs, result, arm)
    _legacy().write_json(output / 'numerical_checks.json', result['checks'])
    names = ('configuration.json', 'selected_solution.json', 'scientific_diagnostics.json', 'annual_predictions_2016_2023.csv', 'candidate_precision_checks.json', 'identifiability.json')
    _legacy().write_json(output / 'selection_freeze_manifest.json', {n: _legacy().hashlib.sha256((output / n).read_bytes()).hexdigest() for n in names})
    return selected
run_arm.__module__ = 'hpv.models.tr4.time_varying_progression_calibration'

def prepare_directory(output):
    output.mkdir(parents=True, exist_ok=False)
    excluded = {f'src/hpv/models/tr4/{name}.py' for name in ('time_varying_progression_calibration', 'time_varying_progression_report')}
    excluded.update({'tests/test_tr4_time_varying_progression.py', 'examples/tr4_time_varying_progression_audit.py'})
    baseline = {}
    for folder in ('src', 'tests', 'docs', 'results', 'MATLAB', 'Matlab'):
        path = _legacy().ROOT / folder
        if not path.exists():
            continue
        for p in path.rglob('*'):
            rel = p.relative_to(_legacy().ROOT).as_posix()
            if p.is_file() and '__pycache__' not in p.parts and (output not in p.parents) and (rel not in excluded):
                baseline[rel] = _legacy().hashlib.sha256(p.read_bytes()).hexdigest()
    _legacy().write_json(output / 'preservation_before.json', baseline)
    with (output / 'protocol_frozen.md').open('x', encoding='utf-8') as h:
        h.write(_legacy().PROTOCOL.read_text(encoding='utf-8'))
prepare_directory.__module__ = 'hpv.models.tr4.time_varying_progression_calibration'

def run(output):
    output = _legacy().Path(output).resolve()
    if not output.exists():
        _legacy().prepare_directory(output)
    allowed = {'preservation_before.json', 'protocol_frozen.md', 'focused_tests.txt', 'focused_tests_initial_attempt.txt'}
    if any((p.name not in allowed for p in output.iterdir())):
        raise FileExistsError('A new directory is required; no historical overwrite')
    inputs = _legacy().prepare_inputs()
    seeds = _legacy().initializations(inputs)
    contract = dict(model='M3 only; M4 not authorized', names=list(_legacy().NAMES), budget=_legacy().BUDGET, reference=str(_legacy().REFERENCE), objective='exact M1-B J_bal and 31 cells; J_raw descriptive only', conditioning=_legacy().asdict(inputs.conditioning), seeds=[dict(label=l, theta=t) for l, t in seeds], coordinate_scales=_legacy().COORDINATE_SCALES, rate_encoding_scales=_legacy().RATE_SCALES, rtol=1e-09, atol=1e-12, strict_rtol=1e-11, strict_atol=1e-14, method='least_squares/TRF linear; original eight derivatives; LSODA', selection_rule=_legacy().SELECTION, local_diagnostic='one physical local Jacobian, 11 trajectories; no profiles or broad sensitivity', source_authorization='Investigator authorizes six base seeds plus b2=1, 10/15/80 evaluations, 1100/6600 integrations, 1320 seconds', diagnostic_reserve='120 integrations / 60 seconds, as methodological protocol; strict precision and local Jacobian only', design='all 2016-2023 fitted; no independent validation', versions=dict(python=_legacy().platform.python_version(), numpy=_legacy().np.__version__, scipy=_legacy().scipy.__version__))
    _legacy().write_json(output / 'execution_contract.json', contract)
    _legacy().write_json(output / 'input_provenance.json', inputs.provenance)
    _legacy().m0._observations_csv(output / 'observations_all_fit.csv', inputs.observations)
    _legacy().write_csv(output / 'scales.csv', ['indicator', 'n', 'scale_cases'], [[n, int(inputs.observations.sample_counts[j]), float(inputs.observations.scales[j])] for j, n in enumerate(_legacy().INDICATORS)])
    _legacy().write_csv(output / 'external_input_nodes.csv', ['year', 'df', 'dm', 'd', 'k_effective', 'provider_closure'], [[int(y), *map(float, p.demographic[i]), float(p.k_f[i]), p.metadata['closure_year']] for p in inputs.segments for i, y in enumerate(p.observations.years)])
    for name in ('observations_all_fit.csv', 'scales.csv', 'external_input_nodes.csv'):
        if (output / name).read_bytes() != (_legacy().REFERENCE_ROOT / name).read_bytes():
            raise ValueError('M1-B input contract differs: ' + name)
    source_paths = [_legacy().Path(_legacy().__file__), _legacy().PROTOCOL, _legacy().ROOT / 'src/hpv/models/tr4/time_varying_progression_report.py', _legacy().ROOT / 'src/hpv/models/tr4/temporal_weighted_calibration.py', _legacy().ROOT / 'src/hpv/models/tr4/time_varying_beta_calibration.py', _legacy().ROOT / 'src/hpv/models/tr4/joint_temporal_calibration.py', _legacy().ROOT / 'src/hpv/models/tr4/equations.py', _legacy().ROOT / 'src/hpv/models/tr4/parameters.py', _legacy().ROOT / 'tests/test_tr4_time_varying_progression.py']
    _legacy().write_json(output / 'source_hashes.json', {p.relative_to(_legacy().ROOT).as_posix(): _legacy().hashlib.sha256(p.read_bytes()).hexdigest() for p in source_paths})
    ref = output / 'M1_B_reference'
    ref.mkdir(exist_ok=False)
    ref_files = ('configuration.json', 'selected_solution.json', 'scientific_diagnostics.json', 'identifiability.json', 'annual_predictions_2016_2023.csv', 'trajectories.csv', 'annual_accumulation_curves.csv', 'objective_contributions.csv', 'candidate_precision_checks.json', 'multistart.json', 'computational_budget.json', 'diagnostic_budget.json', 'boundary_states.json', 'numerical_checks.json', 'candidate_parameters.csv')
    manifest = {}
    for name in ref_files:
        data = (_legacy().REFERENCE / name).read_bytes()
        with (ref / name).open('xb') as h:
            h.write(data)
        manifest[name] = _legacy().hashlib.sha256(data).hexdigest()
    _legacy().write_json(output / 'reference_manifest.json', dict(original=str(_legacy().REFERENCE), files=manifest, no_reference_refit=True))
    common_files = ('execution_contract.json', 'observations_all_fit.csv', 'scales.csv', 'external_input_nodes.csv', 'source_hashes.json', 'reference_manifest.json', 'protocol_frozen.md', 'input_provenance.json')
    freeze = {n: _legacy().hashlib.sha256((output / n).read_bytes()).hexdigest() for n in common_files}
    _legacy().write_json(output / 'design_freeze_manifest.json', freeze)
    result = _legacy().run_arm(output / 'M3', inputs, 'B_temporal', seeds)
    if not all((_legacy().hashlib.sha256((output / n).read_bytes()).hexdigest() == digest for n, digest in freeze.items())):
        raise RuntimeError('Frozen M3 execution contract changed')
    from hpv.models.tr4.time_varying_progression_report import write_report
    write_report(output, _legacy().ROOT / 'docs/tr4_time_varying_progression_results.md')
    print(_legacy().json.dumps(dict(output=str(output), selected=result), ensure_ascii=False, indent=2), flush=True)
    return result
run.__module__ = 'hpv.models.tr4.time_varying_progression_calibration'

def _legacy_main():
    import argparse
    parser = argparse.ArgumentParser(description=_legacy().__doc__)
    parser.add_argument('--output', required=True)
    parser.add_argument('--prepare-only', action='store_true')
    args = parser.parse_args()
    if args.prepare_only:
        _legacy().prepare_directory(_legacy().Path(args.output).resolve())
        print(args.output, flush=True)
    else:
        _legacy().run(args.output)
if __name__ == '__main__':
    _legacy_main()
