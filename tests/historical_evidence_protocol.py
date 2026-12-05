"""PEI-1: identidades y validación de datos; sin I/O, evaluadores o política CLI.

La compatibilidad B1.1 consume exclusivamente objetos ya cargados por el llamador.
Validar un registro no acredita sus observaciones ni autoriza cambios científicos.
"""
from collections import Counter
from copy import deepcopy
import hashlib
import json
import math
import re

VERSION = 'PEI-1'
COMPARISON_PATH = 'docs/test_separation_2D1_2026-11-03/comparison.json'
OPERATORS = frozenset(('sha256','size','equal','exists','G','W','comments',
    'alias','function_ast','function_values','return_type','signature'))
COMPARISONS = frozenset(('coincide','no_coincide','no_disponible','no_evaluada'))
EXECUTIONS = frozenset(('completada','bloqueada','no_ejecutada','error_ejecucion',
    'error_infraestructura','omision_original'))
ORIGINS = frozenset(('metodo_original','piloto','independiente'))
IDENTITY_FIELDS = ('protocol_version','method_id','point_id','original_anchor',
    'manifest_origin','section_segments','target','declared_path','revision_stage',
    'case_key','comparison_contract','expected','parameters','operand_origins',
    'conditions','dependencies')
DESCRIPTOR_FIELDS = frozenset((*IDENTITY_FIELDS,'legacy_instance_id','legacy_section',
    'purposes','original_order','original_failure_links','compatibility'))
LEGACY_REQUIRED = frozenset(('dependencies','e_tranche','enabled','expected','expected_sha256',
    'guard_paths','id','key','manifest','method','operation','original_execution',
    'original_expression','path','point','purposes','section','stage'))
LEGACY_OPTIONAL = frozenset(('actual','before','before_function','duration','function',
    'owner_manifest','paths_before','paths_current','related_manifest','values'))


# Conserva incidencias estructuradas, sin usar aserciones eliminables con python -O.
class ProtocolError(ValueError):
    # Expone todas las incidencias y un mensaje determinista para el llamador.
    def __init__(self, issues):
        self.issues = issues
        super().__init__('; '.join(i['path']+': '+i['code'] for i in issues))


# Añade una incidencia sin detener la validación de los demás registros.
def _issue(issues, path, code, detail=''):
    issues.append(dict(path=path, code=code, detail=detail))


# Verifica el subconjunto JSON permitido antes de serializar o validar estructuras.
def _json_issues(value):
    issues=[]
    active=set()
    # Detecta ciclos, claves inválidas y valores no finitos sin invocar conversiones ajenas.
    def visit(item, path):
        if type(item) is str:
            if any(0xD800 <= ord(c) <= 0xDFFF for c in item):
                _issue(issues,path,'invalid_unicode')
        elif item is None or type(item) in (bool,int):
            return
        elif type(item) is float:
            if not math.isfinite(item):
                _issue(issues,path,'nonfinite_number')
        elif type(item) in (dict,list):
            if id(item) in active:
                _issue(issues,path,'cyclic_json'); return
            if len(active)>=128:
                _issue(issues,path,'excessive_depth'); return
            active.add(id(item))
            if type(item) is dict:
                for key in sorted(item,key=lambda k: k if type(k) is str else '<invalid-key>'):
                    if type(key) is not str:
                        _issue(issues,path,'nonstring_key'); continue
                    visit(key,path+'/key')
                    visit(item[key],path+'/'+key.replace('~','~0').replace('/','~1'))
            else:
                for i,child in enumerate(item):
                    visit(child,path+'/'+str(i))
            active.remove(id(item))
        else:
            _issue(issues,path,'unsupported_json_type',type(item).__name__)
    visit(value,'$')
    return issues


# Produce UTF-8 ASCII escapado, orden léxico de claves y ningún espacio ni normalización.
def canonical_bytes(value):
    issues=_json_issues(value)
    if issues:
        raise ProtocolError(issues)
    return json.dumps(value,ensure_ascii=True,sort_keys=True,separators=(',',':'),allow_nan=False).encode('utf-8')


# Decodifica UTF-8 y rechaza claves duplicadas, constantes no JSON y números no finitos.
def loads_document(raw):
    # Rechaza una clave repetida antes de que json construya un diccionario que la oculte.
    def pairs(items):
        result={}
        for key,value in items:
            if key in result:
                raise ValueError('duplicate_json_key: '+key)
            result[key]=value
        return result
    # No convierte NaN o Infinity en datos de protocolo válidos.
    def constant(value):
        raise ValueError('nonfinite_constant: '+value)
    try:
        if type(raw) is bytes:
            raw=raw.decode('utf-8-sig')
        if type(raw) is not str:
            raise ValueError('Expected UTF-8 bytes or str')
        value=json.loads(raw,object_pairs_hook=pairs,parse_constant=constant)
    except (ValueError,UnicodeError,RecursionError) as exc:
        raise ProtocolError([dict(path='$',code='invalid_json',detail=str(exc))]) from exc
    issues=_json_issues(value)
    if issues:
        raise ProtocolError(issues)
    return value


# Decodifica documentos independientes ya recibidos, manteniendo todos los errores.
def decode_documents(documents):
    if type(documents) is not dict or any(type(name) is not str for name in documents):
        raise ProtocolError([dict(path='$',code='invalid_document_collection',detail='Expected text document names')])
    result={}; issues=[]
    for name in sorted(documents):
        try:
            result[name]=loads_document(documents[name])
        except ProtocolError as exc:
            issues.extend(dict(i,document=name) for i in exc.issues)
    return dict(documents=result,issues=issues)


# Representa tipos numéricos y estructuras sin fusionar int, bool, float o cero con signo.
def typed_value(value):
    canonical_bytes(value)
    # Codifica cada valor con etiquetas y float.hex exacto, sin repr de objetos arbitrarios.
    def encode(item):
        if item is None: return dict(type='null',value=None)
        if type(item) is bool: return dict(type='bool',value=item)
        if type(item) is int: return dict(type='int',value=str(item))
        if type(item) is float: return dict(type='float',value=item.hex())
        if type(item) is str: return dict(type='str',value=item)
        if type(item) is list: return dict(type='list',value=[encode(x) for x in item])
        return dict(type='dict',value=[[k,encode(item[k])] for k in sorted(item)])
    return encode(value)


# Verifica campos obligatorios y rechaza extensiones desconocidas en PEI-1.
def _shape(value, required, optional, path, issues):
    if type(value) is not dict:
        _issue(issues,path,'expected_object'); return False
    for key in sorted(set(required)-value.keys()):
        _issue(issues,path+'/'+key,'missing_field')
    for key in sorted(value.keys()-set(required)-set(optional)):
        _issue(issues,path+'/'+key,'unknown_field')
    return set(required)<=value.keys()


# Exige texto no vacío sin cambiar mayúsculas, rutas ni cadenas históricas.
def _text(value,path,issues):
    if type(value) is not str or not value:
        _issue(issues,path,'expected_nonempty_text')


# Valida la representación tipada, incluida su forma canónica numérica.
def _typed(value,path,issues):
    if not _shape(value,('type','value'),(),path,issues): return
    kind=value['type']; item=value['value']
    valid=True
    if kind=='null': valid=item is None
    elif kind=='bool': valid=type(item) is bool
    elif kind=='int': valid=type(item) is str and re.fullmatch(r'0|-?[1-9][0-9]*',item) is not None
    elif kind=='float':
        try:
            valid=type(item) is str and math.isfinite(float.fromhex(item)) and float.fromhex(item).hex()==item
        except (ValueError,OverflowError): valid=False
    elif kind=='str': valid=type(item) is str
    elif kind=='list':
        valid=type(item) is list
        if valid:
            for i,child in enumerate(item): _typed(child,path+'/'+str(i),issues)
    elif kind=='dict':
        valid=type(item) is list
        if valid:
            keys=[]
            for i,pair in enumerate(item):
                if type(pair) is not list or len(pair)!=2 or type(pair[0]) is not str:
                    valid=False; continue
                keys.append(pair[0]); _typed(pair[1],path+'/'+str(i),issues)
            valid=valid and keys==sorted(set(keys))
    else: valid=False
    if not valid: _issue(issues,path,'invalid_typed_value')


# Valida un descriptor sin leer el objetivo, ejecutar su operación o aprobar evidencia.
def validate_descriptor(entry):
    issues=_json_issues(entry)
    if issues: return issues
    if not _shape(entry,DESCRIPTOR_FIELDS,(), '$',issues): return issues
    if entry['protocol_version']!=VERSION: _issue(issues,'$/protocol_version','unknown_version')
    for key in ('method_id','point_id','legacy_section','declared_path','revision_stage','case_key'):
        _text(entry[key],'$/'+key,issues)
    if not re.fullmatch(r'M[0-9]{2}\.[a-z]',str(entry['point_id'])):
        _issue(issues,'$/point_id','invalid_point_id')
    anchor=entry['original_anchor']
    if _shape(anchor,('comparison_path','method_index','assertion_index','source_file','source_sha256','line','expression'),(), '$/original_anchor',issues):
        for key in ('comparison_path','source_file','source_sha256','expression'):
            _text(anchor[key],'$/original_anchor/'+key,issues)
        if type(anchor['source_sha256']) is not str or not re.fullmatch('[a-fA-F0-9]{64}',anchor['source_sha256']):
            _issue(issues,'$/original_anchor/source_sha256','invalid_digest')
        for key in ('method_index','assertion_index','line'):
            if type(anchor[key]) is not int or anchor[key]<(1 if key=='line' else 0):
                _issue(issues,'$/original_anchor/'+key,'invalid_integer')
    origin=entry['manifest_origin']
    if _shape(origin,('path','version_reference'),(), '$/manifest_origin',issues):
        _text(origin['path'],'$/manifest_origin/path',issues)
        if origin['version_reference'] is not None and type(origin['version_reference']) is not str:
            _issue(issues,'$/manifest_origin/version_reference','invalid_reference')
    segments=entry['section_segments']
    if type(segments) is not list or not segments or any(type(x) is not str or not x for x in segments):
        _issue(issues,'$/section_segments','invalid_segments')
    target=entry['target']
    if _shape(target,('domain','locator','locator_kind'),(), '$/target',issues):
        if target['domain'] not in ('production','snapshot','matlab_workspace','packaging','functional','composite','manifest_relation'):
            _issue(issues,'$/target/domain','unknown_domain')
        if target['locator_kind'] not in ('declared_path','symbolic'):
            _issue(issues,'$/target/locator_kind','unknown_locator_kind')
        if target['locator']!=entry['declared_path']:
            _issue(issues,'$/target/locator','locator_mismatch')
    contract=entry['comparison_contract']
    if _shape(contract,('operator','original_expression','options','message','derivation','obligations'),(), '$/comparison_contract',issues):
        if type(contract['operator']) is not str or contract['operator'] not in OPERATORS: _issue(issues,'$/comparison_contract/operator','unknown_operator')
        if contract['original_expression']!=(anchor.get('expression') if type(anchor) is dict else None):
            _issue(issues,'$/comparison_contract/original_expression','anchor_mismatch')
        if type(contract['options']) is not dict: _issue(issues,'$/comparison_contract/options','expected_object')
        if contract['message'] is not None and type(contract['message']) is not str:
            _issue(issues,'$/comparison_contract/message','invalid_message_reference')
        if contract['derivation'] is not None and type(contract['derivation']) is not dict:
            _issue(issues,'$/comparison_contract/derivation','invalid_derivation')
        expected_obligations=['G1','G2','G3'] if contract['operator']=='G' else ['W1'] if contract['operator']=='W' else []
        if contract['obligations']!=expected_obligations: _issue(issues,'$/comparison_contract/obligations','obligation_mismatch')
    expected=entry['expected']
    if _shape(expected,('kind','value','archived_argument'),(), '$/expected',issues):
        if expected['kind'] not in ('literal','reference','derived'): _issue(issues,'$/expected/kind','unknown_expectation_kind')
        _typed(expected['value'],'$/expected/value',issues)
        _typed(expected['archived_argument'],'$/expected/archived_argument',issues)
    _typed(entry['parameters'],'$/parameters',issues)
    if type(entry['operand_origins']) is not list or len(entry['operand_origins'])!=2:
        _issue(issues,'$/operand_origins','two_origins_required')
    else:
        for i,operand in enumerate(entry['operand_origins']):
            if _shape(operand,('side','reference','resolution','archived_value'),(), '$/operand_origins/'+str(i),issues):
                if operand['side']!=('left' if i==0 else 'right'):
                    _issue(issues,'$/operand_origins/'+str(i),'operand_order_mismatch')
                _text(operand['reference'],'$/operand_origins/'+str(i)+'/reference',issues)
                if operand['resolution'] not in ('anchored_expression','archived_metadata_not_dereferenced'):
                    _issue(issues,'$/operand_origins/'+str(i)+'/resolution','unknown_resolution')
                _typed(operand['archived_value'],'$/operand_origins/'+str(i)+'/archived_value',issues)
    conditions=entry['conditions']
    if _shape(conditions,('enabled','guard_paths','guard_effect','source_condition'),(), '$/conditions',issues):
        if type(conditions['enabled']) is not bool: _issue(issues,'$/conditions/enabled','expected_boolean')
        if type(conditions['guard_paths']) is not list or any(type(p) is not str or not p for p in conditions['guard_paths']):
            _issue(issues,'$/conditions/guard_paths','invalid_guard_paths')
        if conditions['guard_effect'] not in (None,'method_skiptest','loop_not_entered'):
            _issue(issues,'$/conditions/guard_effect','unknown_guard_effect')
        _text(conditions['source_condition'],'$/conditions/source_condition',issues)
    if (type(conditions) is dict and conditions.get('enabled') is True and type(expected) is dict
            and expected.get('kind')=='literal' and type(contract) is dict):
        value=expected.get('value')
        if type(value) is dict:
            operator=contract.get('operator')
            if operator in ('sha256','G','W','equal') and (value.get('type')!='str' or type(value.get('value')) is not str or not re.fullmatch('[a-fA-F0-9]{64}',value['value'])):
                _issue(issues,'$/expected/value','invalid_expected_digest')
            if operator=='size' and (value.get('type')!='int' or not re.fullmatch('0|[1-9][0-9]*',str(value.get('value')))):
                _issue(issues,'$/expected/value','invalid_expected_size')
            if operator=='exists' and value.get('type')!='bool':
                _issue(issues,'$/expected/value','invalid_exists_expectation')
    if type(entry['dependencies']) is not list: _issue(issues,'$/dependencies','expected_list')
    else:
        for i,dependency in enumerate(entry['dependencies']):
            if _shape(dependency,('reference','kind','condition'),(), '$/dependencies/'+str(i),issues):
                _text(dependency['reference'],'$/dependencies/'+str(i)+'/reference',issues)
                if dependency['kind'] not in ('datos','arista','guarda','control_original') or dependency['condition']!='coincide':
                    _issue(issues,'$/dependencies/'+str(i),'invalid_dependency')
    if type(entry['purposes']) is not list or not entry['purposes'] or any(p not in ('H','T','F','S') for p in entry['purposes']) or len(set(entry['purposes']))!=len(entry['purposes']):
        _issue(issues,'$/purposes','invalid_purposes')
    if entry['original_order'] is not None and (type(entry['original_order']) is not int or entry['original_order']<0):
        _issue(issues,'$/original_order','invalid_order')
    if entry['legacy_instance_id'] is not None: _text(entry['legacy_instance_id'],'$/legacy_instance_id',issues)
    if type(entry['original_failure_links']) is not list:
        _issue(issues,'$/original_failure_links','expected_list')
    else:
        for link in entry['original_failure_links']:
            if _shape(link,('original_failure_id','coverage'),(), '$/original_failure_links',issues):
                _text(link['original_failure_id'],'$/original_failure_links/original_failure_id',issues)
                if link['coverage'] not in ('equivalent','partial','contextual'): _issue(issues,'$/original_failure_links','unknown_coverage')
    if not isinstance(entry['compatibility'],dict): _issue(issues,'$/compatibility','expected_object')
    return issues


# Devuelve solo el contenido semántico estable, nunca observaciones o aprobaciones.
def identity_payload(entry):
    issues=validate_descriptor(entry)
    if issues: raise ProtocolError(issues)
    return {key:deepcopy(entry[key]) for key in IDENTITY_FIELDS}


# Calcula un identificador suplementario; no reemplaza hashes esperados ni IDs B1.1.
def instance_id(entry):
    return 'pei1:instance:'+hashlib.sha256(canonical_bytes(identity_payload(entry))).hexdigest()


# Anida una obligación sin crear otro punto estático.
def obligation_id(entry,name):
    base=instance_id(entry)
    if name not in entry['comparison_contract']['obligations']:
        raise ProtocolError([dict(path='$/obligation',code='unknown_obligation',detail=name)])
    return base+'/'+name


# Distingue observaciones de ejecuciones diferentes y sus intentos, sin evaluar nada.
def observation_id(entry,run_id,attempt=0,obligation=None):
    if type(run_id) is not str or not run_id or type(attempt) is not int or attempt<0:
        raise ProtocolError([dict(path='$/observation',code='invalid_run_or_attempt',detail='')])
    target=instance_id(entry) if obligation is None else obligation_id(entry,obligation)
    return 'pei1:observation:'+hashlib.sha256(canonical_bytes([target,run_id,attempt])).hexdigest()


# Comprueba estados declarados, sin verificar la verdad de observaciones o ejecutar helpers.
def validate_observation(observation,entry=None):
    issues=_json_issues(observation)
    if issues: return issues
    required=('protocol_version','observation_id','run_id','instance_id','attempt','obligation',
        'execution_origin','execution','comparison','assertion_result','raw_exception',
        'original_execution','source_observations','evidence_refs','traceability_context','approval_context','environment')
    if not _shape(observation,required,(), '$',issues): return issues
    if observation['protocol_version']!=VERSION: _issue(issues,'$/protocol_version','unknown_version')
    for key in ('observation_id','run_id','instance_id'): _text(observation[key],'$/'+key,issues)
    if type(observation['execution_origin']) is not str or observation['execution_origin'] not in ORIGINS: _issue(issues,'$/execution_origin','unknown_origin')
    if type(observation['attempt']) is not int or observation['attempt']<0: _issue(issues,'$/attempt','invalid_attempt')
    execution=observation['execution']; comparison=observation['comparison']
    e_ok=_shape(execution,('status','reason_code','blocked_by','branch','read_attempt','sequence'),(), '$/execution',issues)
    c_ok=_shape(comparison,('status','boolean','expected','observed','predicate_kind'),(), '$/comparison',issues)
    if e_ok:
        if type(execution['status']) is not str or execution['status'] not in EXECUTIONS: _issue(issues,'$/execution/status','unknown_execution_state')
        if type(execution['blocked_by']) is not list or any(type(x) is not str for x in execution['blocked_by']):
            _issue(issues,'$/execution/blocked_by','invalid_dependencies')
        if type(execution['read_attempt']) is not bool: _issue(issues,'$/execution/read_attempt','expected_boolean')
        for key in ('reason_code','branch'):
            if execution[key] is not None and type(execution[key]) is not str:
                _issue(issues,'$/execution/'+key,'expected_text_or_null')
        if execution['sequence'] is not None and (type(execution['sequence']) is not int or execution['sequence']<0):
            _issue(issues,'$/execution/sequence','invalid_sequence')
        if execution['status']!='completada' and not execution['reason_code']:
            _issue(issues,'$/execution/reason_code','reason_required')
        if execution['status']=='bloqueada' and not execution['blocked_by']:
            _issue(issues,'$/execution/blocked_by','dependency_required')
    if c_ok:
        if type(comparison['status']) is not str or comparison['status'] not in COMPARISONS: _issue(issues,'$/comparison/status','unknown_comparison_state')
        if comparison['boolean'] is not None and type(comparison['boolean']) is not bool:
            _issue(issues,'$/comparison/boolean','expected_boolean_or_null')
        if comparison['predicate_kind'] not in ('assertion','branch_predicate','helper_call'):
            _issue(issues,'$/comparison/predicate_kind','unknown_predicate_kind')
    if e_ok and c_ok:
        completed=execution['status']=='completada'
        evaluated=comparison['status'] in ('coincide','no_coincide')
        helper=comparison['predicate_kind']=='helper_call'
        if completed!=evaluated: _issue(issues,'$/comparison','incoherent_execution_pair')
        if evaluated and comparison['boolean']!=(comparison['status']=='coincide'):
            if not (helper and comparison['boolean'] is None and execution['branch'] and observation['evidence_refs']):
                _issue(issues,'$/comparison/boolean','incoherent_boolean')
        if not evaluated and (comparison['boolean'] is not None or observation['assertion_result'] is not None):
            _issue(issues,'$/assertion_result','blocked_cannot_be_passed')
        if comparison['predicate_kind']!='assertion' and observation['assertion_result'] is not None:
            _issue(issues,'$/assertion_result','unobserved_assertion')
        if evaluated and comparison['predicate_kind']=='assertion' and observation['assertion_result']!=comparison['boolean']:
            _issue(issues,'$/assertion_result','assertion_result_mismatch')
        if execution['status']=='omision_original' and observation['execution_origin']=='independiente':
            _issue(issues,'$/execution','independent_cannot_claim_original_skip')
    raw=observation['raw_exception']
    if observation['assertion_result'] is not None and type(observation['assertion_result']) is not bool:
        _issue(issues,'$/assertion_result','expected_boolean_or_null')
    if raw is not None and _shape(raw,('type','message','traceback'),(), '$/raw_exception',issues):
        for key in ('type','message','traceback'):
            if type(raw[key]) is not str: _issue(issues,'$/raw_exception/'+key,'expected_text')
    if e_ok and execution['status'] in ('error_ejecucion','omision_original') and raw is None:
        _issue(issues,'$/raw_exception','exception_required')
    if e_ok and execution['status']=='omision_original' and raw is not None and (type(raw) is not dict or raw.get('type')!='SkipTest'):
        _issue(issues,'$/raw_exception','original_skip_requires_skiptest')
    original=observation['original_execution']
    if _shape(original,('status','evidence_refs'),(), '$/original_execution',issues):
        if original['status'] not in ('no_observada','observada','inferencia_control'):
            _issue(issues,'$/original_execution/status','unknown_original_state')
        if original['status']!='no_observada' and not original['evidence_refs']:
            _issue(issues,'$/original_execution/evidence_refs','evidence_required')
        if type(original['evidence_refs']) is not list or any(type(r) is not str or not r for r in original['evidence_refs']):
            _issue(issues,'$/original_execution/evidence_refs','invalid_evidence_refs')
    approval=observation['approval_context']
    if _shape(approval,('status','decision_ref','scope'),(), '$/approval_context',issues):
        if approval['status'] not in ('not_established','explicit_decision'):
            _issue(issues,'$/approval_context/status','unknown_approval_state')
        if approval['status']=='explicit_decision' and (not approval['decision_ref'] or not approval['scope']):
            _issue(issues,'$/approval_context','decision_scope_required')
        if type(approval['scope']) is not list or any(type(s) is not str or not s for s in approval['scope']):
            _issue(issues,'$/approval_context/scope','invalid_scope')
        if approval['decision_ref'] is not None and type(approval['decision_ref']) is not str:
            _issue(issues,'$/approval_context/decision_ref','invalid_reference')
    for key in ('source_observations','evidence_refs'):
        if type(observation[key]) is not list: _issue(issues,'$/'+key,'expected_list')
    if type(observation['evidence_refs']) is list and any(type(r) is not str or not r for r in observation['evidence_refs']):
        _issue(issues,'$/evidence_refs','invalid_evidence_refs')
    for key in ('traceability_context','environment'):
        if type(observation[key]) is not dict: _issue(issues,'$/'+key,'expected_object')
    if entry is not None:
        try:
            if observation['instance_id']!=instance_id(entry): _issue(issues,'$/instance_id','identity_mismatch')
            if observation['observation_id']!=observation_id(entry,observation['run_id'],observation['attempt'],observation['obligation']):
                _issue(issues,'$/observation_id','identity_mismatch')
        except ProtocolError as exc: issues.extend(exc.issues)
    return issues


# Comprueba el grafo declarado; no resuelve valores ni ejecuta sus dependencias.
def _dependency_issues(instances):
    issues=[]
    refs=[e['legacy_instance_id'] or instance_id(e) for e in instances]
    counts=Counter(refs)
    for ref,count in sorted(counts.items()):
        if count!=1: _issue(issues,'$/instances','duplicate_reference',ref)
    if any(n!=1 for n in counts.values()): return issues
    graph={ref:[d['reference'] for d in e['dependencies']] for ref,e in zip(refs,instances)}
    for ref,dependencies in sorted(graph.items()):
        for dep in dependencies:
            if dep not in graph: _issue(issues,'$/dependencies','missing_dependency',dep)
    active=set(); done=set()
    # Detecta un ciclo estructural sin confundirlo con una comparación fallida.
    def visit(ref):
        if ref in done or ref not in graph: return
        if ref in active:
            _issue(issues,'$/dependencies','cyclic_dependency',ref); return
        active.add(ref)
        for dep in sorted(graph[ref]): visit(dep)
        active.remove(ref); done.add(ref)
    for ref in sorted(graph): visit(ref)
    return issues


# Valida multiplicidad y correspondencia antes de construir índices de instancias.
def validate_catalog(catalog,reference=None,expected_counts=None):
    issues=_json_issues(catalog)
    if issues: return issues
    if not _shape(catalog,('protocol_version','points','instances','historical_links','compatibility'),(), '$',issues): return issues
    if catalog['protocol_version']!=VERSION: _issue(issues,'$/protocol_version','unknown_version')
    for key in ('points','instances','historical_links'):
        if type(catalog[key]) is not list: _issue(issues,'$/'+key,'expected_list')
    if issues: return issues
    if expected_counts is not None and tuple(len(catalog[k]) for k in ('points','instances','historical_links'))!=tuple(expected_counts):
        _issue(issues,'$','coverage_count_mismatch')
    point_counts=Counter(p['point_id'] for p in catalog['points'] if type(p) is dict and type(p.get('point_id')) is str)
    for key,count in sorted(point_counts.items(),key=lambda x:str(x[0])):
        if count!=1: _issue(issues,'$/points','duplicate_point',str(key))
    points_valid=True
    for i,p in enumerate(catalog['points']):
        if not _shape(p,('point_id','method_id','original_anchor','helper','obligations','original_record_numbers','purposes','legacy_point'),(), '$/points/'+str(i),issues):
            points_valid=False; continue
        if type(p['point_id']) is not str or type(p['method_id']) is not str or type(p['original_anchor']) is not dict:
            points_valid=False; _issue(issues,'$/points/'+str(i),'invalid_point_fields'); continue
        if type(p['original_record_numbers']) is not list or any(type(n) is not int or n<1 for n in p['original_record_numbers']):
            _issue(issues,'$/points/'+str(i),'invalid_record_numbers')
        expected=['G1','G2','G3'] if p['helper']=='G' else ['W1'] if p['helper']=='W' else []
        if p['helper'] not in (None,'G','W') or p['obligations']!=expected:
            _issue(issues,'$/points/'+str(i),'invalid_obligations')
    valid=[]
    for i,entry in enumerate(catalog['instances']):
        errors=validate_descriptor(entry)
        issues.extend(dict(error,path='$/instances/'+str(i)+error['path'][1:]) for error in errors)
        if not errors: valid.append(entry)
    ids=[instance_id(e) for e in valid]
    for key,count in sorted(Counter(ids).items()):
        if count!=1: _issue(issues,'$/instances','duplicate_instance',key)
    if len(valid)==len(catalog['instances']): issues.extend(_dependency_issues(valid))
    if points_valid and all(v==1 for v in point_counts.values()):
        points={p['point_id']:p for p in catalog['points']}
        for entry in valid:
            point=points.get(entry['point_id'])
            if point is None or entry['method_id']!=point['method_id'] or entry['original_anchor']!=point['original_anchor']:
                _issue(issues,'$/instances','point_anchor_mismatch',entry['point_id'])
            elif entry['comparison_contract']['obligations']!=point['obligations']:
                _issue(issues,'$/instances','point_obligation_mismatch',entry['point_id'])
        missing=set(points)-{e['point_id'] for e in valid}
        for point in sorted(missing): _issue(issues,'$/instances','unrepresented_point',point)
    history=[]
    for link in catalog['historical_links']:
        if _shape(link,('original_failure_id','point_ids','coverage','resolved'),(), '$/historical_links',issues):
            if type(link['original_failure_id']) is str: history.append(link['original_failure_id'])
            else: _issue(issues,'$/historical_links','invalid_historical_id')
            if link['resolved'] is not False or link['coverage']!='contextual':
                _issue(issues,'$/historical_links','historical_resolution_not_supported')
            if type(link['point_ids']) is not list or not link['point_ids'] or any(type(p) is not str or p not in point_counts for p in link['point_ids']):
                _issue(issues,'$/historical_links','invalid_point_links')
            elif len(set(link['point_ids']))!=len(link['point_ids']):
                _issue(issues,'$/historical_links','duplicate_point_link')
    for key,count in sorted(Counter(history).items()):
        if count!=1: _issue(issues,'$/historical_links','duplicate_historical_id',key)
    if not issues:
        for entry in valid:
            expected_links=[dict(original_failure_id=r['original_failure_id'],coverage='contextual') for r in catalog['historical_links'] if entry['point_id'] in r['point_ids']]
            if Counter(canonical_bytes(r) for r in entry['original_failure_links'])!=Counter(canonical_bytes(r) for r in expected_links):
                _issue(issues,'$/instances','historical_link_mismatch',entry['point_id'])
    if reference is not None:
        reference_issues=validate_catalog(reference)
        if reference_issues:
            _issue(issues,'$/reference','invalid_reference'); return issues
        expected=Counter(instance_id(e) for e in reference['instances'])
        obtained=Counter(ids)
        for key in sorted((expected-obtained).elements()): _issue(issues,'$/instances','missing_instance',key)
        for key in sorted((obtained-expected).elements()): _issue(issues,'$/instances','unexpected_instance',key)
        for field in ('points','historical_links'):
            left=Counter(canonical_bytes(e) for e in catalog[field]); right=Counter(canonical_bytes(e) for e in reference[field])
            if left!=right: _issue(issues,'$/'+field,'reference_mapping_mismatch')
        if canonical_bytes(catalog['compatibility'])!=canonical_bytes(reference['compatibility']):
            _issue(issues,'$/compatibility','reference_metadata_mismatch')
        if len(valid)==len(catalog['instances']):
            left=Counter(canonical_bytes(e) for e in valid); right=Counter(canonical_bytes(e) for e in reference['instances'])
            if left!=right and obtained==expected:
                _issue(issues,'$/instances','reference_metadata_mismatch')
    return issues


# Conserva segmentos de claves con barras; no intenta resolver el manifiesto físico.
def _section_segments(section):
    head,separator,tail=section.partition('/')
    if not separator: return [head]
    endings=('after_sha256','before_sha256','previous_sha256','current_sha256','sha256','bytes','source')
    middle,slash,last=tail.rpartition('/')
    return [head,middle,last] if slash and last in endings else [head,tail]


# Traduce metadatos B1.1 sin importar sus evaluadores ni abrir las fuentes referenciadas.
def from_b11(legacy,comparison):
    canonical_bytes(legacy); canonical_bytes(comparison)
    issues=[]
    _shape(legacy,('methods','points','instances','original_records'),('conditions','catalog_errors','static_problems','obligations'),'$/legacy',issues)
    _shape(comparison,('methods','records'),('new_failure_ids','execution_errors','comparison_rule'),'$/comparison',issues)
    if issues: raise ProtocolError(issues)
    for key in ('methods','points','instances','original_records'):
        if type(legacy[key]) is not list: _issue(issues,'$/legacy/'+key,'expected_list')
    for key in ('methods','records'):
        if type(comparison[key]) is not list: _issue(issues,'$/comparison/'+key,'expected_list')
    if issues: raise ProtocolError(issues)
    methods=comparison.get('methods',[]); records=comparison.get('records',[])
    for method in methods:
        if not _shape(method,('id','file','file_sha256','line','original_source','original_assertions','original_record_numbers'),('complementary_tests','gap','decision','equivalence_claim'),'$/methods',issues): continue
        if type(method['id']) is not str or type(method['original_assertions']) is not list:
            _issue(issues,'$/methods','invalid_method_fields'); continue
        for assertion in method['original_assertions']:
            _shape(assertion,('line','expression'),(),'$/original_assertions',issues)
    for record in records:
        if type(record) is not dict or type(record.get('number')) is not int or type(record.get('original_id')) is not str:
            _issue(issues,'$/records','invalid_original_record')
    for point in legacy['points']:
        if type(point) is not dict or any(key not in point for key in ('method','point','line','expression','file','original_record_numbers','helper','obligations','purposes')):
            _issue(issues,'$/points','invalid_legacy_point')
    if issues: raise ProtocolError(issues)
    if len({m['id'] for m in methods})!=len(methods):
        _issue(issues,'$/methods','duplicate_method')
    if Counter(r['number'] for r in records)!=Counter(range(1,27)) or len({r['original_id'] for r in records})!=26:
        _issue(issues,'$/records','duplicate_or_missing_original_record')
    if issues: raise ProtocolError(issues)
    if legacy.get('methods')!=methods or legacy.get('original_records')!=records or len(methods)!=18 or len(records)!=26:
        _issue(issues,'$','historical_anchor_mismatch')
    if legacy.get('catalog_errors') or legacy.get('static_problems'):
        _issue(issues,'$/legacy','declared_catalog_problems')
    if len(legacy.get('points',[]))!=55 or len(legacy.get('instances',[]))!=609:
        _issue(issues,'$','legacy_coverage_mismatch')
    methods_by_id={m['id']:(i,m) for i,m in enumerate(methods)}
    points=[]
    for p in legacy.get('points',[]):
        if p.get('method') not in methods_by_id:
            _issue(issues,'$/points','unknown_method'); continue
        index,method=methods_by_id[p['method']]
        matched=[(i,a) for i,a in enumerate(method['original_assertions']) if a['line']==p['line'] and a['expression']==p['expression']]
        if len(matched)!=1 or p['file']!=method['file'] or p['original_record_numbers']!=method['original_record_numbers']:
            _issue(issues,'$/points','assertion_anchor_mismatch',p['point']); continue
        assertion_index,assertion=matched[0]
        anchor=dict(comparison_path=COMPARISON_PATH,method_index=index,assertion_index=assertion_index,
            source_file=method['file'],source_sha256=method['file_sha256'],line=assertion['line'],expression=assertion['expression'])
        points.append(dict(point_id=p['point'],method_id=p['method'],original_anchor=anchor,
            helper=p['helper'],obligations=deepcopy(p['obligations']),original_record_numbers=deepcopy(p['original_record_numbers']),
            purposes=deepcopy(p['purposes']),legacy_point=deepcopy(p)))
    if Counter((p['method_id'],p['original_anchor']['line'],p['original_anchor']['expression']) for p in points)!=Counter((m['id'],a['line'],a['expression']) for m in methods for a in m['original_assertions']):
        _issue(issues,'$/points','incomplete_static_correspondence')
    if len({p['point_id'] for p in points})!=len(points): _issue(issues,'$/points','duplicate_point')
    if issues: raise ProtocolError(issues)
    point_index={p['point_id']:p for p in points}
    history=[dict(original_failure_id=r['original_id'],point_ids=sorted(p['point_id'] for p in points if r['number'] in p['original_record_numbers']),coverage='contextual',resolved=False) for r in records]
    entries=[]
    for i,e in enumerate(legacy['instances']):
        where='$/instances/'+str(i)
        if not _shape(e,LEGACY_REQUIRED,LEGACY_OPTIONAL,where,issues): continue
        p=point_index.get(e['point'])
        if p is None or e['method']!=p['method_id'] or e['original_expression']!=p['original_anchor']['expression']:
            _issue(issues,where,'legacy_point_mismatch'); continue
        old_id=json.dumps([e.get(k) for k in ('method','point','manifest','section','key','path','stage','expected_sha256')],ensure_ascii=True)
        if old_id!=e['id']: _issue(issues,where,'legacy_identity_mismatch')
        op=e['operation']
        domain='manifest_relation' if op=='equal' else 'composite' if op=='comments' else 'functional' if op in ('alias','function_ast','function_values','return_type','signature') else 'matlab_workspace' if e['stage']=='workspace' else 'packaging' if e['path']=='pyproject.toml' else 'production' if e['path'].startswith('src/') else 'snapshot'
        derived=op in ('comments','function_ast','function_values','return_type','signature','alias')
        kind='reference' if derived else 'derived' if op=='G' and e['dependencies'] else 'literal'
        expected=typed_value(p['original_anchor']['expression'] if derived else e['expected'])
        left=COMPARISON_PATH+'#'+e['method']+'/'+e['point']+'/left' if op=='equal' else e['path']
        params={k:deepcopy(e[k]) for k in ('values','duration','function','before_function','before','paths_before','paths_current') if k in e}
        conditions=dict(enabled=e['enabled'],guard_paths=deepcopy(e['guard_paths']),
            guard_effect='loop_not_entered' if e['point']=='M05.g' else 'method_skiptest' if e['point'] in ('M01.a','M15.a') else None,
            source_condition='anchored_in_original_method')
        entries.append(dict(protocol_version=VERSION,method_id=e['method'],point_id=e['point'],original_anchor=deepcopy(p['original_anchor']),
            legacy_instance_id=e['id'],manifest_origin=dict(path=e['manifest'],version_reference=None),
            section_segments=_section_segments(e['section']),legacy_section=e['section'],
            target=dict(domain=domain,locator=e['path'],locator_kind='symbolic' if derived else 'declared_path'),declared_path=e['path'],
            revision_stage=e['stage'],case_key=e['key'],comparison_contract=dict(operator=op,
                original_expression=e['original_expression'],options={},message='embedded_in_original_expression',
                derivation=dict(required_edges=deepcopy(e['dependencies']),resolution='archived_metadata_only') if op=='G' and e['dependencies'] else None,
                obligations=deepcopy(p['obligations'])),
            expected=dict(kind=kind,value=expected,archived_argument=typed_value(e['expected'])),parameters=typed_value(params),
            operand_origins=[dict(side='left',reference=left,resolution='anchored_expression',archived_value=typed_value(e.get('actual'))),
                dict(side='right',reference=e.get('related_manifest',e['manifest'])+'#'+(e['section'] if 'related_manifest' not in e else 'original_expression/right'),resolution='archived_metadata_not_dereferenced',archived_value=typed_value(e['expected']))],
            purposes=deepcopy(e['purposes']),conditions=conditions,
            dependencies=[dict(reference=d,kind='arista',condition='coincide') for d in e['dependencies']],
            original_order=None,original_failure_links=[dict(original_failure_id=r['original_failure_id'],coverage='contextual') for r in history if e['point'] in r['point_ids']],
            compatibility=dict(source_format='B1.1',record=deepcopy(e))))
    if issues: raise ProtocolError(issues)
    result=dict(protocol_version=VERSION,points=sorted(points,key=lambda p:p['point_id']),
        instances=sorted(entries,key=instance_id),historical_links=history,
        compatibility=dict(source_format='B1.1',methods=deepcopy(methods),original_records=deepcopy(records),
            catalog_metadata=deepcopy({k:v for k,v in legacy.items() if k not in ('methods','original_records','points','instances')})))
    issues=validate_catalog(result,expected_counts=(55,609,26))
    if issues: raise ProtocolError(issues)
    return result
