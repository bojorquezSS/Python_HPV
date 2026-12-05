"""Contratos de correspondencia B1.1 y diagnósticos sobre archivos temporales."""
from collections import Counter
import copy
import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import historical_assertion_support as support


class HistoricalAssertionMappingTests(unittest.TestCase):
    @classmethod
    # Comparte exclusivamente descriptores en memoria, sin ejecutar métodos históricos.
    def setUpClass(cls):
        cls.catalog = support.build_catalog()

    # Contrasta los 55 sitios con matriz, AST actual y expresiones archivadas.
    def test_55_static_points_18_methods_and_26_original_ids(self):
        catalog = self.catalog
        self.assertEqual(catalog['static_problems'], [])
        self.assertEqual(catalog['catalog_errors'], [])
        self.assertEqual(len(catalog['points']), 55)
        self.assertEqual(Counter(p['helper'] or 'direct' for p in catalog['points']), {'direct':40,'G':12,'W':3})
        self.assertEqual(len({p['method'] for p in catalog['points']}), 18)
        self.assertEqual(sorted({n for p in catalog['points'] for n in p['original_record_numbers']}), list(range(1,27)))
        old = support.read_json(support.ROOT, 'docs/constant_population_differentiated_2026-11-03/full_tests.json')['failures']
        self.assertEqual([r['original_id'] for r in catalog['original_records']], old)

    # Verifica independientemente las claves de cada dominio declarado en los manifiestos.
    def test_every_manifest_domain_and_unreachable_instance_is_represented(self):
        instances = self.catalog['instances']
        expected = {}
        # Añade la cobertura esperada sin utilizar el expansor DomainBuilder.
        def keys(point, values):
            expected[point] = Counter(str(v) for v in values)
        # Lee una referencia declarada sin mutarla.
        def manifest(folder, filename='manifest.json'):
            return support.read_json(support.ROOT,'tests/fixtures/'+folder+'/'+filename)
        keys('M01.a',manifest('demography')['files'])
        keys('M02.a',['tests/fixtures/initial_conditions_reorganization/before/parameters_demography.py.txt'])
        r1=manifest('initial_conditions_reorganization')
        keys('M03.a',[p for p in r1['before_python_sha256'] if p.startswith('src/hpv/models/')])
        ledger=manifest('initial_conditions_reorganization','source_lineage.json')
        for section,letter in [('historical_manifests','a'),('python','b'),('new_python','c')]:
            keys('M04.'+letter,ledger[section])
        for method,folder,letters in [('M05','projections','abcde'),('M16','waning','cdefg')]:
            for letter in letters:
                keys(method+'.'+letter,manifest(folder)['unchanged_modules'])
        for letter in ('f','g'):
            keys('M05.'+letter,manifest('demography')['files'])
        for method,folder in [('M06','tr0'),('M07','tr0_diagnostics'),('M08','tr0_main'),('M09','tr0_plotting'),('M10','tr6'),('M11','tr8')]:
            m=manifest(folder)
            if method=='M06':
                for letter in 'abc':
                    keys(method+'.'+letter,m['files'])
                for letter in 'de':
                    keys(method+'.'+letter,m['unchanged_python'])
            elif method in ('M07','M08','M09'):
                keys(method+'.a',m['unchanged_python'])
                keys(method+('.d' if method=='M08' else '.b'),m['new_python'])
                original=support.read_json(support.ROOT,m['matlab_manifest'])
                keys(method+('.c' if method=='M08' else '.d'),original['files'])
                if method!='M08':
                    keys(method+'.c',original['files'])
                else:
                    keys(method+'.b',['pyproject.toml'])
            else:
                keys(method+'.a',list(m['matlab'])*2)
                keys(method+'.b',m['unchanged_python'])
        keys('M12.a',['coverage_to_rate']); keys('M12.b',['coverage_to_rate']); keys('M12.e',['coverage_to_rate'])
        for letter in 'cd':
            keys('M12.'+letter,[str(i)+':'+str(duration) for i in range(3) for duration in (.5,1,2)])
        u=manifest('utils')
        for letter in 'ab':
            keys('M13.'+letter,u['python'])
        for letter in 'cd':
            keys('M13.'+letter,u['matlab'])
        keys('M14.a',['matlab_round']); keys('M14.b',['matlab_round'])
        keys('M15.a',manifest('waning_scientific_20261028')['files'])
        for letter in 'ab':
            keys('M16.'+letter,manifest('waning')['files'])
        allowed={'src/hpv/parameters/waning.py','src/hpv/data/inputs.py','src/hpv/data/recalculate.py',
                 'src/hpv/data/provenance.py','src/hpv/visualization/antibodies.py',
                 'src/hpv/models/tr6/parameters.py','src/hpv/models/tr8/parameters.py'}
        keys('M17.a',[p for p in manifest('waning_month61','audit_before.json')['before_python_sha256'] if p not in allowed])
        keys('M18.a',[p for p in manifest('waning_scientific_20261028','audit_before.json')['python_before'] if p.startswith('src/hpv/models/') and p.endswith(('/equations.py','/initial_conditions.py'))])
        self.assertEqual(set(expected),{p['point'] for p in self.catalog['points']})
        for point,domain in expected.items():
            with self.subTest(point=point):
                self.assertEqual(Counter(e['key'] for e in instances if e['point']==point),domain)

    # Distingue explícitamente nueve combinaciones, subdominios, excepciones y etapas E.
    def test_conditions_matlab_domains_grid_and_e28(self):
        entries=self.catalog['instances']
        for point in ('M12.c','M12.d'):
            selected=[e for e in entries if e['point']==point]
            self.assertEqual(len(selected),9)
            self.assertEqual({e['duration'] for e in selected},{.5,1,2})
            self.assertEqual({json.dumps(e['values']) for e in selected},{json.dumps(v) for v in (.48,[0,.48,.7,.9],[[0,.2],[.4,.9]])})
        for point in ('M10.a','M11.a'):
            selected=[e for e in entries if e['point']==point]
            for name in {e['key'] for e in selected}:
                pair=[e for e in selected if e['key']==name]
                self.assertEqual({e['stage'] for e in pair},{'snapshot','workspace'})
                self.assertEqual({tuple(e['purposes']) for e in pair},{('H',),('T',)})
        self.assertEqual(len(support.M17_EXCEPTIONS),7)
        self.assertFalse(any(e['path'] in support.M17_EXCEPTIONS for e in entries if e['point']=='M17.a'))
        self.assertNotEqual({e['key'] for e in entries if e['point']=='M05.e'},{e['key'] for e in entries if e['point']=='M16.g'})
        self.assertEqual({e['e_tranche'] for e in entries if e['e_tranche']},{'E%02d'%i for i in range(1,29)})
        central=[e for e in entries if e['e_tranche']=='E28']
        self.assertEqual({e['stage'] for e in central},{'new'})
        self.assertEqual({e['point'] for e in central},{'M04.c'})
        for point in ('M01.a','M05.g','M15.a'):
            self.assertTrue(all(e['guard_paths'] for e in entries if e['point']==point))

    # Detecta que quitar una instancia oculta tras otro fallo pierde cobertura histórica.
    def test_omitted_historical_instance_is_reported(self):
        reference=self.catalog['instances']
        removed=next(e for e in reference if e['point']=='M04.c')
        candidate=[e for e in reference if e is not removed]
        report=support.coverage_problems(candidate,reference)
        self.assertEqual(report['missing'],[removed['id']])
        self.assertEqual(report['unexpected'],[])
        self.assertEqual(report['duplicate'],[])

    # Un sitio estático perdido tampoco desaparece por conservar sus otras instancias.
    def test_missing_static_point_is_reported(self):
        candidate=support.static_catalog()
        candidate['points']=candidate['points'][:-1]
        self.assertTrue(support.static_problems(candidate))

    # Conserva expresiones y resultados brutos sin clasificarlos como errores científicos.
    def test_deterministic_real_diagnosis_and_nested_obligations(self):
        entries=self.catalog['instances']
        first=support.diagnose(entries)
        self.assertEqual(first,support.diagnose(list(reversed(entries))))
        self.assertEqual(len(first),len(entries))
        self.assertEqual(support.coverage_problems(entries,entries),dict(missing=[],unexpected=[],duplicate=[]))
        self.assertEqual(set(self.catalog['obligations']),{'G1','G2','G3','W1'})
        for result in first:
            self.assertIn(result['status'],support.STATES)
            self.assertEqual(result['original_execution'],'no_observado_en_B1.1')
            if result['instance']['operation']=='G':
                self.assertEqual([o['id'] for o in result['obligations']],['G1','G2','G3'])
            if result['instance']['operation']=='W':
                self.assertEqual([o['id'] for o in result['obligations']],['W1'])


class SyntheticAssertionDiagnosisTests(unittest.TestCase):
    # Crea archivos temporales y un expansor que conserva identificadores de sitios reales.
    def setUp(self):
        temporary=tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root=Path(temporary.name)
        self.builder=support.DomainBuilder(self.root,support.static_catalog())

    # Escribe únicamente datos de prueba, conservando por separado su hash calculado.
    def source(self, name, raw=b'contenido'):
        path=self.root/name
        path.parent.mkdir(parents=True,exist_ok=True)
        path.write_bytes(raw)
        return hashlib.sha256(raw).hexdigest()

    # Proporciona una arista sintética sin modificar los manifiestos del proyecto.
    def ledger(self, record):
        path=self.root/support.LEDGER
        path.parent.mkdir(parents=True,exist_ok=True)
        path.write_text(json.dumps({'python':{'source.py':record} if record is not None else {}}),encoding='utf-8')

    # Dos fallos en el mismo método no interrumpen una tercera comparación correcta.
    def test_two_mismatches_in_one_method_continue(self):
        digest=self.source('a.py')
        for key,expected in [('uno','0'*64),('dos','1'*64),('tres',digest)]:
            self.builder.add('M03.a','manifest.json','files/'+key,'a.py',expected,key=key)
        results=support.diagnose(self.builder.entries,self.root)
        self.assertEqual(Counter(r['status'] for r in results),{'no_coincide':2,'coincide':1})
        self.assertTrue(all(r['assertion_result'] is False for r in results if r['status']=='no_coincide'))

    # Una dependencia que no figura en el catálogo bloquea, sin aprobar ni omitir.
    def test_absent_dependency_blocks(self):
        digest=self.source('a.py')
        self.builder.add('M03.a','manifest.json','files/a','a.py',digest,dependencies=['missing-dependency'])
        result=support.diagnose(self.builder.entries,self.root)[0]
        self.assertEqual(result['status'],'bloqueado_por_dependencia')
        self.assertIsNone(result['assertion_result'])

    # G1 falso conserva su resultado y deja G2 y G3 bloqueados.
    def test_g1_absent_record_blocks_g2_g3(self):
        self.source('source.py'); self.ledger(None)
        self.builder.add('M05.e','manifest.json','source','source.py','0'*64,operation='G')
        result=support.diagnose(self.builder.entries,self.root)[0]
        self.assertEqual([r['status'] for r in result['obligations']],['no_coincide','bloqueado_por_dependencia','bloqueado_por_dependencia'])
        self.assertFalse(result['assertion_result'])

    # Una arista G2 incorrecta no permite evaluar ni aprobar G3.
    def test_wrong_historical_edge(self):
        digest=self.source('source.py')
        self.ledger({'historical_sha256':['1'*64],'after_sha256':digest})
        self.builder.add('M05.e','manifest.json','source','source.py','0'*64,operation='G')
        result=support.diagnose(self.builder.entries,self.root)[0]
        self.assertEqual([r['status'] for r in result['obligations']],['coincide','no_coincide','bloqueado_por_dependencia'])
        self.assertEqual(result['obligations'][1]['observed'],'0'*64)

    # G retorna por identidad directa; sus tres aserciones internas no se ejecutan.
    def test_g_direct_hash_branch_needs_no_ledger(self):
        digest=self.source('source.py')
        self.builder.add('M05.e','manifest.json','source','source.py',digest,operation='G')
        result=support.diagnose(self.builder.entries,self.root)[0]
        self.assertEqual(result['status'],'coincide')
        self.assertEqual(result['branch'],'direct_hash_return')
        self.assertEqual({o['status'] for o in result['obligations']},{'no_ejecutado'})

    # El endpoint correcto o incorrecto se decide por G3, después de G1 y G2.
    def test_g3_endpoint_is_checked(self):
        digest=self.source('source.py')
        for endpoint,expected in [(digest,'coincide'),('2'*64,'no_coincide')]:
            with self.subTest(endpoint=endpoint):
                self.ledger({'historical_sha256':['0'*64],'after_sha256':endpoint})
                self.builder.entries=[]
                self.builder.add('M05.e','manifest.json','source','source.py','0'*64,operation='G')
                result=support.diagnose(self.builder.entries,self.root)[0]
                self.assertEqual(result['status'],expected)
                self.assertEqual(result['obligations'][-1]['observed'],digest)

    # Una misma ruta con dos hashes de etapas distintas conserva dos resultados.
    def test_same_path_two_stages_are_not_merged(self):
        digest=self.source('a.py')
        self.builder.add('M03.a','manifest.json','before/a','a.py','0'*64,stage='before')
        self.builder.add('M03.a','manifest.json','after/a','a.py',digest,stage='after')
        results=support.diagnose(self.builder.entries,self.root)
        self.assertEqual(len(results),2)
        self.assertEqual({r['status'] for r in results},{'coincide','no_coincide'})
        self.assertEqual({r['instance']['stage'] for r in results},{'before','after'})

    # Las duplicaciones ambiguas se informan como infraestructura, sin aprobar el archivo.
    def test_duplicate_instance_is_not_silently_accepted(self):
        digest=self.source('a.py')
        self.builder.add('M03.a','manifest.json','files/a','a.py',digest)
        duplicate=copy.deepcopy(self.builder.entries[0])
        result=support.diagnose([duplicate,duplicate],self.root)[0]
        self.assertEqual(result['status'],'error_de_infraestructura')
        self.assertIsNone(result['assertion_result'])
        self.assertEqual(support.coverage_problems([duplicate,duplicate],[duplicate])['duplicate'],[duplicate['id']])

    # Una arista fallida bloquea solo a sus dependientes y deja avanzar otro archivo.
    def test_failed_check_blocks_only_its_dependents(self):
        digest=self.source('a.py')
        dep=self.builder.add('M05.a','manifest.json','edge','a.py','before',operation='equal',actual='different')
        self.builder.add('M05.e','manifest.json','source','a.py',digest,operation='G',dependencies=[dep])
        self.builder.add('M03.a','manifest.json','independent','a.py',digest)
        results=support.diagnose(self.builder.entries,self.root)
        self.assertEqual(Counter(r['status'] for r in results),{'coincide':1,'no_coincide':1,'bloqueado_por_dependencia':1})

    # La guarda colectiva conserva la ausencia y el bloqueo de las otras fuentes MATLAB.
    def test_missing_matlab_source_preserves_guard(self):
        digest=self.source('present.m')
        for path in ('present.m','missing.m'):
            self.builder.add('M01.a','manifest.json','files/'+path,path,digest,operation='W',guard_paths=['present.m','missing.m'])
        results=support.diagnose(self.builder.entries,self.root)
        self.assertEqual({r['status'] for r in results},{'fuente_ausente','bloqueado_por_dependencia'})
        self.assertTrue(all(r['accepted_omission'] is False and r['assertion_result'] is None for r in results))

    # La excepción W existente sigue limitada al par exacto, sin propagar aprobación.
    def test_special_w_pair_is_not_extended(self):
        self.source('source.m')
        self.builder.add('M01.a','manifest.json','files/source','source.m',support.SPECIAL_W[0],operation='W')
        with patch.object(support.hashlib,'sha256') as sha:
            sha.return_value.hexdigest.return_value=support.SPECIAL_W[1]
            result=support.diagnose(self.builder.entries,self.root)[0]
            self.assertEqual(result['status'],'no_ejecutado')
            self.assertIsNone(result['assertion_result'])
            sha.return_value.hexdigest.return_value='3'*64
            result=support.diagnose(self.builder.entries,self.root)[0]
            self.assertEqual(result['status'],'no_coincide')

    # JSON inválido se registra como infraestructura y no impide otra comprobación.
    def test_infrastructure_error_continues(self):
        digest=self.source('source.py')
        self.source(support.LEDGER,b'{broken json')
        self.builder.add('M05.e','manifest.json','source','source.py','0'*64,operation='G')
        self.builder.add('M03.a','manifest.json','independent','source.py',digest)
        results=support.diagnose(self.builder.entries,self.root)
        self.assertEqual({r['status'] for r in results},{'coincide','error_de_infraestructura'})

    # Una fuente ausente no es un fallo científico ni una omisión aceptada.
    def test_missing_file_and_determinism(self):
        self.builder.add('M03.a','manifest.json','files/missing','missing.py','0'*64)
        first=support.diagnose(self.builder.entries,self.root)
        self.assertEqual(first,support.diagnose(copy.deepcopy(self.builder.entries),self.root))
        self.assertEqual(first[0]['status'],'fuente_ausente')
        self.assertIsNone(first[0]['assertion_result'])


if __name__=='__main__':
    unittest.main()
