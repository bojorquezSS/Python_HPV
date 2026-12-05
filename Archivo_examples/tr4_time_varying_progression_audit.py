"""Audit M3 and its frozen M1-B reference using saved artifacts only."""
from pathlib import Path
import argparse
import csv
import hashlib
import json
import re

import numpy as np

MODELS = ('M1_B_reference', 'M3')
INDICATORS = ('HPV_f', 'LSIL', 'HSIL', 'CC')
STATES = ('Sf', 'Vf', 'If', 'L', 'H', 'Cf', 'Sm', 'Im')


def audit(output):
    output = Path(output).resolve()
    root = Path(__file__).resolve().parents[1]

    def load(path):
        return json.loads(Path(path).read_text(encoding='utf-8'))

    def rows(path):
        with Path(path).open(encoding='utf-8', newline='') as h:
            return list(csv.DictReader(h))

    def sha(path):
        return hashlib.sha256(Path(path).read_bytes()).hexdigest()

    def save(name, data):
        path = output/name
        if path.exists():
            if load(path) == data:
                return
            raise FileExistsError(f'Refusing to replace a different audit: {path}')
        with path.open('x', encoding='utf-8') as h:
            json.dump(data, h, ensure_ascii=False, indent=2, allow_nan=False)

    before = load(output/'preservation_before.json')
    changed, missing = [], []
    for rel, expected in before.items():
        path = root/rel
        if not path.exists():
            missing.append(rel)
        elif sha(path) != expected:
            changed.append(rel)
    preservation = dict(historical_files_checked=len(before), changed=changed, missing=missing,
                        all_historical_files_unchanged=not changed and not missing)
    save('preservation_check.json', preservation)
    assert preservation['all_historical_files_unchanged'], preservation
    assert all(sha(root/rel) == expected for rel, expected in load(output/'source_hashes.json').items())
    assert all(sha(output/name) == expected for name, expected in load(output/'design_freeze_manifest.json').items())
    ref_manifest = load(output/'reference_manifest.json')
    ref_original = Path(ref_manifest['original'])
    for name, expected in ref_manifest['files'].items():
        assert sha(output/'M1_B_reference'/name) == sha(ref_original/name) == expected
    contract = load(output/'execution_contract.json')
    previous = load(ref_original.parent/'common_configuration.json')
    seeds = contract['seeds']
    assert len(seeds) == 6 and len(contract['names']) == 10
    assert contract['names'][-1] == 'b2'
    assert contract['conditioning'] == previous['conditioning']
    for new, old in zip(seeds, previous['seeds']):
        assert new['label'] == old['label'] and new['theta'][:9] == old['theta'] and new['theta'][9] == 1.
    for name in ('observations_all_fit.csv', 'scales.csv', 'external_input_nodes.csv'):
        assert (output/name).read_bytes() == (ref_original.parent/name).read_bytes()
    observations = rows(output/'observations_all_fit.csv')
    assert len(observations) == 32 and sum(r['included'] == 'True' for r in observations) == 31
    obs = {(int(r['year']), r['indicator']): r for r in observations}
    scale_rows = rows(output/'scales.csv')
    scales = {r['indicator']: float(r['scale_cases']) for r in scale_rows}
    n = {r['indicator']: int(r['n']) for r in scale_rows}
    assert [n[k] for k in INDICATORS] == [8, 8, 8, 7]
    assert np.allclose([scales[k] for k in INDICATORS], [17180.125, 27568.5, 4144.875, 22098/7], rtol=0, atol=1e-10)
    crossed = rows(output/'objective_cross_evaluation.csv')
    period_parts = rows(output/'objective_period_contributions.csv')
    max_endpoint_error = 0.
    summaries = {}
    for model in MODELS:
        directory = output/model
        if model == 'M3':
            assert all(sha(directory/name) == expected for name, expected in load(directory/'selection_freeze_manifest.json').items())
        predictions = rows(directory/'annual_predictions_2016_2023.csv')
        lookup = {(int(r['year']), r['indicator']): r for r in predictions}
        assert len(predictions) == 32 and sum(bool(r['observed']) for r in predictions) == 31
        assert all(r['phase'] == 'descriptive_fit' for r in predictions)
        for key, row in lookup.items():
            assert row['observed'] == obs[key]['observed']
            expected_w = 1. if key[0] <= 2019 else .3 if key[0] <= 2021 else 1.5
            assert float(row['scientific_weight']) == expected_w
        selected = load(directory/'selected_solution.json')
        jb = jr = ju = 0.
        for name in INDICATORS:
            sub = [r for r in predictions if r['indicator'] == name and r['observed']]
            w = np.array([float(r['scientific_weight']) for r in sub])
            e = np.array([(float(r['predicted'])-float(r['observed']))/scales[name] for r in sub])
            jb += float(sum(w*e*e)/sum(w))
            jr += float(sum(w*e*e)/n[name])
            ju += float(sum(e*e)/n[name])
        assert abs(jb-selected['J_bal']) < 1e-12 and abs(jr-selected['J_raw']) < 1e-12
        assert abs(ju-selected['J_uniform']) < 1e-12
        row = next(r for r in crossed if r['candidate'] == model and r['evaluation_weights'] == 'temporal_common')
        assert abs(float(row['J_bal'])-jb) < 1e-12
        for partition in ('weight_period', 'parameter_period'):
            sub = [r for r in period_parts if r['arm'] == model and r['partition'] == partition]
            assert abs(sum(float(r['J_bal_contribution']) for r in sub)-jb) < 1e-12
            assert abs(sum(float(r['J_raw_contribution']) for r in sub)-jr) < 1e-12
        states = rows(directory/'trajectories.csv')
        x = np.array([[float(r[name]) for name in STATES] for r in states])
        assert x.shape == (801, 8) and np.isfinite(x).all() and x.min() >= -2e-13
        assert np.max(np.abs(x[:, :6].sum(axis=1)-1)) < 1e-9
        assert np.max(np.abs(x[:, 6:].sum(axis=1)-1)) < 1e-9
        boundaries = np.array(load(directory/'boundary_states.json')['states'])
        assert boundaries.shape == (9, 8)
        assert np.allclose(x[300], boundaries[3], rtol=0, atol=2e-13)
        assert np.allclose(x[600], boundaries[6], rtol=0, atol=2e-13)
        checks = load(directory/'numerical_checks.json')
        assert checks['state_continuity_2022_error'] == 0 and checks['max_quadrature_error_normalized'] <= 1e-8
        curves = rows(directory/'annual_accumulation_curves.csv')
        assert len(curves) == 808
        for year in range(2016, 2024):
            year_curves = [r for r in curves if int(r['year']) == year]
            for name in INDICATORS:
                values = np.array([float(r[name]) for r in year_curves])
                assert len(values) == 101 and values[0] == 0 and np.all(np.diff(values) >= -1e-7)
                difference = abs(values[-1]-float(lookup[year, name]['predicted']))
                max_endpoint_error = max(max_endpoint_error, difference)
                assert difference <= 1e-8*max(1, values[-1])
        precision = load(directory/'candidate_precision_checks.json')
        assert next(r for r in precision if r['label'] == selected['label'])['passed']
        if model == 'M3':
            starts = load(directory/'multistart.json')
            budget = load(directory/'computational_budget.json')
            diagnostic = load(directory/'diagnostic_budget.json')
            assert 1 <= len(starts) <= 6
            assert budget['actual_simulations'] <= 6600 and budget['elapsed_seconds'] <= 1320
            assert diagnostic['actual_simulations'] <= 120 and diagnostic['elapsed_seconds'] <= 60
            for record in starts:
                assert record['actual_simulations'] <= 1100
                for block in record['blocks']:
                    if block['nfev'] is not None:
                        assert block['nfev'] <= {'A_CI': 10, 'B_rates': 15, 'C_joint': 80}[block['label']]
                if record['success']:
                    assert record['status'] > 0 and record['blocks'][-1]['success']
            statuses = {r['label']: r['success'] for r in starts}
            eligible = [r for r in precision if r['passed']]
            if any(statuses[r['label']] for r in eligible):
                eligible = [r for r in eligible if statuses[r['label']]]
            assert selected['J_bal'] <= min(r['J_bal'] for r in eligible)+1e-12
            ident = load(directory/'identifiability.json')
            if ident['status'] == 'completed':
                assert len(ident['parameter_names']) == 10
                assert np.array(ident['B_temporal']['jacobian_physical']).shape == (31, 10)
        summaries[model] = dict(J_bal=jb, J_raw=jr, J_uniform=ju, converged=selected['converged'])
    rates = rows(output/'progression_by_period.csv')
    for model in MODELS:
        t = load(output/model/'selected_solution.json')['theta']
        for row in [r for r in rates if r['model'] == model]:
            factor = 1. if row['period'] == '2016-2018' else t.get('b2', 1.)
            for name in ('PL', 'PH', 'PrC'):
                assert abs(float(row[name])-t[name]*factor) <= 1e-12*max(1, abs(t[name]*factor))
    assert len(rows(output/'interannual_changes.csv')) == 54
    tests = (output/'focused_tests.txt').read_text(encoding='utf-8')
    assert tests.rstrip().endswith('OK') and 'test_archived_M1_B_is_reproduced_at_b2_one' in tests
    specs = rows(output/'figure_index.csv')
    assert len(specs) == 9 and len(list((output/'figures').glob('*.png'))) == 9 and len(list((output/'figures').glob('*.pdf'))) == 9
    assert all(Path(r['Windows_full_path']).is_file() for r in specs)
    result = dict(all_passed=True, focused_tests=int(re.search(r'Ran (\d+) tests', tests).group(1)),
        design='descriptive, 31 observations in 2016-2023; no independent validation',
        exact_M1_equivalence_and_archived_reference_test_passed=True, same_inputs_and_objective=True,
        six_archived_base_seeds_with_b2_one=True, sources_and_selection_frozen=True,
        all_historical_files_unchanged=True, reference_original_and_copies_identical=True,
        reference_refitted=False, annual_endpoints_checked=64, endpoint_max_difference_cases=max_endpoint_error,
        figures_png_and_pdf=9, interannual_pairs_per_candidate=27, models=summaries,
        scope='Saved files and arithmetic only; no new integration or optimization')
    save('delivery_audit.json', result)
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', required=True)
    audit(parser.parse_args().output)
