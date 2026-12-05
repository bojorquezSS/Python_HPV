"""Closed Tr4 orchestration; providers and numerical engines remain at their active locations."""
from __future__ import annotations
from importlib import import_module as _import_module

def _legacy():
    """Resolve original globals on use, avoiding import cycles and preserving mock destinations."""
    return _import_module('hpv.models.tr4.time_varying_beta_calibration')

def run(output, *, prepared=None):
    """One bounded experiment; holdout is read by evaluation only after freezing selection."""
    output = _legacy().Path(output)
    if output.exists():
        if any((p.name not in {'preservation_before.json', 'focused_tests.txt', 'focused_tests_initial_attempt.txt', 'report_before.md'} for p in output.iterdir())):
            raise FileExistsError('Output must be new or contain only the preservation baseline')
    else:
        _legacy().create_output(output)
    prepared = _legacy().prepare_inputs() if prepared is None else prepared
    train, c = (prepared.training, prepared.conditioning)
    seeds = _legacy().initializations(c)
    root = _legacy().Path(_legacy().__file__).resolve().parents[4]
    protocol = root / 'docs/tr4_time_varying_beta_protocol.md'
    with (output / 'protocol_frozen.md').open('x', encoding='utf-8') as handle:
        handle.write(protocol.read_text(encoding='utf-8'))
    _legacy().write_json(output / 'source_hashes.json', {str(path.relative_to(root)): _legacy().hashlib.sha256(path.read_bytes()).hexdigest() for path in (_legacy().Path(_legacy().__file__), root / 'src/hpv/models/tr4/equations.py', root / 'src/hpv/models/tr4/time_varying_beta_report.py', root / 'src/hpv/models/tr4/joint_temporal_calibration.py', root / 'src/hpv/models/tr4/parameters.py', root / 'tests/test_tr4_time_varying_beta.py', protocol)})
    configuration = {'names': list(_legacy().NAMES), 'conditioning': _legacy().asdict(c), 'budget': _legacy().BUDGET, 'family': 'M1 only; shared a2 from 2019; continued through 2023', 'baseline': str(_legacy().BASELINE), 'break_year': 2019, 'seeds': [{'label': label, 'theta': theta.tolist()} for label, theta in seeds], 'rng_seed': _legacy().SEED, 'method': 'least_squares/trf; LSODA', 'training_years': [2016, 2021], 'validation_years': [2022, 2023], 'training_observations': 23, 'validation_observations': 8, 'selection_rule': _legacy().SELECTION_RULE, 'loss': 'linear', 'weights_per_indicator': [1] * 4, 'metric_units': {'MAPE': 'fraction', 'relative_error': 'fraction', 'NRMSE': 'RMSE / training mean', 'NMAE': 'MAE / training mean'}, 'objective': 'sum_j mean_y(((prediction-observed)/training_mean_j)^2), 23 training cells', 'rate_upper_bounds': 'none; nonnegative mathematical domain', 'coordinate_scales': _legacy().COORDINATE_SCALES.tolist(), 'rate_encoding_scales': _legacy().RATE_SCALES.tolist(), 'versions': {'python': _legacy().platform.python_version(), 'numpy': _legacy().np.__version__, 'scipy': _legacy().scipy.__version__}, 'rtol': 1e-09, 'atol': 1e-12, 'vaccination_population': 'quinquenio_15_19', 'demography_mode': _legacy().MODE, 'created_utc': _legacy().datetime.now(_legacy().timezone.utc).isoformat()}
    _legacy().write_json(output / 'configuration.json', configuration)
    _legacy().write_json(output / 'input_provenance.json', prepared.provenance)
    _legacy()._observations_csv(output / 'observations_training.csv', train.observations)
    _legacy().write_csv(output / 'training_scales.csv', ['indicator', 'n', 'scale_cases'], [[name, int(train.observations.sample_counts[j]), float(train.observations.scales[j])] for j, name in enumerate(_legacy().INDICATORS)])
    _legacy().write_csv(output / 'training_external_inputs.csv', ['year', 'df', 'dm', 'd', 'k_effective'], [[int(year), *map(float, train.demographic[i]), float(train.k_f[i])] for i, year in enumerate(train.observations.years)])
    budget = _legacy().Budget()
    evaluator = _legacy().Evaluator(train, c, budget)
    records, candidates = ([], [])
    for order, (label, theta) in enumerate(seeds):
        print(_legacy().json.dumps({'event': 'start', 'label': label, 'simulation_count': budget.simulations}), flush=True)
        before, started = (budget.simulations, _legacy().time.perf_counter())
        evaluator.start_limit = min(budget.max_simulations, before + _legacy().BUDGET['simulations_per_start'])
        blocks, current, final = ([], theta.copy(), None)
        for block_name, indices, nfev in zip(('A_CI', 'B_rates', 'C_joint'), (range(3), range(3, 9), range(9)), _legacy().BUDGET['block_nfev']):
            record, item = _legacy().optimize_block(evaluator, current, indices, block_name, nfev)
            blocks.append(record)
            if item is not None:
                current, final = (item['theta'], item)
            if record['budget_exhausted'] and budget.simulations >= evaluator.start_limit:
                break
            if record['numerical_failure']:
                break
        joint = blocks[-1] if blocks and blocks[-1]['label'] == 'C_joint' else None
        record = {'label': label, 'order': order, 'theta_initial': theta.tolist(), 'theta': final['theta'].tolist() if final else None, 'J': final['J'] if final else None, 'success': bool(joint is not None and joint['success']), 'status': joint['status'] if joint is not None else blocks[-1]['status'], 'message': joint['message'] if joint is not None else blocks[-1]['message'], 'nfev': sum((b['nfev'] or 0 for b in blocks)), 'njev': sum((b['njev'] or 0 for b in blocks)), 'actual_simulations': budget.simulations - before, 'elapsed_seconds': _legacy().time.perf_counter() - started, 'budget_exhausted': any((b['budget_exhausted'] for b in blocks)), 'blocks': blocks, 'active_mask': joint['active_mask'] if joint is not None else None}
        records.append(record)
        if final is not None:
            candidates.append((record, final['theta'].copy()))
        _legacy().write_json(output / f'start_{label}.json', record)
        print(_legacy().json.dumps({'event': 'end', 'label': label, 'J': record['J'], 'converged': record['success'], 'simulations': record['actual_simulations']}), flush=True)
        if _legacy().time.perf_counter() - budget.started >= budget.seconds or budget.simulations >= budget.max_simulations:
            break
    _legacy().write_json(output / 'multistart.json', records)
    _legacy().write_json(output / 'evaluation_log.json', evaluator.log)
    _legacy().write_json(output / 'computational_budget.json', {'actual_simulations': budget.simulations, 'elapsed_seconds': _legacy().time.perf_counter() - budget.started, 'declared': _legacy().BUDGET})
    if not candidates:
        raise RuntimeError('No admissible training candidate; all records were preserved')
    strict_started = _legacy().time.perf_counter()
    diagnostic_budget = _legacy().Budget(max_simulations=_legacy().BUDGET['diagnostic_max_simulations'], seconds=_legacy().BUDGET['strict_seconds'])
    strict, precision_records = ([], [])
    for record, theta in sorted(candidates, key=lambda pair: (not pair[0]['success'], pair[0]['J'], pair[0]['order'])):
        if _legacy().time.perf_counter() - strict_started >= _legacy().BUDGET['strict_seconds']:
            break
        try:
            diagnostic_budget.reserve()
            outcome = _legacy().simulate(theta, train, c, rtol=1e-11, atol=1e-14, dense=True, check_quadrature=True, budget=diagnostic_budget)
            residual = _legacy().residual_from_counts(outcome['counts'], train.observations)
            strict_j = float(residual @ residual)
            original = evaluator.cache[tuple(theta)]['prediction']
            delta = float(_legacy().np.max(_legacy().np.abs(outcome['counts'] - original) / train.observations.scales))
            precise = delta <= 1e-05 and outcome['checks']['max_quadrature_error_normalized'] <= 1e-08
            precision_records.append({'label': record['label'], 'passed': precise, 'J_strict': strict_j, 'max_difference_training_scale': delta, 'checks': outcome['checks']})
            if precise:
                strict.append((record, theta, outcome, strict_j))
        except (RuntimeError, ValueError, FloatingPointError) as exc:
            precision_records.append({'label': record['label'], 'passed': False, 'message': str(exc)})
    _legacy().write_json(output / 'candidate_precision_checks.json', precision_records)
    if not strict:
        raise RuntimeError('No training candidate passed strict numerical verification; no holdout evaluated')
    strict.sort(key=lambda item: (not item[0]['success'], item[3], item[0]['order']))
    selected_record, theta, training_result, selected_j = strict[0]
    scientific = _legacy().scientific_diagnostics(theta, train, c)
    p2 = _legacy().parameter_at(3.0, theta, train, c, 3)
    states = training_result['states']
    scientific.update({'beta_f2': p2.beta_f, 'beta_m2': p2.beta_m, 'a2': float(theta[5]), 'training_Im_range': [float(states[:, 7].min()), float(states[:, 7].max())], 'training_lambda_f_range': [float(min((_legacy().parameter_at(t, theta, train, c).beta_f * x[7] for t, x in zip(training_result['times'], states)))), float(max((_legacy().parameter_at(t, theta, train, c).beta_f * x[7] for t, x in zip(training_result['times'], states))))], 'training_lambda_m_range': [float(min((_legacy().parameter_at(t, theta, train, c).beta_m * sum(x[2:5]) for t, x in zip(training_result['times'], states)))), float(max((_legacy().parameter_at(t, theta, train, c).beta_m * sum(x[2:5]) for t, x in zip(training_result['times'], states))))], 'pre_holdout_assessment': 'Lower training error is not clinical validation. Initial boundary, male reservoir, competitive progression risks and directional compensation must be interpreted before attributing a2 to biological transmission.'})
    _legacy().write_json(output / 'scientific_diagnostics.json', scientific)
    try:
        identifiability = _legacy().focused_identifiability(theta, train, c, budget=diagnostic_budget)
    except (RuntimeError, ValueError, FloatingPointError) as exc:
        identifiability = {'status': 'optional focal diagnostic incomplete', 'message': str(exc), 'parameter_names': list(_legacy().NAMES)}
    _legacy().write_json(output / 'identifiability.json', identifiability)
    try:
        dependence = _legacy().im0_dependence(theta, train, c, budget=diagnostic_budget)
    except (RuntimeError, ValueError, FloatingPointError) as exc:
        dependence = {'status': 'optional Im0 probe incomplete', 'message': str(exc)}
    _legacy().write_json(output / 'Im0_dependence.json', dependence)
    _legacy().write_json(output / 'diagnostic_budget.json', {'actual_simulations': diagnostic_budget.simulations, 'elapsed_seconds': _legacy().time.perf_counter() - diagnostic_budget.started, 'max_simulations': diagnostic_budget.max_simulations, 'max_seconds': diagnostic_budget.seconds, 'scope': 'strict training reevaluation and optional focal diagnostics; no optimization'})
    parameter_rows = []
    for record, candidate, _, objective in strict:
        parameter_rows.append([record['label'], record['success'], objective, *candidate])
    _legacy().write_csv(output / 'candidate_parameters.csv', ['label', 'converged', 'J_strict', *_legacy().NAMES], parameter_rows)
    selected = {'label': selected_record['label'], 'theta': dict(zip(_legacy().NAMES, map(float, theta))), 'converged': selected_record['success'], 'J': selected_j, 'selection_rule': _legacy().SELECTION_RULE, 'conditioning': _legacy().asdict(c), 'numerical_checks_passed': True, 'clinical_validation_claim': False, 'best_nonconverged': min((r for r in records if not r['success'] and r['J'] is not None), key=lambda r: r['J'], default=None), 'frozen_utc': _legacy().datetime.now(_legacy().timezone.utc).isoformat()}
    _legacy().write_json(output / 'selected_solution.json', selected)
    freeze_files = ('selected_solution.json', 'configuration.json', 'scientific_diagnostics.json', 'protocol_frozen.md', 'source_hashes.json', 'input_provenance.json', 'identifiability.json', 'candidate_parameters.csv', 'candidate_precision_checks.json', 'training_scales.csv', 'observations_training.csv', 'training_external_inputs.csv')
    freeze = {name: _legacy().hashlib.sha256((output / name).read_bytes()).hexdigest() for name in freeze_files}
    _legacy().write_json(output / 'selection_freeze_manifest.json', freeze)
    print(_legacy().json.dumps({'event': 'selection_frozen', 'label': selected['label'], 'J_train': selected_j}), flush=True)
    validation = prepared.validation
    validation_result = _legacy().simulate(theta, validation, c, initial=training_result['final_state'], rtol=1e-11, atol=1e-14, dense=True, check_quadrature=True)
    _legacy()._observations_csv(output / 'observations_validation.csv', validation.observations)
    _legacy().write_json(output / 'metrics_training.json', _legacy().metrics(training_result['counts'], train.observations))
    _legacy().write_json(output / 'metrics_validation.json', _legacy().metrics(validation_result['counts'], validation.observations))
    rows = []
    for phase, data, result in (('training', train, training_result), ('validation', validation, validation_result)):
        for i, year in enumerate(data.observations.years):
            for j, indicator in enumerate(_legacy().INDICATORS):
                pred = float(result['counts'][i, j])
                observed = float(data.observations.counts[i, j]) if data.observations.mask[i, j] else None
                error = pred - observed if observed is not None else None
                rows.append([int(year), phase, indicator, observed, pred, error, abs(error) if error is not None else None, error / observed if observed is not None else None])
    _legacy().write_csv(output / 'annual_predictions_2016_2023.csv', ['year', 'phase', 'indicator', 'observed', 'predicted', 'signed_error', 'absolute_error', 'relative_error'], rows)
    times = _legacy().np.r_[training_result['times'], validation_result['times'][1:]]
    states = _legacy().np.vstack([training_result['states'], validation_result['states'][1:]])
    _legacy().write_csv(output / 'trajectories.csv', ['t', 'year', *_legacy().COMPARTMENTS], [[float(t), float(t + 2016), *map(float, state)] for t, state in zip(times, states)])
    _legacy().write_csv(output / 'estimated_parameters.csv', ['parameter', 'estimate', 'units'], [[name, float(theta[j]), 'normalized persons' if j < 3 else 'dimensionless' if j == 5 else 'year^-1'] for j, name in enumerate(_legacy().NAMES)])
    _legacy().write_csv(output / 'initial_conditions.csv', ['compartment', 'initial', 'status'], [[name, float(_legacy().initial_state(theta, c)[j]), 'estimated' if j in (2, 3, 4) else 'balance' if j in (0, 6) else 'conditioned'] for j, name in enumerate(_legacy().COMPARTMENTS)])
    validation_coarse = _legacy().simulate(theta, validation, c, initial=training_result['final_state'])
    precision_delta = float(_legacy().np.max(_legacy().np.abs(validation_coarse['counts'] - validation_result['counts']) / train.observations.scales))
    validation_precision_passed = precision_delta <= 1e-05 and validation_result['checks']['max_quadrature_error_normalized'] <= 1e-08
    _legacy().write_json(output / 'numerical_checks.json', {'training': training_result['checks'], 'validation': validation_result['checks'], 'precision': {'max_relative_case_difference': precision_delta, 'validation_precision_passed': validation_precision_passed, 'training_precision_passed': True, 'difference_units': 'absolute case difference / training indicator mean', 'boundary_state_continuity_error': float(_legacy().np.max(_legacy().np.abs(validation_result['boundary_states'][0] - training_result['final_state'])))}})
    matches = all((_legacy().hashlib.sha256((output / name).read_bytes()).hexdigest() == value for name, value in freeze.items()))
    _legacy().write_json(output / 'validation_freeze_check.json', {'matches': matches, 'frozen_files': freeze, 'same_parameters': True, 'same_initial_conditions': True, 'no_refitting': True, 'validation_opened_after_selection': True})
    if not matches:
        raise RuntimeError('Frozen training selection changed during validation')
    _legacy().write_csv(output / 'annual_accumulation_curves.csv', ['year', 'month', *_legacy().INDICATORS], training_result['annual_curves'] + validation_result['annual_curves'])
    _legacy().write_json(output / 'boundary_states.json', {'training': training_result['boundary_states'], 'validation': validation_result['boundary_states'], 'state_continuity_2022': bool(_legacy().np.array_equal(training_result['final_state'], validation_result['boundary_states'][0]))})
    from hpv.models.tr4.time_varying_beta_report import write_report
    write_report(output, _legacy().Path(_legacy().__file__).resolve().parents[4] / 'docs/tr4_time_varying_beta_results.md')
    return {'output': str(output), 'selected': selected['label'], 'J_training': selected_j, 'converged': selected['converged'], 'main_simulations': budget.simulations, 'training_metrics': _legacy().metrics(training_result['counts'], train.observations), 'validation_metrics': _legacy().metrics(validation_result['counts'], validation.observations)}
run.__module__ = 'hpv.models.tr4.time_varying_beta_calibration'

def _legacy_main():
    import argparse
    parser = argparse.ArgumentParser(description=_legacy().__doc__)
    parser.add_argument('--output', required=True)
    args = parser.parse_args()
    print(_legacy().json.dumps(_legacy().run(args.output), ensure_ascii=False, indent=2))
if __name__ == '__main__':
    _legacy_main()
