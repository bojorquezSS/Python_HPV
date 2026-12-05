"""Preserve the initial A1 evidence revision and seal the annotated delivery."""
import hashlib
import json
from pathlib import Path
import zipfile

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
CAT=HERE.parent

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_text(encoding='utf-8'))
def write(p,value):
    with p.open('x',encoding='utf-8',newline='\n') as f:
        f.write(value if isinstance(value,str) else json.dumps(value,ensure_ascii=False,indent=2)+'\n')

def main():
    first=read(HERE/'manifest.json');revisions={}
    for name,row in first['new_files'].items():
        p=ROOT/name
        if sha(p)==row['sha256']:continue
        assert p.name in ('build_catalog.py','informe.md'),name
        text=p.read_text(encoding='utf-8')
        start=text.index('El finalizador congelado de etapa 6 también exige')
        end=text.index('\n\n',start)+2
        previous=(text[:start]+text[end:]).encode('utf-8')
        assert hashlib.sha256(previous).hexdigest()==row['sha256'] and len(previous)==row['size_bytes'],name
        revisions[name]=previous
    assert len(revisions)==2
    with zipfile.ZipFile(HERE/'initial_A1_evidence_sources.zip','x',zipfile.ZIP_DEFLATED) as archive:
        for name,data in revisions.items():archive.writestr(name,data)
    with zipfile.ZipFile(HERE/'initial_A1_evidence_sources.zip') as archive:
        for name in revisions:assert hashlib.sha256(archive.read(name)).hexdigest()==first['new_files'][name]['sha256']
    write(HERE/'manifest_revision_note.md','''# Revisión del sello de entrega A1

El manifiesto inicial se conserva en manifest.json. Después de su generación se añadió al informe y a su generador una nota sobre el conjunto exacto de resultados exigido por el finalizador congelado de etapa 6. La comprobación independiente detectó esas dos diferencias antes de entregar A1.

initial_A1_evidence_sources.zip conserva los bytes exactos de ambas fuentes anteriores, contrastados con los SHA-256 y tamaños del manifiesto inicial. Los otros diez archivos registrados por ese manifiesto no cambiaron.

El manifiesto vigente de entrega es manifest_delivery_v2.json: registra las fuentes actuales, el manifiesto inicial, las fuentes preservadas y esta explicación. Ningún archivo original anterior a A1 fue modificado. La revisión afecta exclusivamente a nueva documentación y su generador de evidencia A1; no a implementaciones científicas, resultados ni identidades anteriores.
''')
    # The scientific/originals check is unchanged; validate all original byte hashes again.
    originals=read(HERE/'preflight.json')['original_files_sha256']
    assert all((ROOT/name).is_file() and sha(ROOT/name)==h for name,h in originals.items())
    a0=ROOT/'docs/remaining_organization_A0_20261112'
    assert all(sha(a0/name)==v['sha256'] for name,v in read(a0/'manifest.json')['evidence'].items())
    files={p.relative_to(ROOT).as_posix():dict(sha256=sha(p),size_bytes=p.stat().st_size) for p in sorted(CAT.rglob('*')) if p.is_file()}
    write(HERE/'manifest_delivery_v2.json',dict(version='remaining-organization-A1-20261112-delivery-v2',status='A1_complete_pending_review',supersedes_delivery_manifest='manifest.json',initial_revision_sources='initial_A1_evidence_sources.zip',files=files,self_excluded=True,original_files_verified=len(originals),original_changes=[],historical_referenced_paths=first['historical_referenced_paths'],moves=0,A2_started=False))
    current=read(HERE/'manifest_delivery_v2.json')
    assert all(sha(ROOT/name)==row['sha256'] and (ROOT/name).stat().st_size==row['size_bytes'] for name,row in current['files'].items())
    print(json.dumps(dict(passed=True,delivery_manifest='manifest_delivery_v2.json',files=len(files),initial_revisions_preserved=len(revisions),original_files_verified=len(originals),moves=0,A2_started=False)))

if __name__=='__main__':main()
