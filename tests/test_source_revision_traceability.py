"""Evidence-engine tests and diagnostic coverage; pending revisions are not approved."""
import hashlib
import json
from pathlib import Path
import tempfile
import unittest

from integrity_catalog import collect
from source_revision_traceability import (
    ROOT, LEDGER, audit_rows, build_traceability, classify_revision, expectation_id,
)


class RevisionEvidenceTests(unittest.TestCase):
    # Keep all invented sources/documents in temporary storage.
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        self.old = self.root/'old.py'
        self.current = self.root/'src/hpv/module.py'
        self.current.parent.mkdir(parents=True)

    # Build an observation through the actual 2A collector, not a synthetic verdict.
    def observation(self, old, current, stage='after'):
        self.old.write_text(old, encoding='utf-8')
        self.current.write_text(current, encoding='utf-8')
        manifest = self.root/'revision.json'
        manifest.write_text(json.dumps({'python': {'src/hpv/module.py': {
            stage+'_sha256': hashlib.sha256(self.old.read_bytes()).hexdigest()}}}), encoding='utf-8')
        return collect(self.root, [manifest])['records'][0]

    # Scientific evidence is explicitly tied to exact before/after hashes and a document.
    def scientific_evidence(self, record):
        doc = self.root/'change.md'
        doc.write_text('Documented scientific change: return 2 instead of 1.', encoding='utf-8')
        return dict(previous='old.py', scientific=dict(
            before_sha256=record['expected_sha256'], after_sha256=record['actual_sha256'],
            documents=[dict(path='change.md', sha256=hashlib.sha256(doc.read_bytes()).hexdigest(),
                            quote='return 2 instead of 1')]))

    # A requires exact recovered bytes and identical executable operations.
    def test_documentary_change_is_demonstrated(self):
        record = self.observation('"""Old documentation"""\nx = 1\n',
                                  '# New comment\n"""New documentation"""\nx = 1\n')
        result = classify_revision(record, self.root, {'previous': 'old.py'})
        self.assertEqual(result['category'], 'A')
        self.assertTrue(result['executable_equal'])
        self.assertTrue(result['exact_historical_version_available'])
        self.assertEqual(result['authorization'], 'not_established')
        self.assertEqual(result['expectation'], record)

    # Documenting a scientific delta never grants authorization to the delta.
    def test_scientific_documentation_does_not_grant_approval(self):
        record = self.observation('def f():\n return 1\n', 'def f():\n return 2\n')
        evidence = self.scientific_evidence(record)
        evidence['approved'] = True
        result = classify_revision(record, self.root, evidence)
        self.assertEqual(result['category'], 'C')
        self.assertFalse(result['executable_equal'])
        self.assertEqual(result['authorization'], 'not_established')

    # Documentation and functioning current sources cannot recover a missing version.
    def test_missing_historical_version_remains_e(self):
        record = self.observation('x=1\n', 'x=2\n')
        evidence = self.scientific_evidence(record)
        self.old.unlink()
        result = classify_revision(record, self.root, evidence)
        self.assertEqual(result['category'], 'E')
        self.assertEqual(result['traceability_status'], 'pending')
        self.assertFalse(result['historical_candidate_available'])
        self.assertFalse(result['exact_historical_version_available'])

    # A candidate with the wrong historical hash is not the required version.
    def test_wrong_candidate_cannot_support_documentary_classification(self):
        record = self.observation('x=1\n', '# comment\nx=1\n')
        self.old.write_text('x=2\n', encoding='utf-8')
        self.assertEqual(classify_revision(record, self.root, {'previous':'old.py'})['category'], 'E')

    # Strings used by executable code are preserved by the AST comparator.
    def test_non_docstring_change_is_not_classified_as_a(self):
        record = self.observation('x="old"\n', 'x="new"\n')
        result = classify_revision(record, self.root, {'previous': 'old.py'})
        self.assertIsNone(result['category'])
        self.assertEqual(result['traceability_status'], 'pending')

    # Scientific evidence must bind the exact pair and keep its verified text/hash.
    def test_wrong_pair_or_changed_document_cannot_support_c(self):
        record = self.observation('x=1\n', 'x=2\n')
        evidence = self.scientific_evidence(record)
        evidence['scientific']['before_sha256'] = '0'*64
        self.assertIsNone(classify_revision(record, self.root, evidence)['category'])
        evidence = self.scientific_evidence(record)
        (self.root/'change.md').write_text('Edited document', encoding='utf-8')
        self.assertIsNone(classify_revision(record, self.root, evidence)['category'])

    # Different stages/hashes never collapse to one record or inherit another's proof.
    def test_distinct_stages_remain_distinct_and_errors_do_not_abort(self):
        record = self.observation('x=1\n', '# comment\nx=1\n')
        other = dict(record, stage='before', section='python/src/hpv/module.py/before_sha256',
                     expected_sha256='0'*64)
        results = [classify_revision(r, self.root, {'previous':'old.py'}) for r in (other, record)]
        self.assertEqual([r['category'] for r in results], ['E','A'])
        self.assertNotEqual(expectation_id(other), expectation_id(record))
        self.assertEqual(len({r['expectation_id'] for r in results}), 2)

    # Repeated classification is stable and does not mutate the collector observation.
    def test_classification_is_deterministic(self):
        record = self.observation('x=1\n', '# comment\nx=1\n')
        before = json.dumps(record, sort_keys=True)
        first = classify_revision(record, self.root, {'previous':'old.py'})
        self.assertEqual(first, classify_revision(record, self.root, {'previous':'old.py'}))
        self.assertEqual(before, json.dumps(record, sort_keys=True))


class KnownRevisionTraceabilityTests(unittest.TestCase):
    # Collect all expectations before asserting evidence coverage.
    @classmethod
    def setUpClass(cls):
        cls.result = build_traceability()

    # Diagnostic success means evidence reproduced, never that revisions were approved.
    def test_known_33_and_extra_are_assessed_without_approval(self):
        records = self.result['classified']
        self.assertEqual(len(records), 34)
        main = [r for r in records if r['expectation']['section'].startswith('python/')]
        self.assertEqual(len(main), 33)
        self.assertEqual(self.result['counts'], {'A':3, 'C':3, 'E':28})
        audit = audit_rows(ROOT)
        for item in main:
            with self.subTest(path=item['expectation']['path']):
                self.assertEqual(item['category'], audit[item['expectation']['path']]['audited_category'])
                self.assertEqual(item['expectation']['expected_sha256'], audit[item['expectation']['path']]['before'])
                self.assertEqual(item['expectation']['actual_sha256'], audit[item['expectation']['path']]['after'])
        extra = [r for r in records if r not in main]
        self.assertEqual(extra[0]['expectation']['path'], 'src/hpv/parameters/initial_conditions.py')
        self.assertEqual(extra[0]['category'], 'E')
        self.assertTrue(all(r['authorization']=='not_established' for r in records))

    # Original IDs are retained verbatim, not transformed into expected failures.
    def test_original_ids_and_every_collector_expectation_are_preserved(self):
        original = json.loads((ROOT/'docs/constant_population_differentiated_2026-11-03/full_tests.json').read_text(encoding='utf-8'))['failures']
        self.assertEqual([x['original_failure_id'] for x in self.result['original_failures']], original)
        self.assertEqual(len(original), 26)
        self.assertTrue(all(not x['resolved'] for x in self.result['original_failures']))
        self.assertEqual(self.result['expectations'], collect()['records'])
        grouped = [x for g in self.result['shared_expectations'] for x in g['expectation_ids']]
        self.assertCountEqual(grouped, [expectation_id(r) for r in self.result['expectations']])

    # Current numerical validation cannot fill historical gaps.
    def test_current_baseline_has_no_historical_continuity_edge(self):
        baseline = self.result['baseline']
        self.assertEqual(baseline['role'], 'independent_current_reference')
        self.assertIs(baseline['historical_continuity_claim'], False)
        self.assertIs(baseline['continuity_edge_created'], False)
        self.assertEqual(baseline['evidence']['status'], 'verified')


if __name__ == '__main__':
    unittest.main()
