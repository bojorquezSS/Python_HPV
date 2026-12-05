"""A1: catalog existing evidence without moving it (stdlib only)."""
from collections import Counter, defaultdict
import csv
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import re
import zipfile

HERE=Path(__file__).resolve().parent
CAT=HERE.parent
ROOT=HERE.parents[2]
A0=ROOT/'docs/remaining_organization_A0_20261112'
S6=ROOT/'docs/code_reorganization_stage6_20261111'
S0=ROOT/'docs/code_reorganization_stage0_20261111'

def sha(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for chunk in iter(lambda:f.read(1024*1024),b''):h.update(chunk)
    return h.hexdigest()

def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def write(p,value):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('x',encoding='utf-8',newline='\n') as f:
        f.write(value if isinstance(value,str) else json.dumps(value,ensure_ascii=False,indent=2)+'\n')
def rel(p,base):return Path(os.path.relpath(p,base)).as_posix()
def table(p,rows,fields):
    with p.open('x',encoding='utf-8-sig',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=fields,extrasaction='ignore');writer.writeheader()
        for row in rows:writer.writerow({k:json.dumps(v,ensure_ascii=False) if isinstance(v,(list,dict)) else v for k,v in row.items() if k in fields})

def main():
    # All checks precede catalog creation; only this new audit script exists yet.
    a0_manifest=read(A0/'manifest.json')
    for name,row in a0_manifest['evidence'].items():
        p=A0/name;assert sha(p)==row['sha256'] and p.stat().st_size==row['size_bytes'],p
    assert sha(S6/'active_identity.json')==a0_manifest['baseline_sha256']
    for name,row in read(S6/'manifest.json')['files'].items():
        assert sha(S6/name)==row['sha256'] and (S6/name).stat().st_size==row['size_bytes'],name
    spec=importlib.util.spec_from_file_location('a1_identity',S0/'verify_identity.py')
    verifier=importlib.util.module_from_spec(spec);spec.loader.exec_module(verifier)
    identities=dict(active=verifier.verify_active(S6/'active_identity.json',ROOT),historical=verifier.verify_historical(S0/'historical_identity.json',ROOT),recovered=verifier.verify_historical(S0/'recovered_historical_identity.json',ROOT))
    assert all(v['passed'] for v in identities.values()),identities
    snapshot=read(A0/'inventory.json')
    expected={r['path']:r for r in snapshot['files']}
    protected=read(S6/'before.json')['files_sha256']
    start={}
    for name in sorted(set(expected)|set(protected)):
        p=ROOT/name;h=sha(p);start[name]=h
        assert h==expected.get(name,{}).get('sha256',protected.get(name)),name
        if name in protected:assert h==protected[name],name
        if name in expected:assert p.stat().st_size==expected[name]['size_bytes'],name
    pins=[];history=read(S0/'historical_identity.json');historical_rows={r['original_path']:r for r in history['files']}
    with zipfile.ZipFile(S0/history['archive']) as archive:
        for pin in read(S6/'pinned_sources_verification.json')['files']:
            row=historical_rows[pin['path']]
            data=archive.read(row['archive_member']) if row['storage']=='archive' else (ROOT/pin['path']).read_bytes()
            assert hashlib.sha256(data).hexdigest()==pin['sha256']
            assert sha(ROOT/pin['path'])==pin['active_sha256']
            for contract in pin['contracts']:assert read(ROOT/contract)[pin['path']]==pin['sha256']
            pins.append(dict(path=pin['path'],historical_sha256=pin['sha256'],active_sha256=pin['active_sha256'],contracts=pin['contracts'],source_bytes_verified=True))
    assert len(pins)==11
    scope_before={p.relative_to(ROOT).as_posix() for folder in ('results','docs','examples') for p in (ROOT/folder).rglob('*') if p.is_file() and not p.is_relative_to(CAT)}
    assert scope_before==set(expected)|{p.relative_to(ROOT).as_posix() for p in A0.rglob('*') if p.is_file()}
    write(HERE/'preflight.json',dict(passed=True,identities=identities,A0_evidence_files_verified=len(a0_manifest['evidence']),stage6_evidence_files_verified=len(read(S6/'manifest.json')['files']),A0_inventory_files_verified=len(expected),stage6_protected_files_verified=len(protected),pins=pins,original_files_sha256=start))
    print('Preflight OK; catalog creation authorized checks passed.',flush=True)
    root_rows=read(A0/'root_results.json')
    assert len(root_rows)==20
    locked={'results/lsoda_validation.json','results/odeint_interface_baseline.npz'}
    pending=[r for r in root_rows if r['path'] not in locked];assert len(pending)==18
    target_set={r['path'] for r in root_rows}|{'results/retrospective_lsoda_validation'}
    # Reuse the verified A0 references; do not rescan/reclassify the whole project.
    refs=defaultdict(dict)
    with (A0/'references.csv').open(encoding='utf-8-sig',newline='') as f:
        for r in csv.DictReader(f):
            if r['target'] not in target_set:continue
            key=(r['source'],r['line'])
            if key not in refs[r['target']]:refs[r['target']][key]=dict(source=r['source'],line=int(r['line']),kinds=[],excerpt=r['excerpt'])
            refs[r['target']][key]['kinds'].append(r['kind'])
    groups={
        'A2-1':dict(title='Logs LSODA y RK4',destination='compartida/lsoda_20261105/ y compartida/rk4_20261105/',condition='Resolver consultas de docs/lsoda_migration.md, su patrón results/lsoda_*, y verificadores congelados que leen hashes por ruta antigua.'),
        'A2-2':dict(title='Logs solve_ivp',destination='compartida/solve_ivp_lsoda_20261105/',condition='Conservar referencias de docs/solve_ivp_lsoda_validation.md y docs/lsoda_closure_2026-11-05/classification_77.md; probar lectura de revisión histórica.'),
        'A2-3':dict(title='Logs retrospectivos',destination='retrospectivo_tr4/lsoda_20261105/',condition='Mantener enlace de docs/retrospective_lsoda_migration.md al log final; nunca trasladar ni dividir el directorio de nueve NPZ y summary.'),
        'A2-4':dict(title='JSON de comparación solve_ivp',destination='compartida/solve_ivp_lsoda_20261105/',condition='docs/validate_solve_ivp_lsoda.py escribe esta ruta directamente; docs/solve_ivp_lsoda_validation.md la enlaza. Compatibilidad de lectura y protección contra regeneración, sin ejecutar el validador.'),
        'A2-5':dict(title='Clasificación histórica de pruebas solve_ivp',destination='compartida/solve_ivp_lsoda_20261105/',condition='Preservar concordancia con solve_ivp_full_tests.txt y classification_77.md, multiconjunto de fallos y referencias de inventarios; no sustituir la línea base actual de 91 eventos.'),
        'A2-6':dict(title='Identidad de fuentes de migración',destination='compartida/lsoda_20261105/',condition='Conservar bytes y hashes internos de la revisión anterior; no regenerar contra fuentes activas. Mantener las referencias y el verificador histórico de rutas originales.')}
    reviewed=[]
    actual_uses={
        'results/solve_ivp_lsoda_validation.json':[dict(source='docs/validate_solve_ivp_lsoda.py',role='escritor_directo_ROOT_ruta; main genera simulaciones y sobrescribe JSON, no ejecutar'),dict(source='docs/solve_ivp_lsoda_validation.md',role='lector_documental_enlace_relativo')],
        'results/solve_ivp_test_classification.json':[dict(source='docs/solve_ivp_lsoda_validation.md',role='lector_documental_enlace_relativo'),dict(source='docs/lsoda_closure_2026-11-05/classification_77.md',role='fuente_de_clasificacion_historica')],
        'results/lsoda_current_sources.json':[dict(source='docs/solve_ivp_lsoda_validation.md',role='referencia_explicita_a_identidad_no_actualizada')]}
    reference_rows=[]
    for row in pending:
        name=Path(row['path']).name
        group='A2-3' if name.startswith('retrospective_') else 'A2-4' if name=='solve_ivp_lsoda_validation.json' else 'A2-5' if name=='solve_ivp_test_classification.json' else 'A2-6' if name=='lsoda_current_sources.json' else 'A2-2' if name.startswith('solve_ivp_') else 'A2-1'
        allrefs=list(refs[row['path']].values())
        for r in allrefs:
            source=r['source']
            r['reference_class']='A0_audit' if source.startswith('docs/remaining_organization_A0_') else 'frozen_evidence_or_verifier' if any(s in source for s in ('code_reorganization_','results_reorganization_','lsoda_closure_','test_separation_','historical_')) else 'documentary_reference' if source.endswith('.md') else 'source_or_other_metadata'
            reference_rows.append(dict(target=row['path'],**r))
        uses=list(actual_uses.get(row['path'],[]))
        if name in ('rk4_regression_tests.txt','lsoda_final_focused.txt','lsoda_differentiated_tests.txt','lsoda_scientific_tests.txt','lsoda_tr0_tests.txt','lsoda_full_tests.txt'):
            uses.append(dict(source='docs/lsoda_migration.md',role='referencia_documental_explicita_y_patron_results_lsoda'))
        if name in ('solve_ivp_focused_tests.txt','solve_ivp_full_tests.txt'):
            uses.append(dict(source='docs/solve_ivp_lsoda_validation.md',role='referencia_documental_explicita'))
        if name=='retrospective_lsoda_final_tests.txt':uses.append(dict(source='docs/retrospective_lsoda_migration.md',role='enlace_relativo_al_log_final'))
        # All 18 files have a real hash/path consumer, even without a production reader.
        uses.extend([dict(source='docs/code_reorganization_stage6_20261111/finalize.py',role='lector_dinamico_de_before_json_ROOT_p_hash; exige_ruta_fisica'),dict(source='docs/remaining_organization_A0_20261112/close_audit.py',role='lector_dinamico_de_stage6_before_json_ROOT_p_hash')])
        for use in uses:assert (ROOT/use['source']).is_file()
        manifests=sorted({r['source'] for r in allrefs if r['source'].endswith('.json')})
        reviewed.append(dict(original_path=row['path'],proposed_path=row['proposed_path'],group=group,size_bytes=row['size_bytes'],sha256=row['sha256'],risk='requiere compatibilidad; mantener físicamente mientras lectores congelados usen ROOT/ruta',actual_consumers=uses,reference_locations=allrefs,manifest_references=manifests,conditions=groups[group]['condition'],shared_conditions=['Mantener SHA-256, tamaño y bytes; sin regenerar resultados ni logs.','Inventarios de etapas 0–6 y A0 permanecen congelados; no sustituir sus rutas.','resolve_result_path y bind_tr4_result_references actuales no cubren estos traslados; no modificados en A1.','Un alias en JSON no satisface lectores ROOT/p ni Path.exists; sin copia/symlink no hay traslado compatible demostrado.','Si no se demuestra ejecución aislada del verificador contra la revisión/layout original, conservar y catalogar.'],executable_production_reader_found=bool(name=='solve_ivp_lsoda_validation.json'),production_reader_note='No se detectó lector productivo por archivo distinto del escritor indicado; esto no elimina consumidores históricos ni rutas dinámicas.'))
    assert Counter(r['group'] for r in reviewed)==Counter({'A2-1':8,'A2-2':3,'A2-3':4,'A2-4':1,'A2-5':1,'A2-6':1})
    write(HERE/'individual_review.json',reviewed)
    table(HERE/'A2_groups.csv',reviewed,['group','original_path','proposed_path','size_bytes','sha256','risk','actual_consumers','manifest_references','conditions','shared_conditions'])
    write(HERE/'A2_groups.json',dict(status='proposal_only_no_movement_authorized',groups=groups,files=reviewed,protected_exclusions=sorted(locked)+['results/retrospective_lsoda_validation/']))
    table(HERE/'references.csv',reference_rows,['target','source','line','kinds','reference_class','excerpt'])
    print('18 files reviewed individually; references retained.',flush=True)
    retro=[r for r in snapshot['files'] if r['path'].startswith('results/retrospective_lsoda_validation/')]
    assert len(retro)==10
    catalog_rows=[]
    for row in root_rows+retro:
        scope='retrospectivo_tr4' if 'retrospective_lsoda' in row['path'] else 'compartida'
        page=CAT/scope/'README.md'
        catalog_rows.append(dict(original_path=row['path'],catalog_page=page.relative_to(ROOT).as_posix(),relative_link=rel(ROOT/row['path'],page.parent),size_bytes=row['size_bytes'],sha256=row['sha256'],protected_location=row['path'] in locked or row['path'].startswith('results/retrospective_lsoda_validation/'),group=next((r['group'] for r in reviewed if r['original_path']==row['path']),None)))
    for scope in ('compartida','retrospectivo_tr4'):
        heading='Validación numérica compartida' if scope=='compartida' else 'Validación retrospectiva Tr4'
        intro='LSODA, solve_ivp, captura odeint y regresión RK4 de Tr0/Tr4/Tr6/Tr8. Los logs conservan los fallos de su revisión; no representan la línea base actual.' if scope=='compartida' else 'Motor reducido de reconstrucción Tr4 con nueve escenarios de betas fijas; no corresponde a una nueva calibración ni al paquete seleccionado F1/G. Los nueve NPZ y summary permanecen juntos.'
        lines=['# '+heading,'',intro,'','[Índice principal](../README.md). Las rutas siguientes enlazan los originales; no contienen copias.','', '| Evidencia original | Tamaño (bytes) | Grupo futuro | Ubicación protegida |','|---|---:|---|---|']
        for row in catalog_rows:
            if row['catalog_page']!='results/validacion_numerica/'+scope+'/README.md':continue
            lines.append(f"| [{Path(row['original_path']).name}]({row['relative_link']}) | {row['size_bytes']} | {row['group'] or 'sin traslado'} | {'sí' if row['protected_location'] else 'conservar en A1'} |")
        lines+=['','Los SHA-256 y rutas históricas completas se registran en [catalog.json](../catalog.json). Ninguna herramienta de validación debe ejecutarse para consultar este índice: algunas escriben en resultados originales.','']
        write(CAT/scope/'README.md','\n'.join(lines))
    write(CAT/'catalog.json',dict(schema_version=1,version='A1-20261112',purpose='Catalog links only; original scientific evidence unchanged',baseline='docs/remaining_organization_A0_20261112/manifest.json',entries=catalog_rows))
    write(CAT/'README.md','''# Catálogo de validación numérica

Este catálogo organiza el acceso a las evidencias existentes sin moverlas, copiarlas ni modificarlas. Fase A1, 12 de noviembre de 2026 (America/Hermosillo).

- [Compartida: LSODA, solve_ivp, odeint y RK4](compartida/README.md): validaciones transversales de los modelos.
- [Retrospectivo Tr4](retrospectivo_tr4/README.md): integrador de reconstrucción con betas fijas, nueve escenarios.
- [Inventario con rutas reales, tamaños y SHA-256](catalog.json).
- [Informe A1 y condiciones de A2](_auditoria_A1_20261112/informe.md).
- [Propuesta concreta de grupos A2](_auditoria_A1_20261112/A2_groups.csv).

## Rutas que permanecen físicamente protegidas

- [results/lsoda_validation.json](../lsoda_validation.json)
- [results/odeint_interface_baseline.npz](../odeint_interface_baseline.npz)
- [results/retrospective_lsoda_validation/](../retrospective_lsoda_validation/)

La prueba `test_migration_artifacts_are_not_relocated` exige su permanencia. Los otros 18 archivos sueltos también se conservan en A1; los grupos A2 son propuestas condicionadas a compatibilidad y nueva autorización. Los verificadores históricos leen rutas directamente; añadir una equivalencia no basta para trasladarlas.

No ejecutar validadores para consultar evidencia: algunos generan simulaciones y sobrescriben salidas históricas. Este catálogo no contiene calibraciones ni una nueva certificación numérica; reutiliza el cierre de etapa 6, con sus 91 eventos históricos documentados. Se mantienen las 49 referencias Tr6/Tr8, los paquetes F1/G, sus cuatro entradas temporales y las equivalencias actuales de resultados.
''')
    group_lines=['| Grupo | Archivos | Descripción |','|---|---:|---|']
    for group,data in groups.items():group_lines.append(f"| {group} | {sum(r['group']==group for r in reviewed)} | {data['title']} |")
    write(HERE/'informe.md','''# Informe A1: catálogo y protección

Estado: A1 completada; A2 no iniciada. Fecha: 12 de noviembre de 2026, America/Hermosillo.

Se creó únicamente el [catálogo de validación numérica](../README.md), sus índices compartido/retrospectivo y la evidencia propia A1. No se reorganizaron docs ni examples. No se movió, duplicó ni modificó ningún resultado original; tampoco se crearon enlaces simbólicos, accesos directos o nuevas ejecuciones científicas.

## Integridad de entrada

`preflight.json` verifica el inventario A0 completo de 3 617 archivos, las 22 evidencias del manifiesto A0, las 34 del cierre de etapa 6, los 3 981 archivos protegidos y las identidades activa (335 fuentes), histórica (140 fuentes archivadas más 104 canónicas) y recuperada (cinco revisiones). Las once fuentes F/G se contrastan con sus bytes históricos preservados, hashes activos y contratos originales; un hash aislado no se usa como sustituto de la fuente.

## Catálogo y protección

Los tres README ofrecen enlaces relativos a las ubicaciones reales de 30 archivos: veinte sueltos y diez dentro del paquete retrospectivo (nueve NPZ y summary). `catalog.json` conserva ruta histórica, índice consumidor, enlace, tamaño y SHA-256 por archivo. Los tres emplazamientos protegidos por `test_migration_artifacts_are_not_relocated` permanecen sin cambios. Ninguno de los otros 18 archivos se trasladó.

## Revisión individual y consumidores

`individual_review.json` revisa por separado los 18 archivos, con consumidores efectivos, referencias documentales y de manifiestos, ubicación propuesta, hashes, riesgo y condiciones. `references.csv` conserva archivo/línea de las referencias verificadas en A0, distinguiendo evidencia congelada de coincidencias candidatas por basename. El análisis se reutiliza después de comprobar los hashes del snapshot; no se rehízo la clasificación completa.

Además de los enlaces documentales de las migraciones, hay lectores reales construidos dinámicamente: `docs/code_reorganization_stage6_20261111/finalize.py` y `docs/remaining_organization_A0_20261112/close_audit.py` leen inventarios congelados y aplican `ROOT / p` y SHA-256. Los 18 archivos están cubiertos por esos inventarios. El validador solve_ivp escribe directamente `results/solve_ivp_lsoda_validation.json`; se registra como escritor, no como un lector de producción. Los otros validadores también tienen escrituras en evidencia protegida; no se ejecutó ninguno.

Por tanto, **ninguno de los 18 archivos es un traslado directo demostrado**. La ausencia de un import no elimina contratos de ubicación. Las referencias de `docs/lsoda_migration.md` incluyen también `results/lsoda_*`; hay que conservar el patrón de consulta y no solo enlaces individuales. El JSON de clasificación solve_ivp se relaciona con su log completo y con `docs/lsoda_closure_2026-11-05/classification_77.md`. Los hashes internos de `lsoda_current_sources.json` son una revisión antigua: no deben actualizarse al código activo.

## Grupos concretos propuestos para A2

'''+ '\n'.join(group_lines)+'''

Los destinos archivo por archivo y sus referencias están en `A2_groups.csv/.json`. Las rutas destino son propuestas; no se han creado carpetas de ejecuciones ni movido resultados. Los tres emplazamientos bloqueados quedan excluidos de esos grupos.

Para autorizar cualquier grupo deben preservarse bytes/tamaño y trazabilidad de ruta, sin modificar inventarios ni verificadores congelados. Una equivalencia externa solo funciona si el consumidor la aplica; no arregla `ROOT / p`, `exists()` ni los hashes de inventarios originales. Sin copias, symlinks o cambios a esos verificadores, un traslado físico en el workspace no preserva todavía esos procedimientos. Se recomienda continuar con catálogo si no se demuestra antes una reproducción aislada del layout original y una vía compatible de verificación histórica, sin regeneración científica. A1 no implementa ese mecanismo ni lo da por probado.

## Comprobaciones y límites

El finalizador congelado de etapa 6 también exige un conjunto exacto de archivos en results/. Esa condición describe el snapshot de cierre: la adición autorizada de este catálogo amplía ese conjunto sin cambiar los originales. No debe repetirse el finalizador de cierre como verificador del workspace ampliado. Para comprobar las identidades se usa verify_identity.py y para la protección de originales, los hashes y ubicaciones registrados en preflight.json y verification.json. Este límite debe distinguirse de una alteración científica o de la identidad activa, que no ocurrió.

`verification.json` registra todos los enlaces relativos comprobados, 30 originales referenciados y la comprobación posterior de archivos, tamaños y ubicaciones. `manifest.json` registra todos los archivos nuevos, incluidos los índices, con sus hashes. Se verificó que `resolve_result_path()` y `bind_tr4_result_references()` conservan exactamente sus bytes, mediante la identidad activa y el snapshot protegido.

No hubo simulaciones, calibraciones, optimización, semillas ni suite científica. Se reutiliza la certificación íntegra de etapa 6; no se presenta como una repetición A1 de F1/G o de las 49 referencias. Las rutas dinámicas registradas justifican la cautela; el análisis estático no prueba ausencia absoluta de otros consumidores. No se modificaron las expectativas de pruebas ni las APIs. Se detiene A1 y se requiere nueva autorización para A2.
''')
    # Verify every link in the new Markdown pages, including the audit report.
    links=[]
    for p in sorted(CAT.rglob('*.md')):
        for link in re.findall(r'\]\(([^)]+)\)',p.read_text(encoding='utf-8')):
            assert not Path(link).is_absolute() and '://' not in link and '\\' not in link,link
            target=(p.parent/link).resolve();assert target.is_relative_to(ROOT) and target.exists(),(p,link)
            links.append(dict(page=p.relative_to(ROOT).as_posix(),link=link,resolved=target.relative_to(ROOT).as_posix()))
    for row in catalog_rows:
        p=ROOT/row['original_path'];assert p.stat().st_size==row['size_bytes'] and sha(p)==row['sha256']
    changes=[name for name,h in start.items() if not (ROOT/name).is_file() or sha(ROOT/name)!=h]
    assert not changes,changes
    scope_after={p.relative_to(ROOT).as_posix() for folder in ('results','docs','examples') for p in (ROOT/folder).rglob('*') if p.is_file() and not p.is_relative_to(CAT)}
    assert scope_after==scope_before
    for name,row in a0_manifest['evidence'].items():assert sha(A0/name)==row['sha256']
    assert verifier.verify_active(S6/'active_identity.json',ROOT)['passed']
    write(HERE/'verification.json',dict(passed=True,links_verified=links,original_catalog_files_verified=len(catalog_rows),pending_files_individually_reviewed=18,protected_paths=['results/lsoda_validation.json','results/odeint_interface_baseline.npz','results/retrospective_lsoda_validation/'],original_files_checked_before_after=len(start),stage6_protected_files=3981,A0_inventory_files=3617,original_files_changed=changes,original_file_locations_unchanged=True,source_implementations_unchanged=True,A0_manifest_unchanged=True,moves=0,simulations=0,optimizations=0,seed_generation=0,docs_examples_reorganized=False,A2_started=False))
    files={p.relative_to(ROOT).as_posix():dict(size_bytes=p.stat().st_size,sha256=sha(p)) for p in sorted(CAT.rglob('*')) if p.is_file()}
    write(HERE/'manifest.json',dict(version='remaining-organization-A1-20261112',status='A1_complete_pending_review',baseline_A0_manifest_sha256=sha(A0/'manifest.json'),baseline_stage6_identity_sha256=sha(S6/'active_identity.json'),new_files=files,self_excluded=True,historical_referenced_paths=[r['original_path'] for r in catalog_rows],moves=0,A2_started=False))
    print(json.dumps(dict(passed=True,catalog_files=4,evidence_files=len(files)-4,links=len(links),original_files=len(catalog_rows),reviewed_files=18,moves=0,A2_started=False)),flush=True)

if __name__=='__main__':main()
