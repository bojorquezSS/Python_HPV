"""PEI-1 B2.3: evidencia H/T independiente; no ejecuta históricos ni modelos.

La referencia se valida antes de leer objetivos. Sus anclas son metadatos de
entrada, no nuevos esperados científicos ni autorizaciones de revisiones.
"""
import ast
from collections import Counter
from copy import deepcopy
import hashlib
import io
import json
from pathlib import Path
import tokenize
import unittest

import historical_evidence_protocol as protocol

ROOT = Path(__file__).resolve().parents[1]
ARCHIVE = 'docs/test_separation_2D2C_B1_1_2026-11-04/mapping_diagnostics.json'
COMPARISON = 'docs/test_separation_2D1_2026-11-03/comparison.json'
LEDGER = 'tests/fixtures/initial_conditions_reorganization/source_lineage.json'
AUDIT = 'docs/integrity_audit_2026-11-03/informe.md'
CATALOG_SHA256 = '450ab407c82f25d80413aeafe946ad73ca7272cca344daa7a8981e07cafac4ed'
FUNCTIONAL = frozenset(('alias', 'function_values', 'return_type', 'signature'))
SPECIAL_W = ('9fbf82174343751089e2e53b5fab78d06ff39f02e4dc3f7f24f4e3dbc8e86209',
             '4e3ae6b00e1a9f43212e5b6a82299ffb32eccd9580dd84bb9e52e3b03d10c613')


# Calcula identidad de bytes sin interpretar el contenido del archivo.
def digest(raw):
    return hashlib.sha256(raw).hexdigest()


class Reference:
    """Referencia explícita, copiada al construir y al consultar; no autovalidación."""

    # Comprueba estructura antes de conservar una referencia independiente.
    def __init__(self, catalog, manifests, contexts=None, pins=None):
        problems = protocol.validate_catalog(catalog)
        if problems:
            raise protocol.ProtocolError(problems)
        self._catalog = deepcopy(catalog)
        self._manifests = deepcopy(manifests)
        self._contexts = deepcopy(contexts or [])
        self.pins = deepcopy(pins or {})

    @property
    # Impide que modificar el candidato cambie también la referencia de contraste.
    def catalog(self):
        return deepcopy(self._catalog)


# Carga exclusivamente las anclas verificadas; todavía no lee fuentes objetivo.
def load_reference(root=ROOT):
    root = Path(root)
    loaded = {}
    for path, expected in REFERENCE_PINS.items():
        raw = (root/path).read_bytes()
        if digest(raw) != expected:
            raise ValueError('Ancla de referencia alterada: '+path)
        loaded[path] = raw
    legacy = protocol.loads_document(loaded[ARCHIVE])['catalog']
    catalog = protocol.from_b11(legacy, protocol.loads_document(loaded[COMPARISON]))
    if digest(protocol.canonical_bytes(catalog)) != CATALOG_SHA256:
        raise ValueError('Catálogo B1.1 distinto de la referencia PEI-1 B2.2')
    manifests = {path: protocol.loads_document(raw) for path, raw in loaded.items()
                 if path.startswith('tests/fixtures/') and path.endswith('.json')}
    # La tabla auditada identifica pares exactos; no se infieren categorías nuevas.
    import re
    contexts = []
    for line in loaded[AUDIT].decode('utf-8-sig').splitlines():
        match = re.match(r'\| `?(src/hpv/[^`|]+)`? \| `([a-f0-9]{64})` \| `([a-f0-9]{64})`.*\*\*([ACE])\*\*', line)
        if match:
            path, before, after, category = match.groups()
            contexts.append(dict(path=path, before=before, after=after, category=category,
                                 evidence_ref=AUDIT, approval='not_established'))
    central = manifests[LEDGER]['new_python']['src/hpv/parameters/initial_conditions.py']
    contexts.append(dict(path='src/hpv/parameters/initial_conditions.py', before=central,
        after='bb3e4b87d1ce5533dc2a45963ba6ba32d4358fd12e46eea9cebf518b16ad20da',
        category='E', evidence_ref=AUDIT+'#41', approval='not_established'))
    if Counter(c['category'] for c in contexts) != Counter(A=3, C=3, E=28):
        raise ValueError('La tabla contextual no conserva los 34 pares auditados')
    return Reference(catalog, manifests, contexts, REFERENCE_PINS)


class Reader:
    """Lectura por evaluación; caché solo de bytes y trazas de procedencia."""

    # Inicializa una ejecución independiente, sin importar módulos del proyecto.
    def __init__(self, root):
        self.root = Path(root)
        self.cache = {}
        self.events = []

    # Registra existencia sin transformar una ausencia en omisión aceptada.
    def exists(self, path):
        value = (self.root/path).is_file()
        self.events.append(dict(path=path, operation='is_file', observed=value))
        return value

    # Conserva bytes y errores observados durante esta evaluación de solo lectura.
    def read(self, path):
        try:
            if path not in self.cache:
                self.cache[path] = (self.root/path).read_bytes()
            raw = self.cache[path]
            self.events.append(dict(path=path, operation='read_bytes', bytes=len(raw),
                                    sha256=digest(raw), resolved=str((self.root/path).resolve())))
            return raw
        except OSError as exc:
            self.events.append(dict(path=path, operation='read_bytes', error=type(exc).__name__, message=str(exc)))
            raise

    # Rechaza JSON ambiguo o mal formado mediante el decodificador PEI-1.
    def document(self, path):
        return protocol.loads_document(self.read(path))


# Resuelve claves léxicas conservando rutas con barras dentro de una clave JSON.
def section_value(document, segments):
    value = document
    for part in segments:
        value = value[part]
    return value


class Evaluator:
    """Estado local de una visita; ninguna lectura ejecuta Python histórico."""

    # Solo se construye después de validar identidad y multiplicidad completas.
    def __init__(self, candidate, reference, root, run_id):
        problems = protocol.validate_catalog(candidate, reference.catalog)
        if problems:
            raise protocol.ProtocolError(problems)
        self.reference = reference
        self.reader = Reader(root)
        self.run_id = run_id
        self.entries = {e['legacy_instance_id']: deepcopy(e) for e in candidate['instances']}
        self.results = {}

    # Produce una observación validable, sin atribuir ejecución al método original.
    def observation(self, entry, expected=None, observed=None, status='completada',
                    reason=None, blocked=(), branch=None, obligation=None, kind='assertion',
                    boolean=None, comparison=None, exception=None):
        if status == 'completada':
            if boolean is None and kind != 'helper_call':
                boolean = observed == expected
            comparison = comparison or ('coincide' if boolean else 'no_coincide')
        else:
            boolean = None
            comparison = comparison or 'no_evaluada'
        context = [c for c in self.reference._contexts
                   if c['path'] == entry['declared_path'] and
                   c['before'] == entry['compatibility']['record']['expected']]
        context = [dict(c, classification_scope='audited_pair_only',
                        historical_version_state='not_recovered_in_audit' if c['category'] == 'E' else 'recovered_exact_in_audit',
                        current_endpoint_matches_audit=(observed == c['after'])
                        if entry['comparison_contract']['operator'] in ('sha256', 'G', 'W') and isinstance(observed, str)
                        else None) for c in context]
        result = dict(protocol_version=protocol.VERSION,
            observation_id=protocol.observation_id(entry, self.run_id, obligation=obligation),
            run_id=self.run_id, instance_id=protocol.instance_id(entry), attempt=0, obligation=obligation,
            execution_origin='independiente', execution=dict(status=status, reason_code=reason,
                blocked_by=list(blocked), branch=branch, read_attempt=False, sequence=None),
            comparison=dict(status=comparison, boolean=boolean, expected=expected,
                observed=observed, predicate_kind=kind),
            assertion_result=boolean if kind == 'assertion' else None, raw_exception=exception,
            original_execution=dict(status='no_observada', evidence_refs=[]),
            source_observations=[], evidence_refs=[ARCHIVE, entry['manifest_origin']['path']],
            traceability_context=dict(audited_pairs=deepcopy(context), reclassified=False,
                historical_continuity_claim=False),
            approval_context=dict(status='not_established', decision_ref=None, scope=[]),
            environment=dict(evaluator='B2.3', models_executed=False, historical_modules_executed=False))
        return result

    # Construye una comparación independiente con la operación unittest original.
    def assertion(self, entry, observed, expected, operation='equal', obligation=None, message=None):
        case = unittest.TestCase()
        error = None
        if message is None and obligation is None:
            expression = ast.parse(entry['original_anchor']['expression'], mode='eval').body
            if isinstance(expression, ast.Call) and len(expression.args) >= 3:
                argument = expression.args[2]
                if isinstance(argument, ast.Name) and argument.id == 'name':
                    message = entry['case_key']
                elif isinstance(argument, ast.Name) and argument.id == 'path':
                    message = str(self.reader.root/entry['declared_path'])
        try:
            if operation == 'is_not_none':
                case.assertIsNotNone(observed, message)
            elif operation == 'in':
                case.assertIn(observed, expected, message)
            elif operation == 'false':
                case.assertFalse(observed, message)
            elif operation == 'true':
                case.assertTrue(observed, message)
            else:
                case.assertEqual(observed, expected, message)
            passed = True
        except AssertionError as exc:
            passed = False
            error = dict(type='AssertionError', message=str(exc), traceback='')
        return self.observation(entry, expected, observed, boolean=passed,
                                obligation=obligation, exception=error)

    # Verifica el vínculo de un operando esperado sin adoptar datos sustituidos.
    def bound(self, path, segments):
        trusted = section_value(self.reference._manifests[path], segments)
        observed = section_value(self.reader.document(path), segments)
        if observed != trusted:
            raise BindingError(path, segments, trusted, observed)
        return trusted

    # Lee el lado izquierdo de REN/CENTRAL/U desde sus manifiestos actuales.
    def edge(self, entry, legacy):
        stage = legacy['stage']
        path = legacy['manifest']
        key = legacy['key']
        if stage in ('pre_rename', 'rename'):
            field = 'previous_sha256' if stage == 'pre_rename' else 'current_sha256'
            actual = section_value(self.reader.document(path), ['authorized_module_changes', key, field])
            if stage == 'pre_rename':
                expected = self.bound(path, ['unchanged_modules', key])
            else:
                expected = self.bound(legacy['related_manifest'], ['modules', key, 'after_sha256'])
        else:
            # El digest previo viene de la arista anterior; si falla, visit bloquea.
            dependencies = legacy['dependencies']
            if dependencies:
                previous = self.entries[dependencies[-1]]['compatibility']['record']
                related = previous.get('related_manifest')
                if previous['stage'] == 'rename':
                    actual = self.bound(related, ['modules', key, 'after_sha256'])
                else:
                    actual = self.bound(related, [key, 'after'])
            else:
                actual = section_value(self.reader.document(path), entry['section_segments'])
            segments = [key, 'before'] if stage == 'pre_central' else ['python', legacy['path'], 'before_sha256']
            expected = self.bound(legacy['related_manifest'], segments)
        if expected != legacy['expected']:
            raise BindingError(path, entry['section_segments'], legacy['expected'], expected)
        return self.assertion(entry, actual, expected)

    # Evalúa las obligaciones G sin inventar aprobaciones en ramas no alcanzadas.
    def helper_g(self, entry, actual, legacy):
        children = []
        if actual == legacy['expected']:
            parent = self.observation(entry, legacy['expected'], actual, kind='helper_call',
                branch='direct_hash_return', comparison='coincide')
            for name in ('G1', 'G2', 'G3'):
                children.append(self.observation(entry, status='no_ejecutada', reason='direct_hash_return', obligation=name))
            return parent, children
        record = self.reader.document(LEDGER)['python'].get(legacy['path'])
        children.append(self.assertion(entry, record, 'record is not None', 'is_not_none', 'G1',
                                       'Unrecorded source revision: '+legacy['path']))
        if record is None:
            for name in ('G2', 'G3'):
                children.append(self.observation(entry, status='bloqueada', reason='G1_false',
                    blocked=[protocol.obligation_id(entry, 'G1')], obligation=name))
        else:
            history = self.bound(LEDGER, ['python', legacy['path'], 'historical_sha256'])
            children.append(self.assertion(entry, legacy['expected'], history, 'in', 'G2',
                                           'Unknown historical hash: '+legacy['path']))
            if not children[-1]['assertion_result']:
                children.append(self.observation(entry, status='bloqueada', reason='G2_false',
                    blocked=[protocol.obligation_id(entry, 'G2')], obligation='G3'))
            else:
                endpoint = self.bound(LEDGER, ['python', legacy['path'], 'after_sha256'])
                children.append(self.assertion(entry, actual, endpoint, obligation='G3',
                    message='Source changed after recorded relocation: '+legacy['path']))
        passed = all(c['comparison']['status'] == 'coincide' for c in children)
        parent = self.observation(entry, legacy['expected'], actual, kind='helper_call',
            branch='ledger', comparison='coincide' if passed else 'no_coincide')
        return parent, children

    # Evalúa H/T preservando docstrings y comentarios de las operaciones originales.
    def evaluate(self, entry):
        if self.entries.get(entry['legacy_instance_id']) != entry:
            raise ValueError('Descriptor no validado o modificado después de validar')
        legacy = entry['compatibility']['record']
        op = legacy['operation']
        if not legacy['enabled']:
            return self.observation(entry, status='no_ejecutada', reason='original_branch_not_applicable'), []
        if op in FUNCTIONAL:
            return self.observation(entry, status='no_ejecutada', reason='functional_contract_pending_B2.4'), []
        if op not in ('equal', 'comments', 'function_ast'):
            # El argumento y la ruta provienen del registro histórico fijado.
            # Detectar un registro reemplazado no autoriza usar su nuevo esperado.
            segments = entry['section_segments']
            container = segments[:-1] if segments[-1] in ('sha256', 'bytes', 'source', 'after_sha256', 'before_sha256') else segments
            self.bound(legacy['manifest'], container)
        guards = legacy['guard_paths']
        missing = [path for path in guards if not self.reader.exists(path)]
        if missing:
            return self.observation(entry, status='bloqueada', reason='collective_matlab_guard_false',
                blocked=missing, comparison='no_disponible', observed=dict(missing=missing,
                target_available=self.reader.exists(legacy['path']),
                original_guard_effect=entry['conditions']['guard_effect'])), []
        if op == 'equal':
            return self.edge(entry, legacy), []
        if op == 'comments':
            counters = []
            for paths in (legacy['paths_before'], legacy['paths_current']):
                counter = Counter()
                for path in paths:
                    raw = self.reader.read(path)
                    if path in legacy['paths_before']:
                        name = Path(path).name.replace('parameters_', '').replace('.py.txt', '.py')
                        before = self.reference._manifests[legacy['manifest']]['before_python_sha256']['src/hpv/parameters/'+name]
                        if digest(raw) != before:
                            raise BindingError(path, [], before, digest(raw))
                    text = raw.decode('utf-8').replace('\r\n', '\n').replace('\r', '\n')
                    counter.update(t.string for t in tokenize.generate_tokens(io.StringIO(text).readline)
                                   if t.type == tokenize.COMMENT)
                counters.append(counter)
            return self.assertion(entry, dict(counters[0]-counters[1]), {}, 'false'), []
        if op == 'function_ast':
            before = self.reader.read(legacy['before'])
            record = section_value(self.reference._manifests[legacy['manifest']], entry['section_segments'])
            if digest(before) != record['before_sha256']:
                raise BindingError(legacy['before'], [], record['before_sha256'], digest(before))
            old = next(n for n in ast.walk(ast.parse(before)) if isinstance(n, ast.FunctionDef)
                       and n.name == legacy['before_function'])
            current = next(n for n in ast.walk(ast.parse(self.reader.read(legacy['path'])))
                           if isinstance(n, ast.FunctionDef) and n.name == legacy['function'])
            if legacy['point'] == 'M14.b':
                old.name = 'matlab_round'
            return self.assertion(entry, ast.dump(old, include_attributes=False),
                                  ast.dump(current, include_attributes=False)), []
        if op == 'exists':
            return self.assertion(entry, self.reader.exists(legacy['path']), True, 'true'), []
        raw = self.reader.read(legacy['path'])
        actual = len(raw) if op == 'size' else digest(raw)
        if op == 'G':
            return self.helper_g(entry, actual, legacy)
        if op == 'W':
            if (legacy['expected'], actual) == SPECIAL_W:
                parent = self.observation(entry, legacy['expected'], actual, status='no_ejecutada',
                    reason='exact_original_skip_pair', kind='helper_call', branch='exact_W_exception')
                return parent, [self.observation(entry, status='no_ejecutada',
                    reason='exact_original_skip_pair', obligation='W1')]
            child = self.assertion(entry, actual, legacy['expected'], obligation='W1')
            parent = self.observation(entry, legacy['expected'], actual, kind='helper_call', branch='W1',
                comparison=child['comparison']['status'])
            return parent, [child]
        return self.assertion(entry, actual, legacy['expected']), []

    # Resuelve dependencias en orden determinista y conserva fallos simultáneos.
    def visit(self, key):
        if key in self.results:
            return self.results[key]
        entry = self.entries[key]
        start = len(self.reader.events)
        children = []
        try:
            blocked = [d['reference'] for d in entry['dependencies']
                       if self.visit(d['reference'])['observation']['comparison']['status'] != 'coincide']
            if blocked and entry['conditions']['enabled']:
                observation = self.observation(entry, status='bloqueada', reason='edge_not_satisfied', blocked=blocked)
            else:
                observation, children = self.evaluate(entry)
        except BindingError as exc:
            observation = self.observation(entry, status='bloqueada', reason='operand_binding_changed',
                blocked=[exc.path], comparison='no_disponible', observed=exc.details)
        except FileNotFoundError as exc:
            observation = self.observation(entry, status='bloqueada', reason='source_missing',
                blocked=[str(exc.filename)], comparison='no_disponible')
        except (OSError, ValueError, KeyError, TypeError, SyntaxError, StopIteration, tokenize.TokenError) as exc:
            observation = self.observation(entry, status='error_infraestructura', reason='input_read_or_schema_error',
                comparison='no_disponible', exception=dict(type=type(exc).__name__, message=str(exc), traceback=''))
        events = deepcopy(self.reader.events[start:])
        if not children and entry['comparison_contract']['obligations']:
            for name in entry['comparison_contract']['obligations']:
                children.append(self.observation(entry, status='bloqueada',
                    reason='parent_operand_unavailable', blocked=[protocol.instance_id(entry)], obligation=name))
        for item in [observation, *children]:
            item['source_observations'] = events
            item['execution']['read_attempt'] = bool(events) and (item is observation or item['execution']['status'] == 'completada')
            problems = protocol.validate_observation(item, entry)
            if problems:
                raise protocol.ProtocolError(problems)
        result = dict(instance_id=protocol.instance_id(entry), legacy_instance_id=key,
            point_id=entry['point_id'], method_id=entry['method_id'],
            manifest_origin=deepcopy(entry['manifest_origin']), section_segments=deepcopy(entry['section_segments']),
            declared_path=entry['declared_path'], revision_stage=entry['revision_stage'],
            expected_contract=deepcopy(entry['expected']),
            operand_origins=deepcopy(entry['operand_origins']), dependencies=deepcopy(entry['dependencies']),
            original_failure_links=deepcopy(entry['original_failure_links']), observation=observation,
            obligations=children, limitations=['Independent H/T observation; original execution not observed',
                'No scientific approval or historical resolution inferred'])
        self.results[key] = result
        return result


class BindingError(ValueError):
    """El dato observado no puede reemplazar un operando histórico anclado."""

    # Conserva ambos valores y el origen de un vínculo alterado.
    def __init__(self, path, segments, expected, observed):
        self.path = path
        self.details = dict(path=path, segments=segments, expected=expected, observed=observed)
        super().__init__('Operando histórico alterado: '+path)


# Valida el universo completo antes de construir índices o leer archivos objetivo.
def evaluate_catalog(candidate, reference, root=ROOT, run_id='B2.3'):
    problems = protocol.validate_catalog(candidate, reference.catalog)
    if problems:
        raise protocol.ProtocolError(problems)
    evaluator = Evaluator(candidate, reference, root, run_id)
    results = [evaluator.visit(key) for key in sorted(evaluator.entries)]
    observations = [r['observation'] for r in results]
    obligations = [o for r in results for o in r['obligations']]
    return dict(protocol_version=protocol.VERSION, scope='B2.3-independent-H/T',
        catalog_complete=True, global_execution_complete=False, results=results,
        counts=dict(instances=len(results), points=len(candidate['points']),
            historical_ids=len(candidate['historical_links']),
            comparison=dict(Counter(o['comparison']['status'] for o in observations)),
            execution=dict(Counter(o['execution']['status'] for o in observations)),
            reasons=dict(Counter(o['execution']['reason_code'] for o in observations
                                if o['execution']['reason_code'])),
            obligations=dict(Counter(o['execution']['status']+':'+o['comparison']['status'] for o in obligations))),
        historical_links=deepcopy(candidate['historical_links']),
        audited_context=deepcopy(reference._contexts),
        historical_checks_resolved=False, historical_continuity_claim=False,
        functional_pending_B2_4=True, output_policy_B2_5_implemented=False)


# Anclas de lectura B2.3: no sustituyen expectativas hist?ricas.
REFERENCE_PINS = {'docs/integrity_audit_2026-11-03/informe.md': 'be1627afcd727211c25a9cd1913d463dd08d917d11be69c2e38d8145602b07a0', 'docs/test_separation_2D1_2026-11-03/comparison.json': 'e0147067d771c957836ee00bd29f98895c0908841d179aecb15412423569ac4d', 'docs/test_separation_2D2C_B1_1_2026-11-04/mapping_diagnostics.json': '763cd8b8576a458d0bfe336c6139dbf6daf37a6c0982b24ead5247712f06d7e5', 'tests/fixtures/centralized/module_changes.json': 'f85f707d529034f06e14b940972d52a6c610c9fcdba9eb9dce51edb7c1d9e8c0', 'tests/fixtures/demography/manifest.json': 'cd5d09935df133d26675a1b9773e6bffb09a1bf5ef983deae6ac9f55cd02e4fb', 'tests/fixtures/incidence_rename/manifest.json': '7fcfc7ccdc85c2a727908116167b4255446fed5b9cc9a09a8f3d40abcc442b35', 'tests/fixtures/initial_conditions_reorganization/manifest.json': 'd86ad151c5275e668c7dbc3a3678ec0bf50928cad5ced3eec6c7736af03b8dce', 'tests/fixtures/initial_conditions_reorganization/source_lineage.json': '9bd25ec9cd63f55dff7b560403fcd7a5e2c9ab11f81bd46557258839ce6bfe2a', 'tests/fixtures/projections/manifest.json': 'a026b2a714927f743802d9e238a882395d51c741a99d8ed615b0eefe2a6de487', 'tests/fixtures/tr0/manifest.json': 'c735e357d86e6d0355c84ce15cc1fa646ec77a8f704120f59d08bc19082c770f', 'tests/fixtures/tr0_diagnostics/manifest.json': '45c3c0097b24dfaf3e3f0a36de98df18cf8e392758cfe40f044f5527b39036b5', 'tests/fixtures/tr0_main/manifest.json': '726fe027029ad762a46c829cd3c602a8746bdfe81486ba70e6844ef27f25117b', 'tests/fixtures/tr0_plotting/manifest.json': 'b04595b8a184b78bccaaba7441dcf304dd9a5988b00caad12781caf59578abc7', 'tests/fixtures/tr6/manifest.json': '736acc9de8a4afaf51aa020ff59a73c708ff4c19b4b7736c9c9d54ba2b307f50', 'tests/fixtures/tr8/manifest.json': '59a4fe30ea7cb1ec92b48db75238a0ed56f0c581bf5934b2785bad31af4ee658', 'tests/fixtures/utils/manifest.json': '5415ab295e862d0645d450e5584bb7ebc0819183561ec78d25bf37a66e078d0e', 'tests/fixtures/waning/manifest.json': 'fd61f59fb34689f668a72eb9c500d8276bef4661fa2ab939e9cd00f570158936', 'tests/fixtures/waning_month61/audit_before.json': 'c90be24d65f789fde86104a02aa4ff395526c10341232a41b4c5fec2bf1047d0', 'tests/fixtures/waning_scientific_20261028/audit_before.json': 'f796fafaf43660bc8830f6c21b0aea33f436d176e5b4c25f6e8f95895427cae9', 'tests/fixtures/waning_scientific_20261028/manifest.json': '39995f838cc3cff3ec2ac4c43dc124d570a833d2b8b573f3565042c58d25c7d9'}
