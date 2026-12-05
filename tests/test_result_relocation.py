"""Result relocation preserves archived bytes and resolves legacy manifest paths."""
import hashlib
import json
from pathlib import Path
import unittest

from hpv.utils.result_paths import PROJECT_ROOT, resolve_result_path


AUDIT = PROJECT_ROOT / 'docs/results_reorganization_tr0_tr6_tr8_20261111'


class ResultRelocationTests(unittest.TestCase):
    def test_every_relocated_file_matches_its_original_hash(self):
        plan = json.loads((AUDIT / 'planned_moves.json').read_text(encoding='utf-8'))
        self.assertEqual(len(plan['files']), 191)
        for record in plan['files']:
            with self.subTest(original=record['old_path']):
                current = resolve_result_path(record['old_path'])
                self.assertEqual(current, PROJECT_ROOT / record['new_path'])
                self.assertTrue(current.is_file())
                self.assertEqual(current.stat().st_size, record['bytes'])
                self.assertEqual(hashlib.sha256(current.read_bytes()).hexdigest(), record['sha256'])

    def test_windows_manifest_paths_and_nested_case_are_resolved(self):
        self.assertEqual(resolve_result_path(r'docs\tr8_figures\case_4\validation.json'),
                         PROJECT_ROOT / 'results/Tr8/validacion_modelo/case_4/validation.json')
        self.assertTrue(resolve_result_path(r'docs\tr8_figures\case_4\validation.json').is_file())

    def test_figure_references_inside_frozen_manifests_still_resolve(self):
        for old in ('docs/tr6_figures/validation.json', 'docs/tr8_figures/validation.json',
                    'docs/tr8_figures/case_4/validation.json'):
            manifest = json.loads(resolve_result_path(old).read_text(encoding='utf-8'))
            for path in manifest['figures']:
                with self.subTest(manifest=old, figure=path):
                    self.assertTrue(resolve_result_path(path).is_file())

    def test_tr4_antibodies_and_shared_validation_packages_stay_in_place(self):
        for path in ('results/antibodies', 'docs/tr4_figures',
                     'docs/baseline_tr6_tr8_2026-11-03',
                     'docs/constant_population_2026-11-03',
                     'docs/constant_population_differentiated_2026-11-03',
                     'results/tr4_temporal_weighted_calibration'):
            with self.subTest(path=path):
                expected = {'docs/tr4_figures': 'results/Tr4/pruebas/validacion_modelo',
                    'results/tr4_temporal_weighted_calibration':
                    'results/Tr4/historico/tr4_temporal_weighted_calibration'}.get(path, path)
                self.assertEqual(resolve_result_path(path), PROJECT_ROOT / expected)
                self.assertTrue(resolve_result_path(path).is_dir())

    def test_paths_outside_project_are_rejected(self):
        for path in ('../outside', PROJECT_ROOT.parent / 'outside'):
            with self.subTest(path=str(path)), self.assertRaises(ValueError):
                resolve_result_path(path)


if __name__ == '__main__':
    unittest.main()
