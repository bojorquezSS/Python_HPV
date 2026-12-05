"""Archived integrity only; current-source differences remain traceability data."""
import json
from pathlib import Path
import re
import unittest

from integrity_catalog import ROOT, collect, historical_problems


class HistoricalSnapshotIntegrityTests(unittest.TestCase):
    # Collect everything before any assertion can interrupt a test.
    @classmethod
    def setUpClass(cls):
        cls.catalog = collect()

    # Every unavailable, corrupt, or unsupported declared historical check stays visible.
    def test_archived_references_and_manifest_coverage(self):
        problems = historical_problems(self.catalog)
        self.assertTrue(any(r['kind'] == 'historical' for r in self.catalog['records']))
        self.assertEqual(problems, [], json.dumps(problems, ensure_ascii=True, indent=2))

    # Verify exhaustive reporting against the independently documented set of 33 paths.
    # This checks the collector, not acceptance of those unresolved source revisions.
    def test_all_documented_lineage_conflicts_are_reported(self):
        ledger = 'tests/fixtures/initial_conditions_reorganization/source_lineage.json'
        records = [r for r in self.catalog['records'] if r['manifest'] == ledger]
        conflicts = {r['path'] for r in records if r['section'].startswith('python/')
                     and r['stage'] == 'after' and r['status'] != 'passed'}
        audit = (ROOT/'docs/integrity_audit_2026-11-03/informe.md').read_text(encoding='utf-8')
        table = audit.split('## 4. Tabla completa de los 33 conflictos', 1)[1].split('### 4.1', 1)[0]
        expected = set(re.findall(r'^\| `([^`]+)` \|', table, re.M))
        self.assertEqual(len(expected), 33)
        self.assertEqual(conflicts, expected)
        extra = [r for r in records if r['section'].startswith('new_python/') and r['status'] != 'passed']
        self.assertEqual([r['path'] for r in extra], ['src/hpv/parameters/initial_conditions.py'])
        self.assertTrue(all(r['kind'] == 'current_source' for r in extra))


if __name__ == '__main__':
    unittest.main()
