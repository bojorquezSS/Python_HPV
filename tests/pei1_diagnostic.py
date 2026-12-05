"""Diagnóstico PEI-1 aislado H/T+F; no modifica los comandos de pruebas."""
import argparse
from collections import Counter
from copy import deepcopy
import hashlib
import json
from pathlib import Path
import sys
import traceback
import uuid

import historical_evidence_protocol as protocol
import historical_visibility_support as ht
import test_historical_functional_complements as functional

ROOT = Path(__file__).resolve().parents[1]


# Conserva multiplicidad antes de indexar y rechaza una observación de otra identidad.
def index_results(results, entries, layer):
    expected = Counter(protocol.instance_id(e) for e in entries)
    observed = Counter(r.get('instance_id') for r in results)
    if expected != observed or any(n != 1 for n in observed.values()):
        raise ValueError('Cobertura o multiplicidad incorrecta en '+layer)
    by_id = {protocol.instance_id(e): e for e in entries}
    indexed = {}
    for result in results:
        entry = by_id[result['instance_id']]
        if (result['legacy_instance_id'] != entry['legacy_instance_id']
                or result['point_id'] != entry['point_id'] or result['method_id'] != entry['method_id']
                or result['original_failure_links'] != entry['original_failure_links']):
            raise ValueError('Correspondencia histórica alterada en '+layer)
        observation = result['observation']
        issues = protocol.validate_observation(observation, entry)
        if issues:
            raise protocol.ProtocolError(issues)
        if observation['execution_origin'] != 'independiente' or observation['original_execution']['status'] != 'no_observada':
            raise ValueError('La integración no acepta atribución de ejecución original')
        if observation['approval_context']['status'] != 'not_established':
            raise ValueError('No existe aprobación de revisión en este diagnóstico')
        indexed[result['instance_id']] = result
    return indexed


# Decide solo el alcance declarado y preserva la precedencia 2 antes de 1 antes de 0.
def decide(records, obligations, expected_count, protocol_issues=()):
    issues = list(protocol_issues)
    if type(expected_count) is not int or expected_count <= 0 or len(records) != expected_count:
        issues.append('Alcance requerido incompleto o desconocido')
    nodes = {}
    aliases = {}
    for record in [*records, *obligations]:
        key = record['id']
        if key in nodes:
            issues.append('Identidad de decisión duplicada: '+key)
        nodes[key] = record
        for alias in (record.get('legacy_id'), record['observation']['observation_id']):
            if alias:
                if alias in aliases:
                    issues.append('Referencia de dependencia ambigua: '+alias)
                aliases[alias] = key
        issues.extend(protocol.validate_observation(record['observation'], record['entry']))
    outcomes = {}
    active = set()

    # Resuelve la causa del bloqueo sin contar una dependencia falsa como aprobada.
    def visit(key):
        key = aliases.get(key, key)
        if key in outcomes:
            return outcomes[key]
        if key not in nodes or key in active:
            return 'unknown'
        active.add(key)
        record = nodes[key]
        observation = record['observation']
        execution, comparison = observation['execution'], observation['comparison']
        state, reason = execution['status'], execution['reason_code']
        result = 'unknown'
        if state == 'completada':
            result = 'false' if comparison['status'] == 'no_coincide' else 'true'
        elif state == 'no_ejecutada' and reason == 'original_branch_not_applicable':
            if not record['entry']['conditions']['enabled'] and observation['obligation'] is None:
                result = 'conditional'
        elif state == 'no_ejecutada' and reason == 'direct_hash_return':
            parent = nodes.get(record.get('parent_id'))
            if parent:
                obs = parent['observation']
                if (parent['entry']['comparison_contract']['operator'] == 'G'
                        and obs['execution']['branch'] == 'direct_hash_return'
                        and obs['execution']['status'] == 'completada'
                        and obs['comparison']['status'] == 'coincide'
                        and obs['comparison']['expected'] == obs['comparison']['observed']):
                    result = 'conditional'
        elif state == 'bloqueada' and reason in ('edge_not_satisfied', 'G1_false', 'G2_false', 'parent_operand_unavailable'):
            causes = [visit(ref) for ref in execution['blocked_by']]
            if causes and all(c == 'false' for c in causes):
                result = 'false'
        active.remove(key)
        outcomes[key] = result
        return result

    for key in sorted(nodes):
        visit(key)
    unknown = sorted(key for key,value in outcomes.items() if value == 'unknown')
    false = sorted(key for key,value in outcomes.items() if value == 'false')
    code = 2 if issues or unknown else 1 if false else 0
    return dict(code=code, scope='independent-H/T+F', protocol_issues=issues,
        incomplete_or_unavailable=unknown, false_or_blocked_by_false=false,
        outcomes=dict(Counter(outcomes.values())),
        approvals_inferred=False, scientific_or_historical_continuity_certified=False)


# Integra por identidad validada, conservando intactas las dos capas de observaciones.
def integrate(reference, historical, functionals):
    catalog = reference.catalog
    issues = protocol.validate_catalog(catalog, expected_counts=(55,609,26))
    if issues:
        raise protocol.ProtocolError(issues)
    entries = catalog['instances']
    selected = [e for e in entries if e['comparison_contract']['operator'] in ht.FUNCTIONAL]
    hi = index_results(historical['results'], entries, 'H/T')
    fi = index_results(functionals['results'], selected, 'F')
    if historical['historical_links'] != catalog['historical_links']:
        raise ValueError('Los 26 vínculos históricos no corresponden al catálogo')
    if Counter(c['category'] for c in historical['audited_context']) != Counter(A=3,C=3,E=28):
        raise ValueError('Clasificaciones auditadas alteradas')
    if historical['audited_context'] != reference._contexts:
        raise ValueError('Pares exactos de la auditoría alterados')
    if functionals['audit_categories'] != dict(A=3,C=3,E=28):
        raise ValueError('Contexto F no corresponde a la auditoría')
    if any(layer.get('historical_checks_resolved') is not False for layer in (historical, functionals)):
        raise ValueError('Una capa pretende resolver identificadores históricos')
    view, policy_records, obligations = [], [], []
    for entry in sorted(entries, key=protocol.instance_id):
        identity = protocol.instance_id(entry)
        original = hi[identity]
        layer = 'F' if identity in fi else 'H/T'
        effective = fi.get(identity, original)
        if identity in fi and original['observation']['execution']['reason_code'] != 'functional_contract_pending_B2.4':
            raise ValueError('La capa F intenta sustituir una comprobación H/T ejecutable')
        references = [dict(layer='H/T', observation_id=original['observation']['observation_id'])]
        if identity in fi:
            references.append(dict(layer='F', observation_id=effective['observation']['observation_id']))
        view.append(dict(instance_id=identity, legacy_instance_id=entry['legacy_instance_id'],
            point_id=entry['point_id'], method_id=entry['method_id'], observations=references,
            effective_layer=layer, effective_observation_id=effective['observation']['observation_id']))
        policy_records.append(dict(id=identity, legacy_id=entry['legacy_instance_id'],
                                   entry=entry, observation=effective['observation']))
        children = original.get('obligations', [])
        expected_names = entry['comparison_contract']['obligations']
        if Counter(o['obligation'] for o in children) != Counter(expected_names):
            raise ValueError('Obligaciones internas ausentes o duplicadas: '+identity)
        for child in children:
            if protocol.validate_observation(child, entry):
                raise ValueError('Obligación interna inválida')
            if (child['execution_origin'] != 'independiente'
                    or child['original_execution']['status'] != 'no_observada'
                    or child['approval_context']['status'] != 'not_established'):
                raise ValueError('Obligación con aprobación o ejecución original no acreditada')
            obligations.append(dict(id=protocol.obligation_id(entry, child['obligation']), parent_id=identity,
                                    entry=entry, observation=child))
    observation_ids = [r['observation']['observation_id'] for r in [*hi.values(), *fi.values()]]
    if len(set(observation_ids)) != len(observation_ids):
        raise ValueError('Observaciones de capas distintas comparten identidad')
    links = []
    for link in catalog['historical_links']:
        related = [r for r in view if r['point_id'] in link['point_ids']]
        links.append(dict(link, instance_ids=[r['instance_id'] for r in related],
            observation_refs=[ref for r in related for ref in r['observations']]))
    observations = [r['observation'] for r in policy_records]
    return dict(protocol_version=protocol.VERSION, scope='independent-H/T+F',
        layers=dict(HT=deepcopy(historical), F=deepcopy(functionals)), instances=view,
        historical_links=links, policy=decide(policy_records, obligations, 609),
        counts=dict(points=55, instances=609, unique_instance_ids=len({r['instance_id'] for r in view}),
            historical_ids=26, observation_layers=630,
            effective_comparison=dict(Counter(o['comparison']['status'] for o in observations)),
            effective_execution=dict(Counter(o['execution']['status'] for o in observations)),
            internal_obligations=len(obligations)),
        separate_evidence=dict(scientific_contracts=dict(status='not_executed_by_this_command',
                sources=['tests/test_tr6_tr8_scientific_contracts.py','tests/test_tr6_tr8_current_baseline.py']),
            mechanism_tests=dict(status='not_executed_by_this_command'),
            original_methods=dict(status='not_executed_by_this_command')),
        historical_checks_resolved=False, historical_continuity_claim=False, B2_5_implemented=True)


# Verifica las versiones documentadas sin escribir en ninguna etapa anterior.
def verify_versions():
    result = {}
    for path, expected in VERSION_PINS.items():
        actual = hashlib.sha256((ROOT/path).read_bytes()).hexdigest()
        if actual != expected:
            raise ValueError('Versión de entrada no corresponde a B2.5: '+path)
        result[path] = actual
    for folder, result_file, source in [
            ('test_separation_2D2C_B2_3_2026-11-04','results_delivery.json','tests/historical_visibility_support.py'),
            ('test_separation_2D2C_B2_4_2026-11-04','results.json','tests/test_historical_functional_complements.py')]:
        archived = json.loads((ROOT/'docs'/folder/result_file).read_text(encoding='utf-8'))
        if result[source] != archived['new_code_sha256'][source]:
            raise ValueError('La fuente no coincide con el registro de su etapa: '+source)
    return result


# Crea un namespace de ejecución distinto sin cambiar identidades de expectativa.
def new_run_id():
    return 'PEI-1:B2.5:'+uuid.uuid4().hex


# Asigna la ejecución fresca a F sin modificar los registros anteriores ni sus operandos.
def namespace_functional(result, reference, run_id):
    copied = deepcopy(result)
    entries = {protocol.instance_id(e):e for e in reference.catalog['instances']}
    for record in copied['results']:
        observation = record['observation']
        native = dict(run_id=observation['run_id'], observation_id=observation['observation_id'])
        observation['run_id'] = run_id
        observation['observation_id'] = protocol.observation_id(entries[record['instance_id']],run_id,observation['attempt'])
        observation['traceability_context']['producer_default_identity'] = native
        issues = protocol.validate_observation(observation,entries[record['instance_id']])
        if issues:
            raise protocol.ProtocolError(issues)
    return copied


# Ejecuta únicamente evidencia H/T y F; S y métodos originales tienen trabajos separados.
def build_report():
    versions = verify_versions()
    run_id = new_run_id()
    reference = ht.load_reference()
    historical = ht.evaluate_catalog(reference.catalog, reference, run_id=run_id+':HT')
    native_functionals = functional.evaluate_functional(reference)
    functionals = namespace_functional(native_functionals,reference,run_id+':F')
    report = integrate(reference, historical, functionals)
    report['input_versions'] = versions
    report['diagnostic_run_id'] = run_id
    report['execution_environment'] = dict(python=sys.version,numpy=functional.np.__version__,root=str(ROOT))
    return report


# Expone 0/1/2 solo en este comando nuevo, sin alterar unittest ni run_tests.py.
def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, help='JSON nuevo; no sobrescribe archivos')
    args = parser.parse_args(argv)
    try:
        report = build_report()
        code = report['policy']['code']
    except Exception as exc:
        code = 2
        report = dict(protocol_version=protocol.VERSION, scope='independent-H/T+F',
            policy=dict(code=2), coverage_known=False, expected_universe=dict(points=55,instances=609,historical_ids=26),
            infrastructure_error=dict(type=type(exc).__name__, message=str(exc), traceback=traceback.format_exc()),
            historical_checks_resolved=False)
    try:
        if args.output:
            with args.output.open('x', encoding='utf-8') as stream:
                json.dump(report, stream, ensure_ascii=True, indent=2, allow_nan=False)
    except OSError as exc:
        print(json.dumps(dict(policy=dict(code=2), output_error=str(exc), diagnostic_policy_code=code)), flush=True)
        return 2
    summary = {key:report['policy'][key] for key in ('code','scope','outcomes') if key in report['policy']}
    print(json.dumps(dict(policy=summary, counts=report.get('counts'), output=str(args.output) if args.output else None)), flush=True)
    return code


# Anclas de las versiones le?das; no sustituyen expectativas cient?ficas.
VERSION_PINS = {'docs/test_separation_2D2C_B2_1_2026-11-04/informe.md': '8385f99e61e1f5ba9a9fe4ef58a7f4071ced1370c3a5ea992e631f8b2d4bf08b', 'docs/test_separation_2D2C_B2_2_2026-11-04/informe.md': '3fe761c88784165a35ca8781a43df4a86f35c4c6f893b37433e92da3e5689dac', 'docs/test_separation_2D2C_B2_3_2026-11-04/informe.md': 'f323c282f750485c9e7a456591d7b393c0d00d14ff23f8097dad7e27f2c722a6', 'docs/test_separation_2D2C_B2_4_2026-11-04/informe.md': '462e22894181f531fc7a1d363e82e81bbf1f4f02f8f9c5bb7a5101a4233a7e63', 'docs/test_separation_2D2B_2026-11-03/informe.md': '430b75f3aefafa708e04e59f5823421f40000227b82559b347f61433514e951a', 'tests/historical_evidence_protocol.py': '53645f6c8f3633cae0bc05940c2d53e0f37aa8c7a2695cb1f85531d7f7405272', 'tests/historical_visibility_support.py': '680e4d908cc5e410f428be0fb84ecba3ef1d98937bb70b8595b608c958a7c0e3', 'tests/test_historical_functional_complements.py': '9d3f8fbdc5e4e6cca096051fda5a0c88711a046f37902e57a415b79cf46f6959'}


if __name__ == '__main__':
    raise SystemExit(main())
