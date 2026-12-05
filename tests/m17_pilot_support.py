"""Revisión cerrada M17-B1.3; preserva M03 y todas las expectativas antiguas."""
import ast
from collections import Counter
import importlib
import json
from pathlib import Path
from unittest.mock import patch

from m03_pilot_support import digest, ObservedResult

ROOT=Path(__file__).resolve().parents[1]
REVISION='tests/fixtures/assertion_revisions/m17_b1_3/revision.v1.json'
METHOD='test_waning_recalculation.WaningRecalculationTests.test_other_production_modules_are_unchanged'
FILE='tests/test_waning_recalculation.py'
EXCEPTIONS=frozenset(('src/hpv/parameters/waning.py','src/hpv/data/inputs.py',
    'src/hpv/data/recalculate.py','src/hpv/data/provenance.py','src/hpv/visualization/antibodies.py',
    'src/hpv/models/tr6/parameters.py','src/hpv/models/tr8/parameters.py'))


# Lee solo el registro suplementario M17, nunca reescribe el registro M03.
def revision(root=ROOT):
    return json.loads((Path(root)/REVISION).read_text(encoding='utf-8'))


# Obtiene la definición y sus límites conservando los bytes del archivo original.
def method_bytes(raw):
    tree=ast.parse(raw)
    cls=next(n for n in tree.body if isinstance(n,ast.ClassDef) and n.name=='WaningRecalculationTests')
    node=next(n for n in cls.body if isinstance(n,ast.FunctionDef) and n.name==METHOD.split('.')[-1])
    return b''.join(raw.splitlines(keepends=True)[node.lineno-1:node.end_lineno]),node


# Rechaza cualquier conjunto de excepciones distinto del literal original.
def exceptions(raw):
    _,node=method_bytes(raw)
    value=next(n.value for n in node.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='allowed' for t in n.targets))
    result=ast.literal_eval(value)
    if result!=EXCEPTIONS:
        raise ValueError('Las siete excepciones M17 fueron modificadas')
    return result


# Añade exclusivamente la envoltura subTest alrededor de la misma igualdad.
def pilot_bytes(original):
    exceptions(original)
    block,_=method_bytes(original)
    line=block.splitlines(keepends=True)[-1]
    if line.strip()!=b'self.assertEqual(hashlib.sha256((ROOT/name).read_bytes()).hexdigest(),digest,name)' or original.count(block)!=1:
        raise ValueError('Definición original M17 distinta o ambigua')
    newline=b'\r\n' if line.endswith(b'\r\n') else b'\n'
    replacement=b'                with self.subTest(point="M17.a",path=name):'+newline+b'    '+line
    return original.replace(block,block.replace(line,replacement))


# Deriva las 38 instancias del manifiesto histórico y verifica todos sus identificadores.
def validate_instances(instances,root=ROOT):
    record=revision(root)
    raw=(Path(root)/record['manifest']).read_bytes()
    if digest(raw)!=record['manifest_sha256'] or set(record['exceptions'])!=EXCEPTIONS:
        raise ValueError('Manifiesto o excepciones M17 alterados')
    before=json.loads(raw)['before_python_sha256']
    if len(before)!=45 or not EXCEPTIONS<=before.keys():
        raise ValueError('Dominio previo M17 distinto de 45 entradas')
    historical={p:h for p,h in before.items() if p not in EXCEPTIONS}
    recorded=record['instances']
    for entry in [*recorded,*instances]:
        if (entry['method']!=METHOD or entry['point']!='M17.a' or entry['manifest']!=record['manifest']
                or entry['stage']!='before' or entry['section']!='before_python_sha256/'+entry['path']
                or historical.get(entry['path'])!=entry['expected_sha256']):
            raise ValueError('Origen M17.a alterado')
        identity=json.dumps([entry.get(k) for k in ('method','point','manifest','section','key','path','stage','expected_sha256')],ensure_ascii=True,sort_keys=True)
        if identity!=entry['id']:
            raise ValueError('Identificador M17.a alterado')
    expected=Counter((e['path'],e['expected_sha256'],e['point'],e['id']) for e in recorded)
    actual=Counter((e['path'],e['expected_sha256'],e['point'],e['id']) for e in instances)
    if len(recorded)!=38 or len(instances)!=38 or len({e['path'] for e in instances})!=38 or actual!=expected:
        raise ValueError('Dominio M17 duplicado o incompleto')
    if {e['path']:e['expected_sha256'] for e in recorded}!=historical:
        raise ValueError('Las 38 expectativas no corresponden al manifiesto histórico')
    return True


# Reconoce el piloto por transformación exacta, sin relajar otros métodos del archivo.
def verified_original_view(root,current,expected_file_sha256):
    root=Path(root)
    record=revision(root)
    if record['file']!=FILE or record['method']!=METHOD or record['point']!='M17.a' or record['version']!='M17-B1.3':
        raise ValueError('Identidad de revisión M17 incorrecta')
    original=(root/record['original_file']).read_bytes()
    if digest(original)!=record['original_file_sha256'] or digest(original)!=expected_file_sha256:
        raise ValueError('Respaldo M17 no exacto')
    if current!=pilot_bytes(original) or digest(current)!=record['pilot_file_sha256']:
        raise ValueError('Edición no autorizada del archivo piloto M17')
    for prefix,raw in [('original',original),('pilot',current)]:
        block,node=method_bytes(raw)
        signature=ast.dump(node,include_attributes=False)
        if digest(block)!=record[prefix+'_method_sha256'] or signature!=record[prefix+'_method_ast'] or digest(signature.encode())!=record[prefix+'_ast_sha256']:
            raise ValueError('Definición o AST M17 alterado')
    if (root/record['original_method']).read_bytes()!=method_bytes(original)[0]:
        raise ValueError('Copia independiente del método M17 alterada')
    validate_instances(record['instances'],root)
    return original


# Genera solo el nuevo reconocimiento M17 y deja intacto el reconocimiento M03 previo.
def extended_support_bytes(previous):
    marker=b"            if hashlib.sha256(raw).hexdigest() != method['file_sha256']:"
    insertion=b"            if method['file']=='tests/test_waning_recalculation.py' and hashlib.sha256(raw).hexdigest()!=method['file_sha256']:\n                from m17_pilot_support import verified_original_view as m17_original_view\n                raw=m17_original_view(root,raw,method['file_sha256'])\n"
    if previous.count(marker)!=1:
        raise ValueError('Punto de extensión M17 no exacto')
    return previous.replace(marker,insertion+marker,1)


# Recupera la versión B1.2 del soporte después de verificar la extensión exacta M17.
def verified_previous_support(root,current):
    root=Path(root)
    record=revision(root)
    previous=(root/record['previous_support']).read_bytes()
    old_record=json.loads((root/'tests/fixtures/assertion_revisions/m03_b1_2/revision.v1.json').read_text(encoding='utf-8'))
    if digest(previous)!=record['previous_support_sha256'] or digest(previous)!=old_record['pilot_support_sha256']:
        raise ValueError('Soporte B1.2 preservado no exacto')
    if current!=previous and (current!=extended_support_bytes(previous) or digest(current)!=record['pilot_support_sha256']):
        raise ValueError('Extensión del soporte distinta de M17')
    return previous


# Versiona la comprobación de infraestructura M03 manteniendo su hash histórico B1.2.
def extended_m03_test_bytes(previous):
    old=b"        self.assertEqual(pilot.digest((pilot.ROOT/'tests/historical_assertion_support.py').read_bytes()),record['pilot_support_sha256'])"
    new=b"        from m17_pilot_support import verified_previous_support\n        self.assertEqual(pilot.digest(verified_previous_support(pilot.ROOT,(pilot.ROOT/'tests/historical_assertion_support.py').read_bytes())),record['pilot_support_sha256'])"
    if previous.count(old)!=1:
        raise ValueError('Comprobación original del soporte M03 distinta')
    return previous.replace(old,new,1)


# Ejecuta M17 real y registra cada igualdad sin cambiar sus argumentos ni resultado.
def execute_pilot(root=ROOT):
    module=importlib.import_module('test_waning_recalculation')
    case=module.WaningRecalculationTests(METHOD.split('.')[-1])
    original_equal=case.assertEqual
    calls=[]
    # Observa los dos operandos y delega inmediatamente en la igualdad original.
    def observe_equal(first,second,msg=None):
        calls.append(dict(actual=first,expected=second,path=msg))
        return original_equal(first,second,msg)
    result=ObservedResult()
    with patch.object(module,'ROOT',Path(root)),patch.object(module,'FIXTURE',Path(root)/'tests/fixtures/waning_month61'),patch.object(case,'assertEqual',observe_equal):
        case.run(result)
    return dict(method=METHOD,point='M17.a',version='M17-B1.3',tests=result.testsRun,
        subtests=result.observations,assertion_calls=calls,failures=len(result.failures),errors=len(result.errors),
        skips=len(result.skipped),successful=result.wasSuccessful())


# Relaciona las 38 observaciones reales con sus instancias históricas inmutables.
def compare_execution(execution,instances):
    expected={e['path']:e for e in instances}
    problems=[]
    paths=[s['params'].get('path') for s in execution['subtests']]
    if len(paths)!=38 or Counter(paths)!=Counter(expected.keys()):
        problems.append('Las 38 rutas no se ejecutaron exactamente una vez')
    calls={r['path']:r for r in execution['assertion_calls']}
    if len(calls)!=len(execution['assertion_calls']):
        problems.append('Igualdad duplicada')
    rows=[]
    for observed in execution['subtests']:
        path=observed['params'].get('path')
        entry=expected.get(path)
        call=calls.get(path)
        if entry is None or observed['params'].get('point')!='M17.a':
            problems.append('Subprueba sin relación M17.a: '+str(path))
        if entry is None or call is None or call['expected']!=entry['expected_sha256']:
            problems.append('Operando histórico no conservado: '+str(path))
        rows.append(dict(path=path,point='M17.a',instance_id=None if entry is None else entry['id'],
            historical_method=METHOD,subtest_id=observed['id'],status=observed['status'],
            expected_sha256=None if call is None else call['expected'],actual_sha256=None if call is None else call['actual']))
    return dict(problems=problems,rows=rows,historical_checks_resolved=False)
