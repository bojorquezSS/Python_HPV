"""Independent arithmetic and preservation audit of the archive-only comparison."""
from hpv.utils.result_paths import resolve_result_path
from pathlib import Path
import argparse
import ast
import csv
import hashlib
import json
import math

from PIL import Image

ROOT=Path(__file__).resolve().parents[1]
OUT=resolve_result_path(ROOT/'results/tr4_E2_F2_trajectory_comparison', prefer_existing=True)
REPORT=ROOT/'docs/tr4_E2_F2_trajectory_comparison.md'


def read(name):
    with (OUT/name).open(encoding='utf-8',newline='') as h:return list(csv.DictReader(h))


def load(path):return json.loads(path.read_text(encoding='utf-8'))
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def close(a,b):assert math.isclose(float(a),float(b),rel_tol=1e-12,abs_tol=1e-10),(a,b)


def save_csv(name,columns,rows):
    with (OUT/name).open('x',encoding='utf-8',newline='') as h:
        writer=csv.writer(h);writer.writerow(columns);writer.writerows(rows)


def audit(summary_only=False):
    provenance=load(OUT/'provenance.json')
    for name,h in provenance['source_sha256'].items():assert sha(ROOT/name)==h
    annual=read('annual_level_errors.csv');assert len(annual)==64
    indexed={(v['model'],int(v['year']),v['indicator']):v for v in annual}
    sources={}
    for m,directory in provenance['source_directories'].items():
        with (Path(directory)/'annual_predictions_2016_2023.csv').open(encoding='utf-8') as h:rows=list(csv.DictReader(h))
        sources[m]={(int(v['year']),v['indicator']):v for v in rows}
        for v in rows:
            actual=indexed[m,int(v['year']),v['indicator']]
            close(actual['predicted_cases'],v['predicted']);assert actual['SICAM_cases']==v['observed']
    assert sum(bool(v['SICAM_cases']) for v in annual)==62
    for v in annual:
        if v['SICAM_cases']:
            error=float(v['predicted_cases'])-float(v['SICAM_cases'])
            close(v['signed_error_cases'],error);close(v['absolute_error_cases'],abs(error))
    pairs=read('interannual_changes_long.csv');assert len(pairs)==54
    for v in pairs:
        y,p=int(v['year']),int(v['previous_year']);assert y-p==1 and y>=2017
        if v['indicator']=='CC':assert y>=2018
        before=indexed[v['model'],p,v['indicator']];after=indexed[v['model'],y,v['indicator']]
        dp=float(after['predicted_cases'])-float(before['predicted_cases'])
        do=float(after['SICAM_cases'])-float(before['SICAM_cases'])
        ro=100*do/float(before['SICAM_cases']);rp=100*dp/float(before['predicted_cases'])
        close(v['SICAM_change_cases'],do);close(v['predicted_change_cases'],dp)
        close(v['absolute_change_error_cases'],abs(dp-do));close(v['amplitude_only_error_cases'],abs(abs(dp)-abs(do)))
        close(v['absolute_growth_error_pp'],abs(rp-ro))
        sign=lambda x:1 if x>0 else -1 if x<0 else 0
        assert (v['direction_agrees']=='True')==(sign(do)==sign(dp))
    level=read('level_metrics.csv');shape=read('shape_metrics.csv');level_map={};tallies=[];pointwise=[];decomposition=[]
    for indicator in ('HPV_f','LSIL','HSIL','CC'):
        counts={'E2':0,'F2':0,'Empate':0}
        for year in range(2016,2024):
            a,b=indexed['E2',year,indicator],indexed['F2',year,indicator]
            if a['SICAM_cases']:
                aa,bb=float(a['absolute_error_cases']),float(b['absolute_error_cases'])
                preferred='E2' if aa<bb else 'F2' if bb<aa else 'Empate';counts[preferred]+=1
            else:preferred='Sin observación'
            pointwise.append([year,indicator,a['SICAM_cases'],a['predicted_cases'],b['predicted_cases'],a['absolute_error_cases'],b['absolute_error_cases'],preferred])
        tallies.append([indicator,sum(counts.values()),counts['E2'],counts['F2'],counts['Empate']])
        for model in ('E2','F2'):
            rows=[v for v in annual if v['model']==model and v['indicator']==indicator and v['SICAM_cases']]
            error=[float(v['predicted_cases'])-float(v['SICAM_cases']) for v in rows]
            item=next(v for v in level if v['model']==model and v['indicator']==indicator)
            close(item['RMSE_cases'],math.sqrt(math.fsum(e*e for e in error)/len(error)))
            close(item['MAE_cases'],math.fsum(abs(e) for e in error)/len(error))
            level_map[model,indicator]=item
            pr=[v for v in pairs if v['model']==model and v['indicator']==indicator]
            sm=next(v for v in shape if v['model']==model and v['indicator']==indicator)
            close(sm['MAE_interannual_change_cases'],math.fsum(float(v['absolute_change_error_cases']) for v in pr)/len(pr))
            close(sm['MAE_interannual_growth_pp'],math.fsum(float(v['absolute_growth_error_pp']) for v in pr)/len(pr))
            assert int(sm['direction_concordant'])==sum(v['direction_agrees']=='True' for v in pr)
    totals={m:math.fsum(float(v['archived_J_bal_contribution']) for v in level if v['model']==m) for m in ('E2','F2')}
    total_gain=totals['E2']-totals['F2']
    for j in ('HPV_f','LSIL','HSIL','CC'):
        old=float(level_map['E2',j]['archived_J_bal_contribution']);new=float(level_map['F2',j]['archived_J_bal_contribution'])
        decomposition.append([j,old,new,old-new,100*(old-new)/total_gain])
    if not (OUT/'pointwise_level_comparison.csv').exists():
        save_csv('pointwise_level_comparison.csv',['year','indicator','SICAM_cases','E2_cases','F2_cases','E2_absolute_error_cases','F2_absolute_error_cases','closer_in_level'],pointwise)
        save_csv('pointwise_level_summary.csv',['indicator','observed_years','E2_closer_years','F2_closer_years','tied_years'],tallies)
        save_csv('objective_difference_decomposition.csv',['indicator','E2_J_bal_contribution','F2_J_bal_contribution','E2_minus_F2','share_of_total_reduction_percent'],decomposition)
    print(dict(pointwise=tallies,objective_decomposition=decomposition),flush=True)
    if summary_only:return
    normalized=read('normalized_series.csv');assert len(normalized)==62
    for v in normalized:
        y,base=int(v['year']),int(v['baseline_year']);assert base==(2017 if v['indicator']=='CC' else 2016) and y>=base
        before=indexed[v['model'],base,v['indicator']];now=indexed[v['model'],y,v['indicator']]
        close(v['SICAM_ratio'],float(now['SICAM_cases'])/float(before['SICAM_cases']))
        close(v['model_ratio'],float(now['predicted_cases'])/float(before['predicted_cases']))
    plot=load(OUT/'plot_checks.json');assert plot['verified_panels']==12 and plot['annual_points_only']
    for p in plot['panels']:
        assert p['same_axis_for_all_series'] and p['archived_or_normalized_points_verified'] and p['no_interpolation'] and p['no_year_jitter']
        if p['indicator']=='CC':assert p['observed_years']==list(range(2017,2024))
    inventory=read('figure_inventory.csv');assert len(inventory)==6
    assert {v['filename'] for v in inventory}=={p.name for p in (OUT/'figures').glob('*.png')}
    for v in inventory:
        with Image.open(OUT/'figures'/v['filename']) as image:image.verify()
    report=REPORT.read_text(encoding='utf-8');assert report.count('![')==6
    assert all(v['filename'] in report for v in inventory)
    for path in (ROOT/'examples/tr4_E2_F2_trajectory_comparison.py',Path(__file__)):
        tree=ast.parse(path.read_text(encoding='utf-8'))
        for node in ast.walk(tree):
            modules=[a.name for a in node.names] if isinstance(node,ast.Import) else [node.module or ''] if isinstance(node,ast.ImportFrom) else []
            assert all(not m.startswith(('hpv','scipy')) for m in modules),modules
    before=load(OUT/'preservation_before.json')
    changed=[name for name,h in before.items() if not (ROOT/name).exists() or sha(ROOT/name)!=h];assert not changed,changed
    assert sha(ROOT/'examples/tr4_E2_F2_trajectory_comparison.py')==provenance['script_sha256']
    checks=dict(passed=True,observations_per_model=31,annual_comparison_rows=32,interannual_rows=54,
        normalized_rows=62,events=24,figures=6,verified_figure_panels=12,
        no_optimizer_or_ODE_imports=True,simulations=0,optimizations=0,
        historical_files_unchanged=len(before),source_hashes_verified=True,
        report_sha256=sha(REPORT),audit_script_sha256=sha(Path(__file__)),
        figure_sha256={v['filename']:sha(OUT/'figures'/v['filename']) for v in inventory})
    with (OUT/'artifact_checks.json').open('x',encoding='utf-8') as h:json.dump(checks,h,indent=2,ensure_ascii=False)
    print({k:v for k,v in checks.items() if k!='figure_sha256'},flush=True)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--summary-only',action='store_true')
    audit(parser.parse_args().summary_only)
