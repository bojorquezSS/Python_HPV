"""Four-way fixed-artifact comparison; no fitting or ODE integration."""
from dataclasses import replace
from pathlib import Path
import os

import numpy as np
from scipy.integrate import quad

from . import four_progression_blocks_experiment_F as f
from . import time_varying_progression_calibration as m3
from . import temporal_weighted_calibration as w
from .zero_initial_vaccination_report import read_csv,table,n

ARMS=('reference_E1','F1','reference_E2','F2')
LABELS={'reference_E1':'E1: progresiones en dos bloques','F1':'F1: progresiones en cuatro bloques',
    'reference_E2':'E2: If0 restringido, dos bloques','F2':'F2: If0 restringido, cuatro bloques'}
COLORS={'reference_E1':'#2864a5','F1':'#c44048','reference_E2':'#827692','F2':'#538050'}
STATES=w.COMPARTMENTS
TITLES=('HPV femenino','LSIL','HSIL','CC')
PERIODS=(('2016-2023',range(2016,2024)),('2016-2019',range(2016,2020)),
    ('2020-2021',range(2020,2022)),('2022-2023',range(2022,2024)),
    ('2016-2018',range(2016,2019)),('2019',range(2019,2020)),('2019-2023',range(2019,2024)))


from hpv.calibrations.tr4.shared.reporting.progression_probabilities import competing_probabilities as competing_probabilities


def write_report(output,report_path):
    output,report_path=Path(output),Path(report_path)
    inputs,central=f.prepare_inputs()
    selected={a:f.load(output/a/'selected_solution.json') for a in ARMS}
    full={a:f.from_E([selected[a]['theta'][k] for k in f.e.NAMES]) for a in ('reference_E1','reference_E2')}
    full.update({a:np.array([selected[a]['theta'][k] for k in f.NAMES]) for a in ('F1','F2')})
    state_rows={a:read_csv(output/a/'trajectories.csv') for a in ARMS}
    time={a:np.array([float(r['t']) for r in state_rows[a]]) for a in ARMS}
    x={a:np.array([[float(r[k]) for k in STATES] for r in state_rows[a]]) for a in ARMS}
    initial={a:{r['compartment']:float(r['initial']) for r in read_csv(output/a/'initial_conditions.csv')} for a in ARMS}
    data={a:read_csv(output/a/'annual_predictions_2016_2023.csv') for a in ARMS}
    lookup={a:{(int(r['year']),r['indicator']):r for r in data[a]} for a in ARMS}
    curves={a:read_csv(output/a/'annual_accumulation_curves.csv') for a in ARMS}
    contributions={a:read_csv(output/a/'objective_contributions.csv') for a in ARMS}
    parameter_rows=[[name,*[float(full[a][j]) for a in ARMS],'fraction' if j<3 else 'dimensionless' if j in (5,6,7,11,12,13) else 'year^-1'] for j,name in enumerate(f.NAMES)]
    ci_rows=[[name,*[initial[a][name] for a in ARMS]] for name in STATES]
    f.write_csv(output/'parameter_comparison.csv',['parameter',*ARMS,'units'],parameter_rows)
    f.write_csv(output/'initial_condition_comparison.csv',['compartment',*ARMS],ci_rows)
    metrics,periods,trends,comparison,endpoints=[],[],[],[],[]
    resolution=2*max(r['max_difference_cases'] for a in ARMS for r in f.load(output/a/'candidate_precision_checks.json') if r.get('passed'))
    for a in ARMS:
        for period,years in PERIODS:
            for j,name in enumerate(f.INDICATORS):
                r=[v for v in data[a] if v['observed'] and v['indicator']==name and int(v['year']) in years]
                error=np.array([float(v['signed_error']) for v in r]);obs=np.array([float(v['observed']) for v in r])
                weights=np.array([float(v['scientific_weight']) for v in r])
                jb=sum(float(v['J_bal_contribution']) for v in contributions[a] if v['indicator']==name and int(v['year']) in years)
                metrics.append([a,period,name,len(r),float(np.sqrt(np.mean(error**2))),float(np.mean(abs(error))),
                    float(np.mean(abs(error/obs))*100),float(np.sqrt(np.sum(weights*error**2)/sum(weights))/inputs.observations.scales[j]),jb])
                periods.append([a,period,name,jb])
        for name in f.INDICATORS:
            for year in range(2017,2024):
                before,after=lookup[a][year-1,name],lookup[a][year,name]
                if not before['observed'] or not after['observed']: continue
                do=float(after['observed'])-float(before['observed']);dp=float(after['predicted'])-float(before['predicted'])
                sign=int(np.sign(dp)) if abs(dp)>resolution else None
                trends.append([a,name,year,do,dp,dp-do,100*(float(after['observed'])/float(before['observed'])-1),
                    100*(float(after['predicted'])/float(before['predicted'])-1),sign==int(np.sign(do)) if sign is not None else None])
    direction=[]
    for a in ARMS:
        for name in f.INDICATORS:
            r=[v for v in trends if v[0]==a and v[1]==name]
            direction.append([a,name,sum(v[-1] is True for v in r),len(r),sum(v[-1] is None for v in r)])
    for year in range(2016,2024):
        for name in f.INDICATORS:
            observed=lookup[ARMS[0]][year,name]['observed']
            assert all(lookup[a][year,name]['observed']==observed for a in ARMS)
            comparison.append([year,name,observed,*[float(lookup[a][year,name]['predicted']) for a in ARMS]])
            for a in ARMS:
                r=[v for v in curves[a] if int(v['year'])==year]
                delta=abs(float(r[-1][name])-float(lookup[a][year,name]['predicted']))
                assert float(r[0][name])==0 and delta<1e-8
                endpoints.append([a,year,name,delta])
    f.write_csv(output/'metrics_by_indicator_period.csv',['model','period','indicator','n','RMSE_cases','MAE_cases','MAPE_percent','weighted_NRMSE','J_bal_contribution'],metrics)
    f.write_csv(output/'objective_period_contributions.csv',['model','period','indicator','J_bal_contribution'],periods)
    f.write_csv(output/'interannual_changes.csv',['model','indicator','year','observed_change_cases','predicted_change_cases','change_error_cases','observed_growth_percent','predicted_growth_percent','direction_agrees'],trends)
    f.write_csv(output/'direction_agreement.csv',['model','indicator','concordant','adjacent_pairs','indeterminate'],direction)
    f.write_csv(output/'annual_comparison.csv',['year','indicator','observed',*ARMS],comparison)
    f.write_csv(output/'comparison_endpoint_checks.csv',['model','year','indicator','absolute_error_cases'],endpoints)

    force,force_rows,probabilities,rates,stock_summary={},{},[],[],[]
    scientific=[]
    for a in ARMS:
        cfg=f.load(output/a/'configuration.json')['conditioning']
        base=w.prepare_inputs();base=replace(base,conditioning=replace(base.conditioning,**cfg))
        lf,lm,effective=[],[],[];points=[]
        for t,state in zip(time[a],x[a]):
            p=f.parameter_at(float(t),full[a],base)
            l_f=p.beta_f*state[7]/sum(state[6:]);l_m=p.beta_m*sum(state[2:5])/sum(state[:6]);eff=state[0]+(1-p.eV)*state[1]
            lf.append(l_f);lm.append(l_m);effective.append(eff)
            points.append([a,2016+t,l_f,(1-p.eV)*l_f,l_m,eff,state[1],sum(state[2:5]),state[7]])
        force_rows[a]=points;force[a]=dict(lf=np.array(lf),lm=np.array(lm),effective=np.array(effective))
        for j,name in enumerate(STATES): stock_summary.append([a,name,x[a][0,j],x[a][:,j].min(),x[a][:,j].max(),x[a][-1,j]])
        for year in range(2016,2024):
            p=f.parameter_at(float(year-2016),full[a],base,annual_year=year)
            end=f.parameter_at(float(year-2015),full[a],base,annual_year=year)
            rates.append([a,year,p.beta_f,p.beta_m,p.PL,p.PH,p.PrC])
            slope=end.J_df-p.J_df
            for state,prog,comp in (('If',p.PL,p.gamma_f),('L',p.PH,p.r_I),('H',p.PrC,p.r_L)):
                total=prog+comp+p.J_df
                fp,fc,fd,stay=competing_probabilities(prog,comp,p.J_df,slope)
                assert abs(fp+fc+fd+stay-1)<1e-12
                probabilities.append([a,year,state,prog,1/total,fp,fc,fd,stay])
        bf=x[a][:,2:5].sum(axis=1)
        scientific.append([a,float(x[a][0,2]),float(x[a][:,7].max()),float(x[a][-1,7]),float(x[a][:,1].max()),float(x[a][-1,1]),
            float(bf[-1]),float(x[a][-1,7]/bf[-1]),min(lf),max(lf),min(lm),max(lm)])
    f.write_csv(output/'forces_and_effective_susceptibility.csv',['model','year','lambda_f','lambda_f_vaccinated','lambda_m','effective_susceptibility','Vf','Bf','Im'],[r for a in ARMS for r in force_rows[a]])
    f.write_csv(output/'progression_competing_risks.csv',['model','year','state','progression_rate','local_mean_first_exit_years','probability_progression','probability_recovery_or_regression','probability_demographic_exit','probability_no_exit'],probabilities)
    f.write_csv(output/'rates_by_year.csv',['model','year','beta_f','beta_m','PL','PH','PrC'],rates)
    f.write_csv(output/'compartment_summary.csv',['model','state','initial','minimum','maximum','closing_2023'],stock_summary)
    f.write_csv(output/'scientific_comparison.csv',['model','If0','Im_max','Im_closing_2023','Vf_max','Vf_closing_2023','Bf_closing_2023','male_female_infectious_ratio_closing','lambda_f_min','lambda_f_max','lambda_m_min','lambda_m_max'],scientific)

    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.ticker import MaxNLocator
    plt.rcParams.update({'font.size':9,'axes.spines.top':False,'axes.spines.right':False})
    figures=output/'figures';figures.mkdir(exist_ok=False);inventory=[]
    def save(fig,name,description):
        fig.savefig(figures/(name+'.png'),dpi=170,bbox_inches='tight');plt.close(fig);inventory.append([name+'.png',description])
    def bands(ax):
        ax.axvspan(2016,2020,color='#80b5d0',alpha=.10);ax.axvspan(2020,2022,color='#999999',alpha=.12);ax.axvspan(2022,2024,color='#e4b265',alpha=.15)
        ax.axvline(2019,color='#8555a4',ls=':',lw=1,label='Cambio de tasas: 2019');ax.axvline(2020,color='#888888',ls=':',lw=.7);ax.axvline(2022,color='#a87516',ls=':',lw=.7);ax.grid(alpha=.2)
    def legend(fig,ax,cols=2):
        handles,labels=ax.get_legend_handles_labels();fig.legend(handles,labels,loc='outside lower center',ncols=cols)
    fig,axes=plt.subplots(2,2,figsize=(12,8),layout='constrained')
    for ax,name,title in zip(axes.flat,f.INDICATORS,TITLES):
        for a in ARMS: ax.plot(range(2016,2024),[float(lookup[a][y,name]['predicted']) for y in range(2016,2024)],'o-',color=COLORS[a],label=LABELS[a])
        ys=[y for y in range(2016,2024) if lookup[ARMS[0]][y,name]['observed']]
        ax.scatter(ys,[float(lookup[ARMS[0]][y,name]['observed']) for y in ys],color='black',marker='s',label='SICAM anual',zorder=5)
        bands(ax);ax.set(title=title,xlabel='Año',ylabel='Casos nuevos anuales',xlim=(2015.8,2023.5),xticks=range(2016,2024));ax.tick_params(axis='x',rotation=35)
    legend(fig,axes.flat[0]);fig.suptitle('Comparación descriptiva · mismos 31 datos y pesos 1.0 / 0.3 / 1.5')
    save(fig,'annual_incidence_E1_F1_E2_F2_SICAM','Incidencias anuales de E1, F1, E2 y F2 frente a SICAM.')
    fig,axes=plt.subplots(2,2,figsize=(12,8),layout='constrained')
    for ax,name,title in zip(axes.flat,f.INDICATORS,TITLES):
        for a in ARMS:
            r=[v for v in trends if v[0]==a and v[1]==name];ax.plot([v[2] for v in r],[v[4] for v in r],'o-',color=COLORS[a],label=LABELS[a])
        r=[v for v in trends if v[0]==ARMS[0] and v[1]==name];ax.plot([v[2] for v in r],[v[3] for v in r],'s--',color='black',label='Cambio SICAM')
        bands(ax);ax.axhline(0,color='#777777',lw=.8);ax.set(title=title,xlabel='Año final del par',ylabel='Cambio de casos frente al año anterior',xlim=(2016.8,2023.3))
    legend(fig,axes.flat[0]);fig.suptitle('Cambios interanuales · evaluación de magnitud y dirección')
    save(fig,'interannual_changes_E1_F1_E2_F2','Cambios interanuales de los cuatro candidatos y de los registros.')
    for name,title in zip(f.INDICATORS,TITLES):
        fig,axes=plt.subplots(2,4,figsize=(18,9),layout='constrained')
        for ax,y in zip(axes.flat,range(2016,2024)):
            finals={}
            for a in ARMS:
                r=[v for v in curves[a] if int(v['year'])==y];values=[float(v[name]) for v in r]
                ax.plot([float(v['month']) for v in r],values,color=COLORS[a],label=LABELS[a]);ax.scatter(12,values[-1],color=COLORS[a],s=17,zorder=4);finals[a]=values[-1]
            observed=lookup[ARMS[0]][y,name]['observed']
            text=f'SICAM {float(observed):,.0f}' if observed else 'Sin observación SICAM'
            if observed: ax.axhline(float(observed),color='black',ls='--',label='SICAM: total anual observado')
            for tag,a in zip(('E1','F1','E2','F2'),ARMS):
                text+=f'\n{tag}: {finals[a]:,.0f}'
                if observed: text+=f' ({100*(finals[a]/float(observed)-1):+.1f}%)'
            ax.text(.035,.96,text,transform=ax.transAxes,va='top',fontsize=7.5,bbox=dict(facecolor='white',alpha=.86,edgecolor='none'))
            wt=1 if y<=2019 else .3 if y<=2021 else 1.5
            ax.set(title=f'{y} · peso {wt:g}',xlabel='Meses desde inicio del año',ylabel='Casos nuevos acumulados',xlim=(0,12),ylim=(0,None),xticks=(0,3,6,9,12))
            ax.set_facecolor('#f2f6fa' if y<=2019 else '#f1f1f1' if y<=2021 else '#fff6e6');ax.yaxis.set_major_locator(MaxNLocator(4));ax.grid(alpha=.2)
        legend(fig,axes.flat[-1],cols=2);fig.suptitle(f'{title} · acumuladores anuales · SICAM sólo aporta el total anual')
        save(fig,name+'_annual_accumulation_E1_F1_E2_F2',f'{title}: acumulación intranual en ocho paneles; totales SICAM sin trayectoria mensual inventada.')
    fig,axes=plt.subplots(2,4,figsize=(18,8),layout='constrained')
    for j,(ax,name) in enumerate(zip(axes.flat,STATES)):
        for a in ARMS: ax.plot(2016+time[a],x[a][:,j],color=COLORS[a],label=LABELS[a])
        bands(ax);ax.set(title=name,xlabel='Año',ylabel='Fracción del mismo sexo',xlim=(2016,2024));ax.ticklabel_format(axis='y',style='sci',scilimits=(-3,3))
    legend(fig,axes.flat[0]);fig.suptitle('Ocho estados continuos · 2024.0 es sólo cierre de 2023')
    save(fig,'eight_compartments_E1_F1_E2_F2','Evolución de los ocho compartimentos de los cuatro candidatos.')
    fig,axes=plt.subplots(1,2,figsize=(12,5),layout='constrained')
    for ax,key,title in zip(axes,('lf','lm'),('Fuerza de infección femenina','Fuerza de infección masculina')):
        for a in ARMS: ax.plot(2016+time[a],force[a][key],color=COLORS[a],label=LABELS[a])
        bands(ax);ax.set(title=title,xlabel='Año',ylabel='Tasa (años⁻¹)',xlim=(2016,2024))
    legend(fig,axes[0]);fig.suptitle('Fuerzas efectivas · no son probabilidades de transmisión por pareja')
    save(fig,'forces_of_infection_E1_F1_E2_F2','Fuerzas de infección femenina y masculina.')
    fig,axes=plt.subplots(1,2,figsize=(12,5),layout='constrained')
    for a in ARMS:
        axes[0].plot(2016+time[a],x[a][:,1],color=COLORS[a],label=LABELS[a]);axes[1].plot(2016+time[a],force[a]['effective'],color=COLORS[a],label=LABELS[a])
    for ax,title in zip(axes,('Vf','Sf + (1−eV)Vf')): bands(ax);ax.set(title=title,xlabel='Año',ylabel='Fracción femenina',xlim=(2016,2024))
    legend(fig,axes[0]);fig.suptitle('Vacunación y susceptibilidad efectiva')
    save(fig,'vaccination_effective_susceptibility_E1_F1_E2_F2','Evolución de Vf y susceptibilidad efectiva femenina.')
    fig,axes=plt.subplots(1,2,figsize=(12,5),layout='constrained')
    for ax,j,title in zip(axes,(2,3),('beta_f','beta_m')):
        for a in ARMS:
            r=[v for v in rates if v[0]==a];ax.step([v[1] for v in r]+[2024],[v[j] for v in r]+[r[-1][j]],where='post',color=COLORS[a],label=LABELS[a])
        bands(ax);ax.set(title=title,xlabel='Año',ylabel='Coeficiente (años⁻¹)',xlim=(2016,2024))
    legend(fig,axes[0]);fig.suptitle('Transmision: cuatro bloques, misma estructura de E')
    save(fig,'transmission_by_period_E1_F1_E2_F2','Coeficientes de transmisión de ambos sexos por periodo.')
    fig,axes=plt.subplots(1,3,figsize=(15,5),layout='constrained')
    for ax,j,title in zip(axes,(4,5,6),('PL: If→L','PH: L→H','PrC: H→CC')):
        for a in ARMS:
            r=[v for v in rates if v[0]==a]
            ax.step([v[1] for v in r]+[2024],[v[j] for v in r]+[r[-1][j]],where='post',color=COLORS[a],label=LABELS[a])
        bands(ax);ax.set(title=title,xlabel='Año',ylabel='Tasa (años⁻¹)',xlim=(2016,2024))
    legend(fig,axes[0]);fig.suptitle('Progresiones: E en dos bloques; F en cuatro bloques')
    save(fig,'progression_rates_by_period_E1_F1_E2_F2','PL, PH y PrC por periodo; escalones sin reinicialización de estados.')
    fig,axes=plt.subplots(1,3,figsize=(15,5),layout='constrained')
    for ax,state,title in zip(axes,('If','L','H'),('If→L','L→H','H→CC')):
        for a in ARMS:
            r=[v for v in probabilities if v[0]==a and v[2]==state]
            ax.plot([v[1] for v in r],[100*v[5] for v in r],'o-',color=COLORS[a],label=LABELS[a])
        bands(ax);ax.set(title=title,xlabel='Año de inicio',ylabel='Primera progresión anual (%)',ylim=(0,100),xlim=(2016,2023))
    legend(fig,axes[0]);fig.suptitle('Probabilidades de primera salida: progresión frente a riesgos competitivos')
    save(fig,'competitive_progression_probabilities_E1_F1_E2_F2','Probabilidades anuales de progresión con recuperación/regresión y salida demográfica.')
    seed_rows=[]
    for a in ('F1','F2'):
        for j,state in enumerate(STATES):
            seed=float(central.initial[j]);final=initial[a][state]
            seed_rows.append([a,state,seed,final,final-seed,100*(final/seed-1) if seed else None,
                'estimated_with_If0_scenario' if a=='F2' and j==2 else 'estimated' if j in (2,3,4)
                else 'population_balance' if j in (0,6) else 'conditioned'])
    f.write_csv(output/'central_seeds_vs_final_initial_conditions.csv',
        ['model','compartment','central_epidemiological_seed','final','signed_difference','percent_difference','status'],seed_rows)
    fig,axes=plt.subplots(1,3,figsize=(14,5),layout='constrained')
    for ax,j in zip(axes,(2,3,4)):
        values=[central.initial[j],initial['F1'][STATES[j]],initial['F2'][STATES[j]]]
        bars=ax.bar(['Referencia central','F1','F2'],np.array(values)*1e5,color=['#7b899b',COLORS['F1'],COLORS['F2']])
        for bar,value in zip(bars,values):
            ax.annotate(f'{value:.6g}',(bar.get_x()+bar.get_width()/2,bar.get_height()),ha='center',va='bottom',fontsize=9)
        ax.set(title=STATES[j]+'0',ylabel='Personas por 100 000 mujeres',ylim=(0,max(values)*1e5*1.25));ax.grid(axis='y',alpha=.2)
    fig.suptitle('Referencias epidemiológicas y CI estimadas · etiquetas en fracción femenina · F2 restringe sólo If0')
    save(fig,'central_seeds_vs_estimated_CI_F1_F2','Referencias centrales frente a If0, L0 y H0 finales de F1/F2.')
    f.write_csv(output/'figure_inventory.csv',['filename','description'],inventory)
    budgets={a:f.load(output/a/'computational_budget.json') for a in ('F1','F2')}
    reserves={a:f.load(output/a/'diagnostic_budget.json') for a in ('F1','F2')}
    checks={a:f.load(output/a/'numerical_checks.json') for a in ('F1','F2')}
    identifiers={a:f.load(output/a/'identifiability.json') for a in ('F1','F2')}
    starts={a:f.load(output/a/'multistart.json') for a in ('F1','F2')}
    direction_total={a:[sum(v[2] for v in direction if v[0]==a),sum(v[3] for v in direction if v[0]==a)] for a in ARMS}
    paired=[]
    for a,reference in (('F1','reference_E1'),('F2','reference_E2')):
        for name in f.INDICATORS:
            old=next(v for v in metrics if v[0]==reference and v[1]=='2016-2023' and v[2]==name)
            new=next(v for v in metrics if v[0]==a and v[1]=='2016-2023' and v[2]==name)
            paired.append([a,reference,name,old[8],new[8],new[8]-old[8],old[4],new[4],new[4]-old[4]])
    f.write_csv(output/'paired_indicator_comparison.csv',
        ['model','reference','indicator','reference_J_bal_contribution','F_J_bal_contribution','J_bal_difference',
         'reference_RMSE_cases','F_RMSE_cases','RMSE_difference'],paired)
    summary=dict(objectives={a:{k:selected[a][k] for k in ('J_bal','J_raw','J_uniform')} for a in ARMS},
        direction_agreement=direction_total,scientific_rows=scientific,search_budgets=budgets,diagnostic_budgets=reserves,
        F2_authorized_conditional_scenario=True,R521_operational_equivalence_verified=False,free_parameters=14,
        F1_If0=float(full['F1'][0]),F2_If0=float(full['F2'][0]),F2_interval=[.021,.028],
        E_embedding_preflight=f.load(output/'preflight_budget.json')['E_reproduction'],
        paired_J_difference={a:selected[a]['J_bal']-selected[ref]['J_bal'] for a,ref in (('F1','reference_E1'),('F2','reference_E2'))},
        simultaneous_indicator_improvement={a:all(v[5]<0 for v in paired if v[0]==a) for a in ('F1','F2')},
        endpoint_error_cases=max(v[-1] for v in endpoints),direction_resolution_cases=resolution,
        no_independent_validation=True,references_refitted=False,preservation=f.verify_preservation(output))
    f.write_json(output/'comparison_summary.json',summary)
    rel=lambda p:os.path.relpath(p,report_path.parent).replace('\\','/')
    objectives=table(['Objetivo','E1','F1','E2','F2'],[[k,*[n(selected[a][k]) for a in ARMS]] for k in ('J_bal','J_raw','J_uniform')])
    params=table(['Parámetro','E1','F1','E2','F2','Unidad'],[[v[0],*[n(x) for x in v[1:5]],v[5]] for v in parameter_rows])
    initials=table(['Estado','E1','F1','E2','F2'],[[v[0],*[n(x) for x in v[1:]]] for v in ci_rows])
    seed_table=table(['Modelo','CI','Referencia central','Final','Diferencia','Diferencia %'],
        [[v[0],v[1],n(v[2]),n(v[3]),n(v[4]),n(v[5]) if v[5] is not None else 'No definida: referencia cero']
         for v in seed_rows if v[1] in ('If','L','H')])
    metric_table=table(['Modelo','Indicador','RMSE casos','MAPE %','Aporte J_bal'],
        [[v[0],v[2],f'{v[4]:.2f}',f'{v[6]:.2f}',n(v[8])] for v in metrics if v[1]=='2016-2023'])
    pair_table=table(['Variante','Referencia','Indicador','J referencia','J nuevo','Diferencia J','RMSE referencia','RMSE nuevo'],
        [[v[0],v[1],v[2],n(v[3]),n(v[4]),n(v[5]),f'{v[6]:.2f}',f'{v[7]:.2f}'] for v in paired])
    period_table=table(['Modelo','Periodo de ponderación','Aporte J_bal'],[[a,p,n(sum(v[3] for v in periods if v[0]==a and v[1]==p))]
        for a in ARMS for p in ('2016-2019','2020-2021','2022-2023')])
    block_table=table(['Modelo','Bloque','beta_f','beta_m','PL','PH','PrC'],
        [[a,label,*[n(v) for v in next(row for row in rates if row[0]==a and row[1]==year)[2:]]]
         for a in ARMS for label,year in (('2016–2018',2016),('2019',2019),('2020–2021',2020),('2022–2023',2022))])
    science_table=table(['Magnitud','E1','F1','E2','F2'],[
        ['Im máximo %',*[n(100*v[2]) for v in scientific]],['Im cierre 2023 %',*[n(100*v[3]) for v in scientific]],
        ['Vf máximo %',*[n(100*v[4]) for v in scientific]],['Vf cierre 2023 %',*[n(100*v[5]) for v in scientific]],
        ['Bf cierre 2023 %',*[n(100*v[6]) for v in scientific]],
        ['lambda_f rango',*[f'{n(v[8])}–{n(v[9])}' for v in scientific]],
        ['lambda_m rango',*[f'{n(v[10])}–{n(v[11])}' for v in scientific]]])
    risk_table=table(['Modelo','Año representativo','Estado','Tasa','Tiempo local años','Progresión %','Recup./regresión %','Egreso %','Sin salida %'],
        [[v[0],v[1],v[2],n(v[3]),n(v[4]),*[f'{100*x:.3f}' for x in v[5:]]]
         for v in probabilities if v[0] in ('F1','F2') and v[1] in (2016,2019,2020,2022)])
    start_table=table(['Variante','Inicio','J_bal inicial','J_bal final búsqueda','Convergencia conjunta','Motivo','Integraciones','Segundos'],
        [[a,v['label'],n(v['J_bal_initial']) if v['J_bal_initial'] is not None else 'No disponible',
          n(v['J_bal']) if v['J_bal'] is not None else 'Sin candidato',v['success'],str(v['message']).replace('|','/'),
          v['actual_simulations'],f"{v['elapsed_seconds']:.2f}"] for a in ('F1','F2') for v in starts[a]])
    idrows=[]
    for a in ('F1','F2'):
        local=identifiers[a].get('B_temporal')
        if local:
            c=np.array(local['column_cosines'])
            idrows.append([a,n(local['condition']),n(c[3,4]),n(c[5,11]),n(c[6,12]),n(c[7,13]),n(c[0,8])])
    idtable=table(['Variante','Condición reescalada','cos beta_f–beta_m','cos a2–b2','cos a3–b3','cos a4–b4','cos If0–PL1'],idrows)
    budget_table=table(['Variante','Integraciones búsqueda/9000','Segundos búsqueda/1800','Fallos','Integraciones comprobación/180','Segundos comprobación/90'],
        [[a,budgets[a]['actual_simulations'],f"{budgets[a]['elapsed_seconds']:.3f}",budgets[a]['failed_simulations'],
          reserves[a]['actual_simulations'],f"{reserves[a]['elapsed_seconds']:.3f}"] for a in ('F1','F2')])
    numerical_table=table(['Variante','Balance máximo','Estado mínimo','Cuadratura normalizada','Continuidad 2022'],
        [[a,*[n(checks[a][k]) for k in ('max_balance_error','min_state','max_quadrature_error_normalized','state_continuity_2022_error')]] for a in ('F1','F2')])
    nesting_table=table(['Referencia','Error máximo casos','J archivado','J reproducido','Diferencia J'],
        [[a,n(v['max_difference_cases']),n(v['archived_J_bal']),n(v['reproduced_J_bal']),n(v['absolute_J_difference'])]
         for a,v in summary['E_embedding_preflight'].items()])
    image_text='\n\n'.join(f'### {description}\n\n![{description}]({rel(figures/name)})' for name,description in inventory)
    improvement={a:100*(1-selected[a]['J_bal']/selected[ref]['J_bal']) for a,ref in (('F1','reference_E1'),('F2','reference_E2'))}
    search_problem={a:f.load(output/a/'embedded_E_comparison.json')['F_search_loss_exceeds_E'] for a in ('F1','F2')}
    text=f'''# Tr4 — Experimento F: progresiones en cuatro bloques

## Resultados y alcance

Se ejecutaron exclusivamente **F1 y F2**, calibraciones descriptivas de catorce parámetros. La única ampliación científica respecto de E fue añadir b3 y b4 a las progresiones. La estructura de transmisión, las ocho ecuaciones y el contrato de CI se conservan. Los valores de todos los parámetros estimables se ajustaron de nuevo; las betas no se congelaron. E1/E2 se copiaron y verificaron sin reajustarlos.

{objectives}

F1 reduce J_bal frente a E1 en **{improvement['F1']:.4f} %** y estima If0={full['F1'][0]:.9g}; F2 lo reduce frente a E2 en **{improvement['F2']:.4f} %** y estima If0={full['F2'][0]:.9g}. Son pérdidas descriptivas de búsquedas locales acotadas, no verosimilitudes ni pruebas de significación. Todos los años 2016–2023 participaron: **no hay validación temporal independiente**. J_raw y J_uniform se registran sin seleccionar por ellos.

## Equivalencia previa con E y capacidad de la familia

{nesting_table}

Antes de optimizar se reprodujeron los conteos anuales y objetivos archivados de E1/E2 mediante b3=b4=b2, con tolerancias de 1e-8 casos y 1e-11 en J. La comparación de precisión de búsqueda frente a estricta se evalúa por separado. La familia F contiene E; su mínimo global no puede ser peor. Indicadores de que el candidato local seleccionado quedó por encima de su E correspondiente: **{search_problem}**. Si alguno fuera verdadero, corresponde a búsqueda/selección numérica local y no a inferioridad estructural de F. No se afirman mínimos globales.

## Contrato epidemiológico y catorce parámetros

{params}

Las coordenadas repetidas b3=b4=b2 en las columnas E son identidades de incrustación para comparar, no parámetros adicionales estimados en E. F sí estima los catorce componentes. Las tasas y betas son años⁻¹; las CI son fracciones y a2/a3/a4/b2/b3/b4 son factores adimensionales.

La transmisión conserva E: factores 1, a2, a3 y a4 respecto a beta_f1/beta_m1 en 2016–2018, 2019, 2020–2021 y 2022–2023. Las progresiones PL/PH/PrC comparten respectivamente 1, b2, b3 y b4 en los mismos bloques. Ningún factor es acumulativo. Los saltos se aplican exactamente al inicio de 2019/2020/2022 a las ecuaciones y los flujos, sin reiniciar estados.

{block_table}

Se mantienen LSODA, quinquenio_15_19 desde 2016, constant_population_differentiated, eV=0.93, recuperaciones gamma_f=0.72/gamma_m=1.36, regresiones rI=0.32/rL=0.22, mortalidad y calendarios/cierres originales. No se añaden pérdida de inmunidad ni mecanismos de detección. Los factores son parámetros efectivos; un cambio estimado no demuestra cambio biológico de progresión durante la pandemia.

## Condiciones iniciales y semillas

{initials}

{seed_table}

If0/L0/H0 se estiman una sola vez al inicio de 2016. Vf0=0, Cf0 central≈0.000318 e Im0=0.05 permanecen condicionados. Sf0=1−If0−L0−H0−Cf0 y Sm0=1−Im0. F1 conserva no negatividad y balance. F2 restringe sólo 0.021≤If0≤0.028 como escenario condicionado a la interpretación autorizada de R521, **sin equivalencia documental demostrada**. El intervalo no es una región determinista exacta ni una incertidumbre posterior. No se crearon límites nuevos para L0/H0 ni residuos de prevalencia.

El primer inicio físico de F1 es el óptimo E1, y el de F2 el óptimo E2, ambos con b3=b4=b2. Además se incluyen las CI centrales leídas de calculate_initial_conditions(coverage=0.): If0=0.024, L0=0.0062832 y H0=0.0007176, con distintas tasas/factores y semillas alternativas reproducibles de E. No se usa F1 para sembrar F2. Valores completos y hashes quedaron guardados antes de las pruebas en execution_contract.json; el [protocolo]({rel(f.PROTOCOL)}) detalla seis inicios por variante. Las prevalencias originales no se modifican ni se convierten en penalización de proximidad.

## Datos, objetivo y errores

Se conservan las mismas 31 observaciones SICAM: HPV/LSIL/HSIL 2016–2023 y CC 2017–2023, sin CC 2016 ni datos masculinos sintéticos. El supuesto de casos nuevos asociados a HPV16 es el autorizado por la investigadora; la definición operativa original del registro sigue pendiente. No se modifica el operador de incidencia.

J_bal=suma_j suma_y [w_y/W_j] [(pred_yj−obs_yj)/s_j]², con W_j=suma_y w_y para los datos existentes del indicador. Escalas {inputs.observations.scales.tolist()}, pesos 1.0 para 2016–2019, 0.3 para 2020–2021 y 1.5 para 2022–2023. Se preservan las proporciones, máscara y denominadores Pob_F. Los casos anuales son Pob_F(y) por la integral de qf=beta_f Im/Nm·[Sf+0.07Vf], qL=PL(t)If, qH=PH(t)L y qC=PrC(t)H. Son flujos brutos, no diferencias netas ni prevalencias; los retornos del modelo pueden originar reingresos al flujo.

{metric_table}

{pair_table}

Mejora simultánea de los cuatro aportes ponderados por indicador: **{summary['simultaneous_indicator_improvement']}**. Esto no requiere que todos los errores anuales o signos mejoren. Los CSV guardan RMSE, MAE, MAPE, NRMSE ponderado, pérdidas, errores con signo/absolutos/porcentuales y observaciones originales. CC 2016 es sólo predicción y no aporta residuo.

{period_table}

Los tres periodos de ponderación particionan el objetivo. Las vistas por cuatro bloques y la vista 2019–2023 en los CSV son alternativas y no deben sumarse otra vez con esa partición. El peso pandémico 0.3 no estima ni corrige subregistro. No se cambiaron pesos después de observar resultados.

## Forma temporal y concordancia

{table(['Modelo','Indicador','Signos concordantes','Pares','Indeterminados'],direction)}

Totales: {', '.join(a+': '+str(v[0])+'/'+str(v[1]) for a,v in direction_total.items())}. interannual_changes.csv conserva magnitudes y tasas de crecimiento, además de signos. Cambios menores que {resolution:.6g} casos se clasifican indeterminados por precisión (dos veces la mayor diferencia normal/estricta), no por un criterio clínico.

Permitir cambios en las progresiones produce saltos de los flujos anuales desde 2019/2020/2022, aunque los stocks continúen. Una caída/recuperación mejor representada puede reflejar parámetros efectivos que absorben detección/registro. Estas calibraciones no separan procesos biológicos de observacionales ni justifican atribuir causalmente los factores a la pandemia.

## Estados, fuerzas y plausibilidad

{science_table}

Los rangos son extremos de malla, no intervalos. Bf=If+L+H es el reservorio transmisible femenino; If excluye L/H. Lambda_f=beta_f Im/Nm y lambda_m=beta_m Bf/Nf son fuerzas poblacionales, no probabilidades por pareja. La fuerza residual en vacunadas es 0.07 lambda_f y la susceptibilidad efectiva es Sf+0.07Vf. Vf0=0 no impide una acumulación posterior alta bajo el calendario fijo. El punto 2024.0 sólo cierra 2023.

Se deben revisar simultáneamente las CI, Im, Vf, tasas y cambios de factores. Un If0 positivo impuesto en F2 no demuestra plausibilidad; un If0 cercano a cero en F1 no demuestra ausencia real de infección. No se acepta un candidato científicamente sólo por reducir J. Los seis candidatos estrictamente verificados por variante se conservan en candidates, con sus parámetros, estados y acumulados, para examinar compensaciones sin nuevos ajustes.

## Progresión con riesgos competitivos por bloque

{risk_table}

progression_competing_risks.csv incluye 96 filas: cuatro modelos, ocho años y tres estados. Para una persona en If/L/H al inicio del año, con progresión p, recuperación/regresión r y df(u)=df0+s·u, S(u)=exp[−(p+r+df0)u−s·u²/2]. Se integra p·S(u), r·S(u), df(u)·S(u) y se conserva S(1), verificando suma uno. Son probabilidades de primera salida desde ese estado, sin reingresos posteriores; no riesgo vital ni probabilidad de cáncer desde infección. El tiempo local 1/(p+r+df0) congela los riesgos iniciales y no representa duración total hasta CC.

## Identificabilidad acotada

{idtable}

Estado de diagnóstico local: {', '.join(a+'='+identifiers[a]['status'] for a in ('F1','F2'))}. Se planificó un Jacobiano físico 31×14 por variante, con pasos unilaterales factibles 0.001×max(|theta|,escala) y reescalado max(|theta|,escala). Los pasos de If0 en F2 respetan el intervalo. Se guardan matriz, pasos, valores singulares, cosenos y dirección más débil cuando se completa. Los cosenos son alineamientos de columnas, no correlaciones posteriores; la condición depende del reescalado.

Se examinan beta_f–beta_m, CI–progresiones y a_k–b_k. Convergencia, repetición entre seis inicios o rango numérico completo no prueban unicidad o identificación estructural. No se calcularon perfiles, intervalos, MCMC ni sensibilidad amplia. Si una fase diagnóstica no completa, su error y presupuesto se conservan sin inferir información ausente.

## Convergencia, presupuesto y comprobaciones

{start_table}

{budget_table}

Los límites por variante fueron seis inicios, 1500 integraciones por inicio, 9000/1800 s de búsqueda y 180/90 s de comprobación. Bloques CI/tasas/conjunto 3/11/14 y nfev 10/15/80; simplex/log1p, TRF, pérdida lineal, escalas heredadas ampliadas a b3/b4, ftol=xtol=1e-7 y gtol=1e-6. Los pasos del Jacobiano numérico consumen integraciones y no equivalen a nfev. Los registros distinguen convergencia, agotamiento y fallos sin ampliar presupuestos.

La selección fue admisibilidad/precisión, preferencia por convergencia conjunta y menor J_bal estricto en esa categoría, con orden de semilla como desempate. No se seleccionó por cercanía a prevalencias ni por J_raw. Las reglas y semillas no cambiaron después de resultados.

{numerical_table}

LSODA de búsqueda 1e-9/1e-12 y paso máximo 0.2 años; verificación estricta 1e-11/1e-14 y cuadratura independiente. Los {len(endpoints)} extremos de acumulados coinciden con las incidencias archivadas, diferencia máxima {summary['endpoint_error_cases']:.6g} casos; cada acumulador empieza en cero cada año. Los ocho estados continúan en cada cierre y al comenzar el bloque siguiente, con poblaciones conservadas. No se integra antes de 2016.

Las once pruebas focalizadas verifican catorce coordenadas, dominios F1/F2, semillas centrales/principales E, beta idéntica a E, progresiones independientes por bloque, equivalencia E1/E2 previa, flujos/derivadas, continuidad, balances, no negatividad, Vf0 cero y vacunación activa, acumuladores, precisión, 31 residuos, reproducibilidad/cachés y Jacobianos analíticos mock de 14 columnas para ambos escenarios. Los mocks no integran ODE. Las comprobaciones reales de preflight se cargan a F1; F2 no las repite.

La preservación SHA-256 verifica **{summary['preservation']['historical_files']} archivos históricos** y copias de E1/E2. No se modificaron E1/E2/D/B, ecuaciones, SICAM, referencias centrales, calendarios, recuperación/regresión, mortalidad, MATLAB, Tr6 o Tr8. No se realizaron experimentos adicionales.

## Archivos y figuras

Informe: `{report_path}`

Resultados: `{output}`

Figuras: `{figures}`

{table(['PNG generado','Contenido'],inventory)}

Se generaron las trece figuras; ninguna categoría quedó omitida. En VS Code, Ctrl+P, pegar la ruta completa del PNG y Enter. Para el informe, abrir el Markdown y pulsar Ctrl+Shift+V. Las líneas de 2019/2020/2022 marcan cambios sin reinicialización y los fondos indican pesos 1/0.3/1.5. En acumuladores SICAM sólo es el total anual horizontal, nunca una trayectoria mensual inventada; CC 2016 dice sin observación.

{image_text}

## Detención para revisión científica

F1/F2 se conservan como experimentos descriptivos condicionados al contrato autorizado. Corresponde revisar plausibilidad e identificación antes de decidir otra modificación. No constituyen automáticamente estados de enlace históricos. Se detiene el trabajo después de la comparación, sin nuevas calibraciones o reconstrucciones anteriores a 2016.
'''
    with report_path.open('x',encoding='utf-8') as h:h.write(text)

# BEGIN SHARED COMPATIBILITY
from hpv.calibrations.tr4.shared._compat import bind_legacy as _bind_shared_legacy
_bind_shared_legacy(__name__, {'competing_probabilities': ['hpv.calibrations.tr4.shared.reporting.progression_probabilities', 'competing_probabilities'], 'quad': ['hpv.calibrations.tr4.shared.reporting.progression_probabilities', 'quad']})
# END SHARED COMPATIBILITY
