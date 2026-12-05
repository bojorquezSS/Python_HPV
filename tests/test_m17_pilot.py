"""Pruebas reales y sintéticas de M17-B1.3, con siete excepciones intactas."""
from collections import Counter
import copy
import json
from pathlib import Path
import tempfile
import unittest

import historical_assertion_support as historical
import m03_pilot_support as m03
import m17_pilot_support as pilot


class M17PilotTests(unittest.TestCase):
    @classmethod
    # Ejecuta M17 real una vez y mantiene separado el diagnóstico independiente.
    def setUpClass(cls):
        cls.record=pilot.revision()
        cls.entries=cls.record['instances']
        cls.execution=pilot.execute_pilot()
        cls.mapping=pilot.compare_execution(cls.execution,cls.entries)

    # Verifica la única transformación M17 y las dos extensiones exactas de soporte.
    def test_exact_version_and_infrastructure_extensions(self):
        r=self.record
        current=(pilot.ROOT/r['file']).read_bytes()
        original=pilot.verified_original_view(pilot.ROOT,current,r['original_file_sha256'])
        self.assertEqual(pilot.pilot_bytes(original),current)
        support=(pilot.ROOT/'tests/historical_assertion_support.py').read_bytes()
        self.assertEqual(pilot.digest(pilot.verified_previous_support(pilot.ROOT,support)),r['previous_support_sha256'])
        self.assertEqual(pilot.digest(support),r['pilot_support_sha256'])
        previous_test=(pilot.ROOT/r['previous_m03_test']).read_bytes()
        self.assertEqual(pilot.digest(previous_test),r['previous_m03_test_sha256'])
        current_test=(pilot.ROOT/'tests/test_m03_pilot.py').read_bytes()
        self.assertEqual(current_test,pilot.extended_m03_test_bytes(previous_test))
        self.assertEqual(pilot.digest(current_test),r['extended_m03_test_sha256'])

    # Demuestra el dominio exacto 45 menos siete, con las mismas 38 expectativas.
    def test_38_original_instances_and_seven_exceptions(self):
        self.assertTrue(pilot.validate_instances(self.entries))
        original=(pilot.ROOT/self.record['original_file']).read_bytes()
        current=(pilot.ROOT/self.record['file']).read_bytes()
        self.assertEqual(pilot.exceptions(original),pilot.EXCEPTIONS)
        self.assertEqual(pilot.exceptions(current),pilot.EXCEPTIONS)
        self.assertEqual(set(self.record['exceptions']),pilot.EXCEPTIONS)
        self.assertEqual(len(self.record['excluded_entries']),7)
        self.assertEqual({e['path'] for e in self.record['excluded_entries']},pilot.EXCEPTIONS)
        self.assertEqual(self.record['input_entries'],45)
        self.assertEqual(self.mapping['problems'],[])

    # Observa 38 igualdades reales, once coincidencias y 27 diferencias independientes.
    def test_38_actual_calls_11_matches_27_differences(self):
        execution=self.execution
        self.assertEqual((execution['tests'],execution['failures'],execution['errors'],execution['skips']),(1,27,0,0))
        self.assertEqual(len(execution['subtests']),38)
        self.assertEqual(Counter(r['path'] for r in execution['assertion_calls']),Counter(e['path'] for e in self.entries))
        self.assertEqual(Counter(r['status'] for r in execution['subtests']),{'coincide':11,'no_coincide':27})
        self.assertFalse({r['path'] for r in execution['assertion_calls']}&pilot.EXCEPTIONS)

    # Vincula todas las subpruebas con M17.a, sus operandos y su instancia B1.1.
    def test_all_subtests_retain_historical_identity_and_hashes(self):
        self.assertEqual({r['instance_id'] for r in self.mapping['rows']},{e['id'] for e in self.entries})
        for row in self.mapping['rows']:
            with self.subTest(path=row['path']):
                self.assertEqual(row['point'],'M17.a')
                self.assertEqual(row['historical_method'],pilot.METHOD)
                self.assertIn("point='M17.a'",row['subtest_id'])
                self.assertEqual(row['expected_sha256'],next(e['expected_sha256'] for e in self.entries if e['path']==row['path']))
        self.assertEqual({r['path']:r['status'] for r in self.mapping['rows']},
                         {r['path']:r['status'] for r in self.record['original_outcomes']})

    # Conserva los 609 descriptores, el diagnóstico y las categorías A/C/E anteriores.
    def test_b11_catalog_diagnosis_and_evidence_categories_unchanged(self):
        before=historical.read_json(pilot.ROOT,'docs/test_separation_2D2C_B1_1_2026-11-04/mapping_diagnostics.json')
        catalog=historical.build_catalog()
        self.assertEqual(catalog['static_problems'],[])
        self.assertEqual(catalog['catalog_errors'],[])
        self.assertEqual(catalog['instances'],before['catalog']['instances'])
        self.assertEqual(historical.diagnose(catalog['instances']),before['results'])
        from source_revision_traceability import build_traceability
        evidence=build_traceability()
        self.assertEqual(evidence['counts'],{'A':3,'C':3,'E':28})
        self.assertTrue(all(e['authorization']=='not_established' for e in evidence['classified']))

    # La transformación original M03 sigue siendo exacta y rechaza una edición ajena.
    def test_m03_original_protection_is_not_relaxed(self):
        record=m03.revision()
        current=(pilot.ROOT/record['file']).read_bytes()
        original=m03.verified_original_view(pilot.ROOT,current,record['original_file_sha256'])
        self.assertEqual(m03.pilot_bytes(original),current)
        self.assertEqual(m03.digest(current),record['pilot_file_sha256'])
        with self.assertRaises(ValueError):
            m03.verified_original_view(pilot.ROOT,current+b'# alteracion ajena\n',record['original_file_sha256'])


class M17PilotNegativeTests(unittest.TestCase):
    # Crea un manifiesto sintético de 45 entradas y solo las 38 fuentes aplicables.
    def setUp(self):
        temporary=tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root=Path(temporary.name)
        self.record=pilot.revision()
        before=historical.read_json(pilot.ROOT,self.record['manifest'])['before_python_sha256']
        self.expected={}
        for number,path in enumerate(before):
            raw=('fuente temporal '+str(number)).encode('utf-8')
            self.expected[path]=pilot.digest(raw)
            if path not in pilot.EXCEPTIONS:
                target=self.root/path
                target.parent.mkdir(parents=True,exist_ok=True)
                target.write_bytes(raw)
        self.paths=[e['path'] for e in self.record['instances']]
        self.manifest=self.root/self.record['manifest']
        self.manifest.parent.mkdir(parents=True,exist_ok=True)
        self.write_manifest()

    # Escribe exclusivamente el manifiesto temporal del escenario negativo.
    def write_manifest(self):
        self.manifest.write_text(json.dumps({'before_python_sha256':self.expected}),encoding='utf-8')

    # Guarda descriptores candidatos en un temporal antes de comprobarlos.
    def temporary_entries(self,entries):
        path=self.root/'entries.json'
        path.write_text(json.dumps(entries),encoding='utf-8')
        return json.loads(path.read_text(encoding='utf-8'))

    # Dos discrepancias no impiden observar las otras 36 comparaciones.
    def test_two_simultaneous_discrepancies(self):
        for path in self.paths[:2]:
            (self.root/path).write_bytes(b'alterado')
        result=pilot.execute_pilot(self.root)
        self.assertEqual(len(result['subtests']),38)
        self.assertEqual(Counter(r['status'] for r in result['subtests']),{'coincide':36,'no_coincide':2})
        self.assertEqual({r['params']['path'] for r in result['subtests'] if r['status']=='no_coincide'},set(self.paths[:2]))

    # Una fuente ausente conserva FileNotFoundError y deja continuar las otras 37.
    def test_missing_source_is_visible_and_others_continue(self):
        (self.root/self.paths[0]).unlink()
        result=pilot.execute_pilot(self.root)
        self.assertEqual(len(result['subtests']),38)
        self.assertEqual((result['failures'],result['errors']),(0,1))
        missing=next(r for r in result['subtests'] if r['params']['path']==self.paths[0])
        self.assertEqual(missing['exception_type'],'FileNotFoundError')

    # La comparación real detecta una expectativa temporal alterada.
    def test_altered_expected_hash_is_detected(self):
        self.expected[self.paths[0]]='0'*64
        self.write_manifest()
        result=pilot.execute_pilot(self.root)
        self.assertEqual((result['failures'],result['errors']),(1,0))
        entries=copy.deepcopy(self.record['instances'])
        entries[0]['expected_sha256']='0'*64
        with self.assertRaises(ValueError):
            pilot.validate_instances(self.temporary_entries(entries))

    # Una ruta duplicada no reemplaza una instancia histórica distinta.
    def test_duplicate_route_is_rejected(self):
        entries=copy.deepcopy(self.record['instances'])
        entries[-1]=copy.deepcopy(entries[0])
        with self.assertRaises(ValueError):
            pilot.validate_instances(self.temporary_entries(entries))

    # Una instancia omitida deja el conjunto incompleto y se rechaza.
    def test_missing_route_is_rejected(self):
        with self.assertRaises(ValueError):
            pilot.validate_instances(self.temporary_entries(self.record['instances'][:-1]))

    # Cambiar cualquiera de las excepciones invalida el contrato antes de normalizarlo.
    def test_changed_exceptions_are_rejected(self):
        current=(pilot.ROOT/self.record['file']).read_bytes()
        candidate=self.root/'candidate.py.txt'
        candidate.write_bytes(current.replace(b'src/hpv/parameters/waning.py',b'src/hpv/parameters/other.py',1))
        with self.assertRaises(ValueError):
            pilot.exceptions(candidate.read_bytes())
        with self.assertRaises(ValueError):
            pilot.verified_original_view(pilot.ROOT,candidate.read_bytes(),self.record['original_file_sha256'])

    # Cualquier edición fuera del bloque autorizado se rechaza por bytes exactos.
    def test_edit_outside_m17_is_rejected(self):
        candidate=self.root/'candidate.py.txt'
        candidate.write_bytes((pilot.ROOT/self.record['file']).read_bytes()+b'# cambio ajeno\n')
        with self.assertRaises(ValueError):
            pilot.verified_original_view(pilot.ROOT,candidate.read_bytes(),self.record['original_file_sha256'])

    # La extensión del soporte no admite modificaciones adicionales ni hashes alternativos.
    def test_unrelated_support_edit_is_rejected(self):
        candidate=self.root/'support.py.txt'
        candidate.write_bytes((pilot.ROOT/'tests/historical_assertion_support.py').read_bytes()+b'# otra revision\n')
        with self.assertRaises(ValueError):
            pilot.verified_previous_support(pilot.ROOT,candidate.read_bytes())


if __name__=='__main__':
    unittest.main()
