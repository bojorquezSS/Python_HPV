"""A2 logical closure only: stdlib reads and new closure evidence; no moves."""
from collections import Counter
import hashlib
import importlib.util
import json
from pathlib import Path
import re

HERE=Path(__file__).resolve().parent
CAT=HERE.parent
ROOT=HERE.parents[2]
A1=CAT/'_auditoria_A1_20261112'
S0=ROOT/'docs/code_reorganization_stage0_20261111'
S6=ROOT/'docs/code_reorganization_stage6_20261111'

def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(name,value):
    with (HERE/name).open('x',encoding='utf-8',newline='\n') as f:
        f.write(value if isinstance(value,str) else json.dumps(value,ensure_ascii=False,indent=2)+'\n')

def main():
    delivery=read(A1/'manifest_delivery_v2.json')
    preserved={name:row['sha256'] for name,row in delivery['files'].items()}
    preserved[(A1/'manifest_delivery_v2.json').relative_to(ROOT).as_posix()]=sha(A1/'manifest_delivery_v2.json')
    for name,row in delivery['files'].items():
        p=ROOT/name;assert p.is_file() and sha(p)==row['sha256'] and p.stat().st_size==row['size_bytes'],name
    initial=read(A1/'manifest.json')
    for name,h in [('docs/remaining_organization_A0_20261112/manifest.json',initial['baseline_A0_manifest_sha256']),('docs/code_reorganization_stage6_20261111/active_identity.json',initial['baseline_stage6_identity_sha256'])]:
        assert sha(ROOT/name)==h;preserved[name]=h
    # Focused identity checks only; no repeat of the 4,021-file audit or scientific suite.
    spec=importlib.util.spec_from_file_location('a2_identity',S0/'verify_identity.py')
    identity=importlib.util.module_from_spec(spec);spec.loader.exec_module(identity)
    identities=dict(active=identity.verify_active(S6/'active_identity.json',ROOT),historical=identity.verify_historical(S0/'historical_identity.json',ROOT),recovered=identity.verify_historical(S0/'recovered_historical_identity.json',ROOT))
    assert all(v['passed'] for v in identities.values()),identities
    catalog=read(CAT/'catalog.json');assert len(catalog['entries'])==30
    checked=[]
    for row in catalog['entries']:
        original=ROOT/row['original_path'];page=ROOT/row['catalog_page']
        assert original.is_file() and not original.is_symlink()
        assert original.stat().st_size==row['size_bytes'] and sha(original)==row['sha256']
        assert (page.parent/row['relative_link']).resolve()==original.resolve()
        assert ']('+row['relative_link']+')' in page.read_text(encoding='utf-8')
        checked.append(row|dict(exists=True,size_verified=True,sha256_verified=True,link_resolves_to_original=True))
        preserved[row['original_path']]=row['sha256']
    root_files={p.relative_to(ROOT).as_posix() for p in (ROOT/'results').iterdir() if p.is_file()}
    expected_root={r['original_path'] for r in checked if Path(r['original_path']).parent==Path('results')}
    assert len(expected_root)==20 and root_files==expected_root
    retro=ROOT/'results/retrospective_lsoda_validation'
    assert {p.relative_to(ROOT).as_posix() for p in retro.rglob('*') if p.is_file()}=={r['original_path'] for r in checked if r['original_path'].startswith('results/retrospective_lsoda_validation/')}
    assert len(list(retro.glob('*.npz')))==9 and (retro/'summary.json').is_file()
    plan=read(A1/'A2_groups.json');assert len(plan['files'])==18 and len(plan['groups'])==6
    groups=[]
    for key,group in plan['groups'].items():
        files=[dict(original_path=r['original_path'],current_path=r['original_path'],size_bytes=r['size_bytes'],sha256=r['sha256'],previously_proposed_path=r['proposed_path'],actual_consumers=r['actual_consumers'],manifest_references=r['manifest_references']) for r in plan['files'] if r['group']==key]
        groups.append(dict(group=key,title=group['title'],status='conservados por compatibilidad histórica',physical_move=False,files=files,dependencies=group['condition'],reason='Inventarios congelados y verificadores construyen ROOT / ruta y verifican SHA-256; conservar la ubicación mantiene reproducibilidad y enlaces históricos sin fachadas, copias ni cambios de expectativas.',previous_destinations_are_not_pending_moves=True))
    assert sum(len(g['files']) for g in groups)==18
    write('group_dispositions.json',dict(status='organizacion_logica_terminada',supersedes_move_proposal_only=True,A1_evidence_unchanged=True,groups=groups,other_protected_paths=['results/lsoda_validation.json','results/odeint_interface_baseline.npz','results/retrospective_lsoda_validation/']))
    table=['| Grupo | Archivos | Decisión y dependencia |','|---|---:|---|']
    for g in groups:table.append(f"| {g['group']} — {g['title']} | {len(g['files'])} | Conservados por compatibilidad histórica. {g['dependencies']} |")
    names='\n'.join('- `'+name+'`' for name in sorted(root_files))
    write('README.md','''# Cierre A2: organización lógica de results/

Fecha: 12 de noviembre de 2026, America/Hermosillo. **Organización temática terminada; cero movimientos físicos.** B0 no iniciada.

Se conserva íntegra la fase A1. El [catálogo principal](../README.md) mantiene sus ámbitos [compartida](../compartida/README.md) y [retrospectivo Tr4](../retrospectivo_tr4/README.md). Sus enlaces relativos permiten consultar los 30 archivos originales en sus ubicaciones físicas: veinte archivos sueltos y un paquete retrospectivo con nueve NPZ y summary.json. No hay copias científicas, symlinks ni accesos directos.

## Decisión definitiva sobre los seis grupos

'''+ '\n'.join(table)+'''

Todos los grupos quedan **conservados por compatibilidad histórica**. Sus destinos físicos propuestos en A1 dejan de ser traslados pendientes; A1 permanece como evidencia de la propuesta anterior y esta decisión de cierre la sustituye exclusivamente en ese punto. [group_dispositions.json](group_dispositions.json) registra cada uno de los 18 archivos con ubicación conservada, hash, tamaño, consumidores y referencias a manifiestos.

Los verificadores congelados de etapa 6/A0 leen rutas desde inventarios y aplican ROOT / ruta. Las referencias documentales incluyen enlaces individuales y patrones results/lsoda_*. El JSON de comparación solve_ivp tiene un escritor con ruta directa; su herramienta no se ejecutó. La clasificación de fallos y la identidad de fuentes conservan revisiones históricas, sin actualizar hashes internos ni equipararlas con la línea base actual. Mantener las ubicaciones evita modificar lectores, inventarios, documentos o expectativas.

Además, results/lsoda_validation.json, results/odeint_interface_baseline.npz y results/retrospective_lsoda_validation/ siguen físicamente protegidos por test_migration_artifacts_are_not_relocated. El directorio retrospectivo se mantiene íntegro, no se reparte entre ejecuciones ni se mueve a Tr4/retrospectivo/.

## Los veinte archivos que permanecen en la raíz

'''+names+'''

## Verificación y alcance

Se comprobaron los 30 originales contra catalog.json: ubicación, existencia, tamaño, SHA-256 y presencia/resolución de su enlace relativo en el índice correspondiente. También se comprobaron los enlaces Markdown de los índices y del informe A1, y las huellas de las 16 evidencias/índices registradas por el manifiesto A1 de entrega. Ese manifiesto se conserva, sin cambiar sus estados históricos ni sobrescribirlo.

Se verificaron las identidades histórica, recuperada y activa de etapa 6 con el verificador existente. No se repitieron la auditoría completa A0/A1, simulaciones, suite, calibraciones, optimizaciones, semillas ni validadores con escrituras. Las comprobaciones previas de las once fuentes F/G, paquetes seleccionados, 49 referencias Tr6/Tr8 y equivalencias de rutas se conservan como evidencia A1; este cierre no modifica esos archivos ni presenta una nueva comprobación numérica.

Los resolutores resolve_result_path() y bind_tr4_result_references() no se modifican, ni se cambian código científico, resultados, contratos, manifiestos congelados o pruebas. Solo se añaden archivos de cierre en esta subcarpeta; docs/ y examples/ permanecen intactos. [verification.json](verification.json) registra las comprobaciones nuevas y [manifest.json](manifest.json) las huellas de esta entrega.
''')
    # Link checks include the unchanged A1 Markdown. Output paths are already known;
    # verification and manifest are written below, so only their two local links are deferred.
    links=[]
    pages=[CAT/'README.md',CAT/'compartida/README.md',CAT/'retrospectivo_tr4/README.md',A1/'informe.md',HERE/'README.md']
    deferred={HERE/'verification.json',HERE/'manifest.json'}
    for page in pages:
        for url in re.findall(r'\]\(([^)]+)\)',page.read_text(encoding='utf-8')):
            assert not Path(url).is_absolute() and '://' not in url and '\\' not in url
            destination=(page.parent/url).resolve()
            assert destination.is_relative_to(ROOT) and (destination.exists() or destination in deferred),(page,url)
            links.append(dict(page=page.relative_to(ROOT).as_posix(),relative_link=url,current_target=destination.relative_to(ROOT).as_posix()))
    assert all(sha(ROOT/name)==h for name,h in preserved.items())
    write('verification.json',dict(passed=True,identities=identities,A1_delivery_manifest_sha256=sha(A1/'manifest_delivery_v2.json'),A1_registered_files_verified=16,A1_files_changed=[],originals=checked,root_files_preserved=sorted(root_files),retrospective_directory_files_preserved=10,links=links,groups_closed=6,groups_status='conservados por compatibilidad histórica',originals_changed=0,physical_moves=0,scientific_file_copies=0,symlinks_created=0,simulations=0,calibrations=0,optimizations=0,seeds=0,extensive_audit_repeated=False,docs_examples_reorganized=False,B0_started=False))
    files={p.relative_to(ROOT).as_posix():dict(sha256=sha(p),size_bytes=p.stat().st_size) for p in sorted(HERE.iterdir()) if p.is_file()}
    write('manifest.json',dict(version='remaining-organization-A2-logical-closure-20261112',status='organizacion_logica_results_cerrada',new_files=files,self_excluded=True,A1_manifest_preserved_sha256=sha(A1/'manifest_delivery_v2.json'),historical_referenced_paths=[r['original_path'] for r in checked],physical_moves=0,B0_started=False))
    assert all((ROOT/r['current_target']).exists() for r in links)
    assert all(sha(ROOT/name)==v['sha256'] for name,v in read(HERE/'manifest.json')['new_files'].items())
    assert all(sha(ROOT/name)==h for name,h in preserved.items())
    print(json.dumps(dict(passed=True,originals_verified=len(checked),catalog_links_verified=len(links),groups_closed=len(groups),physical_moves=0,A1_changes=0,B0_started=False)))

if __name__=='__main__':main()
