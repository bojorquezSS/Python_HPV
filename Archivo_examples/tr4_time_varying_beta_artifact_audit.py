"""Audit one frozen M1 run using saved artifacts only; no fitting or integration."""
from pathlib import Path
import argparse
import csv
import hashlib
import json
import re

import numpy as np


def audit(output):
    output = Path(output).resolve()
    root = Path(__file__).resolve().parents[1]

    def load(name):
        return json.loads((output/name).read_text(encoding='utf-8'))

    def rows(path):
        with Path(path).open(encoding='utf-8', newline='') as handle:
            return list(csv.DictReader(handle))

    def digest(path):
        return hashlib.sha256(Path(path).read_bytes()).hexdigest()

    def save(name, obj):
        path = output/name
        if path.exists():
            if json.loads(path.read_text(encoding='utf-8')) == obj:
                return
            raise FileExistsError(f'Refusing to replace a different audit: {path}')
        with path.open('x', encoding='utf-8') as handle:
            json.dump(obj, handle, ensure_ascii=False, indent=2, allow_nan=False)

    before = load('preservation_before.json')
    allowed = 'docs/tr4_time_varying_beta_protocol.md'
    changed, missing = [], []
    for relative, expected in before.items():
        path = root/relative
        if not path.is_file():
            missing.append(relative)
        elif digest(path) != expected:
            changed.append(relative)
    preservation = {'historical_files_checked': len(before), 'missing': missing,
                    'changed': changed, 'authorized_change': allowed,
                    'historical_outputs_preserved': not missing and all(p == allowed for p in changed)}
    save('preservation_check.json', preservation)
    assert preservation['historical_outputs_preserved'], preservation
    frozen = load('selection_freeze_manifest.json')
    freeze_matches = all(digest(output/name) == expected for name, expected in frozen.items())
    source_matches = all(digest(root/name) == expected for name, expected in load('source_hashes.json').items())
    assert freeze_matches and source_matches
    config, selected = load('configuration.json'), load('selected_solution.json')
    baseline = Path(config['baseline'])
    old = json.loads((baseline/'selected_solution.json').read_text(encoding='utf-8'))
    assert (output/'observations_training.csv').read_bytes() == (baseline/'observations_training.csv').read_bytes()
    assert (output/'training_scales.csv').read_bytes() == (baseline/'training_scales.csv').read_bytes()
    assert (output/'training_external_inputs.csv').read_bytes() == (baseline/'training_external_inputs.csv').read_bytes()
    scales_rows = rows(output/'training_scales.csv')
    scales = {r['indicator']: float(r['scale_cases']) for r in scales_rows}
    sizes = {r['indicator']: int(r['n']) for r in scales_rows}
    predictions = rows(output/'annual_predictions_2016_2023.csv')
    lookup = {(int(r['year']), r['indicator']): r for r in predictions}
    train = [r for r in predictions if r['phase'] == 'training' and r['observed']]
    valid = [r for r in predictions if r['phase'] == 'validation' and r['observed']]
    assert len(train) == 23 and len(valid) == 8
    j = sum(((float(r['predicted'])-float(r['observed']))/scales[r['indicator']])**2/sizes[r['indicator']] for r in train)
    assert abs(j-selected['J']) < 1e-12
    period = rows(output/'training_period_metrics.csv')
    for model, target in (('M0', old['J']), ('M1', selected['J'])):
        assert abs(sum(float(r['J_contribution_global_weights']) for r in period if r['model'] == model)-target) < 1e-12
    stockrows = rows(output/'trajectories.csv')
    names = ('Sf', 'Vf', 'If', 'L', 'H', 'Cf', 'Sm', 'Im')
    x = np.array([[float(r[name]) for name in names] for r in stockrows])
    assert len(x) == 801 and np.isfinite(x).all() and x.min() >= -2e-13
    assert np.max(np.abs(x[:, :6].sum(axis=1)-1)) < 1e-9
    assert np.max(np.abs(x[:, 6:].sum(axis=1)-1)) < 1e-9
    boundaries = load('boundary_states.json')
    assert np.array_equal(boundaries['training'][-1], boundaries['validation'][0])
    assert np.array_equal(x[300], boundaries['training'][3])
    assert np.array_equal(x[600], boundaries['training'][-1])
    curves = rows(output/'annual_accumulation_curves.csv')
    max_difference = 0.
    for year in range(2016, 2024):
        annual = [r for r in curves if int(r['year']) == year]
        assert len(annual) == 101
        for name in ('HPV_f', 'LSIL', 'HSIL', 'CC'):
            values = np.array([float(r[name]) for r in annual])
            assert values[0] == 0 and np.all(np.diff(values) >= -1e-7)
            error = abs(values[-1]-float(lookup[year, name]['predicted']))
            max_difference = max(max_difference, error)
            assert error <= 1e-8*max(1., abs(values[-1]))
    coeffs = rows(output/'transmission_by_year.csv')
    t = selected['theta']
    for r in coeffs:
        factor = 1. if int(r['year']) < 2019 else t['a2']
        assert float(r['factor']) == factor
        assert float(r['beta_f']) == factor*t['beta_f1']
        assert float(r['beta_m']) == factor*t['beta_m1']
    checks = load('numerical_checks.json')
    assert checks['precision']['training_precision_passed'] and checks['precision']['validation_precision_passed']
    assert load('validation_freeze_check.json')['matches']
    tests = (output/'focused_tests.txt').read_text(encoding='utf-8')
    assert tests.rstrip().endswith('OK')
    test_count = int(re.search(r'Ran (\d+) tests', tests).group(1))
    figures = list((output/'figures').glob('*.png'))
    assert len(figures) == 7 and len(list((output/'figures').glob('*.pdf'))) == 7
    result = {'all_passed': True, 'focused_tests': test_count,
              'same_training_observations_scales_external_inputs_as_M0': True,
              'training_observations': len(train), 'validation_observations': len(valid),
              'J_recomputed': j, 'freeze_matches': freeze_matches, 'source_hashes_match': source_matches,
              'states': len(x), 'annual_curve_points': len(curves),
              'annual_endpoints_checked': 32, 'endpoint_max_difference_cases': max_difference,
              'state_continuity_2019_and_2022': True, 'figures_png_and_pdf': len(figures),
              'historical_outputs_preserved': True,
              'scope': 'Saved artifacts and arithmetic only; no new simulation or optimization'}
    save('delivery_audit.json', result)
    ident = load('identifiability.json')
    summary = {'J': selected['J'], 'J_M0': old['J'], 'condition': ident['condition'],
               'beta_cosine': ident['column_cosines'][3][4],
               'beta_f_a2_cosine': ident['column_cosines'][3][5],
               'beta_m_a2_cosine': ident['column_cosines'][4][5],
               'weakest_direction': dict(zip(config['names'], ident['weakest_direction'])),
               'validation_2022_to_2023_percent': {
                   name: 100*(float(lookup[2023, name]['predicted'])/float(lookup[2022, name]['predicted'])-1)
                   for name in ('HPV_f', 'LSIL', 'HSIL', 'CC')}, 'audit': result}
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', required=True)
    audit(parser.parse_args().output)
