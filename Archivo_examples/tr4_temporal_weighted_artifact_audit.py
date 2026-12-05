"""Verify frozen descriptive A/B artifacts without simulating or optimizing."""
from pathlib import Path
import argparse
import csv
import hashlib
import json
import re

import numpy as np

ARMS = ('A_uniform', 'B_temporal')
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

    def save(name, value):
        path = output/name
        if path.exists():
            if load(path) == value:
                return
            raise FileExistsError(f'Refusing to overwrite a different audit: {path}')
        with path.open('x', encoding='utf-8') as h:
            json.dump(value, h, ensure_ascii=False, indent=2, allow_nan=False)

    baseline = load(output/'preservation_before.json')
    missing, changed = [], []
    for relative, expected in baseline.items():
        p = root/relative
        if not p.exists():
            missing.append(relative)
        elif sha(p) != expected:
            changed.append(relative)
    allowed = 'docs/tr4_temporal_weighted_calibration_protocol.md'
    preservation = dict(historical_files_checked=len(baseline), missing=missing, changed=changed,
                        authorized_change=allowed,
                        historical_outputs_preserved=not missing and all(p == allowed for p in changed))
    save('preservation_check.json', preservation)
    assert preservation['historical_outputs_preserved'], preservation
    assert all(sha(root/p) == expected for p, expected in load(output/'source_hashes.json').items())
    assert all(sha(output/p) == expected for p, expected in load(output/'design_freeze_manifest.json').items())
    observations = rows(output/'observations_all_fit.csv')
    assert len(observations) == 32 and sum(r['included'] == 'True' for r in observations) == 31
    obs = {(int(r['year']), r['indicator']): r for r in observations}
    scales_rows = rows(output/'scales.csv')
    scales = {r['indicator']: float(r['scale_cases']) for r in scales_rows}
    n = {r['indicator']: int(r['n']) for r in scales_rows}
    assert [n[k] for k in INDICATORS] == [8, 8, 8, 7]
    assert np.allclose([scales[k] for k in INDICATORS], [17180.125, 27568.5, 4144.875, 22098/7], atol=1e-10, rtol=0)
    configs = [load(output/a/'configuration.json') for a in ARMS]
    cleaned = [{k: v for k, v in c.items() if k not in ('arm', 'scientific_weights', 'created_utc')} for c in configs]
    assert cleaned[0] == cleaned[1], 'A/B differs beyond weighting and identifying metadata'
    cross = rows(output/'objective_cross_evaluation.csv')
    max_endpoint_difference = 0.
    summaries = {}
    for arm in ARMS:
        directory = output/arm
        assert all(sha(directory/p) == expected for p, expected in load(directory/'selection_freeze_manifest.json').items())
        annual = rows(directory/'annual_predictions_2016_2023.csv')
        lookup = {(int(r['year']), r['indicator']): r for r in annual}
        assert len(annual) == 32 and all(r['phase'] == 'descriptive_fit' for r in annual)
        assert sum(bool(r['observed']) for r in annual) == 31
        for key, r in lookup.items():
            assert r['observed'] == obs[key]['observed']
        selected = load(directory/'selected_solution.json')
        main_budget = load(directory/'computational_budget.json')
        diag_budget = load(directory/'diagnostic_budget.json')
        starts = load(directory/'multistart.json')
        assert main_budget['actual_simulations'] <= 6000
        assert main_budget['elapsed_seconds'] <= 1200
        assert diag_budget['actual_simulations'] <= 120 and diag_budget['elapsed_seconds'] <= 60
        assert len(starts) == 6
        for record in starts:
            assert record['actual_simulations'] <= 1000
            for block in record['blocks']:
                if block['nfev'] is not None:
                    assert block['nfev'] <= {'A_CI': 10, 'B_rates': 15, 'C_joint': 80}[block['label']]
            if record['success']:
                assert record['blocks'][-1]['success'] and record['status'] > 0
        for evaluate in ARMS:
            jb = jr = 0.
            for name in INDICATORS:
                sub = [r for r in annual if r['indicator'] == name and r['observed']]
                w = np.array([1. if evaluate == ARMS[0] or int(r['year']) <= 2019 else .3 if int(r['year']) <= 2021 else 1.5 for r in sub])
                e = np.array([(float(r['predicted'])-float(r['observed']))/scales[name] for r in sub])
                jb += float(sum(w*e*e)/sum(w))
                jr += float(sum(w*e*e)/n[name])
            saved = next(r for r in cross if r['candidate'] == arm and r['evaluation_weights'] == evaluate)
            assert abs(jb-float(saved['J_bal'])) < 1e-12
            assert abs(jr-float(saved['J_raw_descriptive'])) < 1e-12
            if evaluate == arm:
                assert abs(jb-selected['J_bal']) < 1e-12 and abs(jr-selected['J_raw']) < 1e-12
        precision = load(directory/'candidate_precision_checks.json')
        chosen_check = next(r for r in precision if r['label'] == selected['label'])
        assert chosen_check['passed']
        eligible = [r for r in precision if r['passed']]
        status = {r['label']: r['success'] for r in starts}
        if any(status[r['label']] for r in eligible):
            eligible = [r for r in eligible if status[r['label']]]
        assert selected['J_bal'] <= min(r['J_bal'] for r in eligible)+1e-12
        parts = rows(directory/'objective_contributions.csv')
        assert abs(sum(float(r['J_bal_contribution']) for r in parts)-selected['J_bal']) < 1e-12
        assert abs(sum(float(r['J_raw_contribution']) for r in parts)-selected['J_raw']) < 1e-12
        stockrows = rows(directory/'trajectories.csv')
        x = np.array([[float(r[k]) for k in STATES] for r in stockrows])
        assert x.shape == (801, 8) and np.isfinite(x).all() and x.min() >= -2e-13
        assert np.max(np.abs(x[:, :6].sum(axis=1)-1)) < 1e-9
        assert np.max(np.abs(x[:, 6:].sum(axis=1)-1)) < 1e-9
        boundaries = np.array(load(directory/'boundary_states.json')['states'])
        assert boundaries.shape == (9, 8)
        assert np.allclose(x[300], boundaries[3], atol=2e-13, rtol=0)
        assert np.allclose(x[600], boundaries[6], atol=2e-13, rtol=0)
        checks = load(directory/'numerical_checks.json')
        assert checks['state_continuity_2022_error'] == 0 and checks['max_quadrature_error_normalized'] <= 1e-8
        curves = rows(directory/'annual_accumulation_curves.csv')
        assert len(curves) == 808
        for year in range(2016, 2024):
            annual_curves = [r for r in curves if int(r['year']) == year]
            for name in INDICATORS:
                values = np.array([float(r[name]) for r in annual_curves])
                assert len(values) == 101 and values[0] == 0 and np.all(np.diff(values) >= -1e-7)
                difference = abs(values[-1]-float(lookup[year, name]['predicted']))
                max_endpoint_difference = max(max_endpoint_difference, difference)
                assert difference <= 1e-8*max(1., values[-1])
        summaries[arm] = dict(J_bal=selected['J_bal'], J_raw=selected['J_raw'], converged=selected['converged'],
                             starts_converged=sum(r['success'] for r in starts), integrations=main_budget['actual_simulations'],
                             diagnostic_integrations=diag_budget['actual_simulations'])
    for arm in ARMS:
        weight_rows = [r for r in rows(output/'scientific_and_effective_weights.csv') if r['arm'] == arm]
        for name in INDICATORS:
            included = [r for r in weight_rows if r['indicator'] == name and r['included'] == 'True']
            assert abs(sum(float(r['normalized_weight']) for r in included)/n[name]-1) < 1e-14
            if arm == ARMS[1]:
                y2020 = next(r for r in included if r['year'] == '2020')
                y2022 = next(r for r in included if r['year'] == '2022')
                assert abs(float(y2022['scientific_weight'])/float(y2020['scientific_weight'])-5) < 1e-14
    changes = rows(output/'interannual_changes.csv')
    assert len(changes) == 54
    for arm in ARMS:
        assert len([r for r in changes if r['arm'] == arm]) == 27
    tests = (output/'focused_tests.txt').read_text(encoding='utf-8')
    assert tests.rstrip().endswith('OK')
    png = list((output/'figures').glob('*.png'))
    pdf = list((output/'figures').glob('*.pdf'))
    assert len(png) == len(pdf) == 8
    result = dict(all_passed=True, focused_tests=int(re.search(r'Ran (\d+) tests', tests).group(1)),
                  design='all 31 observations fitted; no independent validation',
                  only_experimental_difference='weights; identical seeds, scales, conditions and numeric settings',
                  sources_and_design_frozen=True, historical_outputs_preserved=True,
                  annual_endpoints_checked=64, endpoint_max_difference_cases=max_endpoint_difference,
                  interannual_pairs_per_candidate=27, figures_png_and_pdf=8, arms=summaries,
                  scope='Saved artifacts and arithmetic only; no additional integration or optimization')
    save('delivery_audit.json', result)
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', required=True)
    audit(parser.parse_args().output)
