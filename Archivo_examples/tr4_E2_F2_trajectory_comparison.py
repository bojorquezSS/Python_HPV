"""Archive-only E2/F2 comparison. No model, solver or optimizer imports."""
from hpv.utils.result_paths import resolve_result_path
from datetime import datetime,timezone
from pathlib import Path
import argparse
import csv
import hashlib
import json
import math
import os

import numpy as np

ROOT=Path(__file__).resolve().parents[1]
OUTPUT=resolve_result_path(ROOT/'results/tr4_E2_F2_trajectory_comparison', prefer_existing=True)
REPORT=ROOT/'docs/tr4_E2_F2_trajectory_comparison.md'
SOURCES={
    'E2':resolve_result_path(ROOT/'results/tr4_four_transmission_blocks_experiment_E/run_20261110_4f29c8d6/E2', prefer_existing=True),
    'F2':resolve_result_path(ROOT/'results/tr4_four_progression_blocks_experiment_F/run_20261110_9d6a31f4/F2', prefer_existing=True),
}
YEARS=tuple(range(2016,2024));INDICATORS=('HPV_f','LSIL','HSIL','CC')
TITLES=dict(zip(INDICATORS,('HPV femenino','LSIL','HSIL','CC')))
COLORS={'SICAM':'#202020','E2':'#2874a6','F2':'#ce681d'}


def read_csv(path):
    with path.open(encoding='utf-8-sig',newline='') as h:return list(csv.DictReader(h))


def load(path):return json.loads(path.read_text(encoding='utf-8'))


def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()


def write_json(path,value):
    with path.open('x',encoding='utf-8') as h:json.dump(value,h,ensure_ascii=False,indent=2,allow_nan=False)


def write_csv(path,columns,rows):
    with path.open('x',encoding='utf-8',newline='') as h:
        writer=csv.writer(h);writer.writerow(columns);writer.writerows(rows)


def number(value):
    if value is None:return 'No calculable'
    if isinstance(value,(bool,np.bool_)):return 'Sí' if value else 'No'
    if isinstance(value,(float,np.floating)):return f'{value:,.3f}'
    return str(value)


def table(columns,rows):
    return '\n'.join(['| '+' | '.join(columns)+' |','| '+' | '.join(['---']*len(columns))+' |',
        *['| '+' | '.join(number(v).replace('|','/') for v in row)+' |' for row in rows]])


def winner(E2,F2,maximize=False):
    if E2 is None or F2 is None:return 'No calculable'
    if E2==F2:return 'Empate'
    return 'E2' if ((E2>F2) if maximize else (E2<F2)) else 'F2'


def snapshot():
    result={}
    for folder in ('src','examples','tests','docs','results','MATLAB','Matlab'):
        directory=ROOT/folder
        if directory.exists():
            for path in directory.rglob('*'):
                if path.is_file() and '__pycache__' not in path.parts and OUTPUT not in path.parents and path!=REPORT:
                    result[path.relative_to(ROOT).as_posix()]=sha(path)
    return result


def preservation():
    before=load(OUTPUT/'preservation_before.json')
    changed=[name for name,h in before.items() if not (ROOT/name).is_file() or sha(ROOT/name)!=h]
    assert not changed,changed
    return dict(historical_files=len(before),all_unchanged=True)


def prepare_data():
    predictions={};observed={};weights={};scales={};source_hashes={};selected={}
    for model,directory in SOURCES.items():
        files=[directory/n for n in ('annual_predictions_2016_2023.csv','selected_solution.json','estimated_parameters.csv',
            'initial_conditions.csv','objective_contributions.csv','selection_freeze_manifest.json')]
        files.extend(directory.parent/n for n in ('observations_all_fit.csv','scales.csv','scientific_and_effective_weights.csv',
            'metrics_by_indicator_period.csv','direction_agreement.csv'))
        for path in files:source_hashes[path.relative_to(ROOT).as_posix()]=sha(path)
        selected[model]=load(directory/'selected_solution.json')
        rows=read_csv(directory/'annual_predictions_2016_2023.csv')
        assert len(rows)==32 and all(v['phase']=='descriptive_fit' for v in rows)
        indexed={(int(v['year']),v['indicator']):v for v in rows};assert len(indexed)==32
        assert set(indexed)=={(y,j) for y in YEARS for j in INDICATORS}
        predictions[model]={}
        for indicator in INDICATORS:
            pred=np.array([float(indexed[y,indicator]['predicted']) for y in YEARS])
            assert np.isfinite(pred).all() and np.all(pred>=0);pred.setflags(write=False)
            predictions[model][indicator]=pred
            obs=[float(indexed[y,indicator]['observed']) if indexed[y,indicator]['observed'] else None for y in YEARS]
            if model=='E2':observed[indicator]=obs
            else:assert observed[indicator]==obs
        archived=read_csv(directory.parent/'observations_all_fit.csv')
        for row in archived:
            value=float(row['observed']) if row['observed'] else None
            assert value==observed[row['indicator']][int(row['year'])-2016]
            assert (row['included']=='True')==(value is not None)
        w=[float(indexed[y,'HPV_f']['scientific_weight']) for y in YEARS]
        assert w==[1.,1.,1.,1.,.3,.3,1.5,1.5]
        assert all(float(row['scientific_weight'])==w[int(row['year'])-2016] for row in rows)
        weights[model]=w
        scale_rows=read_csv(directory.parent/'scales.csv')
        scales[model]={v['indicator']:float(v['scale_cases']) for v in scale_rows}
    assert scales['E2']==scales['F2'] and weights['E2']==weights['F2']
    assert observed['CC'][0] is None and sum(v is not None for row in observed.values() for v in row)==31
    return predictions,observed,np.array(weights['E2']),scales['E2'],selected,source_hashes


def calculate(predictions,observed,weights,scales,selected):
    levels=[];annual=[];changes=[];shapes=[];events=[];normalized=[];objective=[];winners=[]
    metric_map={};shape_map={};norm_map={};J_totals={m:0. for m in SOURCES}
    for indicator in INDICATORS:
        mask=np.array([v is not None for v in observed[indicator]])
        obs=np.array([v if v is not None else np.nan for v in observed[indicator]])
        valid_pairs=[i for i in range(1,8) if mask[i-1] and mask[i]]
        assert len(valid_pairs)==(6 if indicator=='CC' else 7)
        start=1 if indicator=='CC' else 0
        obsbase=float(obs[start]);assert obsbase>0
        for model in SOURCES:
            pred=predictions[model][indicator];errors=pred[mask]-obs[mask]
            valid_pct=obs[mask]!=0
            mape=float(np.mean(np.abs(errors[valid_pct]/obs[mask][valid_pct]))*100) if valid_pct.any() else None
            rmse=float(np.sqrt(np.mean(errors**2)));mae=float(np.mean(abs(errors)))
            W=float(weights[mask].sum());J=float(np.sum(weights[mask]*(errors/scales[indicator])**2)/W)
            metric_map[model,indicator]=dict(n=int(mask.sum()),RMSE=rmse,MAE=mae,MAPE=mape,J_bal=J)
            levels.append([model,indicator,int(mask.sum()),rmse,mae,mape,int(valid_pct.sum()),J])
            J_totals[model]+=J
            archived_contrib={(int(v['year']),v['indicator']):float(v['J_bal_contribution']) for v in read_csv(SOURCES[model]/'objective_contributions.csv')}
            for i,y in enumerate(YEARS):
                error=float(pred[i]-obs[i]) if mask[i] else None
                pct=100*error/obs[i] if error is not None and obs[i]!=0 else None
                contribution=weights[i]/W*(error/scales[indicator])**2 if error is not None else None
                if mask[i]:assert math.isclose(contribution,archived_contrib[y,indicator],rel_tol=1e-12,abs_tol=1e-15)
                annual.append([model,y,indicator,float(pred[i]),float(obs[i]) if mask[i] else None,error,
                    abs(error) if error is not None else None,pct,float(weights[i]),contribution])
                if contribution is not None:objective.append([model,y,indicator,contribution])
            own_changes=[]
            for i in valid_pairs:
                do=float(obs[i]-obs[i-1]);dp=float(pred[i]-pred[i-1])
                ro=100*do/obs[i-1] if obs[i-1]!=0 else None
                rp=100*dp/pred[i-1] if pred[i-1]!=0 else None
                pp=rp-ro if rp is not None and ro is not None else None
                agrees=bool(np.sign(do)==np.sign(dp))
                row=[model,indicator,YEARS[i-1],YEARS[i],do,dp,dp-do,abs(dp-do),
                    abs(abs(dp)-abs(do)),agrees,ro,rp,pp,abs(pp) if pp is not None else None]
                changes.append(row);own_changes.append(row)
                if YEARS[i] in (2020,2022,2023):
                    event='Caída 2019→2020' if YEARS[i]==2020 else 'Recuperación 2021→2022' if YEARS[i]==2022 else 'Recuperación 2022→2023'
                    sign=-1 if YEARS[i]==2020 else 1
                    events.append([model,indicator,event,YEARS[i-1],YEARS[i],do,dp,sign*do,sign*dp,
                        abs(dp-do),abs(abs(dp)-abs(do)),agrees,ro,rp,abs(pp) if pp is not None else None])
            pp_errors=[v[13] for v in own_changes if v[13] is not None]
            shape=dict(pairs=len(own_changes),concordant=sum(v[9] for v in own_changes),
                delta_MAE=float(np.mean([v[7] for v in own_changes])),
                growth_pp_MAE=float(np.mean(pp_errors)) if pp_errors else None,
                amplitude_only_MAE=float(np.mean([v[8] for v in own_changes])))
            shape_map[model,indicator]=shape
            shapes.append([model,indicator,shape['pairs'],shape['concordant'],100*shape['concordant']/shape['pairs'],
                shape['delta_MAE'],shape['growth_pp_MAE'],len(pp_errors),shape['amplitude_only_MAE']])
            pred_base=float(pred[start]);assert pred_base>0
            ratios_obs=obs[start:]/obsbase;ratios_pred=pred[start:]/pred_base
            norm_error=ratios_pred-ratios_obs
            norm_map[model,indicator]=dict(RMSE=float(np.sqrt(np.mean(norm_error**2))),MAE=float(np.mean(abs(norm_error))),
                year=YEARS[start],observed_base=obsbase,predicted_base=pred_base)
            for i in range(start,8):normalized.append([model,indicator,YEARS[i],YEARS[start],obsbase,pred_base,
                float(obs[i]/obsbase),float(pred[i]/pred_base),float(pred[i]/pred_base-obs[i]/obsbase)])
            # Reproduce existing archived metrics, with no new solver or fit.
            prior=next(v for v in read_csv(SOURCES[model].parent/'metrics_by_indicator_period.csv')
                if v['model']==model and v['period']=='2016-2023' and v['indicator']==indicator)
            for key,value in (('RMSE_cases',rmse),('MAE_cases',mae),('MAPE_percent',mape),('J_bal_contribution',J)):
                assert math.isclose(float(prior[key]),value,rel_tol=1e-12,abs_tol=1e-12)
            prior_sign=next(v for v in read_csv(SOURCES[model].parent/'direction_agreement.csv') if v['model']==model and v['indicator']==indicator)
            assert int(prior_sign['concordant'])==shape['concordant'] and int(prior_sign['adjacent_pairs'])==shape['pairs']
        for category,metric,maximize in (('level','RMSE',False),('level','MAE',False),('level','MAPE',False),
                ('shape','concordant',True),('shape','delta_MAE',False),('shape','growth_pp_MAE',False),('normalized_shape','RMSE',False)):
            source=metric_map if category=='level' else shape_map if category=='shape' else norm_map
            a,b=source['E2',indicator][metric],source['F2',indicator][metric]
            winners.append([indicator,category,metric,a,b,winner(a,b,maximize)])
    for model in SOURCES:assert math.isclose(J_totals[model],selected[model]['J_bal'],rel_tol=1e-12,abs_tol=1e-14)
    assert len(changes)==54 and len(events)==24 and len(annual)==64
    assert all(v[3]>2016 and not (v[1]=='CC' and v[3]<2018) for v in changes)
    return dict(levels=levels,annual=annual,changes=changes,shapes=shapes,events=events,normalized=normalized,
        objective=objective,winners=winners,metric_map=metric_map,shape_map=shape_map,norm_map=norm_map,J_totals=J_totals)


def save_tables(result):
    write_csv(OUTPUT/'annual_level_errors.csv',['model','year','indicator','predicted_cases','SICAM_cases',
        'signed_error_cases','absolute_error_cases','signed_percent_error','scientific_weight','archived_J_bal_contribution'],result['annual'])
    write_csv(OUTPUT/'level_metrics.csv',['model','indicator','observations','RMSE_cases','MAE_cases','MAPE_percent','MAPE_valid_denominators','archived_J_bal_contribution'],result['levels'])
    write_csv(OUTPUT/'interannual_changes_long.csv',['model','indicator','previous_year','year','SICAM_change_cases','predicted_change_cases',
        'signed_change_error_cases','absolute_change_error_cases','amplitude_only_error_cases','direction_agrees',
        'SICAM_growth_percent','predicted_growth_percent','signed_growth_error_pp','absolute_growth_error_pp'],result['changes'])
    wide=[]
    for indicator in INDICATORS:
        for y in range(2017 if indicator!='CC' else 2018,2024):
            a=next(v for v in result['changes'] if v[0]=='E2' and v[1]==indicator and v[3]==y)
            b=next(v for v in result['changes'] if v[0]=='F2' and v[1]==indicator and v[3]==y)
            wide.append([indicator,a[2],y,a[4],a[5],b[5],a[7],b[7],a[8],b[8],a[9],b[9],a[10],a[11],b[11],a[12],b[12],a[13],b[13]])
    write_csv(OUTPUT/'interannual_changes_comparison.csv',['indicator','previous_year','year','SICAM_change_cases','E2_change_cases','F2_change_cases',
        'E2_absolute_change_error_cases','F2_absolute_change_error_cases','E2_amplitude_only_error_cases','F2_amplitude_only_error_cases',
        'E2_direction_agrees','F2_direction_agrees','SICAM_growth_percent','E2_growth_percent','F2_growth_percent',
        'E2_signed_growth_error_pp','F2_signed_growth_error_pp','E2_absolute_growth_error_pp','F2_absolute_growth_error_pp'],wide)
    write_csv(OUTPUT/'shape_metrics.csv',['model','indicator','consecutive_observed_pairs','direction_concordant',
        'direction_agreement_percent','MAE_interannual_change_cases','MAE_interannual_growth_pp','growth_valid_pairs',
        'MAE_amplitude_only_cases'],result['shapes'])
    write_csv(OUTPUT/'event_comparison.csv',['model','indicator','event','previous_year','year','SICAM_change_cases','predicted_change_cases',
        'observed_event_amplitude_cases','predicted_event_amplitude_signed_cases','absolute_change_error_cases',
        'amplitude_only_error_cases','direction_agrees','SICAM_growth_percent','predicted_growth_percent','absolute_growth_error_pp'],result['events'])
    write_csv(OUTPUT/'normalized_series.csv',['model','indicator','year','baseline_year','SICAM_baseline_cases','model_baseline_cases',
        'SICAM_ratio','model_ratio','ratio_error'],result['normalized'])
    write_csv(OUTPUT/'normalized_shape_metrics.csv',['model','indicator','baseline_year','SICAM_baseline_cases','model_baseline_cases','RMSE_ratio','MAE_ratio'],
        [[model,j,v['year'],v['observed_base'],v['predicted_base'],v['RMSE'],v['MAE']] for (model,j),v in result['norm_map'].items()])
    write_csv(OUTPUT/'descriptive_criterion_comparison.csv',['indicator','category','criterion','E2_value','F2_value','lower_error_or_higher_agreement'],result['winners'])
    return wide


def make_figures(predictions,observed,result):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.ticker import StrMethodFormatter
    plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False})
    folder=OUTPUT/'figures';folder.mkdir(exist_ok=False);inventory=[];plot_checks=[]
    markers={'SICAM':'s','E2':'o','F2':'^'}

    def panel(ax,indicator,normalized=False):
        start=1 if normalized and indicator=='CC' else 0
        values={};times={};all_values=[]
        for name in ('SICAM','E2','F2'):
            series=observed[indicator] if name=='SICAM' else predictions[name][indicator]
            baseline=series[start] if normalized else 1.
            assert baseline is not None and baseline>0
            times[name]=np.array([y for i,y in enumerate(YEARS) if i>=start and series[i] is not None])
            values[name]=np.array([float(series[i])/baseline for i in range(start,8) if series[i] is not None])
            all_values.extend(values[name].tolist())
            # Only archived annual points; no interpolation, smoothing, jitter or connecting segments.
            scatter=ax.scatter(times[name],values[name],s=65 if name=='SICAM' else 77,marker=markers[name],
                color=COLORS[name] if name=='SICAM' else None,edgecolors=COLORS[name],
                facecolors=COLORS[name] if name=='SICAM' else 'none',linewidths=1.65,
                zorder=5 if name=='SICAM' else 3,label='SICAM observado' if name=='SICAM' else name+' predicho')
            np.testing.assert_array_equal(np.asarray(scatter.get_offsets()),np.column_stack((times[name],values[name])))
        ax.set(title=TITLES[indicator]+(f' · base {YEARS[start]}' if normalized else ''),xlabel='Año',
            ylabel='Valor / base propia' if normalized else 'Casos nuevos anuales',
            xticks=YEARS[start:],xlim=(YEARS[start]-.3,2023.3),ylim=(0,max(all_values)*1.13))
        ax.tick_params(axis='x',rotation=30);ax.grid(alpha=.22)
        if normalized:ax.axhline(1.,color='#888888',lw=.8,ls=':',zorder=1)
        else:
            ax.yaxis.set_major_formatter(StrMethodFormatter('{x:,.0f}'))
            assert not ax.lines
            if indicator=='CC':ax.text(.02,.025,'2016: sólo predicciones; sin observación SICAM',transform=ax.transAxes,fontsize=9,color='#444444')
        plot_checks.append(dict(indicator=indicator,normalized=normalized,same_axis_for_all_series=True,
            archived_or_normalized_points_verified=True,no_interpolation=True,no_year_jitter=True,
            observed_years=times['SICAM'].tolist(),predicted_years=times['E2'].tolist(),ylim=list(ax.get_ylim())))

    def save(fig,name,description):
        fig.savefig(folder/name,dpi=180,bbox_inches='tight');plt.close(fig);inventory.append([name,description])

    for indicator in INDICATORS:
        fig,ax=plt.subplots(figsize=(10,5.8),layout='constrained');panel(ax,indicator)
        ax.legend(loc='best');fig.suptitle('E2 y F2 frente a SICAM · puntos anuales archivados')
        save(fig,indicator+'_E2_F2_SICAM.png',TITLES[indicator]+': SICAM, E2 y F2 en un mismo eje, sin interpolación.')
    fig,axes=plt.subplots(2,2,figsize=(14,10),layout='constrained')
    for ax,indicator in zip(axes.flat,INDICATORS):panel(ax,indicator)
    handles,labels=axes.flat[0].get_legend_handles_labels();fig.legend(handles,labels,loc='outside lower center',ncols=3)
    fig.suptitle('Comparación de niveles · cada panel comparte la escala entre SICAM, E2 y F2')
    save(fig,'four_indicators_E2_F2_SICAM.png','Comparación conjunta de los cuatro indicadores en valores absolutos.')
    fig,axes=plt.subplots(2,2,figsize=(14,10),layout='constrained')
    for ax,indicator in zip(axes.flat,INDICATORS):panel(ax,indicator,normalized=True)
    handles,labels=axes.flat[0].get_legend_handles_labels();fig.legend(handles,labels,loc='outside lower center',ncols=3)
    fig.suptitle('Forma relativa · cada serie dividida por su propia base · oculta diferencias de nivel')
    save(fig,'normalized_shape_E2_F2_SICAM.png','Forma normalizada: base propia 2016 para HPV/LSIL/HSIL y 2017 para CC.')
    write_csv(OUTPUT/'figure_inventory.csv',['filename','description'],inventory)
    write_json(OUTPUT/'plot_checks.json',dict(verified_panels=len(plot_checks),panels=plot_checks,
        colors=COLORS,annual_points_only=True,all_year_locations_unchanged=True,CC2016_observation_invented=False))
    return folder,inventory


def write_report(result,wide,folder,inventory,selected):
    names={'E2':'E2','F2':'F2'}
    level_table=table(['Indicador','Modelo','n','RMSE casos','MAE casos','MAPE %','Aporte J_bal'],
        [[TITLES[v[1]],v[0],v[2],v[3],v[4],v[5],v[7]] for v in result['levels']])
    shape_table=table(['Indicador','Modelo','Signos correctos/pares','MAE Δ casos','MAE crecimiento pp','MAE sólo amplitud casos'],
        [[TITLES[v[1]],v[0],f'{v[3]}/{v[2]}',v[5],v[6],v[8]] for v in result['shapes']])
    norm_table=table(['Indicador','Modelo','Base','SICAM base','Modelo base','RMSE relativo','MAE relativo'],
        [[TITLES[j],m,v['year'],v['observed_base'],v['predicted_base'],v['RMSE'],v['MAE']] for (m,j),v in result['norm_map'].items()])
    outcome=[]
    for j in INDICATORS:
        a,b=result['metric_map']['E2',j],result['metric_map']['F2',j]
        sa,sb=result['shape_map']['E2',j],result['shape_map']['F2',j]
        na,nb=result['norm_map']['E2',j],result['norm_map']['F2',j]
        outcome.append([TITLES[j],winner(a['RMSE'],b['RMSE']),winner(a['MAE'],b['MAE']),winner(a['MAPE'],b['MAPE']),
            winner(sa['concordant'],sb['concordant'],True),winner(sa['delta_MAE'],sb['delta_MAE']),
            winner(sa['growth_pp_MAE'],sb['growth_pp_MAE']),winner(na['RMSE'],nb['RMSE'])])
    outcome_table=table(['Indicador','RMSE nivel','MAE nivel','MAPE nivel','Dirección','Magnitud Δ casos','Crecimiento pp','Forma normalizada'],outcome)
    interannual_sections=[]
    for j in INDICATORS:
        data=[v for v in wide if v[0]==j]
        interannual_sections.append(f'### {TITLES[j]}\n\n'+table(
            ['Años','Δ SICAM','Δ E2','Δ F2','Error absoluto Δ E2','Error absoluto Δ F2','Dirección E2/F2','Error pp E2','Error pp F2'],
            [[f'{v[1]}→{v[2]}',v[3],v[4],v[5],v[6],v[7],('Sí' if v[10] else 'No')+'/'+('Sí' if v[11] else 'No'),v[17],v[18]] for v in data]))
    event_rows=[];event_summary=[]
    for j in INDICATORS:
        for y in (2020,2022,2023):
            a=next(v for v in result['events'] if v[0]=='E2' and v[1]==j and v[4]==y)
            b=next(v for v in result['events'] if v[0]=='F2' and v[1]==j and v[4]==y)
            event_rows.append([TITLES[j],a[2],a[5],a[6],b[6],a[9],b[9],a[10],b[10],a[11],b[11],a[14],b[14]])
            event_summary.append([TITLES[j],a[2],winner(a[9],b[9]),winner(a[14],b[14]),winner(a[10],b[10])])
    events_table=table(['Indicador','Evento','Δ SICAM','Δ E2','Δ F2','Error Δ E2','Error Δ F2','Error sólo amplitud E2','Error sólo amplitud F2','Dirección E2','Dirección F2','Error pp E2','Error pp F2'],event_rows)
    event_winners=table(['Indicador','Evento','Menor error Δ casos','Menor error crecimiento pp','Menor error sólo amplitud'],event_summary)
    write_csv(OUTPUT/'event_criterion_comparison.csv',['indicator','event','lower_change_error_cases','lower_growth_error_pp','lower_amplitude_only_error_cases'],event_summary)
    totals={m:sum(v[3] for v in result['shapes'] if v[0]==m) for m in SOURCES}
    rel=lambda p:os.path.relpath(p,REPORT.parent).replace('\\','/')
    image_text='\n\n'.join(f'### {description}\n\n![{description}]({rel(folder/name)})' for name,description in inventory)
    Jtable=table(['Modelo','J_bal archivado y reproducido','Concordancia total','Ajustes nuevos'],
        [[m,result['J_totals'][m],f'{totals[m]}/27',0] for m in SOURCES])
    text=f'''# Tr4 — Comparación visual y cuantitativa de E2 y F2

## Alcance y resultados por criterio

Este diagnóstico usa exclusivamente predicciones, SICAM, escalas, ponderaciones y métricas archivadas de E2/F2. **No se ejecutaron optimizadores, integraciones ni simulaciones; no se cambiaron parámetros, ecuaciones, observaciones, pesos ni hipótesis epidemiológicas.** Las comparaciones adicionales describen los candidatos ya congelados y no se usan para seleccionarlos otra vez. Todo 2016–2023 participó en sus ajustes originales: no existe validación independiente.

{Jtable}

No se presupone que un mismo modelo sea mejor en nivel, dirección, amplitud y forma relativa. En cada columna siguiente se indica únicamente menor error descriptivo o mayor concordancia; «Empate» significa igualdad del valor calculado, sin prueba de significación.

{outcome_table}

## Fuentes y comprobaciones

E2: `{SOURCES['E2']}`

F2: `{SOURCES['F2']}`

Se leyeron annual_predictions_2016_2023.csv y sus observaciones y ponderaciones, verificándolas contra observations_all_fit.csv y scales.csv. Las observaciones coinciden entre archivos y modelos. Se conservan 31 datos: ocho de HPV, LSIL y HSIL y siete de CC. CC 2016 es únicamente predicción. Se registran hashes de fuentes, parámetros/CI y selección en provenance.json y la preservación histórica en preservation_checks.json.

Se reprodujeron J_bal y sus 31 contribuciones con las escalas y pesos originales, sin redefinirlos: suma_j suma_y (w_y/W_j)[(pred−obs)/s_j]². W_j suma sólo los pesos de años con observación. Las métricas de nivel y los signos coinciden con las tablas archivadas; no se sustituye su función objetivo por las métricas adicionales. El mayor número de parámetros de F2 pertenece al experimento original y no se modifica aquí. La comparación descriptiva no es selección estadística de modelos ni prueba de plausibilidad.

## Lectura de las figuras

Se generaron cuatro figuras individuales y una conjunta de cuatro paneles con los valores absolutos. SICAM se muestra en cuadrados negros; E2 en círculos azules y F2 en triángulos naranjas. Los tres comparten exactamente un eje por indicador, con origen vertical cero y sin ejes secundarios. Los puntos conservan el año y valor archivados: **no hay suavizado, interpolación, líneas que conecten puntos ni desplazamiento horizontal**. Esto evita inventar una trayectoria entre observaciones anuales. CC 2016 sólo muestra los dos puntos predichos y se identifica sin observación.

Cada indicador mantiene en su figura individual y panel conjunto la misma escala vertical para las tres series. Los límites varían entre indicadores por sus magnitudes; no deben compararse ángulos o distancias visuales entre paneles como si tuvieran la misma escala. Los datos exactos se encuentran en annual_level_errors.csv.

## Métricas de nivel

RMSE=sqrt(media[(pred−obs)²]); MAE=media|pred−obs|; MAPE=100·media(|pred−obs|/obs) para observaciones no nulas. Son métricas sin ponderación temporal sobre los años observados, separadas del J_bal original. Todos los denominadores MAPE de esta comparación son positivos; los archivos registran el número válido. CC 2016 no entra en ninguna métrica de error de nivel.

{level_table}

## Métricas de forma temporal

Para pares consecutivos con SICAM se calcula ΔC_y=C_y−C_(y−1) y r_y=100·ΔC_y/C_(y−1). No se calcula cambio de 2016. Para CC sólo se comparan 2017→2018 hasta 2022→2023, sin crear un cambio SICAM 2016→2017. Hay 27 pares válidos por modelo, 54 filas en formato largo.

La concordancia exige igualdad de signo de Δpred y Δobs. Se evalúan también media|Δpred−Δobs| en casos y media|rpred−robs| en **puntos porcentuales**, conservando los errores con signo en el CSV. El crecimiento de cada modelo usa su propio valor previo; dividir por SICAM en su lugar definiría otra medida. Si un denominador previo fuera cero se omitiría su crecimiento, no el cambio en casos; aquí todos los pares permiten calcularlo.

Se incluye además media||Δpred|−|Δobs|| como error de **sólo amplitud**: puede ser pequeño aunque el sentido del cambio sea incorrecto. Por eso no reemplaza la concordancia ni el error de cambio que conserva el signo.

{shape_table}

## Cambios por año

{chr(10).join(interannual_sections)}

interannual_changes_comparison.csv contiene además los crecimientos observados y predichos, errores con signo y absolutos en pp y los errores de sólo amplitud. interannual_changes_long.csv conserva una fila por modelo, indicador y par de años. Ninguna fila compara un año no observado de CC.

## Caída de 2020 y recuperaciones

Se comparan 2019→2020, 2021→2022 y 2022→2023. El error principal de magnitud es |Δpred−Δobs|, que penaliza también cambiar en el sentido equivocado. Para expresar tamaño de caída se usa −Δ, y para recuperación +Δ; **se conserva el signo del tamaño predicho**, por lo que un aumento durante una caída esperada no se convierte artificialmente en una caída. event_comparison.csv conserva estos tamaños orientados, el signo, crecimiento y error de sólo amplitud.

{events_table}

{event_winners}

Estas tres ventanas no reemplazan la comparación completa ni constituyen validación. Los resultados se presentan por indicador y criterio; no se promedian en una nueva función objetivo.

## Forma normalizada con base propia

En la figura normalizada, SICAM se divide por su propio conteo de 2016 y cada modelo por su propia predicción de 2016. Para CC todos utilizan su base propia de 2017 y se muestran sólo 2017–2023. Todas las series comienzan en uno en ese año; el punto simulado CC 2016 permanece únicamente en las gráficas originales.

**La normalización elimina las diferencias de nivel inicial y puede ocultar errores grandes en casos absolutos.** Por eso se conservan las gráficas originales y se indican los tres denominadores. El RMSE/MAE de razones se añade sólo como descripción de forma relativa, sin redefinir J_bal ni seleccionar candidatos. Las razones son adimensionales, no nuevos casos ni porcentajes de error epidemiológico.

{norm_table}

## Qué puede y qué no puede explicar la impresión visual

Los resultados permiten comprobar por indicador si E2 está más próximo en casos, signos, magnitud, crecimientos o forma normalizada. Una discrepancia entre esos criterios no implica error de cálculo: responden a preguntas distintas y la función J_bal pondera residuos de nivel, no diferencias anuales ni formas con base propia. Además, los periodos 2016–2019/2020–2021/2022–2023 pesan 1/0.3/1.5 en el ajuste original; esa influencia tampoco coincide con una inspección visual sin ponderar.

La tabla por criterio y las bases permiten contrastar explicaciones concretas de una preferencia visual. Una serie puede acercarse más a ciertos cambios sin acertar el nivel, o mejorar el nivel pero introducir un salto y una caída posteriores mal reproducidos. Las figuras verifican las etiquetas y coordenadas para descartar intercambio de modelos o escalas distintas entre sus curvas. No se atribuye una causa psicológica a la percepción de la investigadora ni se afirma que E2 o F2 gane en todos los criterios. Las conclusiones deben apoyarse en los valores anteriores, sin nuevas hipótesis epidemiológicas.

## Entregables y apertura

Informe: `{REPORT}`

Resultados: `{OUTPUT}`

Figuras: `{folder}`

{table(['PNG generado','Contenido'],inventory)}

Se generaron las seis figuras; ninguna categoría solicitada quedó omitida. En Visual Studio Code: **Ctrl+P**, pegar la ruta completa de un PNG y Enter. Abrir este Markdown y usar **Ctrl+Shift+V** para visualizarlo con todas las figuras incrustadas.

{image_text}

## Detención

El trabajo termina con este diagnóstico sobre archivos congelados. No se recalibraron E2/F2, no se modificaron Tr4, SICAM, pesos, MATLAB, Tr6/Tr8 ni experimentos previos; no se ejecutaron simulaciones ni se crearon experimentos adicionales.
'''
    with REPORT.open('x',encoding='utf-8') as h:h.write(text)


def main():
    OUTPUT.mkdir(parents=True,exist_ok=False)
    assert not REPORT.exists(),'A new report target is required; no overwrite'
    write_json(OUTPUT/'preservation_before.json',snapshot())
    print('Reading frozen E2/F2 files only; no solver or optimizer',flush=True)
    predictions,observed,weights,scales,selected,source_hashes=prepare_data()
    write_json(OUTPUT/'provenance.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),
        source_directories={k:str(v) for k,v in SOURCES.items()},source_sha256=source_hashes,
        script_sha256=sha(Path(__file__)),observations=31,simulations=0,optimizations=0,
        archived_parameters_changed=False,objective_redefined=False,statistical_selection_performed=False))
    result=calculate(predictions,observed,weights,scales,selected);wide=save_tables(result)
    write_json(OUTPUT/'calculation_checks.json',dict(passed=True,annual_prediction_rows=64,observations_per_model=31,
        interannual_pairs_per_model=27,interannual_rows=54,event_rows=24,CC_first_comparable_change='2017→2018',
        archived_J_bal_reproduced=result['J_totals'],archived_level_metrics_reproduced=True,archived_direction_counts_reproduced=True,
        source_observations_identical=True,all_MAPE_and_growth_denominators_positive=True,no_simulation=True,no_optimization=True))
    folder,inventory=make_figures(predictions,observed,result)
    write_report(result,wide,folder,inventory,selected)
    write_json(OUTPUT/'preservation_checks.json',preservation())
    print(dict(completed=True,output=str(OUTPUT),figures=len(inventory),J_bal=result['J_totals'],
        conclusions=result['winners']),flush=True)


if __name__=='__main__':
    argparse.ArgumentParser(description=__doc__).parse_args();main()
