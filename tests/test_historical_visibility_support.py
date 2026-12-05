"""B2.3: negativos temporales y lecturas H/T; no ejecuta contratos F."""
from collections import Counter
from copy import deepcopy
import ast
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import historical_evidence_protocol as protocol
import historical_visibility_support as visibility


# Reduce un catálogo solo para pruebas, conservando aristas y vínculos coherentes.
def subset(reference, selected):
    catalog = reference.catalog
    by_id = {e['legacy_instance_id']: e for e in catalog['instances']}
    keys = {e['legacy_instance_id'] for e in selected}
    pending = list(keys)
    while pending:
        for dependency in by_id[pending.pop()]['dependencies']:
            if dependency['reference'] not in keys:
                keys.add(dependency['reference'])
                pending.append(dependency['reference'])
    catalog['instances'] = [e for e in catalog['instances'] if e['legacy_instance_id'] in keys]
    points = {e['point_id'] for e in catalog['instances']}
    catalog['points'] = [p for p in catalog['points'] if p['point_id'] in points]
    links = []
    for link in catalog['historical_links']:
        link['point_ids'] = [p for p in link['point_ids'] if p in points]
        if link['point_ids']:
            links.append(link)
    catalog['historical_links'] = links
    return visibility.Reference(catalog, reference._manifests, reference._contexts)


class VisibilityTests(unittest.TestCase):
    @classmethod
    # Fija la referencia antes de cualquier escenario temporal o comparación.
    def setUpClass(cls):
        cls.reference = visibility.load_reference()

    # Aísla todas las alteraciones sintéticas fuera del proyecto.
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)

    # Selecciona operandos archivados por punto, sin cambiar sus valores esperados.
    def entries(self, point):
        return [e for e in self.reference.catalog['instances'] if e['point_id'] == point]

    # Prepara manifiestos exactos en temporales; las fuentes se añaden por caso.
    def prepare(self, entries):
        reference = subset(self.reference, entries)
        catalog = reference.catalog
        for entry in catalog['instances']:
            legacy = entry['compatibility']['record']
            if Path(entry['declared_path']).is_absolute():
                path = 'external/'+visibility.digest(entry['declared_path'].encode())+'/'+Path(entry['declared_path']).name
                entry['declared_path'] = path
                entry['target']['locator'] = path
                legacy['path'] = path
            guards = ['external/'+visibility.digest(p.encode())+'/'+Path(p).name if Path(p).is_absolute() else p
                      for p in legacy['guard_paths']]
            legacy['guard_paths'] = guards
            entry['conditions']['guard_paths'] = guards
        reference = visibility.Reference(catalog, reference._manifests, reference._contexts)
        for path, value in reference._manifests.items():
            target = self.root/path
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(json.dumps(value), encoding='utf-8')
        return reference

    # Escribe bytes sintéticos sin tocar la ruta original de producción.
    def write(self, path, raw):
        if Path(path).is_absolute():
            path = 'external/'+visibility.digest(path.encode())+'/'+Path(path).name
        target = self.root/path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(raw)

    # Evalúa el candidato contra una referencia distinta, incluso en temporales.
    def run_reference(self, reference):
        return visibility.evaluate_catalog(reference.catalog, reference, self.root)

    # Dos diferencias y una coincidencia siguen visibles dentro de M03 (A06/A07).
    def test_two_differences_and_one_match_in_same_method(self):
        entries = self.entries('M03.a')[:3]
        reference = self.prepare(entries)
        for i, entry in enumerate(entries):
            raw = (visibility.ROOT/entry['declared_path']).read_bytes() if i == 2 else b'changed'
            self.write(entry['declared_path'], raw)
        # Una fuente exacta anterior se conserva en el respaldo de B0, no se aproxima.
        entry = entries[2]
        old = b'exact synthetic target'
        catalog = reference.catalog
        target = next(e for e in catalog['instances'] if e['legacy_instance_id'] == entry['legacy_instance_id'])
        target['compatibility']['record']['expected'] = visibility.digest(old)
        target['expected']['value'] = protocol.typed_value(visibility.digest(old))
        self.write(entry['declared_path'], old)
        reference = visibility.Reference(catalog, reference._manifests)
        result = self.run_reference(reference)
        self.assertEqual(result['counts']['comparison'], {'no_coincide': 2, 'coincide': 1})

    # La ausencia de SHA bloquea, pero un is_file ausente produce false (A08).
    def test_missing_source_is_not_success_or_skip(self):
        reference = self.prepare(self.entries('M03.a')[:1])
        item = self.run_reference(reference)['results'][0]['observation']
        self.assertEqual(item['execution']['reason_code'], 'source_missing')
        self.assertIsNone(item['assertion_result'])
        self.assertEqual(item['original_execution']['status'], 'no_observada')

    # El predicado is_file ausente sí se observa como false, sin omisión (A08).
    def test_missing_is_file_is_observed_false(self):
        reference = self.prepare(self.entries('M06.b')[:1])
        item = self.run_reference(reference)['results'][0]['observation']
        self.assertIs(item['assertion_result'], False)
        self.assertIs(item['comparison']['observed'], False)
        self.assertEqual(item['execution']['status'], 'completada')
        self.assertEqual(item['original_execution']['status'], 'no_observada')

    # Un manifiesto inválido no impide otra comparación independiente (A09).
    def test_bad_manifest_continues_other_domain(self):
        entries = self.entries('M03.a')[:1]+self.entries('M17.a')[:1]
        reference = self.prepare(entries)
        self.write(entries[0]['manifest_origin']['path'], b'{invalid')
        self.write(entries[1]['declared_path'], b'changed')
        results = self.run_reference(reference)['results']
        self.assertEqual(Counter(r['observation']['execution']['status'] for r in results),
                         Counter(error_infraestructura=1, completada=1))

    # Un manifiesto ausente deja cobertura incompleta y no impide el otro dominio (A09).
    def test_missing_manifest_continues_other_domain(self):
        entries = self.entries('M03.a')[:1]+self.entries('M17.a')[:1]
        reference = self.prepare(entries)
        (self.root/entries[0]['manifest_origin']['path']).unlink()
        self.write(entries[1]['declared_path'], b'changed')
        result = self.run_reference(reference)
        self.assertEqual(result['counts']['execution'], {'bloqueada': 1, 'completada': 1})

    # Un esquema operativo inválido se informa como infraestructura (A09).
    def test_unknown_manifest_schema_is_not_empty_success(self):
        entry = self.entries('M03.a')[0]
        reference = self.prepare([entry])
        self.write(entry['manifest_origin']['path'], b'{"unexpected": []}')
        item = self.run_reference(reference)['results'][0]['observation']
        self.assertEqual(item['execution']['status'], 'error_infraestructura')
        self.assertIsNone(item['assertion_result'])

    # Retorno directo G no equivale a tres aserciones internas aprobadas (A10).
    def test_g_direct_return_keeps_children_unexecuted(self):
        entries = [e for e in self.reference.catalog['instances']
                   if e['comparison_contract']['operator'] == 'G' and not e['dependencies']]
        entry = next(e for e in entries if (visibility.ROOT/e['declared_path']).is_file() and
            visibility.digest((visibility.ROOT/e['declared_path']).read_bytes()) == e['compatibility']['record']['expected'])
        reference = self.prepare([entry])
        self.write(entry['declared_path'], (visibility.ROOT/entry['declared_path']).read_bytes())
        item = self.run_reference(reference)['results'][0]
        self.assertEqual(item['observation']['execution']['branch'], 'direct_hash_return')
        self.assertTrue(all(o['execution']['status'] == 'no_ejecutada' for o in item['obligations']))

    # Falta de registro G1 impide G2/G3; no se accede a None (A11).
    def test_g_missing_record_blocks_g2_g3(self):
        entry = next(e for e in self.entries('M13.a') if e['declared_path'] == 'pyproject.toml')
        reference = self.prepare([entry])
        self.write(entry['declared_path'], b'changed')
        item = self.run_reference(reference)['results'][0]
        self.assertIs(item['obligations'][0]['assertion_result'], False)
        self.assertEqual([o['execution']['status'] for o in item['obligations'][1:]], ['bloqueada', 'bloqueada'])

    # Un histórico desconocido no autoriza el endpoint G3 (A12).
    def test_g_unknown_historical_hash_blocks_endpoint(self):
        entry = self.entries('M13.a')[0]
        reference = self.prepare([entry])
        catalog = reference.catalog
        record = catalog['instances'][0]['compatibility']['record']
        record['expected'] = '0'*64
        catalog['instances'][0]['expected']['value'] = protocol.typed_value('0'*64)
        reference = visibility.Reference(catalog, reference._manifests)
        self.write(entry['declared_path'], b'changed')
        item = self.run_reference(reference)['results'][0]
        self.assertEqual(item['obligations'][1]['assertion_result'], False)
        self.assertEqual(item['obligations'][2]['execution']['status'], 'bloqueada')

    # G3 compara el endpoint exacto y conserva su mensaje de fallo (A13).
    def test_g_endpoint_mismatch_remains_false(self):
        entry = next(e for e in self.entries('M13.a') if e['declared_path'] != 'pyproject.toml')
        reference = self.prepare([entry])
        self.write(entry['declared_path'], b'changed')
        item = self.run_reference(reference)['results'][0]
        self.assertEqual(item['obligations'][2]['assertion_result'], False)
        self.assertIn('Source changed after recorded relocation', item['obligations'][2]['raw_exception']['message'])

    # Una arista REN falsa bloquea la derivación posterior en vez de adoptar after (A14).
    def test_false_edge_blocks_downstream(self):
        entry = next(e for e in self.entries('M05.e') if e['case_key'] == 'transmission.py')
        reference = self.prepare([entry])
        path = entry['manifest_origin']['path']
        doc = deepcopy(reference._manifests[path])
        doc['authorized_module_changes']['transmission.py']['previous_sha256'] = '0'*64
        self.write(path, json.dumps(doc).encode())
        results = self.run_reference(reference)['results']
        by_point = {r['point_id']: r for r in results}
        self.assertIs(by_point['M05.a']['observation']['assertion_result'], False)
        self.assertEqual(by_point['M05.b']['observation']['execution']['status'], 'bloqueada')
        self.assertEqual(by_point['M05.e']['observation']['execution']['status'], 'bloqueada')

    # El operando derecho alterado se registra sin reemplazar el esperado (A14).
    def test_changed_expected_binding_is_not_adopted(self):
        entry = next(e for e in self.entries('M05.c') if e['conditions']['enabled'])
        reference = self.prepare([entry])
        path = entry['compatibility']['record']['related_manifest']
        doc = deepcopy(reference._manifests[path])
        doc[entry['case_key']]['before'] = '0'*64
        self.write(path, json.dumps(doc).encode())
        result = next(r for r in self.run_reference(reference)['results'] if r['point_id'] == 'M05.c')
        self.assertEqual(result['observation']['execution']['reason_code'], 'operand_binding_changed')

    # Solo el par W exacto activa la excepción; un par cercano evalúa W1 (A15).
    def test_exact_w_pair_and_near_pair(self):
        entry = self.entries('M01.a')[0]
        reference = self.prepare([entry])
        for path in entry['conditions']['guard_paths']:
            self.write(path, b'workspace')
        catalog = reference.catalog
        candidate = catalog['instances'][0]
        candidate['compatibility']['record']['expected'] = visibility.SPECIAL_W[0]
        candidate['expected']['value'] = protocol.typed_value(visibility.SPECIAL_W[0])
        reference = visibility.Reference(catalog, reference._manifests)
        # El predicado se ensaya con bytes sintéticos y un digest controlado localmente.
        evaluator = visibility.Evaluator(catalog, reference, self.root, 'synthetic')
        with patch.object(visibility, 'digest', return_value=visibility.SPECIAL_W[1]):
            parent, children = evaluator.evaluate(candidate)
        self.assertEqual(parent['execution']['reason_code'], 'exact_original_skip_pair')
        self.assertEqual(children[0]['execution']['status'], 'no_ejecutada')
        with patch.object(visibility, 'digest', return_value='0'*64):
            parent, children = evaluator.evaluate(candidate)
        self.assertEqual(children[0]['assertion_result'], False)
        self.assertEqual(parent['original_execution']['status'], 'no_observada')

    # La guarda colectiva bloquea todo el grupo sin bloquear snapshots (A16/A17).
    def test_collective_guard_and_snapshot_are_separate(self):
        entries = self.entries('M05.g')+self.entries('M05.f')
        reference = self.prepare(entries)
        for entry in entries:
            if entry['revision_stage'] == 'snapshot':
                self.write(entry['declared_path'], (visibility.ROOT/entry['declared_path']).read_bytes())
        for path in self.entries('M05.g')[0]['conditions']['guard_paths'][1:]:
            self.write(path, b'workspace')
        results = self.run_reference(reference)['results']
        workspace = [r for r in results if r['point_id'] == 'M05.g']
        snapshots = [r for r in results if r['point_id'] == 'M05.f']
        self.assertTrue(all(r['observation']['execution']['status'] == 'bloqueada' for r in workspace))
        self.assertTrue(all(r['observation']['assertion_result'] is True for r in snapshots))
        self.assertEqual(len(workspace), 3)

    # M01 y M15 conservan guardas de método, distintas del bucle M05.g (A16).
    def test_method_guards_do_not_become_independent_skips(self):
        for point in ('M01.a', 'M15.a'):
            with self.subTest(point=point):
                reference = self.prepare(self.entries(point))
                results = self.run_reference(reference)['results']
                self.assertEqual(len(results), 3)
                for result in results:
                    item = result['observation']
                    self.assertEqual(item['execution']['status'], 'bloqueada')
                    self.assertEqual(item['comparison']['observed']['original_guard_effect'], 'method_skiptest')
                    self.assertEqual(item['original_execution']['status'], 'no_observada')

    # Tamaño y SHA pueden observarse aunque el tamaño falle primero (A18).
    def test_size_difference_does_not_hide_sha(self):
        first = self.entries('M16.a')[0]
        second = next(e for e in self.entries('M16.b') if e['declared_path'] == first['declared_path'])
        reference = self.prepare([first, second])
        self.write(first['declared_path'], b'changed')
        result = self.run_reference(reference)
        self.assertEqual(result['counts']['comparison'], {'no_coincide': 2})

    # before nulo conserva la rama sin leer una fuente sustituta (A19).
    def test_null_before_branch_does_not_read(self):
        entry = next(e for e in self.entries('M13.b') if not e['conditions']['enabled'])
        reference = self.prepare([entry])
        with patch.object(visibility.Reader, 'read', side_effect=AssertionError('unexpected read')):
            result = self.run_reference(reference)['results'][0]['observation']
        self.assertEqual(result['execution']['reason_code'], 'original_branch_not_applicable')

    # C y E son contexto auditado, nunca aprobación ni recuperación (A24/A25).
    def test_c_and_e_context_remain_pending(self):
        entries = self.entries('M04.b')+self.entries('M04.c')
        selected = [e for e in entries if e['declared_path'] in
                    ('src/hpv/data/recalculate.py', 'src/hpv/parameters/initial_conditions.py')]
        reference = self.prepare(selected)
        for entry in selected:
            self.write(entry['declared_path'], b'changed')
        result = self.run_reference(reference)
        categories = []
        for record in result['results']:
            item = record['observation']
            categories.extend(c['category'] for c in item['traceability_context']['audited_pairs'])
            self.assertEqual(item['approval_context']['status'], 'not_established')
            self.assertFalse(item['traceability_context']['reclassified'])
        self.assertEqual(sorted(categories), ['C', 'E'])

    # Dos etapas de una ruta conservan ambas identidades y expectativas.
    def test_two_stages_same_file_are_not_merged(self):
        first = self.entries('M03.a')[0]
        other = next(e for e in self.entries('M17.a') if e['declared_path'] == first['declared_path'])
        reference = self.prepare([first, other])
        self.write(first['declared_path'], b'changed')
        result = self.run_reference(reference)
        self.assertEqual(len({r['instance_id'] for r in result['results']}), 2)

    # El candidato incompleto se rechaza antes de la primera lectura de fuentes.
    def test_missing_instance_rejected_before_source_read(self):
        reference = self.prepare(self.entries('M03.a')[:2])
        candidate = reference.catalog
        candidate['instances'].pop()
        with patch.object(visibility.Reader, 'read', side_effect=AssertionError('read before validation')):
            with self.assertRaises(protocol.ProtocolError):
                visibility.evaluate_catalog(candidate, reference, self.root)

    # Modificar un descriptor después de validar no permite leer otro objetivo.
    def test_post_validation_descriptor_mutation_rejected(self):
        reference = self.prepare(self.entries('M03.a')[:1])
        candidate = reference.catalog
        evaluator = visibility.Evaluator(candidate, reference, self.root, 'synthetic')
        candidate['instances'][0]['declared_path'] = 'untrusted.py'
        with patch.object(visibility.Reader, 'read', side_effect=AssertionError('unexpected read')):
            with self.assertRaises(ValueError):
                evaluator.evaluate(candidate['instances'][0])

    # Los datos de entrada no se mutan y el orden no cambia las observaciones.
    def test_determinism_and_no_input_mutation(self):
        reference = self.prepare(self.entries('M03.a')[:2])
        for entry in reference.catalog['instances']:
            self.write(entry['declared_path'], b'changed')
        candidate = reference.catalog
        before = deepcopy(candidate)
        first = visibility.evaluate_catalog(candidate, reference, self.root)
        candidate['instances'].reverse()
        second = visibility.evaluate_catalog(candidate, reference, self.root)
        self.assertEqual(first, second)
        candidate['instances'].reverse()
        self.assertEqual(candidate, before)

    # La lectura AST mantiene docstrings; no se importa la función histórica.
    def test_original_ast_docstrings_are_not_removed(self):
        entry = self.entries('M12.b')[0]
        reference = subset(self.reference, [entry])
        result = visibility.evaluate_catalog(reference.catalog, reference)['results'][0]['observation']
        self.assertFalse(result['assertion_result'])
        legacy = entry['compatibility']['record']
        tree = ast.parse((visibility.ROOT/legacy['before']).read_bytes())
        function = next(n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef)
                        and n.name == legacy['before_function'])
        self.assertIn(ast.dump(function.body[0], include_attributes=False), result['comparison']['observed'])
        self.assertIsInstance(function.body[0].value, ast.Constant)

    # CENTRAL y U falsas bloquean el uso del after igual que REN (A14).
    def test_central_and_utilities_edges_block_downstream(self):
        for point, downstream, key in [('M05.c', 'M05.d', 'demography.py'),
                                       ('M05.d', 'M05.e', 'demography.py')]:
            with self.subTest(point=point):
                final = next(e for e in self.entries('M05.e') if e['case_key'] == key)
                reference = self.prepare([final])
                target = next(e for e in reference.catalog['instances'] if e['point_id'] == point)
                legacy = target['compatibility']['record']
                if point == 'M05.c':
                    path = legacy['manifest']
                    doc = deepcopy(reference._manifests[path])
                    doc['unchanged_modules'][key] = '0'*64
                else:
                    path = legacy['related_manifest']
                    doc = deepcopy(reference._manifests[path])
                    doc['python'][legacy['path']]['before_sha256'] = '0'*64
                self.write(path, json.dumps(doc).encode())
                by_point = {r['point_id']: r for r in self.run_reference(reference)['results']}
                self.assertNotEqual(by_point[point]['observation']['comparison']['status'], 'coincide')
                self.assertEqual(by_point[downstream]['observation']['execution']['status'], 'bloqueada')


class RealCoverageTests(unittest.TestCase):
    # Comprueba el universo real, los pilotos y todas las observaciones PEI-1 (A30).
    def test_real_609_descriptors_and_unresolved_26_links(self):
        reference = visibility.load_reference()
        catalog = reference.catalog
        result = visibility.evaluate_catalog(catalog, reference)
        self.assertEqual((len(catalog['points']), len(result['results']), len(result['historical_links'])), (55, 609, 26))
        self.assertEqual(result['counts']['reasons'], {'original_branch_not_applicable': 35,
                         'functional_contract_pending_B2.4': 21})
        self.assertEqual(Counter(c['category'] for c in result['audited_context']), Counter(A=3, C=3, E=28))
        for point, expected in [('M03.a', Counter(coincide=1, no_coincide=21)),
                                ('M17.a', Counter(coincide=11, no_coincide=27))]:
            items = [r for r in result['results'] if r['point_id'] == point]
            self.assertEqual(Counter(r['observation']['comparison']['status'] for r in items), expected)
        conditions = catalog['compatibility']['catalog_metadata']['conditions']
        self.assertEqual(len(next(c['exceptions'] for c in conditions if c['method'] == 'M17')), 7)
        self.assertTrue(all(not link['resolved'] for link in result['historical_links']))
        by_id = {protocol.instance_id(e): e for e in catalog['instances']}
        for record in result['results']:
            for observation in [record['observation'], *record['obligations']]:
                self.assertEqual(protocol.validate_observation(observation, by_id[record['instance_id']]), [])


if __name__ == '__main__':
    unittest.main()
