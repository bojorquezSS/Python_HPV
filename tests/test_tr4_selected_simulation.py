"""Focused contracts for fixed-parameter F1/G replay and immutable references."""
from contextlib import ExitStack
import copy
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

import numpy as np

from hpv.models.tr4 import selected_simulation as replay


class SelectedSimulationTests(unittest.TestCase):
    def test_both_candidates_reproduce_without_any_fit_or_seed_generation(self):
        # Historical functions must remain untouched on disk and never be called here.
        originals = {p: replay.sha(p) for p in (replay.ROOT / 'src/hpv').rglob('*.py')}
        for reference in replay.REFERENCES.values():
            originals.update({p: replay.sha(p) for p in replay.project_path(reference).rglob('*') if p.is_file()})
        originals.update({replay.project_path(p): replay.sha(replay.project_path(p))
                          for p in replay.TEMPORAL_DEPENDENCIES})
        with tempfile.TemporaryDirectory(dir=replay.ROOT, prefix='selected_replay_test_') as temporary:
            with ExitStack() as stack:
                for name, module in list(sys.modules.items()):
                    if not name.startswith('hpv.models.tr4.') or name.startswith('hpv.models.tr4.selected_simulation'):
                        continue
                    for operation in ('least_squares', 'initializations', 'seeds', 'optimize',
                                      'optimize_block', 'run', 'run_arm', 'prepare_directory'):
                        if hasattr(module, operation):
                            stack.enter_context(patch.object(module, operation,
                                side_effect=AssertionError('Forbidden calibration operation: ' + name + '.' + operation)))
                for label in ('F1', 'G'):
                    with self.subTest(calibration=label):
                        relative = Path(temporary).relative_to(replay.ROOT) / label
                        output = replay.run(label, relative, operation='reproduce')
                        verification = replay.read_json(output / 'verification.json')
                        self.assertTrue(verification['passed'])
                        self.assertEqual(verification['comparable_observations'], 31)
                        self.assertEqual(verification['annual_predictions'], 32)
                        self.assertEqual(verification['trajectory_shape'], [801, 8])
                        for key in ('max_state_difference', 'max_annual_prediction_difference',
                                    'max_comparable_prediction_difference', 'max_accumulation_difference'):
                            self.assertLessEqual(verification[key], replay.COMPARISON_LIMITS[
                                'states' if key == 'max_state_difference' else 'counts'])
                        config = replay.read_json(output / 'configuration.json')
                        self.assertEqual(config['method'], 'LSODA')
                        self.assertEqual((config['rtol'], config['atol']), (1e-11, 1e-14))
                        self.assertFalse(config['optimizer_called'])
                        self.assertFalse(config['seeds_generated'])
                        self.assertEqual(config['conditioning']['vf0'], 0)
                        self.assertEqual(len(replay.read_json(output / 'parameters.json')), 14)
                        manifest = replay.read_json(output / 'manifest.json')
                        self.assertEqual(manifest['status'], 'complete')
                        self.assertEqual(len(manifest['figures']), 6)
                        for name, digest in manifest['files_sha256'].items():
                            self.assertEqual(replay.sha(output / name), digest)
                        for name in manifest['figures']:
                            with (output / name).open('rb') as stream:
                                self.assertEqual(stream.read(8), b'\x89PNG\r\n\x1a\n')
                        source = replay.read_json(output / 'sources.json')
                        self.assertTrue(source['original_files_unchanged'])
                        self.assertTrue(all(not Path(p).is_absolute() for p in source['sha256']))
                        self.assertNotIn(str(replay.ROOT), (output / 'configuration.json').read_text(encoding='utf-8'))
                        self.assertNotIn(str(replay.ROOT), (output / 'sources.json').read_text(encoding='utf-8'))
        self.assertTrue(all(replay.sha(p) == digest for p, digest in originals.items()))

    def test_existing_directory_is_rejected_before_simulation(self):
        with patch.object(replay, 'simulate_candidate', side_effect=AssertionError('Must not simulate')):
            with self.assertRaises(FileExistsError):
                replay.run('F1', 'results/tr4_four_progression_blocks_experiment_F')

    def test_absolute_escape_and_root_paths_are_rejected(self):
        for path in (replay.ROOT, '../escape', '.'):
            with self.subTest(path=path), self.assertRaises(ValueError):
                replay.project_path(path)

    def test_missing_dependency_is_detected_before_output(self):
        with tempfile.TemporaryDirectory(dir=replay.ROOT, prefix='selected_replay_test_') as temporary:
            output = Path(temporary) / 'missing'
            with patch.object(replay, 'TEMPORAL_DEPENDENCIES',
                              (*replay.TEMPORAL_DEPENDENCIES, Path('results/not_present_selected_replay.json'))):
                with self.assertRaisesRegex(FileNotFoundError, 'Missing required files'):
                    replay.audit_candidate('F1')
            self.assertFalse(output.exists())

    def test_changed_physical_parameter_is_rejected_by_model_validation(self):
        original = replay.read_json
        def altered(path):
            value = original(path)
            if Path(path).name == 'scientific_configuration.json':
                value = copy.deepcopy(value)
                value['candidates']['G']['parameters']['beta_f1'] = -1.
            return value
        with patch.object(replay, 'read_json', side_effect=altered), self.assertRaises(ValueError):
            replay.load_candidate('G')

    def test_reference_hash_mismatch_is_rejected(self):
        with self.assertRaisesRegex(ValueError, 'hash mismatch'):
            replay.verify_hashes({'src/hpv/models/tr4/equations.py': '0' * 64})

    def test_missing_selected_file_is_reported(self):
        with patch.dict(replay.REFERENCES, F1=Path('results/not_present_selected_candidate')):
            with self.assertRaises(FileNotFoundError):
                replay.audit_candidate('F1')

    def test_verification_detects_trajectory_or_prediction_changes(self):
        candidate = replay.load_candidate('F1')
        original = replay.simulate_candidate(candidate)
        for field in ('states', 'counts', 'annual_curves'):
            result = copy.deepcopy(original)
            if field == 'annual_curves':
                result[field][50][2] += 1.
            else:
                result[field][1, 0] += .01
            with self.subTest(field=field):
                self.assertFalse(replay.compare_candidate(candidate, result)['passed'])

    def test_failed_verification_is_persisted_without_complete_manifest(self):
        with tempfile.TemporaryDirectory(dir=replay.ROOT, prefix='selected_replay_test_') as temporary:
            relative = Path(temporary).relative_to(replay.ROOT) / 'failed'
            with patch.object(replay, 'compare_candidate', return_value={'passed': False}), \
                    self.assertRaisesRegex(ValueError, 'tolerances exceeded'):
                replay.run('G', relative, operation='reproduce')
            output = replay.ROOT / relative
            self.assertTrue((output / 'verification.json').is_file())
            self.assertTrue((output / 'failure.json').is_file())
            self.assertFalse((output / 'manifest.json').exists())
            with self.assertRaises(FileExistsError):
                replay.run('G', relative)

    def test_invalid_cli_selection_exits_before_execution(self):
        with patch.object(replay, 'run', side_effect=AssertionError('Must not run')):
            with self.assertRaises(SystemExit) as error:
                replay.main(['--calibration', 'F2'])
        self.assertEqual(error.exception.code, 2)


if __name__ == '__main__':
    unittest.main()
