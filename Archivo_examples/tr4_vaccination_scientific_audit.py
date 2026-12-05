"""Auditoría de vacunación: álgebra y lectura de resultados, sin integrar ni optimizar."""
from hpv.utils.result_paths import resolve_result_path
from pathlib import Path
from dataclasses import replace
import csv
import hashlib
import json
import subprocess
import sys
import time
import numpy as np
from hpv.utils.vaccination import vaccination_schedule, coverage_to_rate
from hpv.models.tr4 import stage2_diagnostics as base
from hpv.models.tr4.stage2_discrepancy_diagnostics import load_frozen, read_csv
from hpv.models.tr4.equations import derivatives


# Registra únicamente archivos nuevos, rechazando sobrescrituras.
def save_json(path, value):
    with path.open('x', encoding='utf-8') as stream:
        json.dump(value, stream, ensure_ascii=False, indent=2, allow_nan=False)


# Conserva tablas reproducibles sin alterar entradas ni candidatas.
def save_csv(path, header, rows):
    with path.open('x', encoding='utf-8', newline='') as stream:
        writer=csv.writer(stream)
        writer.writerow(header)
        writer.writerows(rows)


# Protege fuentes, pruebas, informes y resultados previos mediante huellas completas.
def snapshot(root, output):
    return {str(p.relative_to(root)):hashlib.sha256(p.read_bytes()).hexdigest()
            for folder in ('src','tests','docs','examples','results')
            for p in (root/folder).rglob('*') if p.is_file()
            and '__pycache__' not in p.parts and output not in p.parents}


# Ejecuta comprobaciones algebraicas y resume exclusivamente candidatas y Jacobianos archivados.
def audit(root, output):
    started=time.perf_counter()
    output.mkdir(parents=True, exist_ok=False)
    before=snapshot(root,output)
    prior=resolve_result_path(root/'results/tr4_constant_progression_calibration/run_20261105', prefer_existing=True)
    config,reference,series,counts,den=load_frozen(resolve_result_path(root/'results/tr4_stage2_initial_conditions/diagnostic_20261105', prefer_existing=True))
    selected=json.loads((prior/'selected_solution.json').read_text(encoding='utf-8'))
    physical=json.loads((prior/'identifiability.json').read_text(encoding='utf-8'))
    tangent=json.loads((prior/'tangent_identifiability.json').read_text(encoding='utf-8'))
    names=list(selected['theta'])
    theta=np.array(list(selected['theta'].values()))
    schedule=vaccination_schedule(scenario='historical_then_fixed',female=0,male=0,years=range(2016,2024))
    np.testing.assert_array_equal(schedule.k_f,series.values['k_f'])
    np.testing.assert_allclose(1-np.exp(-schedule.k_f),schedule.coverage_f,atol=2e-16,rtol=0)
    remaining=np.cumprod(1-schedule.coverage_f)
    save_csv(output/'historical_conversion.csv',['year','coverage_fraction','coverage_percent','T_years','k_f_per_year','closed_vaccination_only_fraction_from_zero'],
             [[y,c,100*c,1.,k,1-r] for y,c,k,r in zip(schedule.years,schedule.coverage_f,schedule.k_f,remaining)])
    boundary=[]
    for j in range(1,8):
        for t in (j-1e-6,float(j),j+1e-6):
            generic=series.at_time(t).k_f
            expected=float(schedule.k_f[min(int(t),7)])
            assert generic==expected
            left=base.parameters_at(series,t,j-1,theta[6:8]).k_f
            right=base.parameters_at(series,t,j,theta[6:8]).k_f
            assert left==schedule.k_f[j-1] and right==schedule.k_f[j]
            boundary.append([t,2016+t,generic,left,right])
    save_csv(output/'annual_boundaries.csv',['elapsed_t','calendar_t','generic_previous_k_f','left_segment_k_f','right_segment_k_f'],boundary)
    rng=np.random.default_rng(20261106)
    max_transfer=max_population=max_efficacy=0.
    min_vaccination=float('inf')
    for _ in range(50):
        state=np.r_[rng.dirichlet(np.ones(6)),rng.dirichlet(np.ones(2))]
        for t in (0.,1.,4.,7.,8.):
            p=base.parameters_at(series,t,min(int(t),7),theta[6:8])
            p=replace(p,PL=theta[8],PH=theta[9],PrC=theta[10])
            delta=derivatives(state,p,demography_mode=base.MODE)-derivatives(state,replace(p,k_f=0.),demography_mode=base.MODE)
            q=p.k_f*state[0]
            expected=np.array([-q,q,0,0,0,0,0,0])
            max_transfer=max(max_transfer,float(np.max(abs(delta-expected))))
            d=derivatives(state,p,demography_mode=base.MODE)
            max_population=max(max_population,abs(float(sum(d[:6]))),abs(float(sum(d[6:]))))
            flow=base.incidence_flows(state,p)[0]
            expected_flow=p.beta_f*state[7]/sum(state[6:])*(state[0]+.07*state[1])
            max_efficacy=max(max_efficacy,abs(float(flow-expected_flow)))
            min_vaccination=min(min_vaccination,float(q))
    assert max_transfer<1e-12 and max_population<1e-12 and max_efficacy<1e-12 and min_vaccination>=0
    assert float(coverage_to_rate(0))==0
    try:
        coverage_to_rate(1.)
        raise AssertionError('Coverage one must be rejected')
    except ValueError:
        pass
    near=[(c,float(coverage_to_rate(c))) for c in (.99,.999,.999999)]
    assert near[0][1]<near[1][1]<near[2][1]
    save_csv(output/'near_unit_coverage.csv',['coverage','k_f_per_year'],near)
    candidates=read_csv(prior/'candidate_parameters.csv')
    summary=[]
    for row in candidates:
        values=[float(row[k]) for k in ('Vf0','If0','L0','H0','Cf0','Im0')]
        state=base.balanced_state(values)
        effective=state[0]+.07*state[1]
        bf,bm=float(row['beta_f']),float(row['beta_m'])
        summary.append([row['candidate'],row['converged'],float(row['J']),state[1],state[0],bf,bm,bf*bm,state[7],effective,bf*state[7]*effective,schedule.k_f[0]*state[0]])
    save_csv(output/'candidate_vaccination_summary.csv',['candidate','converged','J','Vf0','Sf0','beta_f','beta_m','beta_product','Im0','effective_susceptibility0','instantaneous_HPV_flow0','instantaneous_vaccination_flow0'],summary)
    jac_rows=read_csv(prior/'physical_jacobian.csv')
    matrix=np.array([[float(r[k]) for k in names] for r in jac_rows])
    vif=names.index('Vf0')
    sensitivity=[]
    for indicator in ('HPV_f','LSIL','HSIL','CC'):
        keep=np.array([r['indicator']==indicator for r in jac_rows])
        col=matrix[keep,vif]
        sensitivity.append([indicator,len(col),float(np.linalg.norm(col)),float(max(abs(col))),float(.01*np.linalg.norm(col))])
    save_csv(output/'archived_Vf0_sensitivity.csv',['indicator','residuals','column_norm_per_unit_Vf0','max_abs_derivative','linearized_norm_for_minus_0_01_Vf0'],sensitivity)
    cos=[]
    for other in ('beta_f','beta_m','Im0','Cf0','PL'):
        j=names.index(other)
        cos.append(['physical','Vf0',other,physical['column_cosines'][vif][j]])
    for other in ('beta_f','beta_m','Im0','Cf0'):
        i,j=tangent['names'].index('Sf0'),tangent['names'].index(other)
        cos.append(['tangent_Vf0_derived','Sf0',other,tangent['column_cosines'][i][j]])
    save_csv(output/'archived_column_dependencies.csv',['chart','first','second','cosine'],cos)
    trajectories=read_csv(prior/'trajectories.csv')
    groups={row['candidate']:[r for r in trajectories if r['candidate']==row['candidate']] for row in candidates}
    trend=[]
    for label,rows in groups.items():
        for y in range(2016,2025):
            r=min(rows,key=lambda r:abs(float(r['elapsed_t'])-(y-2016)))
            trend.append([label,y,r['elapsed_t'],r['Sf'],r['Vf'],float(r['Sf'])+.07*float(r['Vf'])])
    save_csv(output/'saved_vaccination_trajectories.csv',['candidate','calendar_year','elapsed_t','Sf','Vf','effective_susceptibility'],trend)
    pairs=[]
    for i,left in enumerate(candidates):
        for right in candidates[i+1:]:
            gap=abs(float(left['J'])-float(right['J']))/min(float(left['J']),float(right['J']))
            if gap>.01:
                continue
            a,b=groups[left['candidate']],groups[right['candidate']]
            np.testing.assert_array_equal([r['elapsed_t'] for r in a],[r['elapsed_t'] for r in b])
            pairs.append([left['candidate'],right['candidate'],left['converged']=='True' and right['converged']=='True',100*gap,
                          max(abs(float(x['Vf'])-float(y['Vf'])) for x,y in zip(a,b)),max(abs(float(x['Sf'])-float(y['Sf'])) for x,y in zip(a,b))])
    save_csv(output/'close_J_vaccination_pairs.csv',['candidate_1','candidate_2','both_converged','relative_J_difference_percent','max_abs_Vf_difference','max_abs_Sf_difference'],pairs)
    test=subprocess.run([sys.executable,'-B','-m','unittest','discover','-s','tests','-p','test_vaccination_schedule.py'],cwd=root,capture_output=True,text=True)
    with (output/'vaccination_tests.txt').open('x',encoding='utf-8') as stream:
        stream.write(test.stdout+test.stderr)
    assert test.returncode==0,(test.stdout,test.stderr)
    after=snapshot(root,output)
    assert before==after,'Previous files changed during audit'
    save_json(output/'preservation_manifest.json',before)
    save_json(output/'audit_checks.json',{'algebraic_points':250,'max_vaccination_transfer_error':max_transfer,'max_population_derivative_error':max_population,
              'min_vaccination_flow':min_vaccination,'max_residual_infection_flow_error':max_efficacy,'boundary_checks':len(boundary),'frozen_schedule_matches':True,
              'old_files_preserved':len(before),'optimization_calls':0,'ode_integrations':0,'new_sensitivity_integrations':0,'vaccination_test_returncode':test.returncode,
              'reference_Vf0':float(reference[0]),'selected_Vf0':float(theta[0]),'selected_Sf0':float(base.balanced_state(theta[:6])[0]),
              'Vf0_difference_scheme':physical['difference_schemes'][0],'Vf0_step':physical['actual_steps'][0],
              'tangent_dependent_stock':tangent['dependent_stock'],'tangent_condition':tangent['condition'],'elapsed_seconds':time.perf_counter()-started})
    print((output/'audit_checks.json').read_text(encoding='utf-8'))


if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',required=True)
    args=parser.parse_args()
    audit(Path.cwd(),Path(args.output).resolve())
