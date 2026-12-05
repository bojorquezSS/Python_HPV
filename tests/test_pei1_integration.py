"""B2.5: integración por identidad y política aislada 0/1/2."""
from collections import Counter
from contextlib import redirect_stdout
from copy import deepcopy
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import historical_evidence_protocol as protocol
import historical_visibility_support as ht
import pei1_diagnostic as diagnostic
import test_historical_functional_complements as functional


class IntegrationTests(unittest.TestCase):
    @classmethod
    # Carga capas independientes una sola vez; no ejecuta métodos históricos ni modelos.
    def setUpClass(cls):
        cls.reference = ht.load_reference()
        cls.catalog = cls.reference.catalog
        cls.historical = ht.evaluate_catalog(cls.catalog, cls.reference)
        cls.functionals = functional.evaluate_functional(cls.reference)

    # Obtiene tres identidades distintas para negativos con dependencias sintéticas.
    def entry(self, index=0, operator=None):
        entries = [e for e in self.catalog['instances'] if
                   e['comparison_contract']['operator'] == (operator or 'sha256')]
        return deepcopy(entries[index])

    # Construye observaciones sintéticas validables sin fingir lecturas históricas reales.
    def record(self, entry=None, boolean=True, state='completada', reason=None, blocked=(),
               obligation=None, branch=None, parent_id=None):
        entry = entry or self.entry()
        comparison = ('coincide' if boolean else 'no_coincide') if state == 'completada' else 'no_evaluada'
        if state != 'completada':
            boolean = None
        observation = dict(protocol_version=protocol.VERSION,
            observation_id=protocol.observation_id(entry,'synthetic-B2.5',obligation=obligation),
            run_id='synthetic-B2.5', instance_id=protocol.instance_id(entry), attempt=0,
            obligation=obligation, execution_origin='independiente',
            execution=dict(status=state, reason_code=reason, blocked_by=list(blocked),
                           branch=branch, read_attempt=False, sequence=None),
            comparison=dict(status=comparison, boolean=boolean, expected='expected',
                            observed='expected' if boolean else 'different', predicate_kind='assertion'),
            assertion_result=boolean, raw_exception=None,
            original_execution=dict(status='no_observada',evidence_refs=[]),
            source_observations=[],evidence_refs=['synthetic-explicit-scope'], traceability_context={},
            approval_context=dict(status='not_established',decision_ref=None,scope=[]), environment={})
        if state.startswith('error_'):
            observation['raw_exception']=dict(type='RuntimeError',message='synthetic',traceback='synthetic')
        key = protocol.obligation_id(entry,obligation) if obligation else protocol.instance_id(entry)
        result=dict(id=key,entry=entry,observation=observation)
        if obligation:
            result['parent_id']=parent_id
        else:
            result['legacy_id']=entry['legacy_instance_id']
        return result

    # Un alcance completo y verdadero devuelve 0 sin convertir ramas en aprobaciones.
    def test_policy_zero_for_complete_true_scope(self):
        record=self.record()
        result=diagnostic.decide([record],[],1)
        self.assertEqual(result['code'],0)
        self.assertEqual(result['outcomes'],{'true':1})

    # Una diferencia da 1 aunque el test del mecanismo apruebe al detectarla.
    def test_policy_one_for_false_comparison(self):
        result=diagnostic.decide([self.record(boolean=False)],[],1)
        self.assertEqual(result['code'],1)
        self.assertFalse(result['approvals_inferred'])

    # La falta de evidencia requerida da 2 y tiene precedencia sobre diferencias.
    def test_policy_two_precedes_false_for_absent_source(self):
        false=self.record(boolean=False)
        missing=self.record(self.entry(1),state='bloqueada',reason='source_missing',blocked=['missing.py'])
        self.assertEqual(diagnostic.decide([false,missing],[],2)['code'],2)

    # Los errores de infraestructura y ejecución permanecen diferenciados y dan 2.
    def test_policy_errors_are_not_success(self):
        for state in ('error_infraestructura','error_ejecucion'):
            with self.subTest(state=state):
                record=self.record(state=state,reason='synthetic_failure')
                self.assertEqual(diagnostic.decide([record],[],1)['code'],2)

    # Un bloqueo causado únicamente por una comparación falsa conserva salida 1.
    def test_false_dependency_block_is_one(self):
        false=self.record(boolean=False)
        blocked=self.record(self.entry(1),state='bloqueada',reason='edge_not_satisfied',blocked=[false['id']])
        result=diagnostic.decide([false,blocked],[],2)
        self.assertEqual(result['code'],1)
        self.assertEqual(result['outcomes'],{'false':2})

    # Dependencia desconocida o cíclica deja el alcance incompleto, no aprobado.
    def test_unknown_and_cyclic_dependencies_are_two(self):
        first=self.record(state='bloqueada',reason='edge_not_satisfied',blocked=['unknown'])
        self.assertEqual(diagnostic.decide([first],[],1)['code'],2)
        second=self.record(self.entry(1),state='bloqueada',reason='edge_not_satisfied',blocked=[first['id']])
        first['observation']['execution']['blocked_by']=[second['id']]
        self.assertEqual(diagnostic.decide([first,second],[],2)['code'],2)

    # Una rama legítimamente no aplicable no cuenta como true ni como hueco.
    def test_nonapplicable_branch_is_conditional_not_passed(self):
        entry=deepcopy(next(e for e in self.catalog['instances'] if not e['conditions']['enabled']))
        record=self.record(entry,state='no_ejecutada',reason='original_branch_not_applicable')
        result=diagnostic.decide([record],[],1)
        self.assertEqual(result['code'],0)
        self.assertEqual(result['outcomes'],{'conditional':1})

    # No se acepta declarar no aplicable una condición que está habilitada.
    def test_forged_nonapplicable_branch_is_two(self):
        record=self.record(state='no_ejecutada',reason='original_branch_not_applicable')
        self.assertEqual(diagnostic.decide([record],[],1)['code'],2)

    # El retorno G directo justifica únicamente obligaciones no ejecutadas.
    def test_direct_g_return_requires_parent_evidence(self):
        entry=self.entry(operator='G')
        parent=self.record(entry,branch='direct_hash_return')
        parent['observation']['comparison'].update(predicate_kind='helper_call',boolean=None)
        parent['observation']['assertion_result']=None
        child=self.record(entry,state='no_ejecutada',reason='direct_hash_return',
                          obligation='G1',parent_id=parent['id'])
        self.assertEqual(diagnostic.decide([parent],[child],1)['code'],0)
        child['parent_id']='missing-parent'
        self.assertEqual(diagnostic.decide([parent],[child],1)['code'],2)

    # G1 falso bloquea G2/G3 sin crear un error de lectura que no ocurrió.
    def test_g1_false_blocks_children_and_returns_one(self):
        entry=self.entry(operator='G')
        parent=self.record(entry,boolean=False,branch='ledger')
        parent['observation']['comparison'].update(predicate_kind='helper_call',boolean=None)
        parent['observation']['assertion_result']=None
        g1=self.record(entry,boolean=False,obligation='G1',parent_id=parent['id'])
        children=[g1]+[self.record(entry,state='bloqueada',reason='G1_false',
                                  blocked=[g1['id']],obligation=name,parent_id=parent['id']) for name in ('G2','G3')]
        self.assertEqual(diagnostic.decide([parent],children,1)['code'],1)

    # Guarda MATLAB falsa y excepción W dejan identidad sin verificar y dan 2.
    def test_matlab_guard_and_w_exception_are_two(self):
        for state,reason,blocked in [('bloqueada','collective_matlab_guard_false',['matlab.m']),
                                     ('no_ejecutada','exact_original_skip_pair',[])]:
            with self.subTest(reason=reason):
                record=self.record(state=state,reason=reason,blocked=blocked)
                self.assertEqual(diagnostic.decide([record],[],1)['code'],2)

    # Un contrato F pendiente no se convierte en una omisión aceptada.
    def test_pending_functional_scope_is_two(self):
        record=self.record(state='no_ejecutada',reason='functional_contract_pending_B2.4')
        self.assertEqual(diagnostic.decide([record],[],1)['code'],2)

    # Un protocolo inválido o alcance vacío nunca produce código 0.
    def test_protocol_errors_and_missing_scope_are_two(self):
        self.assertEqual(diagnostic.decide([],[],1)['code'],2)
        record=self.record()
        record['observation']['assertion_result']=False
        self.assertEqual(diagnostic.decide([record],[],1)['code'],2)

    # La integración conserva H/T, añade F y mantiene exactamente 609 instancias.
    def test_real_integration_preserves_both_layers_and_ids(self):
        before=deepcopy((self.historical,self.functionals))
        report=diagnostic.integrate(self.reference,self.historical,self.functionals)
        self.assertEqual((self.historical,self.functionals),before)
        self.assertEqual(report['layers'],dict(HT=self.historical,F=self.functionals))
        self.assertEqual(report['counts']['unique_instance_ids'],609)
        self.assertEqual(report['counts']['effective_comparison'],{'coincide':314,'no_coincide':260,'no_evaluada':35})
        self.assertEqual(Counter(r['effective_layer'] for r in report['instances']),Counter({'H/T':588,'F':21}))
        self.assertEqual(report['policy']['code'],1)
        self.assertTrue(all(link['resolved'] is False for link in report['historical_links']))
        self.assertEqual(len(report['historical_links']),26)
        self.assertEqual(report['separate_evidence']['original_methods']['status'],'not_executed_by_this_command')

    # Una F duplicada, ausente o asignada a otro punto se rechaza antes de fusionar.
    def test_missing_duplicate_and_relabelled_f_rejected(self):
        for mode in ('missing','duplicate','relabelled'):
            data=deepcopy(self.functionals)
            if mode=='missing': data['results'].pop()
            elif mode=='duplicate': data['results'].append(deepcopy(data['results'][0]))
            else: data['results'][0]['point_id']='M03.a'
            with self.subTest(mode=mode),self.assertRaises(ValueError):
                diagnostic.integrate(self.reference,self.historical,data)

    # La falta de una observación H/T no queda oculta por el complemento F.
    def test_missing_ht_rejected(self):
        data=deepcopy(self.historical)
        data['results'].pop()
        with self.assertRaises(ValueError):
            diagnostic.integrate(self.reference,data,self.functionals)

    # Una obligación delegada desaparecida no se acepta como cobertura completa.
    def test_missing_internal_obligation_rejected(self):
        data=deepcopy(self.historical)
        next(r for r in data['results'] if r['obligations'])['obligations'].pop()
        with self.assertRaises(ValueError):
            diagnostic.integrate(self.reference,data,self.functionals)

    # Las ejecuciones originales no se deducen de observaciones independientes.
    def test_original_execution_claim_rejected(self):
        data=deepcopy(self.functionals)
        data['results'][0]['observation']['original_execution']=dict(status='observada',evidence_refs=['synthetic'])
        with self.assertRaises(ValueError):
            diagnostic.integrate(self.reference,self.historical,data)

    # Las aprobaciones o categorías alteradas no se aceptan en la integración.
    def test_approval_and_category_changes_rejected(self):
        data=deepcopy(self.functionals)
        data['audit_categories']['E']=27
        with self.assertRaises(ValueError):
            diagnostic.integrate(self.reference,self.historical,data)

    # Mantener los totales A/C/E no permite sustituir los pares auditados.
    def test_audited_pair_substitution_rejected(self):
        data=deepcopy(self.historical)
        data['audited_context'][0]['path']='src/hpv/another.py'
        with self.assertRaises(ValueError):
            diagnostic.integrate(self.reference,data,self.functionals)

    # Una obligación interna tampoco puede atribuirse ejecución histórica original.
    def test_internal_original_execution_claim_rejected(self):
        data=deepcopy(self.historical)
        child=next(r for r in data['results'] if r['obligations'])['obligations'][0]
        child['original_execution']=dict(status='observada',evidence_refs=['invented'])
        with self.assertRaises(ValueError):
            diagnostic.integrate(self.reference,data,self.functionals)
        data=deepcopy(self.functionals)
        data['results'][0]['observation']['approval_context']=dict(status='explicit_decision',decision_ref='invented',scope=['all'])
        with self.assertRaises(ValueError):
            diagnostic.integrate(self.reference,self.historical,data)

    # El orden de entrada no cambia identidades, selección efectiva ni política.
    def test_integration_deterministic_under_input_reordering(self):
        first=diagnostic.integrate(self.reference,self.historical,self.functionals)
        left,right=deepcopy(self.historical),deepcopy(self.functionals)
        left['results'].reverse();right['results'].reverse()
        second=diagnostic.integrate(self.reference,left,right)
        for key in ('instances','counts','policy','historical_links'):
            self.assertEqual(first[key],second[key])

    # La interfaz nueva devuelve exactamente los tres códigos sin ejecutar históricos.
    def test_new_command_exit_codes(self):
        for code in (0,1,2):
            with self.subTest(code=code),patch.object(diagnostic,'build_report',return_value={'policy':{'code':code}}),redirect_stdout(io.StringIO()):
                self.assertEqual(diagnostic.main([]),code)

    # Referencia inválida produce salida 2 y conserva un informe explícito de error.
    def test_command_infrastructure_failure_json(self):
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory)/'error.json'
            with patch.object(diagnostic,'build_report',side_effect=ValueError('untrusted reference')),redirect_stdout(io.StringIO()):
                self.assertEqual(diagnostic.main(['--output',str(path)]),2)
            data=json.loads(path.read_text())
            self.assertFalse(data['coverage_known'])
            self.assertEqual(data['expected_universe']['instances'],609)

    # La salida existente no se sobrescribe ni se utiliza como aprobación.
    def test_command_does_not_overwrite_output(self):
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory)/'existing.json';path.write_bytes(b'preserved')
            with patch.object(diagnostic,'build_report',return_value={'policy':{'code':0}}),redirect_stdout(io.StringIO()):
                self.assertEqual(diagnostic.main(['--output',str(path)]),2)
            self.assertEqual(path.read_bytes(),b'preserved')

    # Los metadatos de versión coinciden con las fuentes documentadas B2.3/B2.4.
    def test_documented_version_pins(self):
        self.assertEqual(len(diagnostic.verify_versions()),8)

    # Cada ejecución nueva tiene namespace propio, aunque sus expectativas coincidan.
    def test_fresh_run_namespaces_are_unique(self):
        first,second=diagnostic.new_run_id(),diagnostic.new_run_id()
        self.assertNotEqual(first,second)
        self.assertTrue(first.startswith('PEI-1:B2.5:'))

    # La adaptación del run F conserva los datos del productor y todos sus operandos.
    def test_functional_run_identity_preserves_observations(self):
        before=deepcopy(self.functionals)
        first=diagnostic.namespace_functional(self.functionals,self.reference,'synthetic:first:F')
        second=diagnostic.namespace_functional(self.functionals,self.reference,'synthetic:second:F')
        self.assertEqual(self.functionals,before)
        for original,a,b in zip(self.functionals['results'],first['results'],second['results']):
            self.assertEqual(original['instance_id'],a['instance_id'])
            self.assertEqual(a['instance_id'],b['instance_id'])
            self.assertNotEqual(a['observation']['observation_id'],b['observation']['observation_id'])
            self.assertEqual(a['observation']['comparison'],original['observation']['comparison'])
            self.assertEqual(a['observation']['source_observations'],original['observation']['source_observations'])
            self.assertEqual(a['observation']['raw_exception'],original['observation']['raw_exception'])
            self.assertEqual(a['observation']['traceability_context']['producer_default_identity']['observation_id'],
                             original['observation']['observation_id'])


if __name__=='__main__':
    unittest.main()
