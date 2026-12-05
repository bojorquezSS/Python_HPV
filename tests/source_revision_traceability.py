"""Read-only evidence classification; documentation never grants approval.

The assessed scope is the 33 audited post-relocation conflicts and new_python CI.
All collector expectations and original failure IDs remain separately available.
No archived source is imported or executed. Missing evidence remains pending.
"""
import ast
from collections import Counter
from copy import deepcopy
import hashlib
import json
from pathlib import Path
import re

from integrity_catalog import ROOT, collect

LEDGER = 'tests/fixtures/initial_conditions_reorganization/source_lineage.json'
AUDIT = 'docs/integrity_audit_2026-11-03/informe.md'
LOG = 'docs/constant_population_differentiated_2026-11-03/full_tests.json'
RECOVERED = {
    'src/hpv/data/inputs.py': 'tests/fixtures/waning_month61/before_python/data/inputs.py',
    'src/hpv/data/provenance.py': 'tests/fixtures/waning_month61/before_python/data/provenance.py',
    'src/hpv/data/recalculate.py': 'tests/fixtures/waning_month61/before_python/data/recalculate.py',
    'src/hpv/models/tr6/parameters.py': 'tests/fixtures/waning_scientific_20261028/before/python/models/tr6/parameters.py',
    'src/hpv/models/tr0/__init__.py': 'C:/Users/bojor/AppData/Roaming/Code/User/History/17d4fb9b/t1Yk.py',
    'src/hpv/data/__init__.py': 'C:/Users/bojor/AppData/Roaming/Code/User/History/-3874ec08/h1ae.py',
}
DOCS = {
    'docs/waning_month61.md': (
        '4bc1e3a63c9126ff4c517077e3f4a7d071e2677ced5dd582415379cd3d0a6365',
        'En recalculate solo cambian las dos selecciones de K.'),
    'docs/waning_scientific_corrections.md': (
        'f279cac440577643e66018c899b2b613f7175a63589b60a1d692a7c3c0649f64',
        'Se corrige únicamente C16=17861 en los títulos de ajuste'),
    'docs/tr6_formulation.md': (
        'ad64c5e530ac9b5efe709007493d5c9c2f9a0c19894b0ada813baf756ef7cb96',
        'J_d reutiliza pf.d central, con muC una sola vez.'),
}


# Identify an expectation by its complete origin, not just the current path.
def expectation_id(record):
    return json.dumps([record.get(k) for k in
        ('manifest', 'section', 'stage', 'path', 'expected_sha256')], ensure_ascii=True)


# Exclude only Python docstrings and comments, preserving executable literals and names.
def executable_ast(raw):
    tree = ast.parse(raw)
    class WithoutDocstrings(ast.NodeTransformer):
        # Only the initial string of a module/class/function is a docstring.
        def visit(self, node):
            node = super().visit(node)
            if isinstance(node, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
                if node.body and isinstance(node.body[0], ast.Expr) and isinstance(
                        node.body[0].value, ast.Constant) and isinstance(node.body[0].value.value, str):
                    node.body = node.body[1:]
            return node
    return ast.dump(WithoutDocstrings().visit(tree), include_attributes=False)


# Read evidence without letting a missing candidate interrupt other expectations.
def read_evidence(root, path, expected=None, quote=None):
    result = dict(path=str(path), status='unavailable', sha256=None)
    try:
        raw = (Path(root)/path).read_bytes()
        result['sha256'] = hashlib.sha256(raw).hexdigest()
        if expected is not None and result['sha256'] != expected:
            result.update(status='hash_mismatch', reason='Candidate is not the exact expected version.')
        elif quote is not None and quote not in raw.decode('utf-8-sig'):
            result.update(status='quote_missing', reason='Required documentary passage is absent.')
        else:
            result['status'] = 'verified'
        return result, raw
    except (OSError, ValueError, UnicodeError) as exc:
        result['reason'] = type(exc).__name__ + ': ' + str(exc)
        return result, None


# Classification is evidence, not authorization or a passed historical assertion.
def classify_revision(record, root, evidence=None):
    evidence = evidence or {}
    result = dict(expectation=deepcopy(record), expectation_id=expectation_id(record),
                  category=None, traceability_status='pending', authorization='not_established',
                  full_historical_chain='not_established', evidence=[], executable_equal=None,
                  historical_candidate_available=False, exact_historical_version_available=False)
    previous = evidence.get('previous')
    if not previous:
        result.update(category='E', reason='Exact historical content has not been recovered in the assessed evidence.')
        return result
    old, old_raw = read_evidence(root, previous, record['expected_sha256'])
    result['historical_candidate_available'] = old_raw is not None
    result['exact_historical_version_available'] = old['status'] == 'verified'
    result['evidence'].append(dict(role='historical_source', **old))
    if old['status'] != 'verified':
        result.update(category='E', reason='Historical candidate is absent, unreadable, or has a different hash.')
        return result
    current, current_raw = read_evidence(root, record['path'], record.get('actual_sha256'))
    result['evidence'].append(dict(role='current_source', **current))
    if current['status'] != 'verified' or current_raw is None:
        result['reason'] = 'Current content could not be verified against the collector observation.'
        return result
    if old_raw == current_raw:
        result.update(traceability_status='identical_content', reason='No byte difference to classify as A–D.')
        return result
    try:
        equal = executable_ast(old_raw) == executable_ast(current_raw)
    except (SyntaxError, ValueError, UnicodeError) as exc:
        result['reason'] = 'Executable comparison unavailable: '+str(exc)
        return result
    result['executable_equal'] = equal
    if equal:
        result.update(category='A', traceability_status='documentary_delta_demonstrated',
                      reason='Exact historical source and identical executable AST excluding only docstrings/comments.')
        return result
    scientific = evidence.get('scientific', {})
    documents = scientific.get('documents', [])
    verified = []
    for item in documents:
        info, _ = read_evidence(root, item['path'], item['sha256'], item['quote'])
        verified.append(info['status'] == 'verified')
        result['evidence'].append(dict(role='scientific_documentation', quote=item['quote'], **info))
    bound = (scientific.get('before_sha256') == record['expected_sha256'] and
             scientific.get('after_sha256') == record['actual_sha256'])
    if bound and verified and all(verified):
        result.update(category='C', traceability_status='scientific_change_documented',
                      reason=scientific.get('description', 'Documented scientific change on an exact source pair.'))
    else:
        result['reason'] = 'Exact sources differ executably; documentation for this exact pair is insufficient.'
    # No complete relocation proof or explicit nonauthorization determination is
    # supplied in this scope. Never infer B/D from a filename, a note, or silence.
    return result


# Read the audited table for pair binding and explanatory evidence, not as a verdict.
def audit_rows(root):
    text = (Path(root)/AUDIT).read_text(encoding='utf-8')
    table = text.split('## 4. Tabla completa de los 33 conflictos', 1)[1].split('### 4.1', 1)[0]
    rows = {}
    for line in table.splitlines():
        match = re.match(r'^\| `([^`]+)` \| `([a-f0-9]{64})` \| `([a-f0-9]{64})` \| (.*?) \| (.*?) \| \*\*([A-E])\*\* \|$', line)
        if match:
            path, before, after, delta, evidence, category = match.groups()
            rows[path] = dict(before=before, after=after, delta=delta,
                              cited_evidence=evidence, audited_category=category)
    return rows


# Keep original IDs with origin links; shared causes never merge expectations.
def original_failure_links(catalog, failures):
    origins = {
        1: ('demography/manifest.json', 'workspace'),
        3: ('initial_conditions_reorganization/manifest.json', 'before_python_sha256/src/hpv/models/'),
        4: ('initial_conditions_reorganization/source_lineage.json', ''),
        10: ('demography/manifest.json', 'workspace'),
        11: ('tr0/manifest.json', ''), 12: ('tr0_diagnostics/manifest.json', ''),
        13: ('tr0_main/manifest.json', ''), 14: ('tr0_plotting/manifest.json', ''),
        15: ('tr6/manifest.json', ''), 16: ('tr8/manifest.json', ''),
        18: ('utils/manifest.json', ''),
        20: ('waning_scientific_20261028/manifest.json', 'workspace'),
        25: ('waning_month61/audit_before.json', 'before_python_sha256/'),
        26: ('waning_scientific_20261028/audit_before.json', 'python_before/src/hpv/models/'),
    }
    output = []
    for index, failure in enumerate(failures, 1):
        selection = origins.get(index)
        if 5 <= index <= 9 or 21 <= index <= 24:
            module = re.search(r"module='([^']+)'", failure).group(1)
            selection = ('projections/manifest.json' if index <= 9 else 'waning/manifest.json',
                         'unchanged_modules/'+module)
        links = []
        if selection:
            manifest, section = selection
            links = [expectation_id(r) for r in catalog['records'] if
                     r['manifest'] == 'tests/fixtures/'+manifest and section in r['section']]
        output.append(dict(number=index, original_failure_id=failure, status='pending_original_review',
                           expectation_ids=links,
                           association='origin_inventory; not proof that every entry caused the original failure' if selection else
                           'documentary/AST contract; no equivalent whole-file hash expectation',
                           resolved=False))
    return output


# Assess only the requested 34 source pairs; retain every other stage unchanged.
def build_traceability(root=ROOT):
    root = Path(root).resolve()
    catalog = collect(root)
    audited = audit_rows(root)
    target = [r for r in catalog['records'] if r['manifest'] == LEDGER and
              ((r['section'].startswith('python/') and r['stage'] == 'after') or
               r['section'].startswith('new_python/')) and r['status'] != 'passed']
    classified = []
    for record in target:
        row = audited.get(record['path'])
        evidence = {'previous': RECOVERED.get(record['path'])}
        if row and record['path'] in ('src/hpv/data/provenance.py', 'src/hpv/data/recalculate.py',
                                      'src/hpv/models/tr6/parameters.py'):
            docs = ['docs/tr6_formulation.md'] if '/tr6/' in record['path'] else ['docs/waning_month61.md']
            if record['path'].endswith('provenance.py'):
                docs.append('docs/waning_scientific_corrections.md')
            evidence['scientific'] = dict(before_sha256=row['before'], after_sha256=row['after'],
                description=row['delta'], documents=[dict(path=p, sha256=DOCS[p][0], quote=DOCS[p][1]) for p in docs])
        item = classify_revision(record, root, evidence)
        item['audit_context'] = row
        # These are contextual notes, never recovered contents or an approval.
        item['cause_group'] = ('documentary' if item['category'] == 'A' else
                               'documented_scientific' if item['category'] == 'C' else
                               'missing_exact_historical_content' if item['category'] == 'E' else 'pending_evidence')
        classified.append(item)
    classified.sort(key=lambda x: x['expectation_id'])
    failures = json.loads((root/LOG).read_text(encoding='utf-8'))['failures']
    original = original_failure_links(catalog, failures)
    groups = {}
    for r in catalog['records']:
        key = (r['path'], r.get('expected_sha256'))
        groups.setdefault(key, []).append(expectation_id(r))
    baseline = root/'docs/baseline_tr6_tr8_2026-11-03/manifest.json'
    baseline_info, raw = read_evidence(root, baseline.relative_to(root).as_posix())
    claim = json.loads(raw)['historical_continuity_claim'] if raw is not None else None
    return dict(classified=classified, counts=dict(sorted(Counter(x['category'] or 'pending' for x in classified).items())),
                expectations=catalog['records'], collector_coverage=catalog['manifests'],
                original_failures=original,
                shared_expectations=[dict(path=p, expected_sha256=h, expectation_ids=ids)
                                     for (p, h), ids in sorted(groups.items(), key=lambda pair: str(pair[0]))],
                baseline=dict(evidence=baseline_info, role='independent_current_reference',
                              historical_continuity_claim=claim, continuity_edge_created=False),
                limitations=['Only requested audited post-relocation/new_python conflicts are classified A–E.',
                             'Other expectations remain intact and unclassified; different stages are not interchangeable.',
                             'No full relocation proof or formal nonauthorization finding: B/D are not inferred.',
                             'Scientific documentation is not formal approval; all approvals remain not established.',
                             'No historical search beyond the six explicitly recovered source locations.'])


if __name__ == '__main__':
    result = build_traceability()
    print(json.dumps(result, ensure_ascii=True, sort_keys=True, indent=2))
    # Pending records remain non-success, independently of unit-test success.
    raise SystemExit(1 if result['classified'] else 0)
