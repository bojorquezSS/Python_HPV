"""Piloto de visibilidad M03: ejecución real y preservación de expectativas."""
from collections import Counter
import copy
import json
from pathlib import Path
import tempfile
import unittest

import historical_assertion_support as historical
import m03_pilot_support as pilot


class M03PilotTests(unittest.TestCase):
    @classmethod
    # Observa una ejecución real y conserva por separado el diagnóstico independiente.
    def setUpClass(cls):
        cls.record=pilot.revision()
        cls.entries=cls.record['instances']
        cls.execution=pilot.execute_pilot()
        cls.mapping=pilot.compare_execution(cls.execution,cls.entries)

    # Verifica bytes, AST y transformación exacta del archivo completo.
    def test_exact_version_and_other_methods_preserved(self):
        record=self.record
        current=(pilot.ROOT/record['file']).read_bytes()
        original=pilot.verified_original_view(pilot.ROOT,current,record['original_file_sha256'])
        self.assertEqual(pilot.digest(original),record['original_file_sha256'])
        self.assertEqual(pilot.digest(current),record['pilot_file_sha256'])
        self.assertEqual(pilot.pilot_bytes(original),current)
        from m17_pilot_support import verified_previous_support
        self.assertEqual(pilot.digest(verified_previous_support(pilot.ROOT,(pilot.ROOT/'tests/historical_assertion_support.py').read_bytes())),record['pilot_support_sha256'])
        self.assertEqual(pilot.digest((pilot.ROOT/record['original_support']).read_bytes()),record['original_support_sha256'])

    # Conserva las 22 rutas y hashes originales, no solo su cardinalidad.
    def test_original_22_paths_and_expected_hashes(self):
        self.assertTrue(pilot.validate_instances(self.entries))
        current=historical.build_catalog()
        self.assertEqual(current['static_problems'],[])
        self.assertEqual(current['catalog_errors'],[])
        self.assertEqual([e for e in current['instances'] if e['point']=='M03.a'],self.entries)
        self.assertEqual(self.mapping['problems'],[])

    # Demuestra una ejecución de cada ruta y una coincidencia frente a 21 diferencias.
    def test_actual_22_comparisons_one_match_21_differences(self):
        execution=self.execution
        self.assertEqual(execution['tests'],1)
        self.assertEqual(len(execution['subtests']),22)
        self.assertEqual(len(execution['assertion_calls']),22)
        self.assertEqual(Counter(r['path'] for r in execution['assertion_calls']),Counter(e['path'] for e in self.entries))
        self.assertEqual(Counter(r['status'] for r in execution['subtests']),{'coincide':1,'no_coincide':21})
        self.assertEqual((execution['failures'],execution['errors'],execution['skips']),(21,0,0))

    # Todas las subpruebas conservan M03.a y su identificador histórico completo.
    def test_every_subtest_maps_to_original_instance(self):
        self.assertEqual(len(self.mapping['rows']),22)
        self.assertEqual({r['instance_id'] for r in self.mapping['rows']},{e['id'] for e in self.entries})
        for row in self.mapping['rows']:
            with self.subTest(path=row['path']):
                self.assertEqual(row['point'],'M03.a')
                self.assertEqual(row['historical_method'],pilot.METHOD)
                self.assertIn("point='M03.a'",row['subtest_id'])
                self.assertEqual(row['expected_sha256'],next(e['expected_sha256'] for e in self.entries if e['path']==row['path']))

    # Contrasta resultados reales con B1.1 sin usar el diagnóstico como sustituto.
    def test_execution_agrees_with_independent_diagnosis(self):
        diagnosis=historical.diagnose(self.entries)
        self.assertEqual({r['path']:r['status'] for r in self.mapping['rows']},
                         {r['instance']['path']:r['status'] for r in diagnosis})
        self.assertEqual({r['path']:r['status'] for r in self.mapping['rows']},
                         {r['path']:r['status'] for r in self.record['original_outcomes']})


class M03PilotNegativeTests(unittest.TestCase):
    # Construye 22 archivos sintéticos con hashes propios en un directorio temporal.
    def setUp(self):
        temporary=tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root=Path(temporary.name)
        self.record=pilot.revision()
        self.paths=[e['path'] for e in self.record['instances']]
        self.expected={}
        for number,path in enumerate(self.paths):
            target=self.root/path
            target.parent.mkdir(parents=True,exist_ok=True)
            raw=('archivo temporal '+str(number)).encode('utf-8')
            target.write_bytes(raw)
            self.expected[path]=pilot.digest(raw)
        self.manifest=self.root/self.record['manifest']
        self.manifest.parent.mkdir(parents=True,exist_ok=True)
        self.write_manifest()

    # Escribe expectativas sintéticas sin tocar el manifiesto histórico real.
    def write_manifest(self):
        self.manifest.write_text(json.dumps({'before_python_sha256':self.expected}),encoding='utf-8')

    # Guarda descriptores alterados en temporales para probar el rechazo del contrato.
    def temporary_entries(self, entries):
        path=self.root/'candidate_entries.json'
        path.write_text(json.dumps(entries),encoding='utf-8')
        return json.loads(path.read_text(encoding='utf-8'))

    # Dos diferencias simultáneas se reportan y las otras veinte comparaciones continúan.
    def test_two_simultaneous_discrepancies(self):
        for path in self.paths[:2]:
            (self.root/path).write_bytes(b'alterado')
        result=pilot.execute_pilot(self.root)
        self.assertEqual(len(result['subtests']),22)
        self.assertEqual(Counter(r['status'] for r in result['subtests']),{'coincide':20,'no_coincide':2})
        self.assertEqual({r['params']['path'] for r in result['subtests'] if r['status']=='no_coincide'},set(self.paths[:2]))

    # Una ausencia mantiene la excepción original visible y no impide las otras rutas.
    def test_missing_file_is_visible_and_others_continue(self):
        (self.root/self.paths[0]).unlink()
        result=pilot.execute_pilot(self.root)
        self.assertEqual(len(result['subtests']),22)
        self.assertEqual((result['failures'],result['errors']),(0,1))
        missing=next(r for r in result['subtests'] if r['params']['path']==self.paths[0])
        self.assertEqual(missing['exception_type'],'FileNotFoundError')
        self.assertEqual(missing['status'],'error')

    # Cambiar una expectativa temporal produce una comparación fallida real.
    def test_altered_expected_hash_is_detected_by_execution(self):
        self.expected[self.paths[0]]='0'*64
        self.write_manifest()
        result=pilot.execute_pilot(self.root)
        self.assertEqual((result['failures'],result['errors']),(1,0))
        call=next(r for r in result['assertion_calls'] if r['path']==self.paths[0])
        self.assertEqual(call['expected'],'0'*64)
        self.assertNotEqual(call['actual'],call['expected'])

    # El validador rechaza una expectativa que difiere de la histórica preservada.
    def test_historical_hash_substitution_is_rejected(self):
        entries=copy.deepcopy(self.record['instances'])
        entries[0]['expected_sha256']='0'*64
        with self.assertRaises(ValueError):
            pilot.validate_instances(self.temporary_entries(entries))

    # Una ruta duplicada no puede compensar la desaparición de otra ruta.
    def test_duplicate_path_is_rejected(self):
        entries=copy.deepcopy(self.record['instances'])
        entries[-1]=copy.deepcopy(entries[0])
        with self.assertRaises(ValueError):
            pilot.validate_instances(self.temporary_entries(entries))

    # Una lista incompleta pierde cobertura y se rechaza expresamente.
    def test_missing_path_is_rejected(self):
        with self.assertRaises(ValueError):
            pilot.validate_instances(self.temporary_entries(self.record['instances'][:-1]))

    # Cualquier otra edición del piloto o de otro método invalida la vista autorizada.
    def test_other_source_edits_are_rejected(self):
        current=(pilot.ROOT/pilot.FILE).read_bytes()
        for raw in (current.replace(b'path=name',b'path=digest',1),current+b'# cambio ajeno\n'):
            with self.subTest(hash=pilot.digest(raw)):
                candidate=self.root/'candidate.py.txt'
                candidate.write_bytes(raw)
                with self.assertRaises(ValueError):
                    pilot.verified_original_view(pilot.ROOT,candidate.read_bytes(),self.record['original_file_sha256'])


if __name__=='__main__':
    unittest.main()
