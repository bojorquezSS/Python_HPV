"""Tr4 result moves preserve bytes, frozen sources and execution-local figures."""
import hashlib
import json
from pathlib import Path
import tempfile
import unittest

from hpv.utils.result_paths import PROJECT_ROOT, resolve_result_path, bind_tr4_result_references
from hpv.models.tr4 import selected_simulation as replay


AUDIT = PROJECT_ROOT / 'results/Tr4/pruebas/organizacion_resultados_20261111'


class Tr4ResultRelocationTests(unittest.TestCase):
    def test_all_moved_results_preserve_hash_size_and_internal_structure(self):
        plan = json.loads((AUDIT / 'planned_moves.json').read_text(encoding='utf-8'))
        self.assertEqual(len(plan['files']), 1890)
        directories = [d for g in plan['groups'] for d in g['directories']]
        for row in plan['files']:
            with self.subTest(path=row['old_path']):
                actual = resolve_result_path(row['old_path'])
                self.assertEqual(actual, PROJECT_ROOT / row['new_path'])
                self.assertEqual(actual.stat().st_size, row['bytes'])
                self.assertEqual(hashlib.sha256(actual.read_bytes()).hexdigest(), row['sha256'])
                directory = next(d for d in directories if row['old_path'].startswith(d['old_path'] + '/'))
                self.assertEqual(Path(row['old_path']).relative_to(directory['old_path']),
                                 Path(row['new_path']).relative_to(directory['new_path']))

    def test_frozen_F_G_sources_and_complete_comparators_remain_available(self):
        for label, comparators in [('F1', ('F1', 'F2', 'reference_E1', 'reference_E2')),
                                   ('G', ('G', 'F1', 'F2', 'E2'))]:
            reference = replay.project_path(replay.REFERENCES[label])
            replay.verify_hashes(replay.read_json(reference / 'source_hashes.json'))
            self.assertTrue((reference / 'figures').is_dir())
            for name in comparators:
                self.assertTrue((reference / name / 'selected_solution.json').is_file())
                self.assertTrue((reference / name / 'trajectories.csv').is_file())

    def test_temporal_dependencies_are_resolved_without_replacing_numerical_functions(self):
        old_simulate, old_rhs = replay.f.simulate, replay.f.derivatives
        bind_tr4_result_references()
        self.assertIs(replay.f.simulate, old_simulate)
        self.assertIs(replay.f.derivatives, old_rhs)
        for p in replay.TEMPORAL_DEPENDENCIES:
            actual = replay.project_path(p)
            self.assertTrue(actual.is_relative_to(PROJECT_ROOT / 'results/Tr4/historico'))
            self.assertTrue(actual.is_file())

    def test_staged_resolution_falls_back_only_until_destination_exists(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            old = root / 'results/tr4_temporal_weighted_calibration/probe.json'
            new = root / 'results/Tr4/historico/tr4_temporal_weighted_calibration/probe.json'
            old.parent.mkdir(parents=True)
            old.write_text('{}', encoding='utf-8')
            self.assertEqual(resolve_result_path(old, root=root, prefer_existing=True), old)
            new.parent.mkdir(parents=True)
            new.write_text('{}', encoding='utf-8')
            self.assertEqual(resolve_result_path(old, root=root, prefer_existing=True), new)

    def test_migration_artifacts_are_not_relocated(self):
        for path in ('results/retrospective_lsoda_validation', 'results/lsoda_validation.json',
                     'results/odeint_interface_baseline.npz'):
            self.assertEqual(resolve_result_path(path), PROJECT_ROOT / path)
            self.assertTrue((PROJECT_ROOT / path).exists())

    def test_existing_selected_simulation_figures_stay_with_their_execution(self):
        for label in ('F1', 'G'):
            for run in (PROJECT_ROOT / 'results/Tr4/simulaciones' / label).glob('run_*'):
                if not (run / 'manifest.json').is_file():
                    continue
                manifest = replay.read_json(run / 'manifest.json')
                self.assertTrue((run / 'trajectories.csv').is_file())
                for figure in manifest['figures']:
                    self.assertEqual(Path(figure).parts[0], 'figures')
                    self.assertTrue((run / figure).is_file())


if __name__ == '__main__':
    unittest.main()
