"""Adaptador suplementario M03-B1.2: visibilidad sin cambiar expectativas."""
import ast
from collections import Counter
import hashlib
import importlib
import json
from pathlib import Path
import traceback
import unittest
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[1]
REVISION='tests/fixtures/assertion_revisions/m03_b1_2/revision.v1.json'
METHOD='test_initial_conditions_reorganization.InitialConditionsReorganizationTests.test_all_model_files_unchanged'
FILE='tests/test_initial_conditions_reorganization.py'


# Calcula identidad de bytes sin normalizar codificación ni finales de línea.
def digest(raw):
    return hashlib.sha256(raw).hexdigest()


# Extrae la definición exacta del método por sus límites AST y líneas originales.
def method_bytes(raw):
    tree=ast.parse(raw)
    cls=next(n for n in tree.body if isinstance(n,ast.ClassDef) and n.name=='InitialConditionsReorganizationTests')
    node=next(n for n in cls.body if isinstance(n,ast.FunctionDef) and n.name==METHOD.split('.')[-1])
    return b''.join(raw.splitlines(keepends=True)[node.lineno-1:node.end_lineno]),node


# Aplica únicamente la envoltura subTest autorizada a la igualdad histórica intacta.
def pilot_bytes(original):
    block,_=method_bytes(original)
    line=block.splitlines(keepends=True)[-1]
    if line.strip()!=b'self.assertEqual(hashlib.sha256((ROOT/name).read_bytes()).hexdigest(),digest,name)':
        raise ValueError('Igualdad original M03 distinta')
    newline=b'\r\n' if line.endswith(b'\r\n') else b'\n'
    replacement=b'                with self.subTest(point="M03.a",path=name):'+newline+b'    '+line
    if original.count(block)!=1:
        raise ValueError('Definición M03 ambigua')
    return original.replace(block,block.replace(line,replacement))


# Lee el registro nuevo sin sustituir manifiestos o comparaciones históricas.
def revision(root=ROOT):
    return json.loads((Path(root)/REVISION).read_text(encoding='utf-8'))


# Verifica las 22 expectativas originales y rechaza hashes, rutas o duplicados nuevos.
def validate_instances(instances, root=ROOT):
    record=revision(root)
    recorded=record['instances']
    manifest=json.loads((Path(root)/record['manifest']).read_text(encoding='utf-8'))
    historical={p:h for p,h in manifest['before_python_sha256'].items() if p.startswith('src/hpv/models/')}
    for entry in [*recorded,*instances]:
        if (entry['method']!=METHOD or entry['point']!='M03.a' or entry['manifest']!=record['manifest']
                or entry['stage']!='before' or entry['section']!='before_python_sha256/'+entry['path']
                or historical.get(entry['path'])!=entry['expected_sha256']):
            raise ValueError('Origen de instancia M03.a incorrecto')
        identity=json.dumps([entry.get(k) for k in ('method','point','manifest','section','key','path','stage','expected_sha256')],ensure_ascii=True,sort_keys=True)
        if identity!=entry['id']:
            raise ValueError('Identificador de instancia M03.a alterado')
    expected=Counter((e['path'],e['expected_sha256'],e['point'],e['id']) for e in recorded)
    actual=Counter((e['path'],e['expected_sha256'],e['point'],e['id']) for e in instances)
    if actual!=expected or len(instances)!=22 or len({e['path'] for e in instances})!=22:
        raise ValueError('Conjunto M03.a alterado, duplicado o incompleto')
    return True


# Reconoce solo el archivo piloto exacto y devuelve una vista histórica verificada.
def verified_original_view(root, current, expected_file_sha256):
    root=Path(root)
    record=revision(root)
    if record['file']!=FILE or record['method']!=METHOD or record['version']!='M03-B1.2' or record['point']!='M03.a':
        raise ValueError('Identidad de revisión M03 incorrecta')
    original=(root/record['original_file']).read_bytes()
    if digest(original)!=record['original_file_sha256'] or digest(original)!=expected_file_sha256:
        raise ValueError('Respaldo original M03 no exacto')
    if current!=pilot_bytes(original) or digest(current)!=record['pilot_file_sha256']:
        raise ValueError('Cambio no autorizado en archivo piloto M03')
    old_block,old_node=method_bytes(original)
    new_block,new_node=method_bytes(current)
    if (root/record['original_method']).read_bytes()!=old_block:
        raise ValueError('Respaldo de definición M03 alterado')
    if digest(old_block)!=record['original_method_sha256'] or digest(new_block)!=record['pilot_method_sha256']:
        raise ValueError('Hash de definición M03 distinto')
    if ast.dump(old_node,include_attributes=False)!=record['original_method_ast'] or ast.dump(new_node,include_attributes=False)!=record['pilot_method_ast']:
        raise ValueError('AST M03 distinto')
    manifest_raw=(root/record['manifest']).read_bytes()
    if digest(manifest_raw)!=record['manifest_sha256']:
        raise ValueError('Manifiesto histórico M03 alterado')
    expected={p:h for p,h in json.loads(manifest_raw)['before_python_sha256'].items() if p.startswith('src/hpv/models/')}
    if len(expected)!=22 or {e['path']:e['expected_sha256'] for e in record['instances']}!=expected:
        raise ValueError('Expectativas históricas M03 alteradas')
    validate_instances(record['instances'],root)
    return original


# Acumula resultados reales de cada subprueba, incluidas coincidencias y errores.
class ObservedResult(unittest.TestResult):
    # Inicializa el registro sin cambiar el tratamiento estándar de unittest.
    def __init__(self):
        super().__init__()
        self.observations=[]

    # Conserva el identificador real y la excepción de cada subprueba ejecutada.
    def addSubTest(self, test, subtest, err):
        super().addSubTest(test,subtest,err)
        self.observations.append(dict(id=subtest.id(),params=dict(subtest.params),
            status='coincide' if err is None else 'no_coincide' if issubclass(err[0],test.failureException) else 'error',
            exception_type=None if err is None else err[0].__name__,
            message=None if err is None else str(err[1]),
            traceback=None if err is None else ''.join(traceback.format_exception(*err))))


# Ejecuta el método piloto real sobre la raíz indicada y observa sus operandos reales.
def execute_pilot(root=ROOT):
    module=importlib.import_module('test_initial_conditions_reorganization')
    case=module.InitialConditionsReorganizationTests(METHOD.split('.')[-1])
    original_equal=case.assertEqual
    calls=[]
    # Registra los argumentos sin reemplazar la comparación ni su resultado.
    def observe_equal(first, second, msg=None):
        calls.append(dict(actual=first,expected=second,path=msg))
        return original_equal(first,second,msg)
    result=ObservedResult()
    with patch.object(module,'ROOT',Path(root)),patch.object(module,'FIXTURE',Path(root)/'tests/fixtures/initial_conditions_reorganization'),patch.object(case,'assertEqual',observe_equal):
        case.run(result)
    return dict(method=METHOD,point='M03.a',version='M03-B1.2',tests=result.testsRun,
        subtests=result.observations,assertion_calls=calls,failures=len(result.failures),errors=len(result.errors),
        skips=len(result.skipped),successful=result.wasSuccessful())


# Relaciona ejecución real, subprueba y descriptor original sin sustituir resultados.
def compare_execution(execution, instances):
    expected={e['path']:e for e in instances}
    paths=[r['params'].get('path') for r in execution['subtests']]
    problems=[]
    if Counter(paths)!=Counter(expected.keys()) or len(paths)!=22:
        problems.append('Las 22 subpruebas no se ejecutaron exactamente una vez')
    calls={r['path']:r for r in execution['assertion_calls']}
    if len(calls)!=len(execution['assertion_calls']):
        problems.append('Comparación duplicada')
    rows=[]
    for observed in execution['subtests']:
        path=observed['params'].get('path')
        entry=expected.get(path)
        call=calls.get(path)
        if observed['params'].get('point')!='M03.a' or entry is None:
            problems.append('Subprueba sin correspondencia M03.a: '+str(path))
        if call is None or entry is None or call['expected']!=entry['expected_sha256']:
            problems.append('Operando histórico no conservado o no ejecutado: '+str(path))
        rows.append(dict(path=path,point='M03.a',instance_id=None if entry is None else entry['id'],
            historical_method=METHOD,subtest_id=observed['id'],status=observed['status'],
            expected_sha256=None if call is None else call['expected'],actual_sha256=None if call is None else call['actual']))
    return dict(problems=problems,rows=rows,historical_checks_resolved=False)
