"""B2.4: contratos F independientes; ningún módulo histórico es importado."""
import ast
from collections import Counter
from copy import deepcopy
import hashlib
import importlib
import inspect
import json
from pathlib import Path
import sys
import tempfile
import traceback
import types
import unittest
from unittest.mock import patch

import numpy as np
from numpy.testing import assert_array_equal

import historical_evidence_protocol as protocol
import historical_visibility_support as visibility

ROOT = Path(__file__).resolve().parents[1]
R4_PATH = 'tests/fixtures/utils/python_before/src/hpv/models/tr0/vaccination.py'
R4_HASH = 'd5d68bf2beccf177dd04d2ef17fdd57b875ac87c7db433194e0cc9757e96baf0'
POINT_COUNTS = {'M12.a': 1, 'M12.c': 9, 'M12.d': 9, 'M12.e': 1, 'M14.a': 1}
MODULE_FILES = {'hpv.utils': 'src/hpv/utils/__init__.py',
    'hpv.utils.vaccination': 'src/hpv/utils/vaccination.py',
    'hpv.utils.numerics': 'src/hpv/utils/numerics.py',
    'hpv.models.tr0.vaccination': 'src/hpv/models/tr0/vaccination.py',
    'hpv.parameters.progression': 'src/hpv/parameters/progression.py'}


class EvidenceBlocked(ValueError):
    """Una dependencia no verificada impide evaluar una proposición funcional."""


# Obtiene la huella de bytes, sin cambiar manifiestos o expectativas archivadas.
def sha256(raw):
    return hashlib.sha256(raw).hexdigest()


# Extrae solo la función necesaria, sin imports, decoradores ni código de módulo.
def isolated_function(raw, filename):
    tree = ast.parse(raw, filename=filename)
    candidates = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == 'coverage_to_rate']
    if len(candidates) != 1:
        raise EvidenceBlocked('R4 no contiene exactamente una función coverage_to_rate')
    node = candidates[0]
    allowed = (ast.FunctionDef, ast.arguments, ast.arg, ast.Expr, ast.Constant, ast.Assign,
        ast.Name, ast.Load, ast.Store, ast.Call, ast.Attribute, ast.keyword, ast.If,
        ast.BoolOp, ast.Or, ast.UnaryOp, ast.Not, ast.USub, ast.Compare, ast.Lt, ast.GtE,
        ast.LtE, ast.Eq, ast.Raise, ast.BinOp, ast.Sub, ast.Div, ast.Return)
    numpy_calls = {'asarray', 'all', 'isfinite', 'any', 'log', 'where'}
    names = {'coverage_to_rate', 'coverage', 'target_years', 'float', 'np', 'values', 'rates', 'ValueError'}
    if node.decorator_list:
        raise EvidenceBlocked('La función aislada no admite decoradores')
    for item in ast.walk(node):
        if not isinstance(item, allowed) or (isinstance(item, ast.FunctionDef) and item is not node):
            raise EvidenceBlocked('AST adicional no permitido: '+type(item).__name__)
        if isinstance(item, ast.Name) and item.id not in names:
            raise EvidenceBlocked('Dependencia global no permitida: '+item.id)
        if isinstance(item, ast.Attribute) and not (isinstance(item.value, ast.Name)
                and item.value.id == 'np' and item.attr in numpy_calls):
            raise EvidenceBlocked('Acceso a atributo no permitido')
        if isinstance(item, ast.Assign) and any(not isinstance(t, ast.Name) or t.id not in ('values', 'rates')
                                               for t in item.targets):
            raise EvidenceBlocked('Asignación adicional no permitida')
        if isinstance(item, ast.Call) and isinstance(item.func, ast.Name) and item.func.id != 'ValueError':
            raise EvidenceBlocked('Llamada global adicional no permitida')
    namespace = {'np': np, '__builtins__': {'float': float, 'ValueError': ValueError},
                 '__name__': '_pei1_r4_isolated'}
    code = compile(ast.Module(body=[deepcopy(node)], type_ignores=[]), filename, 'exec', dont_inherit=True)
    exec(code, namespace)
    function = namespace['coverage_to_rate']
    if set(namespace) != {'np', '__builtins__', '__name__', 'coverage_to_rate'}:
        raise EvidenceBlocked('La extracción ejecutó definiciones adicionales')
    return function, node


# Verifica primero los bytes R4 exactos; un archivo alterado nunca se compila.
def load_historical(reference, path=None):
    archived = reference._manifests['tests/fixtures/utils/manifest.json']['python']['src/hpv/models/tr0/vaccination.py']
    if (archived['before_snapshot'], archived['before_sha256']) != (R4_PATH, R4_HASH):
        raise EvidenceBlocked('La expectativa R4 no corresponde a la etapa archivada')
    target = Path(path) if path is not None else ROOT/R4_PATH
    raw = target.read_bytes()
    if sha256(raw) != R4_HASH:
        raise EvidenceBlocked('SHA-256 R4 diferente del esperado: '+str(target))
    before_modules = set(sys.modules)
    function, node = isolated_function(raw, str(target))
    if set(sys.modules) != before_modules:
        raise EvidenceBlocked('La extracción histórica contaminó sys.modules')
    return function, dict(path=str(target), archived_path=R4_PATH, sha256=sha256(raw), bytes=len(raw),
        function='coverage_to_rate', ast_sha256=sha256(ast.dump(node, include_attributes=False).encode('utf-8')),
        compiled_top_level_nodes=1, namespace_registered_in_sys_modules=False,
        module_imported=False, docstring_preserved=ast.get_docstring(node) is not None)


# Verifica rutas reales de módulos ya cargados antes de importar utilidades actuales.
def verify_loaded_sources(root=ROOT):
    source = (Path(root)/'src/hpv').resolve()
    for name, module in list(sys.modules.items()):
        if name != 'hpv' and not name.startswith('hpv.'):
            continue
        origin = getattr(module, '__file__', None)
        if not origin or not Path(origin).resolve().is_relative_to(source):
            raise EvidenceBlocked('Import hpv fuera de src/hpv: '+name)
        spec_origin = getattr(getattr(module, '__spec__', None), 'origin', None)
        if not spec_origin or Path(spec_origin).resolve() != Path(origin).resolve():
            raise EvidenceBlocked('Origen de spec inconsistente: '+name)
        for location in getattr(module, '__path__', ()):
            if not Path(location).resolve().is_relative_to(source):
                raise EvidenceBlocked('Ruta de paquete histórica o externa: '+name)


# Comprueba módulos, funciones y alias de producción sin ejecutar simulaciones.
def load_current():
    verify_loaded_sources()
    source = str(ROOT/'src')
    inserted = source not in sys.path
    if inserted:
        sys.path.insert(0, source)
    try:
        modules = {name: importlib.import_module(name) for name in MODULE_FILES}
    finally:
        if inserted:
            sys.path.remove(source)
    verify_loaded_sources()
    evidence = []
    for name, relative in MODULE_FILES.items():
        module = modules[name]
        if Path(module.__file__).resolve() != (ROOT/relative).resolve():
            raise EvidenceBlocked('Ruta de módulo incorrecta: '+name)
        evidence.append(dict(module=name, path=str(Path(module.__file__).resolve()),
                             sha256=sha256(Path(module.__file__).read_bytes())))
    current = modules['hpv.utils.vaccination'].coverage_to_rate
    rounding = modules['hpv.utils.numerics'].matlab_round
    for function, name in ((current, 'hpv.utils.vaccination'), (rounding, 'hpv.utils.numerics')):
        target = (ROOT/MODULE_FILES[name]).resolve()
        if (not inspect.isfunction(function) or function.__module__ != name
                or Path(inspect.getsourcefile(function)).resolve() != target
                or Path(function.__code__.co_filename).resolve() != target
                or function.__globals__ is not modules[name].__dict__):
            raise EvidenceBlocked('Función actual con procedencia incorrecta: '+name)
    functions = dict(coverage=current, public_coverage=modules['hpv.utils'].coverage_to_rate,
        old_coverage_alias=modules['hpv.models.tr0.vaccination'].coverage_to_rate,
        rounding=modules['hpv.utils'].matlab_round,
        old_rounding_alias=modules['hpv.parameters.progression']._matlab_round)
    for name, function in functions.items():
        if (not inspect.isfunction(function) or not inspect.getsourcefile(function)
                or not Path(inspect.getsourcefile(function)).resolve().is_relative_to((ROOT/'src/hpv').resolve())
                or Path(function.__code__.co_filename).resolve() != Path(inspect.getsourcefile(function)).resolve()):
            raise EvidenceBlocked('Alias actual procedente de una fuente incorrecta: '+name)
    return functions, evidence


# Serializa observaciones; estas representaciones nunca deciden tipos o firmas.
def describe(value):
    if isinstance(value, np.ndarray):
        return dict(kind='ndarray', dtype=value.dtype.str, shape=list(value.shape),
                    values=protocol.typed_value(value.tolist()))
    if isinstance(value, type):
        return dict(kind='type', module=value.__module__, qualname=value.__qualname__,
                    label_only=True)
    if isinstance(value, inspect.Signature):
        return dict(kind='inspect.Signature', presentation=str(value), label_only=True)
    if inspect.isfunction(value):
        return dict(kind='function', module=value.__module__, qualname=value.__qualname__,
                    code_filename=value.__code__.co_filename)
    return protocol.typed_value(value)


# Decide sobre objetos reales con los operadores y opciones originales.
def compare(point, actual, expected):
    case = unittest.TestCase()
    if point in ('M12.a', 'M14.a'):
        case.assertIs(actual, expected)
    elif point == 'M12.c':
        assert_array_equal(actual, expected)
    elif point in ('M12.d', 'M12.e'):
        case.assertEqual(actual, expected)
    else:
        raise ValueError('Punto funcional no autorizado: '+point)


# Mantiene el error independiente sin atribuirlo al método histórico original.
def exception_record(exc):
    return dict(type=type(exc).__name__, message=str(exc), traceback=traceback.format_exc())


# Evalúa una instancia con nuevas llamadas para valores y para tipos, como M12.
def evaluate_one(entry, functions, historical, historical_info, current_info,
                 current_error=None, historical_error=None, run_id='B2.4'):
    point = entry['point_id']
    legacy = entry['compatibility']['record']
    actual = expected = None
    passed = None
    raw_exception = None
    state = 'completada'
    reason = None
    blocked = []
    failure = current_error or (historical_error if point not in ('M12.a', 'M14.a') else None)
    if failure:
        state, reason, blocked = 'bloqueada', 'function_dependency_unverified', [failure['message']]
        raw_exception = failure
    else:
        try:
            if point == 'M12.a':
                actual, expected = functions['old_coverage_alias'], functions['public_coverage']
            elif point == 'M14.a':
                actual, expected = functions['old_rounding_alias'], functions['rounding']
            elif point in ('M12.c', 'M12.d'):
                # No se convierten las entradas: se preservan escalar, lista y lista anidada.
                actual = functions['coverage'](deepcopy(legacy['values']), legacy['duration'])
                expected = historical(deepcopy(legacy['values']), legacy['duration'])
                if point == 'M12.d':
                    actual, expected = type(actual), type(expected)
            elif point == 'M12.e':
                actual, expected = inspect.signature(functions['coverage']), inspect.signature(historical)
            else:
                raise ValueError('Descriptor fuera de B2.4')
            try:
                compare(point, actual, expected)
                passed = True
            except AssertionError as exc:
                passed = False
                raw_exception = exception_record(exc)
        except Exception as exc:
            state, reason = 'error_ejecucion', 'functional_call_or_inspection_failed'
            raw_exception = exception_record(exc)
    observation = dict(protocol_version=protocol.VERSION,
        observation_id=protocol.observation_id(entry, run_id), run_id=run_id,
        instance_id=protocol.instance_id(entry), attempt=0, obligation=None,
        execution_origin='independiente', execution=dict(status=state, reason_code=reason,
            blocked_by=blocked, branch=None, read_attempt=False, sequence=None),
        comparison=dict(status=('coincide' if passed else 'no_coincide') if state == 'completada'
                        else 'no_disponible', boolean=passed,
            expected=describe(expected) if expected is not None else None,
            observed=describe(actual) if actual is not None else None, predicate_kind='assertion'),
        assertion_result=passed, raw_exception=raw_exception,
        original_execution=dict(status='no_observada', evidence_refs=[]),
        source_observations=[dict(current_modules=current_info, historical_function=historical_info,
            historical_function_required=point not in ('M12.a', 'M14.a'))],
        evidence_refs=[visibility.ARCHIVE, 'tests/fixtures/utils/manifest.json', R4_PATH],
        traceability_context=dict(classification_changed=False, historical_continuity_claim=False,
                                 representations_are_not_comparison_operands=True),
        approval_context=dict(status='not_established', decision_ref=None, scope=[]),
        environment=dict(python=sys.version, numpy=np.__version__, evaluator='B2.4'))
    issues = protocol.validate_observation(observation, entry)
    if issues:
        raise protocol.ProtocolError(issues)
    return dict(instance_id=protocol.instance_id(entry), legacy_instance_id=entry['legacy_instance_id'],
        point_id=point, method_id=entry['method_id'], original_anchor=deepcopy(entry['original_anchor']),
        manifest_origin=deepcopy(entry['manifest_origin']), revision_stage=entry['revision_stage'],
        arguments=dict(values=deepcopy(legacy.get('values')), duration=legacy.get('duration')),
        original_failure_links=deepcopy(entry['original_failure_links']), observation=observation,
        operation={'M12.a': 'is', 'M14.a': 'is', 'M12.c': 'numpy.testing.assert_array_equal(defaults)',
                   'M12.d': 'assertEqual(type(current(...)), type(historical(...)))',
                   'M12.e': 'assertEqual(inspect.signature(current), inspect.signature(historical))'}[point])


# Evalúa exactamente las 21 identidades F, sin integrar el diagnóstico H/T ni salidas CLI.
def evaluate_functional(reference=None, historical_path=None):
    reference = reference or visibility.load_reference()
    catalog = reference.catalog
    issues = protocol.validate_catalog(catalog, expected_counts=(55, 609, 26))
    if issues:
        raise protocol.ProtocolError(issues)
    entries = [e for e in catalog['instances'] if e['point_id'] in POINT_COUNTS]
    if Counter(e['point_id'] for e in entries) != Counter(POINT_COUNTS):
        raise EvidenceBlocked('El catálogo no conserva las 21 instancias funcionales')
    functions, current_info, historical, historical_info = {}, [], None, None
    current_error = historical_error = None
    try:
        functions, current_info = load_current()
    except Exception as exc:
        current_error = exception_record(exc)
    try:
        historical, historical_info = load_historical(reference, historical_path)
    except Exception as exc:
        historical_error = exception_record(exc)
    results = [evaluate_one(e, functions, historical, historical_info, current_info,
                           current_error, historical_error) for e in sorted(entries, key=lambda e:e['legacy_instance_id'])]
    return dict(scope='B2.4-independent-F', results=results,
        counts=dict(instances=len(results), by_point=dict(Counter(r['point_id'] for r in results)),
            comparison=dict(Counter(r['observation']['comparison']['status'] for r in results)),
            execution=dict(Counter(r['observation']['execution']['status'] for r in results))),
        historical_source=historical_info, current_sources=current_info,
        audit_categories=dict(Counter(c['category'] for c in reference._contexts)),
        historical_checks_resolved=False, historical_continuity_claim=False,
        historical_modules_imported=False, B2_5_implemented=False)


class FunctionalComplementsTests(unittest.TestCase):
    @classmethod
    # Prepara fuentes verificadas una sola vez, sin ejecutar métodos históricos.
    def setUpClass(cls):
        cls.reference = visibility.load_reference()
        cls.current, cls.current_info = load_current()
        cls.historical, cls.historical_info = load_historical(cls.reference)
        cls.entries = [e for e in cls.reference.catalog['instances'] if e['point_id'] in POINT_COUNTS]

    # Obtiene una identidad archivada sin mutar sus argumentos ni expectativas.
    def entry(self, point):
        return deepcopy(next(e for e in self.entries if e['point_id'] == point))

    # Cierra las 21 instancias y valida cada observación contra su identidad PEI.
    def test_all_21_functional_contracts_match(self):
        result = evaluate_functional(self.reference)
        self.assertEqual(result['counts']['by_point'], POINT_COUNTS)
        self.assertEqual(result['counts']['comparison'], {'coincide': 21})
        self.assertEqual(result['counts']['execution'], {'completada': 21})
        self.assertEqual(result['audit_categories'], dict(A=3, C=3, E=28))
        self.assertFalse(result['historical_checks_resolved'])
        self.assertEqual(len({r['instance_id'] for r in result['results']}), 21)

    # A20: identidad pública verdadera y AST documental distinto siguen separados.
    def test_alias_matches_while_historical_ast_differs(self):
        compare('M12.a', self.current['old_coverage_alias'], self.current['public_coverage'])
        old = ast.parse((ROOT/R4_PATH).read_bytes())
        new = ast.parse((ROOT/'src/hpv/utils/vaccination.py').read_bytes())
        before = next(n for n in old.body if isinstance(n, ast.FunctionDef) and n.name == 'coverage_to_rate')
        after = next(n for n in new.body if isinstance(n, ast.FunctionDef) and n.name == 'coverage_to_rate')
        self.assertNotEqual(ast.dump(before, include_attributes=False), ast.dump(after, include_attributes=False))
        self.assertIsNotNone(ast.get_docstring(before))
        self.assertIsNone(ast.get_docstring(after))

    # A21: nueve resultados y nueve tipos con las tres entradas y duraciones originales.
    def test_exact_nine_arguments_and_return_types(self):
        expected = [(values, duration) for values in (.48, [0,.48,.7,.9], [[0,.2],[.4,.9]]) for duration in (.5,1,2)]
        for point in ('M12.c', 'M12.d'):
            actual = [e['compatibility']['record'] for e in self.entries if e['point_id'] == point]
            self.assertEqual(Counter(protocol.canonical_bytes(protocol.typed_value([e['values'], e['duration']])) for e in actual),
                             Counter(protocol.canonical_bytes(protocol.typed_value(list(pair))) for pair in expected))
            for record in actual:
                with self.subTest(point=point, key=record['key']):
                    first = self.current['coverage'](deepcopy(record['values']), record['duration'])
                    second = type(self).historical(deepcopy(record['values']), record['duration'])
                    compare(point, first if point == 'M12.c' else type(first),
                            second if point == 'M12.c' else type(second))

    # A22: dos tipos distintos con etiquetas iguales no se aceptan como el mismo tipo.
    def test_real_type_objects_not_textual_names(self):
        first, second = type('SameName', (), {}), type('SameName', (), {})
        self.assertEqual(describe(first), describe(second))
        with self.assertRaises(AssertionError):
            compare('M12.d', first, second)

    # A22: firmas con el mismo texto pueden contener valores distintos y deben diferir.
    def test_signature_objects_not_textual_presentation(self):
        # Los objetos de tipo comparten repr, pero siguen siendo valores distintos.
        first = type('SameName', (), {})
        second = type('SameName', (), {})
        left = inspect.Signature([inspect.Parameter('x', inspect.Parameter.POSITIONAL_OR_KEYWORD, annotation=first)])
        right = inspect.Signature([inspect.Parameter('x', inspect.Parameter.POSITIONAL_OR_KEYWORD, annotation=second)])
        self.assertEqual(str(left), str(right))
        with self.assertRaises(AssertionError):
            compare('M12.e', left, right)

    # A23: bytes R4 alterados quedan bloqueados antes de compilar o ejecutar.
    def test_tampered_r4_not_compiled(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory)/'R4.py'
            path.write_bytes((ROOT/R4_PATH).read_bytes()+b'\n# changed\n')
            with patch(__name__+'.isolated_function', side_effect=AssertionError('Must not compile')):
                result = evaluate_functional(self.reference, path)
        self.assertEqual(result['counts']['comparison'], {'coincide': 2, 'no_disponible': 19})
        self.assertEqual(result['counts']['execution'], {'completada': 2, 'bloqueada': 19})

    # A23: fuente ausente mantiene 19 dependencias bloqueadas; los alias son independientes.
    def test_missing_r4_remains_blocked(self):
        with tempfile.TemporaryDirectory() as directory:
            result = evaluate_functional(self.reference, Path(directory)/'missing.py')
        self.assertEqual(result['counts']['comparison'], {'coincide': 2, 'no_disponible': 19})
        self.assertTrue(all(r['observation']['assertion_result'] is None for r in result['results']
                            if r['observation']['execution']['status'] == 'bloqueada'))

    # A23: un módulo hpv ya cargado desde otra fuente se rechaza, sin borrarlo ni reemplazarlo.
    def test_wrong_current_import_origin_blocks(self):
        fake = types.ModuleType('hpv.external_probe')
        fake.__file__ = str(ROOT/'docs/source_snapshot/hpv/external_probe.py')
        with patch.dict(sys.modules, {'hpv.external_probe': fake}):
            result = evaluate_functional(self.reference)
            self.assertIs(sys.modules['hpv.external_probe'], fake)
        self.assertEqual(result['counts']['comparison'], {'no_disponible': 21})
        self.assertEqual(result['counts']['execution'], {'bloqueada': 21})

    # A23: una referencia sin la función requerida no genera una sustitución actual.
    def test_missing_historical_function_detected(self):
        with self.assertRaises(EvidenceBlocked):
            isolated_function(b'raise RuntimeError("module must not execute")\n', 'synthetic_missing.py')

    # Solo se define una función; el resto del módulo sintético jamás se ejecuta.
    def test_isolation_excludes_module_body_and_sys_modules(self):
        raw = (ROOT/R4_PATH).read_bytes()
        before = set(sys.modules)
        function, _ = isolated_function(b'raise RuntimeError("module body")\n'+raw, 'synthetic_isolation.py')
        assert_array_equal(function(.48, 1), self.current['coverage'](.48, 1))
        self.assertEqual(set(sys.modules), before)
        self.assertNotIn('_pei1_r4_isolated', sys.modules)
        self.assertEqual(set(function.__globals__), {'np', '__builtins__', '__name__', 'coverage_to_rate'})

    # Un fallo de llamada histórico se registra como error, no como diferencia aprobada.
    def test_historical_function_runtime_failure_is_recorded(self):
        function, _ = isolated_function(b'def coverage_to_rate(coverage, target_years: float = 1.0):\n raise ValueError("synthetic failure")\n', 'synthetic_failure.py')
        result = evaluate_one(self.entry('M12.c'), self.current, function,
                              {'synthetic': True}, self.current_info)
        observation = result['observation']
        self.assertEqual(observation['execution']['status'], 'error_ejecucion')
        self.assertIsNone(observation['assertion_result'])
        self.assertEqual(observation['raw_exception']['type'], 'ValueError')

    # La detección de una diferencia funcional no se convierte en éxito del contrato.
    def test_functional_difference_is_a_false_contract(self):
        with self.assertRaises(AssertionError):
            compare('M12.c', np.array([1.0]), np.array([2.0]))
        fake = dict(self.current, old_coverage_alias=lambda x: x)
        result = evaluate_one(self.entry('M12.a'), fake, type(self).historical,
                              self.historical_info, self.current_info)
        self.assertIs(result['observation']['assertion_result'], False)
        self.assertEqual(result['observation']['comparison']['status'], 'no_coincide')

    # Verifica la procedencia real y conserva objetos Signature, no cadenas como criterio.
    def test_provenance_signature_and_rounding_alias(self):
        compare('M14.a', self.current['old_rounding_alias'], self.current['rounding'])
        compare('M12.e', inspect.signature(self.current['coverage']), inspect.signature(type(self).historical))
        self.assertEqual(self.historical_info['sha256'], R4_HASH)
        self.assertEqual(self.historical_info['compiled_top_level_nodes'], 1)
        self.assertTrue(self.historical_info['docstring_preserved'])
        verify_loaded_sources()

    # Rechaza dependencias extra y decoradores en extracción aislada sintética.
    def test_extra_historical_code_dependencies_rejected(self):
        for raw in (b'@danger\ndef coverage_to_rate(x):\n return x\n',
                    b'def coverage_to_rate(coverage):\n import os\n return coverage\n'):
            with self.subTest(raw=raw), self.assertRaises(EvidenceBlocked):
                isolated_function(raw, 'synthetic_unsafe.py')


if __name__ == '__main__':
    unittest.main()
