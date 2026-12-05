"""Collector behavior on temporary references; never rewrites real fixtures."""
import hashlib
import json
from pathlib import Path
import tempfile
import unittest

from integrity_catalog import collect, historical_problems


class IntegrityCatalogTests(unittest.TestCase):
    # All synthetic references live outside the project.
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        self.folder = self.root/'tests/fixtures/revision'
        self.folder.mkdir(parents=True)

    # Write only a temporary manifest, preserving user-provided expectations.
    def manifest(self, data, name='manifest.json'):
        path = self.folder/name
        path.write_text(json.dumps(data), encoding='utf-8')
        return path

    # A single manifest reports both corrupt hashes, a missing file, and a good one.
    def test_all_entries_continue_after_two_bad_hashes_and_missing_file(self):
        for name in ('one', 'two', 'good'):
            (self.folder/name).write_bytes(b'valid')
        digest = hashlib.sha256(b'valid').hexdigest()
        path = self.manifest({'files': {
            'one': {'sha256': '0'*64}, 'two': {'sha256': '1'*64},
            'absent': {'sha256': digest}, 'good': {'sha256': digest, 'bytes': 5}}})
        original = path.read_bytes()
        result = collect(self.root, [path])
        self.assertEqual(path.read_bytes(), original)
        records = {Path(r['path']).name: r for r in result['records']}
        self.assertEqual(len(records), 4)
        self.assertEqual(records['good']['status'], 'passed')
        self.assertEqual(records['absent']['issues'], ['missing_file'])
        self.assertEqual(records['one']['issues'], ['sha256_mismatch'])
        self.assertEqual(records['two']['issues'], ['sha256_mismatch'])
        self.assertEqual(len(historical_problems(result)), 3)

    # Invalid JSON is reported without preventing a later manifest from being checked.
    def test_invalid_json_continues_to_other_manifests(self):
        bad = self.folder/'bad.json'
        bad.write_text('{invalid', encoding='utf-8')
        (self.folder/'good').write_bytes(b'good')
        good = self.manifest({'outputs': {'good': {'sha256': hashlib.sha256(b'good').hexdigest()}}})
        result = collect(self.root, [bad, good])
        self.assertEqual(len(result['manifests']), 2)
        self.assertEqual(len(historical_problems(result)), 1)
        self.assertTrue(any(r['status'] == 'passed' for r in result['records']))

    # Different revisions retain their expected hashes for the same path.
    def test_two_historical_expectations_for_same_file_remain_distinct(self):
        (self.folder/'same').write_bytes(b'now')
        one = self.manifest({'files': {'same': {'sha256': '0'*64}}}, 'one.json')
        two = self.manifest({'files': {'same': {'sha256': '1'*64}}}, 'two.json')
        records = collect(self.root, [one, two])['records']
        self.assertEqual(len(records), 2)
        self.assertEqual(len({r['path'] for r in records}), 1)
        self.assertEqual({r['expected_sha256'] for r in records}, {'0'*64, '1'*64})
        self.assertTrue(all(r['status'] == 'discrepancy' for r in records))

    # Byte size and hash are checked independently, not in an aborting assertion chain.
    def test_size_and_hash_discrepancies_both_reported(self):
        (self.folder/'file').write_bytes(b'x')
        path = self.manifest({'files': {'file': {'sha256': '0'*64, 'bytes': 5}}})
        self.assertEqual(collect(self.root, [path])['records'][0]['issues'],
                         ['sha256_mismatch', 'size_mismatch'])

    # Lineage covers both sections and every before/after/history expectation.
    def test_lineage_sections_are_current_sources_not_archive_corruption(self):
        path = self.manifest({'python': {'src/hpv/a.py': {
            'before_sha256': '0'*64, 'after_sha256': '1'*64,
            'historical_sha256': ['2'*64]}}, 'new_python': {'src/hpv/b.py': '3'*64}})
        result = collect(self.root, [path])
        self.assertEqual(len(result['records']), 4)
        self.assertTrue(all(r['kind'] == 'current_source' for r in result['records']))
        self.assertEqual(historical_problems(result), [])
        self.assertTrue(any(r['section'].startswith('new_python/') for r in result['records']))

    # Absence of an expectation is explicit, not a verified archive.
    def test_reference_without_digest_or_size_is_unverified(self):
        (self.folder/'file').write_bytes(b'data')
        path = self.manifest({'files': {'file': {}}})
        result = collect(self.root, [path])
        self.assertEqual(result['records'][0]['status'], 'unverified')
        self.assertEqual(len(historical_problems(result)), 1)

    # Malformed digests remain errors while good entries still get processed.
    def test_invalid_digest_and_missing_manifest_are_not_passes(self):
        (self.folder/'file').write_bytes(b'data')
        path = self.manifest({'files': {'file': {'sha256': 'bad'}}})
        result = collect(self.root, [path, self.folder/'absent.json'])
        self.assertEqual(len(historical_problems(result)), 2)
        self.assertTrue(any('invalid_sha256' in r['issues'] for r in result['records']))

    # Ordering is independent of input order and manifests are never rewritten.
    def test_result_is_deterministic(self):
        one = self.manifest({'files': {'z': {'sha256': '0'*64}}}, 'one.json')
        two = self.manifest({'files': {'a': {'sha256': '1'*64}}}, 'two.json')
        self.assertEqual(collect(self.root, [one, two]), collect(self.root, [two, one, one]))

    # Prose in audit fields is not an inventory and must not abort other sections.
    def test_audit_prose_and_unknown_digest_coverage(self):
        path = self.manifest({'matlab': 'Narrative audit, not files',
                              'unexpected': {'hash': '0'*64}})
        result = collect(self.root, [path])
        self.assertEqual(result['manifests'][0]['status'], 'partial_schema')
        self.assertEqual(result['manifests'][0]['unhandled_digest_fields'], ['unexpected/hash'])
        self.assertEqual(len(historical_problems(result)), 1)

    # A documented before-copy remains required even when removed from the filesystem.
    def test_missing_known_before_copy_is_not_dropped(self):
        folder = self.root/'tests/fixtures/waning_month61'
        folder.mkdir()
        path = folder/'audit_before.json'
        path.write_text(json.dumps({'before_python_sha256': {
            'src/hpv/parameters/waning.py': '0'*64}}), encoding='utf-8')
        result = collect(self.root, [path])
        archives = [r for r in result['records'] if r['kind'] == 'historical']
        self.assertEqual(len(archives), 1)
        self.assertEqual(archives[0]['issues'], ['missing_file'])
        self.assertEqual(len(historical_problems(result)), 1)


if __name__ == '__main__':
    unittest.main()
