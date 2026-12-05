"""Evidencia documental B0: identidad histórica, sin aprobación retrospectiva."""
import copy
import hashlib
import json
from pathlib import Path
import tempfile
import unittest

from source_revision_traceability import audit_rows, executable_ast, LEDGER, original_failure_links, RECOVERED
from integrity_catalog import collect

ROOT = Path(__file__).resolve().parents[1]
INDEX = 'tests/fixtures/revision_evidence/index.v1.json'


# Verifica una referencia sin ejecutar el contenido histórico ni inferir categorías.
def verify_entry(root, entry, ledger):
    problems = []
    path = Path(entry['backup'])
    if path.is_absolute() or '..' in path.parts:
        return ['ruta de respaldo no relativa o insegura']
    expected = ledger.get('python', {}).get(entry['file'], {}).get('after_sha256')
    if entry['manifest'] != LEDGER or entry['section'] != 'python/' + entry['file'] + '/after_sha256' or entry['stage'] != 'after':
        problems.append('etapa o sección equivocada')
    if expected is None or entry['expected_sha256'] != expected:
        problems.append('hash ajeno a la expectativa histórica')
    try:
        raw = (Path(root) / path).read_bytes()
    except OSError as exc:
        return problems + ['respaldo ausente o ilegible: ' + type(exc).__name__]
    digest = hashlib.sha256(raw).hexdigest()
    if digest != entry['expected_sha256'] or digest != entry['verified_sha256']:
        problems.append('SHA-256 distinto')
    if len(raw) != entry['size_bytes']:
        problems.append('tamaño distinto')
    return problems


class DocumentaryEvidenceTests(unittest.TestCase):
    # Lee el índice nuevo y el contrato histórico sin modificarlos.
    def setUp(self):
        self.index = json.loads((ROOT / INDEX).read_text(encoding='utf-8'))
        self.ledger = json.loads((ROOT / LEDGER).read_text(encoding='utf-8'))

    # Recorre las seis referencias aunque una de ellas falle.
    def test_six_exact_sources_and_unambiguous_provenance(self):
        rows = audit_rows(ROOT)
        entries = self.index['entries']
        self.assertEqual(self.index['schema_version'], 1)
        self.assertEqual(len(entries), 6)
        self.assertEqual({e['file'] for e in entries}, set(RECOVERED))
        for key in ('id', 'file', 'backup'):
            self.assertEqual(len({e[key] for e in entries}), 6, key)
        self.assertEqual(sum(e['preservation'] == 'copied_from_editor_history' for e in entries), 2)
        self.assertEqual(sum(e['preservation'] == 'existing_archive_reference' for e in entries), 4)
        for entry in entries:
            with self.subTest(evidence=entry['id']):
                self.assertEqual(verify_entry(ROOT, entry, self.ledger), [])
                self.assertEqual(entry['expected_sha256'], rows[entry['file']]['before'])
                self.assertEqual(entry['audited_current_sha256'], rows[entry['file']]['after'])
                self.assertEqual(entry['category'], rows[entry['file']]['audited_category'])
                self.assertIn(entry['category'], ('A', 'C'))
                self.assertEqual(entry['authorization'], 'not_established')
                self.assertTrue(entry['provenance'])
                self.assertTrue(entry['limitations'])
                self.assertTrue(entry['original_assertions'])
                self.assertTrue(entry['original_failure_ids'])
                self.assertEqual(entry['origin_sha256'], entry['expected_sha256'])
                self.assertEqual(entry['original_location'], RECOVERED[entry['file']])
                expected_backup = ('tests/fixtures/revision_evidence/' + entry['id'] + '.py.txt'
                                   if entry['id'] in ('H1', 'H2') else entry['original_location'])
                self.assertEqual(entry['backup'], expected_backup)

    # Vincula los identificadores originales con todas sus expectativas conservadas.
    def test_original_expectation_links(self):
        failures = json.loads((ROOT / 'docs/constant_population_differentiated_2026-11-03/full_tests.json').read_text(encoding='utf-8'))['failures']
        links = original_failure_links(collect(ROOT), failures)
        methods = json.loads((ROOT / 'docs/test_separation_2D1_2026-11-03/comparison.json').read_text(encoding='utf-8'))['methods']
        for entry in self.index['entries']:
            with self.subTest(evidence=entry['id']):
                self.assertEqual(entry['original_failure_ids'], [x['original_failure_id'] for x in links if entry['expectation_id'] in x['expectation_ids']])
                numbers = {x['number'] for x in links if entry['expectation_id'] in x['expectation_ids']} | {4}
                if '/models/' in entry['file']:
                    numbers.add(3)
                expected = [dict(method=m['id'], source_file=m['file'], assertions=m['original_assertions'])
                            for m in methods if numbers.intersection(m['original_record_numbers'])]
                self.assertEqual(entry['original_assertions'], expected)

    # Compara únicamente los tres pares A exactos y conserva sus textos distintos.
    def test_only_three_documentary_pairs_have_equal_executable_ast(self):
        expected = {'D-A1': 'src/hpv/data/inputs.py', 'D-A2': 'src/hpv/data/__init__.py', 'D-A3': 'src/hpv/models/tr0/__init__.py'}
        pairs = {e['decision']: e for e in self.index['entries'] if e['category'] == 'A'}
        self.assertEqual(set(pairs), set(expected))
        for decision, entry in pairs.items():
            with self.subTest(decision=decision):
                self.assertEqual(entry['file'], expected[decision])
                self.assertEqual(verify_entry(ROOT, entry, self.ledger), [])
                old = (ROOT / entry['backup']).read_bytes()
                current = (ROOT / entry['file']).read_bytes()
                self.assertEqual(hashlib.sha256(current).hexdigest(), entry['audited_current_sha256'])
                self.assertNotEqual(old, current)
                self.assertEqual(executable_ast(old), executable_ast(current))


class DocumentaryEvidenceNegativeTests(unittest.TestCase):
    # Construye un respaldo temporal con una expectativa propia y explícita.
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        raw = b'"""Documento historico."""\nx = 1\n'
        (self.root / 'old.py').write_bytes(raw)
        digest = hashlib.sha256(raw).hexdigest()
        self.entry = dict(file='src/hpv/example.py', backup='old.py', manifest=LEDGER, section='python/src/hpv/example.py/after_sha256', stage='after', expected_sha256=digest, verified_sha256=digest, size_bytes=len(raw))
        self.ledger = {'python': {self.entry['file']: {'after_sha256': digest}}}

    # Detecta una alteración incluso cuando conserva el tamaño de archivo.
    def test_altered_content(self):
        path = self.root / 'old.py'
        path.write_bytes(path.read_bytes().replace(b'x = 1', b'x = 2'))
        self.assertIn('SHA-256 distinto', verify_entry(self.root, self.entry, self.ledger))

    # Rechaza un hash declarado incorrecto aunque el respaldo exista.
    def test_incorrect_hash(self):
        self.entry['expected_sha256'] = '0' * 64
        self.assertIn('hash ajeno a la expectativa histórica', verify_entry(self.root, self.entry, self.ledger))
        self.assertIn('SHA-256 distinto', verify_entry(self.root, self.entry, self.ledger))

    # Una ausencia se informa como problema, nunca como evidencia aprobada.
    def test_missing_file(self):
        self.entry['backup'] = 'missing.py'
        self.assertTrue(any('ausente' in p for p in verify_entry(self.root, self.entry, self.ledger)))

    # Mantiene separadas las etapas incluso si comparten contenido exacto.
    def test_wrong_stage(self):
        self.entry['stage'] = 'before'
        self.assertIn('etapa o sección equivocada', verify_entry(self.root, self.entry, self.ledger))

    # Una entrada correcta pasa y no modifica su descriptor.
    def test_valid_reference_is_read_only(self):
        previous = copy.deepcopy(self.entry)
        self.assertEqual(verify_entry(self.root, self.entry, self.ledger), [])
        self.assertEqual(previous, self.entry)

    # Quita solo docstrings iniciales y comentarios, sin ocultar código ni cadenas.
    def test_ast_rules_reject_executable_changes(self):
        original = b'"""Anterior."""\ndef f():\n    """Anterior."""\n    return "valor"\n'
        documentary = original.replace(b'Anterior', b'Nueva') + b'# Comentario\n'
        self.assertEqual(executable_ast(original), executable_ast(documentary))
        self.assertNotEqual(executable_ast(original), executable_ast(original.replace(b'valor', b'otro')))
        self.assertNotEqual(executable_ast(original), executable_ast(original + b'"cadena ejecutable adicional"\n'))


if __name__ == '__main__':
    unittest.main()
