"""Analyze preserved results, assertions and duplicate calls; never executes models."""
import ast
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path
import re

OUT=Path(__file__).resolve().parent
ROOT=OUT.parents[1]
H='test_historical_snapshot_integrity.HistoricalSnapshotIntegrityTests.test_archived_references_and_manifest_coverage'
T='test_source_revision_traceability.KnownRevisionTraceabilityTests.test_known_33_and_extra_are_assessed_without_approval'
P='test_baseline_package_integrity.BaselinePackageIntegrityTests.test_all_archived_artifacts_and_49_references'
F='test_tr6_tr8_current_baseline.CurrentBaselineTests.test_regression_'
S='test_tr6_tr8_scientific_contracts.ScientificContractsTests.'


def dump(name,value):
    with (OUT/name).open('x',encoding='utf-8') as stream:
        json.dump(value,stream,indent=2,ensure_ascii=False)


def old_failures():
    text=(ROOT/'docs/constant_population_differentiated_2026-11-03/full_tests.log').read_text(encoding='utf-8-sig')
    matches=list(re.finditer(r'^FAIL: (\w+) \(([^)]+)\)([^\n]*)\n',text,re.M))
    records={}
    for index,m in enumerate(matches):
        block=text[m.end():matches[index+1].start() if index+1<len(matches) else len(text)]
        block=block.split('\n======================================================================')[0]
        block=re.split(r'\n-{10,}\nRan \d+ tests',block)[0]
        records[m.group(2)+m.group(3).rstrip()]=block
    return records


def message(text):
    return text.split('AssertionError:',1)[1].strip() if 'AssertionError:' in text else text.strip()


def main():
    data=json.loads((OUT/'results_verified.json').read_text(encoding='utf-8'))
    historical=data['comparison']['historical_ids']
    old=old_failures(); current={r['id']:r for r in data['failures']}
    comparisons=[]
    for index,key in enumerate(historical,1):
        previous=old[key]; actual=current.get(key)
        comparisons.append(dict(number=index,original_id=key,persists=actual is not None,
            same_assertion_message=actual is not None and message(previous)==message(actual['traceback']),
            old_assertion_message=message(previous),current_assertion_message=message(actual['traceback']) if actual else None,
            historical_traceback=previous,current_traceback=actual['traceback'] if actual else None,
            status='persistent_same_cause' if actual and message(previous)==message(actual['traceback']) else 'requires_review',
            resolved=False))
    parents=list(dict.fromkeys(key.split(' (')[0] for key in historical))
    statuses={r['id']:r['status'] for r in data['test_results']}
    methods=[]
    for parent in parents:
        module,cls,method=parent.split('.')
        path=ROOT/'tests'/(module+'.py'); source=path.read_text(encoding='utf-8'); tree=ast.parse(source)
        node=next(n for c in tree.body if isinstance(c,ast.ClassDef) and c.name==cls for n in c.body
                  if isinstance(n,ast.FunctionDef) and n.name==method)
        assertions=[dict(line=n.lineno,expression=ast.get_source_segment(source,n)) for n in ast.walk(node)
                    if isinstance(n,ast.Call) and ((isinstance(n.func,ast.Attribute) and n.func.attr.startswith('assert')) or
                    (isinstance(n.func,ast.Name) and n.func.id.startswith('assert_')))]
        links=[H,T]; gap='No se demuestra continuidad de los tramos E ni autorización de todo el delta.'
        if module in ('test_tr6','test_tr8'):
            links += [P,F,S]
            gap += ' F/S actual cubre Tr6/Tr8 en 49 escenarios, no identidad de todas las fuentes o versiones MATLAB.'
        elif module.startswith('test_tr0'):
            gap += ' La batería 2C no cubre los modelos, R0, empaquetado ni figuras de Tr0.'
        elif module=='test_utils':
            gap += ' No hay sustituto nuevo de AST funcional, firma, tipos, errores y alias de utilidades.'
        elif module=='test_initial_conditions_reorganization':
            if 'comments' in method: links=[]; gap='No existe sustituto de la preservación literal de siete comentarios.'
            else:
                links += [F,S]
                gap+=' La CI central y Tr0 E no se recuperan por validar CI de Tr6/Tr8; Tr4 no está cubierto por 2C.'
        elif module in ('test_waning','test_waning_recalculation','test_waning_scientific_corrections','test_projections'):
            gap+=' No se ejecuta MATLAB actual; las etapas de anticuerpos y progression conservan referencias diferentes.'
        elif module=='test_demography':
            links=[H]
            gap+=' La integridad de la copia no prueba identidad con MATLAB de trabajo; 2B no clasifica este par MATLAB.'
        if module=='test_waning' and 'current_matlab' in method:
            links=[H]
            gap+=' Las categorías de 2B no se asignan a este par MATLAB.'
        if module=='test_waning_scientific_corrections':
            links += [F,S]
            gap+=' La cobertura actual Tr6/Tr8 no sustituye las ecuaciones/CI de Tr0/Tr4 ni su identidad histórica.'
        matched=sorted({i for pattern in links for i in statuses if i==pattern or i.startswith(pattern)})
        methods.append(dict(id=parent,file=path.relative_to(ROOT).as_posix(),line=node.lineno,
            file_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),original_source=ast.get_source_segment(source,node),
            original_assertions=assertions,original_record_numbers=[r['number'] for r in comparisons if r['original_id'].split(' (')[0]==parent],
            complementary_tests=[dict(id=i,status=statuses[i]) for i in matched],gap=gap,
            decision='Revisión documental/científica explícita por tramo antes de modificar la prueba; conservar expectativas.',
            equivalence_claim=False))
    dump('comparison.json',dict(records=comparisons,methods=methods,
        new_failure_ids=data['comparison']['new_failure_ids'],execution_errors=data['errors'],
        comparison_rule='Exact AssertionError payload, including expected/actual values; stack locations are not the cause.'))
    complete=[r for r in data['simulations'] if r.get('completed') and r.get('duration')==24.]
    strict=defaultdict(list); numeric=defaultdict(list)
    for r in complete:
        key=(r['model'],r['step'],r['duration'],r['mode'])
        strict[key+(r['complete_input_sha256'],)].append(r)
        numeric[key+(r['numeric_input_sha256'],)].append(r)
    def groups(mapping):
        return [dict(model=k[0],step=k[1],duration=k[2],mode=k[3],input_sha256=k[4],
                     calls=len(v),identical_observed_outputs=len({r['output_sha256'] for r in v})==1,
                     tests=[r['test'] for r in v],seconds=sum(r['seconds'] for r in v))
                for k,v in sorted(mapping.items(),key=lambda kv:str(kv[0])) if len(v)>1]
    dup=dict(simulate_calls=len(data['simulations']),completed_24_year_calls=len(complete),
        by_model=dict(Counter(r['model'] for r in complete)),strict_groups=groups(strict),numeric_candidate_groups=groups(numeric),
        strict_redundant_calls=sum(len(v)-1 for v in strict.values()),
        candidate_redundant_calls=sum(len(v)-1 for v in numeric.values()),
        limitations=['Current process only; calls in CLI subprocesses are not profiled.',
                     'Class fixtures appear as class_or_module_fixture.',
                     'Numeric candidates can differ in metadata/API assertions: not automatically interchangeable.',
                     'Matching outputs certify only observed runs; no caching refactor was implemented.'])
    dump('duplicates.json',dup)
    print(json.dumps(dict(tests=data['tests'],passed=data['passed'],failures=len(data['failures']),
        errors=len(data['errors']),skips=len(data['skips']),same_messages=sum(r['same_assertion_message'] for r in comparisons),
        methods=len(methods),long_calls=len(complete),strict_redundant=dup['strict_redundant_calls'],
        numeric_redundant=dup['candidate_redundant_calls'],seconds=data['seconds']),ensure_ascii=True))


if __name__=='__main__': main()
