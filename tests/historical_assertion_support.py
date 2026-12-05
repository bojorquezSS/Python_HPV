"""Mapa B1.1 de contratos originales; diagnóstico independiente, sin reescribirlos.

No importa modelos ni ejecuta métodos históricos o fuentes archivadas. Los resultados
diagnósticos no son resultados observados de la ejecución original de unittest.
"""
import ast
from collections import Counter
import hashlib
import io
import json
from pathlib import Path
import re
import tokenize

ROOT = Path(__file__).resolve().parents[1]
PLAN = 'docs/test_separation_2D2B_2026-11-03/informe.md'
COMPARISON = 'docs/test_separation_2D1_2026-11-03/comparison.json'
LEDGER = 'tests/fixtures/initial_conditions_reorganization/source_lineage.json'
STATES = ('coincide', 'no_coincide', 'fuente_ausente', 'bloqueado_por_dependencia',
          'no_ejecutado', 'error_de_infraestructura')
SPECIAL_W = ('9fbf82174343751089e2e53b5fab78d06ff39f02e4dc3f7f24f4e3dbc8e86209',
             '4e3ae6b00e1a9f43212e5b6a82299ffb32eccd9580dd84bb9e52e3b03d10c613')
M17_EXCEPTIONS = frozenset(('src/hpv/parameters/waning.py', 'src/hpv/data/inputs.py',
    'src/hpv/data/recalculate.py', 'src/hpv/data/provenance.py',
    'src/hpv/visualization/antibodies.py', 'src/hpv/models/tr6/parameters.py',
    'src/hpv/models/tr8/parameters.py'))
OBLIGATIONS = {
    'G1': dict(line=23, expression='case.assertIsNotNone(record,"Unrecorded source revision: "+name)', requires='hash_actual != histórico'),
    'G2': dict(line=24, expression='case.assertIn(historical,record["historical_sha256"],"Unknown historical hash: "+name)', requires='G1 coincide'),
    'G3': dict(line=25, expression='case.assertEqual(digest,record["after_sha256"],"Source changed after recorded relocation: "+name)', requires='G1 y G2 coinciden'),
    'W1': dict(line=33, expression='case.assertEqual(digest,historical)', requires='fuente legible; no par SkipTest especial'),
}


# Lee JSON sin sustituir un manifiesto ausente por otro de una etapa distinta.
def read_json(root, path):
    return json.loads((Path(root) / path).read_text(encoding='utf-8-sig'))


# Conserva la identidad completa, incluidas etapa, clave y expectativas diferentes.
def identity(entry):
    return json.dumps([entry.get(k) for k in ('method', 'point', 'manifest', 'section',
        'key', 'path', 'stage', 'expected_sha256')], ensure_ascii=True, sort_keys=True)


# Vincula cada fila del plan con su expresión y método originales archivados.
def static_catalog(root=ROOT):
    comparison = read_json(root, COMPARISON)
    methods = comparison['methods']
    text = (Path(root) / PLAN).read_text(encoding='utf-8')
    points = []
    for line in text.splitlines():
        match = re.match(r'^\| (M(\d\d)\.[a-z]) / (\d+) \| (.*?) \| (.*?) \| (.*?) \| (.*?) \|$', line)
        if not match:
            continue
        point, number, source_line, contract, purpose, coverage, proposal = match.groups()
        method = methods[int(number)-1]
        original = next(a for a in method['original_assertions'] if a['line'] == int(source_line))
        expression = original['expression']
        helper = 'G' if expression.startswith('assert_source_hash(') else 'W' if expression.startswith('assert_current_matlab_reference(') else None
        points.append(dict(point=point, method=method['id'], method_key='M'+number,
            file=method['file'], line=int(source_line), expression=expression,
            purposes=re.findall(r'\b[HTFS]\b', purpose.split('intención')[0]), purpose_text=purpose,
            contract=contract, coverage=coverage, proposal=proposal, helper=helper,
            obligations=['G1', 'G2', 'G3'] if helper == 'G' else ['W1'] if helper == 'W' else [],
            original_record_numbers=method['original_record_numbers']))
    return dict(points=points, methods=methods, original_records=comparison['records'])


# Comprueba cardinalidad, expresiones, fuentes actuales y ramas de los helpers.
def static_problems(catalog, root=ROOT):
    problems = []
    points = catalog['points']
    expected = Counter((m['id'], a['line'], a['expression']) for m in catalog['methods'] for a in m['original_assertions'])
    obtained = Counter((p['method'], p['line'], p['expression']) for p in points)
    if expected != obtained or len(points) != 55:
        problems.append('Los 55 sitios no corresponden exactamente a comparison.json')
    if Counter(p['helper'] or 'direct' for p in points) != Counter({'direct':40, 'G':12, 'W':3}):
        problems.append('Distribución distinta de 40 directas y 15 delegaciones')
    if len(catalog['methods']) != 18 or len(catalog['original_records']) != 26:
        problems.append('Faltan métodos o identificadores originales')
    for method in catalog['methods']:
        try:
            raw = (Path(root)/method['file']).read_bytes()
            if method['file']=='tests/test_initial_conditions_reorganization.py' and hashlib.sha256(raw).hexdigest()!=method['file_sha256']:
                from m03_pilot_support import verified_original_view
                raw=verified_original_view(root,raw,method['file_sha256'])
            if method['file']=='tests/test_waning_recalculation.py' and hashlib.sha256(raw).hexdigest()!=method['file_sha256']:
                from m17_pilot_support import verified_original_view as m17_original_view
                raw=m17_original_view(root,raw,method['file_sha256'])
            if hashlib.sha256(raw).hexdigest() != method['file_sha256']:
                problems.append('Fuente histórica modificada: '+method['file'])
            tree = ast.parse(raw)
            function = next(n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef) and n.name == method['id'].split('.')[-1])
            expressions = Counter((n.lineno, ast.dump(n, include_attributes=False)) for n in ast.walk(function)
                if isinstance(n, ast.Call) and ((isinstance(n.func, ast.Attribute) and n.func.attr.startswith('assert'))
                    or (isinstance(n.func, ast.Name) and n.func.id in ('assert_source_hash','assert_current_matlab_reference','assert_array_equal'))))
            for point in (p for p in points if p['method']==method['id']):
                call = ast.parse(point['expression']).body[0].value
                if not expressions[(point['line'], ast.dump(call, include_attributes=False))]:
                    problems.append('Expresión o línea alterada: '+point['point'])
        except (OSError, SyntaxError, StopIteration, ValueError) as exc:
            problems.append('Fuente no verificable: '+method['id']+': '+str(exc))
    helper = (Path(root)/'tests/source_lineage.py').read_text(encoding='utf-8')
    for obligation in OBLIGATIONS.values():
        if ast.dump(ast.parse(helper.splitlines()[obligation['line']-1].strip()), include_attributes=False) != ast.dump(ast.parse(obligation['expression']), include_attributes=False):
            problems.append('Obligación interna distinta: '+obligation['expression'])
    if not all(d in helper for d in SPECIAL_W):
        problems.append('Par especial MATLAB alterado')
    return problems


# Construye descriptores de bucles sin ejecutar ni importar las pruebas anteriores.
class DomainBuilder:
    # Conserva origen, condiciones y errores del catálogo en memoria.
    def __init__(self, root, static):
        self.root = Path(root)
        self.points = {p['point']:p for p in static['points']}
        self.entries = []
        self.conditions = []

    # Resuelve únicamente nombres explícitos de fixtures existentes.
    def manifest(self, folder, name='manifest.json'):
        path = 'tests/fixtures/'+folder+'/'+name
        return path, read_json(self.root, path)

    # Añade una instancia sin fusionar otras etapas ni claves del mismo archivo.
    def add(self, point, manifest, section, path, expected=None, stage='historical',
            operation='sha256', key=None, dependencies=(), guard_paths=(), enabled=True, **extra):
        static = self.points[point]
        entry = dict(point=point, method=static['method'], manifest=manifest, section=section,
            path=str(path), stage=stage, key=key if key is not None else str(path),
            expected_sha256=expected if isinstance(expected,str) and re.fullmatch('[a-f0-9]{64}',expected) else None,
            expected=expected, operation=operation, purposes=extra.pop('purposes',static['purposes']),
            dependencies=list(dependencies), guard_paths=list(guard_paths), enabled=enabled,
            original_expression=static['expression'], original_execution='no_observado_en_B1.1', **extra)
        entry['id'] = identity(entry)
        self.entries.append(entry)
        return entry['id']

    # Expande fuentes MATLAB preservando copia y workspace como subdominios distintos.
    def matlab(self, point, folder, domain, helper=False, guard=False):
        manifest, data = self.manifest(folder)
        paths = [r.get('workspace_source',r['source']) for r in data['files'].values()]
        for name, record in data['files'].items():
            path = str(Path(manifest).parent/name) if domain=='snapshot' else record.get('workspace_source',record['source'])
            self.add(point, manifest, 'files/'+name+'/sha256', path, record['sha256'],
                     operation='W' if helper else 'sha256', stage=domain, key=name,
                     guard_paths=paths if guard else (), purposes=['H'] if domain=='snapshot' else ['T'])

    # Conserva las aristas previas de REN, CENTRAL y U antes de delegar en G.
    def module_chain(self, method, folder, letters):
        manifest, data = self.manifest(folder)
        ren_path, ren = self.manifest('incidence_rename')
        central_path, central = self.manifest('centralized', 'module_changes.json')
        utils_path, utils = self.manifest('utils')
        for name, initial in data['unchanged_modules'].items():
            path = 'src/hpv/parameters/'+name
            previous = []
            digest = initial
            change = data.get('authorized_module_changes',{}).get(name)
            self.conditions.append(dict(method=method, key=name, rename=bool(change), central=name in central, utilities=path in utils['python']))
            first = self.add(method+'.'+letters[0], manifest, 'authorized_module_changes/'+name+'/previous_sha256', path,
                digest, operation='equal', stage='pre_rename', key=name, enabled=bool(change),
                actual=change['previous_sha256'] if change else None)
            second = self.add(method+'.'+letters[1], manifest, 'authorized_module_changes/'+name+'/current_sha256', path,
                ren['modules'].get(name,{}).get('after_sha256'), operation='equal', stage='rename', key=name,
                dependencies=[first] if change else [], enabled=bool(change), actual=change['current_sha256'] if change else None,
                related_manifest=ren_path)
            if change:
                previous=[second]
                digest=change['current_sha256']
            edge=self.add(method+'.'+letters[2], manifest, 'unchanged_modules/'+name, path,
                central.get(name,{}).get('before'), operation='equal', stage='pre_central', key=name,
                enabled=name in central, actual=digest, dependencies=previous, related_manifest=central_path)
            if name in central:
                previous=[edge]
                digest=central[name]['after']
            edge=self.add(method+'.'+letters[3], manifest, 'unchanged_modules/'+name, path,
                utils['python'].get(path,{}).get('before_sha256'), operation='equal', stage='pre_utilities', key=name,
                enabled=path in utils['python'], actual=digest, dependencies=previous, related_manifest=utils_path)
            if path in utils['python']:
                previous=[edge]
                digest=utils['python'][path]['after_sha256']
            self.add(method+'.'+letters[4], manifest, 'unchanged_modules/'+name, path, digest,
                operation='G', stage='effective_historical', key=name, dependencies=previous)

    # Expande los dominios completos de los 18 métodos, incluidas ramas no alcanzadas.
    def method(self, number):
        mid='M%02d'%number
        if number == 1:
            self.matlab(mid+'.a','demography','workspace',helper=True,guard=True)
        elif number == 2:
            manifest,_=self.manifest('initial_conditions_reorganization')
            old=['tests/fixtures/initial_conditions_reorganization/before/parameters_'+n+'.py.txt' for n in ('demography','transmission','progression')]
            new=['src/hpv/parameters/'+n+'.py' for n in ('demography','transmission','progression','initial_conditions')]
            self.add(mid+'.a',manifest,'before/comments',old[0],[],operation='comments',stage='before_to_current',paths_before=old,paths_current=new)
        elif number in (3,4):
            manifest,data=self.manifest('initial_conditions_reorganization','manifest.json' if number==3 else 'source_lineage.json')
            if number==3:
                for path,digest in data['before_python_sha256'].items():
                    if path.startswith('src/hpv/models/'):
                        self.add(mid+'.a',manifest,'before_python_sha256/'+path,path,digest,stage='before')
            else:
                for section,letter in [('historical_manifests','a'),('python','b'),('new_python','c')]:
                    for path,value in data[section].items():
                        self.add(mid+'.'+letter,manifest,section+'/'+path+('/after_sha256' if section=='python' else ''),path,
                            value['after_sha256'] if section=='python' else value,
                            stage='after' if section=='python' else 'new' if section=='new_python' else 'archived')
        elif number in (5,16):
            self.module_chain(mid,'projections' if number==5 else 'waning','abcde' if number==5 else 'cdefg')
            if number==5:
                self.matlab(mid+'.f','demography','snapshot')
                self.matlab(mid+'.g','demography','workspace',helper=True,guard=True)
            else:
                manifest,data=self.manifest('waning')
                for name,r in data['files'].items():
                    self.add(mid+'.a',manifest,'files/'+name+'/bytes',str(Path(manifest).parent/name),r['bytes'],operation='size',stage='snapshot',key=name)
                    self.add(mid+'.b',manifest,'files/'+name+'/sha256',str(Path(manifest).parent/name),r['sha256'],stage='snapshot',key=name)
        elif number in (6,7,8,9,10,11):
            folder={6:'tr0',7:'tr0_diagnostics',8:'tr0_main',9:'tr0_plotting',10:'tr6',11:'tr8'}[number]
            manifest,data=self.manifest(folder)
            if number==6:
                self.matlab(mid+'.a','tr0','snapshot')
                for name,r in data['files'].items():
                    self.add(mid+'.b',manifest,'files/'+name+'/source',r['source'],True,operation='exists',stage='workspace',key=name)
                    self.add(mid+'.c',manifest,'files/'+name+'/sha256',r['source'],r['sha256'],stage='workspace',key=name)
            elif number in (7,8,9):
                original_path=data['matlab_manifest']
                original=read_json(self.root,original_path)
                for name,r in original['files'].items():
                    if number != 8:
                        self.add(mid+'.c',original_path,'files/'+name+'/sha256','tests/fixtures/tr0/'+name,r['sha256'],stage='snapshot',key=name,owner_manifest=manifest)
                    self.add(mid+('.c' if number==8 else '.d'),original_path,'files/'+name+'/sha256',r['source'],r['sha256'],stage='workspace',key=name,owner_manifest=manifest)
                if number==8:
                    self.add(mid+'.b',manifest,'pyproject_sha256','pyproject.toml',data['pyproject_sha256'],stage='packaging')
            else:
                for name,r in data['matlab'].items():
                    for domain,path in [('workspace',r['path']),('snapshot',str(Path(manifest).parent/(name+'.txt')))]:
                        self.add(mid+'.a',manifest,'matlab/'+name+'/sha256',path,r['sha256'],stage=domain,key=name,purposes=['H'] if domain=='snapshot' else ['T'])
            utils_path,utils=self.manifest('utils')
            for section,letter in [('unchanged_python','e' if number==6 else 'a' if number in (7,8,9) else 'b'),('new_python','d' if number==8 else 'b')]:
                for path,digest in data.get(section,{}).items():
                    depends=[]
                    if number==6:
                        record=utils['python'].get(path)
                        edge=self.add(mid+'.d',manifest,section+'/'+path,path,record['before_sha256'] if record else None,
                            operation='equal',actual=digest,stage='pre_utilities',enabled=bool(record),related_manifest=utils_path)
                        if record:
                            digest=record['after_sha256']; depends=[edge]
                    self.add(mid+'.'+letter,manifest,section+'/'+path,path,digest,operation='G',stage=section,dependencies=depends)
        elif number in (12,14):
            manifest,data=self.manifest('utils')
            function='coverage_to_rate' if number==12 else 'matlab_round'
            original='src/hpv/models/tr0/vaccination.py' if number==12 else 'src/hpv/parameters/progression.py'
            current='src/hpv/utils/vaccination.py' if number==12 else 'src/hpv/utils/numerics.py'
            for letter,op in [('a','alias'),('b','function_ast')]:
                self.add(mid+'.'+letter,manifest,'python/'+original,current,None,operation=op,stage='function_before_to_current',key=function,
                    before=data['python'][original]['before_snapshot'],function=function,
                    before_function=function if number==12 else '_matlab_round')
            if number==12:
                for i,values in enumerate((.48,[0,.48,.7,.9],[[0,.2],[.4,.9]])):
                    for duration in (.5,1,2):
                        for letter,op in [('c','function_values'),('d','return_type')]:
                            self.add(mid+'.'+letter,manifest,'python/'+original,current,None,operation=op,
                                stage='function_before_to_current',key=str(i)+':'+str(duration),values=values,duration=duration,
                                before=data['python'][original]['before_snapshot'],function=function)
                self.add(mid+'.e',manifest,'python/'+original,current,None,operation='signature',stage='function_before_to_current',key=function)
        elif number==13:
            manifest,data=self.manifest('utils')
            for path,r in data['python'].items():
                self.add(mid+'.a',manifest,'python/'+path+'/after_sha256',path,r['after_sha256'],operation='G',stage='after')
                self.add(mid+'.b',manifest,'python/'+path+'/before_sha256',r.get('before_snapshot',path),r['before_sha256'],stage='before',key=path,enabled=r['before_sha256'] is not None)
            for name,r in data['matlab'].items():
                self.add(mid+'.c',manifest,'matlab/'+name+'/sha256',r['snapshot'],r['sha256'],stage='snapshot',key=name)
                self.add(mid+'.d',manifest,'matlab/'+name+'/sha256',r['source'],r['sha256'],operation='W',stage='workspace',key=name)
        elif number==15:
            self.matlab(mid+'.a','waning_scientific_20261028','workspace',guard=True)
        elif number in (17,18):
            manifest,data=self.manifest('waning_month61' if number==17 else 'waning_scientific_20261028','audit_before.json')
            section='before_python_sha256' if number==17 else 'python_before'
            for path,digest in data[section].items():
                eligible=path not in M17_EXCEPTIONS if number==17 else path.startswith('src/hpv/models/') and path.endswith(('/equations.py','/initial_conditions.py'))
                if eligible:
                    self.add(mid+'.a',manifest,section+'/'+path,path,digest,stage='before')
            if number==17:
                self.conditions.append(dict(method=mid,exceptions=sorted(M17_EXCEPTIONS),domain=section))


# Identifica E01–E27 y E28 por el par exacto, sin reclasificar otros hashes.
def e_tranches(root):
    text=(Path(root)/PLAN).read_text(encoding='utf-8')
    result={}
    for code,path,digest in re.findall(r'\| (E\d\d) \| `([^`]+)` `([a-f0-9]{64})`',text):
        result[('src/hpv/'+path,digest)]=code
    return result


# Conserva los 55 sitios aunque una dependencia impida expandir un dominio.
def build_catalog(root=ROOT):
    static=static_catalog(root)
    builder=DomainBuilder(root,static)
    errors=[]
    for number in range(1,19):
        try:
            builder.method(number)
        except (OSError, ValueError, KeyError, TypeError) as exc:
            errors.append(dict(method='M%02d'%number,status='error_de_infraestructura',reason=type(exc).__name__+': '+str(exc)))
    tranches=e_tranches(root)
    for entry in builder.entries:
        entry['e_tranche']=tranches.get((entry['path'],entry['expected_sha256']))
    return dict(points=static['points'], methods=static['methods'], original_records=static['original_records'],
                instances=sorted(builder.entries,key=lambda e:e['id']),conditions=builder.conditions,
                catalog_errors=errors,static_problems=static_problems(static,root),obligations=OBLIGATIONS)


# Detecta pérdidas, duplicaciones y sustituciones de etapa en un inventario candidato.
def coverage_problems(candidate, reference):
    left=Counter(identity(e) for e in candidate)
    right=Counter(identity(e) for e in reference)
    return dict(missing=sorted((right-left).elements()),unexpected=sorted((left-right).elements()),
                duplicate=sorted(key for key,count in left.items() if count>1))


# Obtiene comentarios con las mismas reglas literales del método original M02.
def comments_counter(paths, root):
    result=Counter()
    for path in paths:
        text=(Path(root)/path).read_text(encoding='utf-8')
        result.update(t.string for t in tokenize.generate_tokens(io.StringIO(text).readline) if t.type==tokenize.COMMENT)
    return result


# Registra el resultado bruto y las obligaciones condicionadas sin aprobar bloqueos.
def evaluate_one(entry, root):
    result=dict(instance=entry, status='no_ejecutado', expected=entry.get('expected'), observed=None,
                assertion_result=None, obligations=[], original_execution='no_observado_en_B1.1')
    if not entry.get('enabled',True):
        result['reason']='Rama original no aplicable'
        return result
    try:
        missing=[p for p in entry.get('guard_paths',[]) if not (Path(root)/p).is_file()]
        if missing:
            result.update(status='fuente_ausente' if entry['path'] in missing else 'bloqueado_por_dependencia',
                reason='Guarda MATLAB all(is_file) falsa',missing_sources=missing,
                original_guard_effect='SkipTest en M01/M15; bucle no ejecutado en M05.g',accepted_omission=False)
            return result
        op=entry['operation']
        if op in ('alias','function_values','return_type','signature'):
            result['reason']='Contrato F catalogado; B1.1 no importa modelos ni ejecuta funciones históricas'
            return result
        if op=='equal':
            actual=entry['actual']
        elif op=='comments':
            actual=dict(comments_counter(entry['paths_before'],root)-comments_counter(entry['paths_current'],root))
            result['expected']={}
        elif op=='function_ast':
            old=ast.parse((Path(root)/entry['before']).read_bytes())
            new=ast.parse((Path(root)/entry['path']).read_bytes())
            original=next(n for n in ast.walk(old) if isinstance(n,ast.FunctionDef) and n.name==entry['before_function'])
            current=next(n for n in ast.walk(new) if isinstance(n,ast.FunctionDef) and n.name==entry['function'])
            if entry['point']=='M14.b':
                original.name='matlab_round'
            actual=ast.dump(original,include_attributes=False)
            result['expected']=ast.dump(current,include_attributes=False)
        elif op=='exists':
            actual=(Path(root)/entry['path']).is_file()
            if not actual:
                result.update(status='fuente_ausente',observed=False,assertion_result=False,reason='assertTrue(is_file) sería falso')
                return result
        else:
            raw=(Path(root)/entry['path']).read_bytes()
            actual=len(raw) if op=='size' else hashlib.sha256(raw).hexdigest()
        result['observed']=actual
        if op=='G':
            if actual==entry['expected']:
                result.update(status='coincide',assertion_result=None,branch='direct_hash_return',
                    obligations=[dict(id=k,status='no_ejecutado',assertion_result=None,reason='Retorno original por identidad directa') for k in ('G1','G2','G3')])
                return result
            ledger=read_json(root,LEDGER)
            name=Path(entry['path']).as_posix()
            if Path(entry['path']).is_absolute():
                name=(Path(root)/entry['path']).resolve().relative_to(Path(root).resolve()).as_posix()
            record=ledger['python'].get(name)
            obligation=dict(id='G1',status='coincide' if record is not None else 'no_coincide',
                expected='record is not None',observed=record,assertion_result=record is not None)
            result['obligations'].append(obligation)
            if record is None:
                result['obligations'].extend(dict(id=k,status='bloqueado_por_dependencia',assertion_result=None,reason='G1 no coincide') for k in ('G2','G3'))
                result.update(status='no_coincide',assertion_result=False,branch='ledger',reason='G1: revisión no registrada')
                return result
            known=entry['expected'] in record['historical_sha256']
            result['obligations'].append(dict(id='G2',status='coincide' if known else 'no_coincide',expected=record['historical_sha256'],observed=entry['expected'],assertion_result=known))
            if not known:
                result['obligations'].append(dict(id='G3',status='bloqueado_por_dependencia',assertion_result=None,reason='G2 no coincide'))
                result.update(status='no_coincide',assertion_result=False,branch='ledger',reason='G2: arista histórica desconocida')
                return result
            equal=actual==record['after_sha256']
            result['obligations'].append(dict(id='G3',status='coincide' if equal else 'no_coincide',expected=record['after_sha256'],observed=actual,assertion_result=equal))
            result.update(status='coincide' if equal else 'no_coincide',assertion_result=equal,branch='ledger')
            return result
        if op=='W':
            if (entry['expected'],actual)==SPECIAL_W:
                result.update(status='no_ejecutado',reason='Par SkipTest exacto preexistente; W1 no ejecutada',
                    original_skiptest=True,accepted_omission=False,
                    obligations=[dict(id='W1',status='no_ejecutado',assertion_result=None)])
                return result
            result['obligations']=[dict(id='W1',status='coincide' if actual==result['expected'] else 'no_coincide',expected=result['expected'],observed=actual,assertion_result=actual==result['expected'])]
        equal=actual==result['expected']
        result.update(status='coincide' if equal else 'no_coincide',assertion_result=equal)
    except FileNotFoundError as exc:
        result.update(status='fuente_ausente',reason=str(exc),assertion_result=None)
    except (OSError, ValueError, KeyError, TypeError, SyntaxError, StopIteration, tokenize.TokenError) as exc:
        result.update(status='error_de_infraestructura',reason=type(exc).__name__+': '+str(exc),assertion_result=None)
    return result


# Evalúa dependencias en orden estable y continúa con las demás instancias.
def diagnose(instances, root=ROOT):
    by_id={e['id']:e for e in instances}
    multiplicities=Counter(e['id'] for e in instances)
    results={}
    active=set()
    # Resuelve una dependencia sin convertir ausencia, ciclo o bloqueo en éxito.
    def visit(key):
        if key in results:
            return results[key]
        entry=by_id[key]
        if multiplicities[key]>1:
            results[key]=dict(instance=entry,status='error_de_infraestructura',
                reason='Identificador de instancia duplicado',duplicate_count=multiplicities[key],
                assertion_result=None,original_execution='no_observado_en_B1.1',obligations=[])
            return results[key]
        if key in active:
            return dict(instance=entry,status='error_de_infraestructura',reason='Ciclo de dependencias',assertion_result=None)
        active.add(key)
        blocked=[]
        for dep in entry.get('dependencies',[]):
            if dep not in by_id or visit(dep)['status']!='coincide':
                blocked.append(dep)
        if blocked and entry.get('enabled',True):
            result=dict(instance=entry,status='bloqueado_por_dependencia',reason='Dependencia ausente o no coincidente',
                blocked_by=blocked,assertion_result=None,expected=entry.get('expected'),observed=None,
                original_execution='no_observado_en_B1.1',obligations=[])
        else:
            result=evaluate_one(entry,root)
        active.remove(key)
        results[key]=result
        return result
    for key in sorted(by_id):
        visit(key)
    return [results[key] for key in sorted(results)]


# Emite el catálogo y diagnóstico completos sin ocultar discrepancias ni aprobarlas.
def main():
    catalog=build_catalog()
    results=diagnose(catalog['instances'])
    print(json.dumps(dict(catalog=catalog,diagnostics=results,counts=dict(Counter(r['status'] for r in results)),
        historical_checks_resolved=False),ensure_ascii=True,sort_keys=True,indent=2))
    return int(bool(catalog['catalog_errors'] or catalog['static_problems'] or any(r['status'] not in ('coincide',) for r in results)))


if __name__=='__main__':
    raise SystemExit(main())
