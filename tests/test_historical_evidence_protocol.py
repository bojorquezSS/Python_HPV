"""B2.2: serialización, identidades, multiplicidad, estados y compatibilidad de datos."""
from collections import Counter
from copy import deepcopy
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import historical_evidence_protocol as protocol

ROOT=Path(__file__).resolve().parents[1]
ARCHIVE=ROOT/'docs/test_separation_2D2C_B1_1_2026-11-04/mapping_diagnostics.json'
COMPARISON=ROOT/protocol.COMPARISON_PATH


class ProtocolFixtures(unittest.TestCase):
    @classmethod
    # Carga únicamente JSON archivados; no importa evaluadores ni ejecuta modelos.
    def setUpClass(cls):
        cls.legacy=protocol.loads_document(ARCHIVE.read_bytes())['catalog']
        cls.comparison=protocol.loads_document(COMPARISON.read_bytes())
        cls.reference=protocol.from_b11(cls.legacy,cls.comparison)

    # Devuelve un descriptor independiente para que los negativos no muten la referencia.
    def entry(self,point='M03.a'):
        return deepcopy(next(e for e in self.reference['instances'] if e['point_id']==point))

    # Construye un registro sintético de estado; no afirma una ejecución histórica.
    def observation(self,entry=None):
        entry=entry or self.entry()
        return dict(protocol_version=protocol.VERSION,observation_id=protocol.observation_id(entry,'synthetic-run'),
            run_id='synthetic-run',instance_id=protocol.instance_id(entry),attempt=0,obligation=None,
            execution_origin='independiente',execution=dict(status='completada',reason_code=None,
                blocked_by=[],branch=None,read_attempt=True,sequence=0),
            comparison=dict(status='coincide',boolean=True,expected='synthetic-expected',
                observed='synthetic-expected',predicate_kind='assertion'),assertion_result=True,
            raw_exception=None,original_execution=dict(status='no_observada',evidence_refs=[]),
            source_observations=[],evidence_refs=['synthetic-evidence'],
            traceability_context={},approval_context=dict(status='not_established',decision_ref=None,scope=[]),environment={})

    # Obtiene códigos de incidencia para comprobar causas precisas, no solo rechazo global.
    def codes(self,issues):
        return {i['code'] for i in issues}


class CanonicalIdentityTests(ProtocolFixtures):
    # Fija bytes canónicos conocidos, escapado Unicode y orden de claves.
    def test_canonical_json_known_vector_and_round_trip(self):
        expected=b'{"a":"\\u00f1","z":true}'
        self.assertEqual(protocol.canonical_bytes({'z':True,'a':'\u00f1'}),expected)
        self.assertEqual(protocol.canonical_bytes(protocol.loads_document(expected)),expected)
        self.assertNotEqual(protocol.canonical_bytes('\u00e9'),protocol.canonical_bytes('e\u0301'))

    # Preserva tipos, float binario exacto y cero negativo en un vector literal.
    def test_typed_numeric_known_vector(self):
        expected=b'{"type":"list","value":[{"type":"int","value":"1"},{"type":"float","value":"0x1.0000000000000p+0"},{"type":"float","value":"-0x0.0p+0"}]}'
        self.assertEqual(protocol.canonical_bytes(protocol.typed_value([1,1.0,-0.0])),expected)
        self.assertEqual(len({protocol.canonical_bytes(protocol.typed_value(v)) for v in (True,1,1.0,0.0,-0.0)}),5)

    # Rechaza NaN, infinito, objetos, claves no textuales y ciclos sin generar repr ambiguo.
    def test_unserializable_nonfinite_and_cyclic_values(self):
        cyclic=[]; cyclic.append(cyclic)
        for value in (float('nan'),float('inf'),b'bytes',{1:'not-text'},object(),cyclic,'\ud800'):
            with self.subTest(kind=type(value).__name__),self.assertRaises(protocol.ProtocolError):
                protocol.canonical_bytes(value)

    # El mismo nombre de tipo no permite serializar ni comparar dos objetos de tipo distintos.
    def test_type_labels_do_not_replace_real_objects(self):
        first=type('SameName',(),{}); second=type('SameName',(),{})
        self.assertEqual(first.__qualname__,second.__qualname__)
        self.assertIsNot(first,second)
        for value in (first,second):
            with self.assertRaises(protocol.ProtocolError): protocol.typed_value(value)

    # El decoder conserva errores de dos documentos y continúa con otro válido.
    def test_temporary_json_errors_continue_and_no_duplicate_keys(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory)
            for name,raw in [('bad.json',b'{broken'),('duplicate.json',b'{"x":1,"x":2}'),('good.json',b'{"version":"PEI-1"}')]:
                (root/name).write_bytes(raw)
            result=protocol.decode_documents({p.name:p.read_bytes() for p in root.iterdir()})
            self.assertEqual(set(result['documents']),{'good.json'})
            self.assertEqual({i['document'] for i in result['issues']},{'bad.json','duplicate.json'})
        for raw in ('NaN','1e999','{"x":Infinity}'):
            with self.assertRaises(protocol.ProtocolError): protocol.loads_document(raw)

    # Estados, aprobaciones y hashes observados no forman parte de la identidad de expectativa.
    def test_observations_and_approvals_do_not_change_instance_identity(self):
        entry=self.entry(); before=deepcopy(entry)
        first=self.observation(entry); second=deepcopy(first)
        second['comparison'].update(status='no_coincide',boolean=False,observed='different')
        second['assertion_result']=False
        second['traceability_context']={'category':'E'}
        self.assertEqual(protocol.validate_observation(first,entry),[])
        self.assertEqual(protocol.validate_observation(second,entry),[])
        self.assertEqual(first['instance_id'],second['instance_id'])
        self.assertEqual(protocol.instance_id(entry),protocol.instance_id(before))
        self.assertEqual(entry,before)

    # Cambiar etapa, manifiesto, caso o esperado produce identidades diferentes.
    def test_expectation_stage_manifest_and_case_are_identity_components(self):
        entry=self.entry(); initial=protocol.instance_id(entry)
        candidates=[]
        for field,value in [('revision_stage','another-stage'),('case_key','another-case')]:
            changed=deepcopy(entry); changed[field]=value; candidates.append(changed)
        changed=deepcopy(entry); changed['manifest_origin']['path']='other/manifest.json'; candidates.append(changed)
        changed=deepcopy(entry); changed['expected']['value']=protocol.typed_value('0'*64); candidates.append(changed)
        self.assertEqual(len({initial,*[protocol.instance_id(c) for c in candidates]}),5)

    # Una observación de otra ejecución o intento obtiene otro ID, sin cambiar la instancia.
    def test_observation_attempts_and_nested_obligations(self):
        entry=self.entry('M05.e')
        ids={protocol.observation_id(entry,'run-a'),protocol.observation_id(entry,'run-b'),protocol.observation_id(entry,'run-a',1)}
        self.assertEqual(len(ids),3)
        self.assertEqual(protocol.obligation_id(entry,'G1'),protocol.instance_id(entry)+'/G1')
        with self.assertRaises(protocol.ProtocolError): protocol.obligation_id(entry,'G4')
        with self.assertRaises(protocol.ProtocolError): protocol.obligation_id({},'G1')

    # Conservar mayúsculas y rutas es parte del contrato, no una normalización automática.
    def test_paths_and_digest_text_are_not_normalized(self):
        entry=self.entry(); changed=deepcopy(entry)
        changed['declared_path']=entry['declared_path'].upper(); changed['target']['locator']=changed['declared_path']
        self.assertNotEqual(protocol.instance_id(entry),protocol.instance_id(changed))
        changed=deepcopy(entry)
        changed['expected']['value']=protocol.typed_value(entry['expected']['value']['value'].upper())
        self.assertNotEqual(protocol.instance_id(entry),protocol.instance_id(changed))


class CatalogCompatibilityTests(ProtocolFixtures):
    # Verifica los 55 sitios, 609 descriptores, 18 métodos y 26 enlaces, sin observaciones nuevas.
    def test_full_archived_correspondence_and_lossless_legacy_records(self):
        c=self.reference
        self.assertEqual(protocol.validate_catalog(c,expected_counts=(55,609,26)),[])
        self.assertEqual(len({p['method_id'] for p in c['points']}),18)
        self.assertEqual(Counter(p['helper'] or 'direct' for p in c['points']),{'direct':40,'G':12,'W':3})
        self.assertEqual(Counter(e['legacy_instance_id'] for e in c['instances']),Counter(e['id'] for e in self.legacy['instances']))
        self.assertEqual(Counter(protocol.canonical_bytes(e['compatibility']['record']) for e in c['instances']),Counter(protocol.canonical_bytes(e) for e in self.legacy['instances']))
        self.assertEqual({r['original_failure_id'] for r in c['historical_links']},{r['original_id'] for r in self.comparison['records']})
        self.assertTrue(all(r['resolved'] is False for r in c['historical_links']))

    # La conversión es determinista y no modifica los JSON archivados recibidos.
    def test_deterministic_conversion_and_input_integrity(self):
        original=deepcopy(self.legacy); reordered=deepcopy(self.legacy)
        reordered['instances'].reverse(); reordered['points'].reverse()
        self.assertEqual(protocol.from_b11(reordered,self.comparison),self.reference)
        self.assertEqual(self.legacy,original)
        self.assertEqual(protocol.validate_catalog(self.reference,self.reference),[])

    # Las 22/38 instancias y siete excepciones siguen como contexto, sin llamar a pilotos.
    def test_pilot_domains_e28_and_functional_grid_are_preserved(self):
        entries=self.reference['instances']
        self.assertEqual(Counter(e['point_id'] for e in entries)['M03.a'],22)
        self.assertEqual(Counter(e['point_id'] for e in entries)['M17.a'],38)
        m17=protocol.loads_document((ROOT/'tests/fixtures/assertion_revisions/m17_b1_3/revision.v1.json').read_bytes())
        self.assertEqual(len(m17['exceptions']),7)
        self.assertFalse({e['declared_path'] for e in entries if e['point_id']=='M17.a'}&set(m17['exceptions']))
        tagged=[e for e in entries if e['compatibility']['record']['e_tranche']=='E28']
        self.assertEqual([(e['point_id'],e['revision_stage']) for e in tagged],[('M04.c','new')])
        self.assertEqual({e['compatibility']['record']['e_tranche'] for e in entries if e['compatibility']['record']['e_tranche']},{'E%02d'%i for i in range(1,29)})
        for point in ('M12.c','M12.d'):
            grid=[e for e in entries if e['point_id']==point]
            self.assertEqual(len(grid),9)
            self.assertEqual(len({protocol.canonical_bytes(e['parameters']) for e in grid}),9)

    # Una copia adicional idéntica se rechaza antes del grafo o de índices por ruta.
    def test_extra_identical_pilot_instances_are_rejected(self):
        for point in ('M03.a','M17.a'):
            candidate=deepcopy(self.reference)
            candidate['instances'].append(self.entry(point))
            codes=self.codes(protocol.validate_catalog(candidate,self.reference))
            with self.subTest(point=point):
                self.assertIn('duplicate_instance',codes)
                self.assertIn('duplicate_reference',codes)
                self.assertIn('unexpected_instance',codes)

    # Quitar E28 o un sitio estático no permite un catálogo aprobado parcial.
    def test_missing_instance_and_point_are_reported(self):
        candidate=deepcopy(self.reference)
        candidate['instances']=[e for e in candidate['instances'] if e['point_id']!='M04.c']
        codes=self.codes(protocol.validate_catalog(candidate,self.reference))
        self.assertIn('missing_instance',codes); self.assertIn('unrepresented_point',codes)
        candidate=deepcopy(self.reference)
        candidate['points']=[p for p in candidate['points'] if p['point_id']!='M04.c']
        self.assertIn('reference_mapping_mismatch',self.codes(protocol.validate_catalog(candidate,self.reference)))

    # Sustituir un esperado genera pérdida del antiguo y entrada inesperada del nuevo.
    def test_expected_hash_substitution_is_not_accepted(self):
        candidate=deepcopy(self.reference)
        candidate['instances'][0]['expected']['value']=protocol.typed_value('0'*64)
        codes=self.codes(protocol.validate_catalog(candidate,self.reference))
        self.assertIn('missing_instance',codes); self.assertIn('unexpected_instance',codes)

    # Dos expectativas válidas de una misma ruta se conservan sin fusionar etapas.
    def test_same_path_two_stages_are_distinct(self):
        first=self.entry(); second=deepcopy(first)
        second['revision_stage']='synthetic-other-stage'
        second['legacy_instance_id']='synthetic:other-stage'
        second['expected']['value']=protocol.typed_value('1'*64)
        point=next(p for p in self.reference['points'] if p['point_id']==first['point_id'])
        links=[r for r in self.reference['historical_links'] if first['point_id'] in r['point_ids']]
        bundle=dict(protocol_version=protocol.VERSION,points=[deepcopy(point)],instances=[first,second],historical_links=deepcopy(links),compatibility={'synthetic':True})
        self.assertEqual(protocol.validate_catalog(bundle),[])
        self.assertNotEqual(protocol.instance_id(first),protocol.instance_id(second))

    # Cambiar enlaces o metadatos sin cambiar la identidad también se detecta.
    def test_historical_links_and_metadata_cannot_disappear(self):
        candidate=deepcopy(self.reference)
        candidate['historical_links'].pop()
        codes=self.codes(protocol.validate_catalog(candidate,self.reference))
        self.assertIn('historical_link_mismatch',codes)
        self.assertIn('reference_mapping_mismatch',codes)
        candidate=deepcopy(self.reference)
        candidate['instances'][0]['purposes']=['S']
        self.assertIn('reference_metadata_mismatch',self.codes(protocol.validate_catalog(candidate,self.reference)))

    # Una dependencia inexistente y un ciclo se detectan sin resolver ni ejecutar nodos.
    def test_missing_dependency_and_cycle(self):
        candidate=deepcopy(self.reference)
        candidate['instances'][0]['dependencies']=[dict(reference='missing',kind='arista',condition='coincide')]
        self.assertIn('missing_dependency',self.codes(protocol.validate_catalog(candidate)))
        candidate=deepcopy(self.reference)
        first,second=candidate['instances'][:2]
        first['dependencies']=[dict(reference=second['legacy_instance_id'],kind='datos',condition='coincide')]
        second['dependencies']=[dict(reference=first['legacy_instance_id'],kind='datos',condition='coincide')]
        self.assertIn('cyclic_dependency',self.codes(protocol.validate_catalog(candidate)))

    # Un campo, versión o forma desconocida se informa sin detener otros errores.
    def test_invalid_descriptors_accumulate_issues(self):
        candidate=deepcopy(self.reference)
        candidate['instances'][0]['protocol_version']='PEI-unknown'
        candidate['instances'][1]['unexpected_sha256']='0'*64
        candidate['instances'][2]['original_anchor']=None
        invalid_digest=next(e for e in candidate['instances'] if e['comparison_contract']['operator']=='sha256' and e['conditions']['enabled'])
        invalid_digest['expected']=dict(kind='literal',value=protocol.typed_value('not-a-digest'),archived_argument=protocol.typed_value('not-a-digest'))
        codes=self.codes(protocol.validate_catalog(candidate))
        self.assertIn('unknown_version',codes); self.assertIn('unknown_field',codes); self.assertIn('expected_object',codes)
        self.assertIn('invalid_expected_digest',codes)

    # Las claves con barras conservan un segmento entero, sin reinterpretar rutas.
    def test_section_segments_and_symbolic_expectations(self):
        entry=self.entry('M18.a')
        self.assertEqual(entry['section_segments'],['python_before',entry['declared_path']])
        before=next(e for e in self.reference['instances'] if e['point_id']=='M13.b' and not e['conditions']['enabled'])
        self.assertFalse(before['conditions']['enabled'])
        self.assertEqual(before['expected']['archived_argument'],protocol.typed_value(None))
        self.assertEqual(self.entry('M12.c')['expected']['kind'],'reference')
        self.assertIsNone(self.entry()['original_order'])

    # Formas JSON incorrectas producen incidencias, sin excepciones accidentales de Python.
    def test_malformed_descriptor_fields_do_not_crash_validation(self):
        original=self.entry()
        for field in original:
            for invalid in (None,[],{},0):
                candidate=deepcopy(original); candidate[field]=invalid
                with self.subTest(field=field,value=invalid):
                    self.assertIsInstance(protocol.validate_descriptor(candidate),list)

    # Los métodos duplicados se rechazan antes de crear el índice de anclas.
    def test_duplicate_method_cannot_shadow_an_original(self):
        comparison=deepcopy(self.comparison); legacy=deepcopy(self.legacy)
        comparison['methods'][1]=deepcopy(comparison['methods'][0])
        legacy['methods']=deepcopy(comparison['methods'])
        with self.assertRaises(protocol.ProtocolError) as caught:
            protocol.from_b11(legacy,comparison)
        self.assertIn('duplicate_method',self.codes(caught.exception.issues))

    # Conserva condiciones y obligaciones globales y no oculta problemas ya declarados.
    def test_global_catalog_metadata_and_declared_problems(self):
        metadata={k:v for k,v in self.legacy.items() if k not in ('methods','original_records','points','instances')}
        self.assertEqual(self.reference['compatibility']['catalog_metadata'],metadata)
        candidate=deepcopy(self.legacy); candidate['static_problems']=['synthetic missing anchor']
        with self.assertRaises(protocol.ProtocolError) as caught:
            protocol.from_b11(candidate,self.comparison)
        self.assertIn('declared_catalog_problems',self.codes(caught.exception.issues))


class ObservationStateTests(ProtocolFixtures):
    # Una comparación falsa puede ser una ejecución completada válida.
    def test_completed_true_and_false_are_separate_from_execution_success(self):
        entry=self.entry(); first=self.observation(entry)
        self.assertEqual(protocol.validate_observation(first,entry),[])
        first['comparison'].update(status='no_coincide',boolean=False,observed='different')
        first['assertion_result']=False
        first['raw_exception']=dict(type='AssertionError',message='synthetic failure',traceback='synthetic traceback')
        self.assertEqual(protocol.validate_observation(first,entry),[])

    # Bloqueos, ausencias y errores no pueden transportar una aprobación ficticia.
    def test_blocked_and_unavailable_cannot_be_passed(self):
        observation=self.observation()
        observation['execution'].update(status='bloqueada',reason_code='dependency_missing',blocked_by=['synthetic:missing'])
        observation['comparison'].update(status='no_disponible',boolean=None,observed=None)
        self.assertIn('blocked_cannot_be_passed',self.codes(protocol.validate_observation(observation)))
        observation['assertion_result']=None
        self.assertEqual(protocol.validate_observation(observation),[])

    # Un contrato F fuera de alcance permanece no ejecutado aunque su catálogo sea válido.
    def test_functional_scope_not_executed_is_explicit(self):
        entry=self.entry('M12.c'); observation=self.observation(entry)
        observation['execution'].update(status='no_ejecutada',reason_code='scope_not_selected')
        observation['comparison'].update(status='no_evaluada',boolean=None,observed=None)
        observation['assertion_result']=None
        self.assertEqual(protocol.validate_observation(observation,entry),[])
        self.assertEqual(observation['comparison']['status'],'no_evaluada')

    # Un helper puede retornar por identidad directa sin ejecutar un assert interno.
    def test_branch_predicate_does_not_invent_an_assertion(self):
        entry=self.entry('M05.e'); observation=self.observation(entry)
        observation['comparison']['predicate_kind']='branch_predicate'
        observation['execution']['branch']='direct_hash_return'
        observation['assertion_result']=None
        self.assertEqual(protocol.validate_observation(observation,entry),[])
        observation['assertion_result']=True
        self.assertIn('unobserved_assertion',self.codes(protocol.validate_observation(observation,entry)))

    # Un lector independiente no afirma que ejecutó SkipTest del método original.
    def test_original_skip_requires_observed_origin_and_exception(self):
        observation=self.observation()
        observation['execution'].update(status='omision_original',reason_code='original_guard')
        observation['comparison'].update(status='no_evaluada',boolean=None,observed=None)
        observation['assertion_result']=None
        observation['raw_exception']=dict(type='SkipTest',message='original skip',traceback='synthetic')
        self.assertIn('independent_cannot_claim_original_skip',self.codes(protocol.validate_observation(observation)))
        observation['execution_origin']='piloto'
        self.assertEqual(protocol.validate_observation(observation),[])

    # Una excepción de lectura real no se transforma en igualdad falsa ni omisión.
    def test_runtime_error_keeps_exception_and_no_boolean(self):
        observation=self.observation()
        observation['execution'].update(status='error_ejecucion',reason_code='source_missing')
        observation['comparison'].update(status='no_disponible',boolean=None,observed=None)
        observation['assertion_result']=None
        observation['raw_exception']=dict(type='FileNotFoundError',message='synthetic missing',traceback='synthetic')
        self.assertEqual(protocol.validate_observation(observation),[])
        observation['raw_exception']=None
        self.assertIn('exception_required',self.codes(protocol.validate_observation(observation)))

    # La categoría E y una comparación favorable no generan una aprobación científica.
    def test_traceability_and_approval_are_independent_metadata(self):
        observation=self.observation()
        observation['traceability_context']={'category':'E','historical_content_recovered':False}
        before=deepcopy(observation)
        self.assertEqual(protocol.validate_observation(observation),[])
        self.assertEqual(observation,before)
        self.assertEqual(observation['approval_context']['status'],'not_established')
        observation['approval_context']={'status':'explicit_decision','decision_ref':None,'scope':[]}
        self.assertIn('decision_scope_required',self.codes(protocol.validate_observation(observation)))

    # No se acredita cobertura original observada solo porque exista un resultado independiente.
    def test_original_execution_claim_needs_evidence(self):
        observation=self.observation()
        observation['original_execution']['status']='observada'
        self.assertIn('evidence_required',self.codes(protocol.validate_observation(observation)))
        observation['original_execution']['evidence_refs']='not-a-reference-list'
        self.assertIn('invalid_evidence_refs',self.codes(protocol.validate_observation(observation)))

    # Estados desconocidos, bool codificado como entero e IDs incorrectos se rechazan.
    def test_unknown_state_boolean_and_observation_identity(self):
        entry=self.entry(); observation=self.observation(entry)
        observation['execution']['status']='approved'
        observation['comparison']['boolean']=1
        observation['observation_id']='wrong'
        codes=self.codes(protocol.validate_observation(observation,entry))
        self.assertIn('unknown_execution_state',codes)
        self.assertIn('expected_boolean_or_null',codes)
        self.assertIn('identity_mismatch',codes)

    # Las formas JSON inválidas de observación se informan como datos inválidos.
    def test_malformed_observation_fields_do_not_crash_validation(self):
        original=self.observation()
        for field in original:
            for invalid in (None,[],{},0):
                candidate=deepcopy(original); candidate[field]=invalid
                with self.subTest(field=field,value=invalid):
                    self.assertIsInstance(protocol.validate_observation(candidate),list)


class CoreBoundaryTests(unittest.TestCase):
    # Un proceso limpio demuestra que el núcleo no importa adaptadores, evaluadores o hpv.
    def test_core_import_has_no_evaluator_or_model_dependencies(self):
        code="import sys,json; sys.path.insert(0,'tests'); import historical_evidence_protocol; print(json.dumps([n for n in sys.modules if n in ('historical_assertion_support','m03_pilot_support','m17_pilot_support','integrity_catalog','numpy') or n=='hpv' or n.startswith('hpv.')]))"
        result=subprocess.run([sys.executable,'-B','-X','utf8','-c',code],cwd=ROOT,capture_output=True,encoding='utf-8',check=True)
        self.assertEqual(json.loads(result.stdout),[])

    # El módulo no ofrece evaluación de objetivos, política de salida ni lectura de archivos.
    def test_no_evaluator_or_exit_policy_is_exposed(self):
        self.assertFalse(any(hasattr(protocol,name) for name in ('evaluate','diagnose','execute_pilot','main','exit_policy')))
        self.assertNotIn('pathlib',protocol.__dict__)
        self.assertNotIn('subprocess',protocol.__dict__)


if __name__=='__main__':
    unittest.main()
