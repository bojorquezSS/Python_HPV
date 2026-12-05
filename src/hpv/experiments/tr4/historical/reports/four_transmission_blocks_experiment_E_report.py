"""Four-way fixed-artifact comparison; no fitting or ODE integration."""
from dataclasses import replace
from pathlib import Path
import os

import numpy as np
from scipy.integrate import quad

from hpv.models.tr4 import four_transmission_blocks_experiment_E as f
from hpv.models.tr4 import time_varying_progression_calibration as m3
from hpv.models.tr4 import temporal_weighted_calibration as w
from hpv.models.tr4.zero_initial_vaccination_report import read_csv, table, n

ARMS=('reference_B','reference_D','E1','E2')
LABELS={'reference_B':'B: M1, CI libres','reference_D':'D: dos bloques, progresiones variables',
    'E1':'E1: cuatro bloques, If0 libre','E2':'E2: cuatro bloques, If0 restringido'}
COLORS={'reference_B':'#b17a22','reference_D':'#2864a5','E1':'#c44048','E2':'#538050'}
STATES=w.COMPARTMENTS
TITLES=('HPV femenino','LSIL','HSIL','CC')
PERIODS=(('2016-2023',range(2016,2024)),('2016-2019',range(2016,2020)),
    ('2020-2021',range(2020,2022)),('2022-2023',range(2022,2024)),
    ('2016-2018',range(2016,2019)),('2019',range(2019,2020)),('2019-2023',range(2019,2024)))


def write_report(output,report_path):
    output,report_path=Path(output),Path(report_path)
    inputs,central=f.prepare_inputs()
    selected={a:f.load(output/a/'selected_solution.json') for a in ARMS}
    full={'reference_B':f.from_D(np.r_[[selected['reference_B']['theta'][k] for k in w.NAMES],1.]),
        'reference_D':f.from_D([selected['reference_D']['theta'][k] for k in f.m3.NAMES])}
    full.update({a:np.array([selected[a]['theta'][k] for k in f.NAMES]) for a in ('E1','E2')})
    state_rows={a:read_csv(output/a/'trajectories.csv') for a in ARMS}
    time={a:np.array([float(r['t']) for r in state_rows[a]]) for a in ARMS}
    x={a:np.array([[float(r[k]) for k in STATES] for r in state_rows[a]]) for a in ARMS}
    initial={a:{r['compartment']:float(r['initial']) for r in read_csv(output/a/'initial_conditions.csv')} for a in ARMS}
    data={a:read_csv(output/a/'annual_predictions_2016_2023.csv') for a in ARMS}
    lookup={a:{(int(r['year']),r['indicator']):r for r in data[a]} for a in ARMS}
    curves={a:read_csv(output/a/'annual_accumulation_curves.csv') for a in ARMS}
    contributions={a:read_csv(output/a/'objective_contributions.csv') for a in ARMS}
    parameter_rows=[[name,*[float(full[a][j]) for a in ARMS],'fraction' if j<3 else 'dimensionless' if j in (5,6,7,11) else 'year^-1'] for j,name in enumerate(f.NAMES)]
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
                survival=lambda u:np.exp(-total*u-.5*slope*u*u)
                integral=quad(survival,0,1,epsabs=1e-13,epsrel=1e-12)[0]
                fd=quad(lambda u:(p.J_df+slope*u)*survival(u),0,1,epsabs=1e-13)[0]
                fp,fc,stay=prog*integral,comp*integral,survival(1)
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
    save(fig,'annual_incidence_B_D_E1_E2_SICAM','Incidencias anuales de B, D, E1 y E2 frente a SICAM.')
    fig,axes=plt.subplots(2,2,figsize=(12,8),layout='constrained')
    for ax,name,title in zip(axes.flat,f.INDICATORS,TITLES):
        for a in ARMS:
            r=[v for v in trends if v[0]==a and v[1]==name];ax.plot([v[2] for v in r],[v[4] for v in r],'o-',color=COLORS[a],label=LABELS[a])
        r=[v for v in trends if v[0]==ARMS[0] and v[1]==name];ax.plot([v[2] for v in r],[v[3] for v in r],'s--',color='black',label='Cambio SICAM')
        bands(ax);ax.axhline(0,color='#777777',lw=.8);ax.set(title=title,xlabel='Año final del par',ylabel='Cambio de casos frente al año anterior',xlim=(2016.8,2023.3))
    legend(fig,axes.flat[0]);fig.suptitle('Cambios interanuales · evaluación de magnitud y dirección')
    save(fig,'interannual_changes_B_D_E1_E2','Cambios interanuales de los cuatro candidatos y de los registros.')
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
            for tag,a in zip(('B','D','E1','E2'),ARMS):
                text+=f'\n{tag}: {finals[a]:,.0f}'
                if observed: text+=f' ({100*(finals[a]/float(observed)-1):+.1f}%)'
            ax.text(.035,.96,text,transform=ax.transAxes,va='top',fontsize=7.5,bbox=dict(facecolor='white',alpha=.86,edgecolor='none'))
            wt=1 if y<=2019 else .3 if y<=2021 else 1.5
            ax.set(title=f'{y} · peso {wt:g}',xlabel='Meses desde inicio del año',ylabel='Casos nuevos acumulados',xlim=(0,12),ylim=(0,None),xticks=(0,3,6,9,12))
            ax.set_facecolor('#f2f6fa' if y<=2019 else '#f1f1f1' if y<=2021 else '#fff6e6');ax.yaxis.set_major_locator(MaxNLocator(4));ax.grid(alpha=.2)
        legend(fig,axes.flat[-1],cols=2);fig.suptitle(f'{title} · acumuladores anuales · SICAM sólo aporta el total anual')
        save(fig,name+'_annual_accumulation_B_D_E1_E2',f'{title}: acumulación intranual en ocho paneles; totales SICAM sin trayectoria mensual inventada.')
    fig,axes=plt.subplots(2,4,figsize=(18,8),layout='constrained')
    for j,(ax,name) in enumerate(zip(axes.flat,STATES)):
        for a in ARMS: ax.plot(2016+time[a],x[a][:,j],color=COLORS[a],label=LABELS[a])
        bands(ax);ax.set(title=name,xlabel='Año',ylabel='Fracción del mismo sexo',xlim=(2016,2024));ax.ticklabel_format(axis='y',style='sci',scilimits=(-3,3))
    legend(fig,axes.flat[0]);fig.suptitle('Ocho estados continuos · 2024.0 es sólo cierre de 2023')
    save(fig,'eight_compartments_B_D_E1_E2','Evolución de los ocho compartimentos de los cuatro candidatos.')
    fig,axes=plt.subplots(1,2,figsize=(12,5),layout='constrained')
    for ax,key,title in zip(axes,('lf','lm'),('Fuerza de infección femenina','Fuerza de infección masculina')):
        for a in ARMS: ax.plot(2016+time[a],force[a][key],color=COLORS[a],label=LABELS[a])
        bands(ax);ax.set(title=title,xlabel='Año',ylabel='Tasa (años⁻¹)',xlim=(2016,2024))
    legend(fig,axes[0]);fig.suptitle('Fuerzas efectivas · no son probabilidades de transmisión por pareja')
    save(fig,'forces_of_infection_B_D_E1_E2','Fuerzas de infección femenina y masculina.')
    fig,axes=plt.subplots(1,2,figsize=(12,5),layout='constrained')
    for a in ARMS:
        axes[0].plot(2016+time[a],x[a][:,1],color=COLORS[a],label=LABELS[a]);axes[1].plot(2016+time[a],force[a]['effective'],color=COLORS[a],label=LABELS[a])
    for ax,title in zip(axes,('Vf','Sf + (1−eV)Vf')): bands(ax);ax.set(title=title,xlabel='Año',ylabel='Fracción femenina',xlim=(2016,2024))
    legend(fig,axes[0]);fig.suptitle('Vacunación y susceptibilidad efectiva')
    save(fig,'vaccination_effective_susceptibility_B_D_E1_E2','Evolución de Vf y susceptibilidad efectiva femenina.')
    fig,axes=plt.subplots(1,2,figsize=(12,5),layout='constrained')
    for ax,j,title in zip(axes,(2,3),('beta_f','beta_m')):
        for a in ARMS:
            r=[v for v in rates if v[0]==a];ax.step([v[1] for v in r]+[2024],[v[j] for v in r]+[r[-1][j]],where='post',color=COLORS[a],label=LABELS[a])
        bands(ax);ax.set(title=title,xlabel='Año',ylabel='Coeficiente (años⁻¹)',xlim=(2016,2024))
    legend(fig,axes[0]);fig.suptitle('Transmisión por bloques · cambio común desde 2019')
    save(fig,'transmission_by_period_B_D_E1_E2','Coeficientes de transmisión de ambos sexos por periodo.')
    fig,axes=plt.subplots(1,3,figsize=(15,5),layout='constrained')
    for ax,j,title in zip(axes,(4,5,6),('PL: If→L','PH: L→H','PrC: H→CC')):
        for a in ARMS:
            r=[v for v in rates if v[0]==a]
            ax.step([v[1] for v in r]+[2024],[v[j] for v in r]+[r[-1][j]],where='post',color=COLORS[a],label=LABELS[a])
        bands(ax);ax.set(title=title,xlabel='Año',ylabel='Tasa (años⁻¹)',xlim=(2016,2024))
    legend(fig,axes[0]);fig.suptitle('Progresiones: B constantes; D/E1/E2 con factor b2 desde 2019')
    save(fig,'progression_rates_by_period_B_D_E1_E2','PL, PH y PrC por periodo; escalones sin reinicialización de estados.')
    fig,axes=plt.subplots(1,3,figsize=(15,5),layout='constrained')
    for ax,state,title in zip(axes,('If','L','H'),('If→L','L→H','H→CC')):
        for a in ARMS:
            r=[v for v in probabilities if v[0]==a and v[2]==state]
            ax.plot([v[1] for v in r],[100*v[5] for v in r],'o-',color=COLORS[a],label=LABELS[a])
        bands(ax);ax.set(title=title,xlabel='Año de inicio',ylabel='Primera progresión anual (%)',ylim=(0,100),xlim=(2016,2023))
    legend(fig,axes[0]);fig.suptitle('Probabilidades de primera salida: progresión frente a riesgos competitivos')
    save(fig,'competitive_progression_probabilities_B_D_E1_E2','Probabilidades anuales de progresión con recuperación/regresión y salida demográfica.')
    seed_rows=[]
    for a in ('E1','E2'):
        for j,state in enumerate(STATES):
            seed=float(central.initial[j]);final=initial[a][state]
            seed_rows.append([a,state,seed,final,final-seed,100*(final/seed-1) if seed else None,
                'estimated_with_scenario_If0_bound' if a=='E2' and j==2 else 'estimated' if j in (2,3,4)
                else 'population_balance' if j in (0,6) else 'conditioned'])
    f.write_csv(output/'central_seeds_vs_final_initial_conditions.csv',
        ['model','compartment','central_epidemiological_seed','final','signed_difference','percent_difference','status'],seed_rows)
    fig,axes=plt.subplots(1,3,figsize=(14,5),layout='constrained')
    for ax,j in zip(axes,(2,3,4)):
        values=[central.initial[j],initial['E1'][STATES[j]],initial['E2'][STATES[j]]]
        bars=ax.bar(['Semilla central','E1','E2'],np.array(values)*1e5,color=['#7b899b',COLORS['E1'],COLORS['E2']])
        for bar,value in zip(bars,values):
            ax.annotate(f'{value:.6g}',(bar.get_x()+bar.get_width()/2,bar.get_height()),ha='center',va='bottom',fontsize=9)
        ax.set(title=STATES[j]+'0',ylabel='Personas por 100 000 mujeres',ylim=(0,max(values)*1e5*1.25));ax.grid(axis='y',alpha=.2)
    fig.suptitle('Semillas y CI estimadas · etiquetas en fracción femenina · sólo E2 restringe If0')
    save(fig,'central_seeds_vs_estimated_CI_E1_E2','Semillas epidemiológicas frente a If0, L0 y H0 finales en E1/E2.')
    f.write_csv(output/'figure_inventory.csv',['filename','description'],inventory)

    budgets={a:f.load(output/a/'computational_budget.json') for a in ('E1','E2')}
    reserves={a:f.load(output/a/'diagnostic_budget.json') for a in ('E1','E2')}
    checks={a:f.load(output/a/'numerical_checks.json') for a in ('E1','E2')}
    identifiers={a:f.load(output/a/'identifiability.json') for a in ('E1','E2')}
    starts={a:f.load(output/a/'multistart.json') for a in ('E1','E2')}
    direction_total={a:[sum(v[2] for v in direction if v[0]==a),sum(v[3] for v in direction if v[0]==a)] for a in ARMS}
    summary=dict(objectives={a:{k:selected[a][k] for k in ('J_bal','J_raw','J_uniform')} for a in ARMS},
        direction_agreement=direction_total,scientific_rows=scientific,search_budgets=budgets,diagnostic_budgets=reserves,
        E2_authorized_conditional_scenario=True,R521_operational_equivalence_verified=False,
        E1_If0=float(full['E1'][0]),E2_If0=float(full['E2'][0]),E2_interval=[.021,.028],
        endpoint_error_cases=max(v[-1] for v in endpoints),direction_resolution_cases=resolution,
        no_independent_validation=True,references_refitted=False,preservation=f.verify_preservation(output))
    f.write_json(output/'comparison_summary.json',summary)
    rel=lambda p:os.path.relpath(p,report_path.parent).replace('\\','/')
    objectives=table(['Objetivo','B','D','E1','E2'],[[k,*[n(selected[a][k]) for a in ARMS]] for k in ('J_bal','J_raw','J_uniform')])
    params=table(['Parámetro','B','D','E1','E2','Unidad'],[[v[0],*[n(x) for x in v[1:5]],v[5]] for v in parameter_rows])
    initials=table(['Estado','B','D','E1','E2'],[[v[0],*[n(x) for x in v[1:]]] for v in ci_rows])
    seed_table=table(['Modelo','CI','Semilla central','Final','Diferencia','Diferencia %'],
        [[v[0],v[1],n(v[2]),n(v[3]),n(v[4]),n(v[5]) if v[5] is not None else 'No definida: semilla cero']
         for v in seed_rows if v[1] in ('If','L','H')])
    metric_table=table(['Modelo','Indicador','RMSE casos','MAPE %','Aporte J_bal'],
        [[v[0],v[2],f'{v[4]:.2f}',f'{v[6]:.2f}',n(v[8])] for v in metrics if v[1]=='2016-2023'])
    period_table=table(['Modelo','Periodo de ponderación','Aporte J_bal'],[[a,p,n(sum(v[3] for v in periods if v[0]==a and v[1]==p))]
        for a in ARMS for p in ('2016-2019','2020-2021','2022-2023')])
    block_table=table(['Modelo','Bloque','beta_f','beta_m','PL','PH','PrC'],
        [[a,label,*[n(v) for v in next(row for row in rates if row[0]==a and row[1]==year)[2:]]]
         for a in ARMS for label,year in (('2016–2018',2016),('2019',2019),('2020–2021',2020),('2022–2023',2022))])
    science_table=table(['Magnitud','B','D','E1','E2'],[
        ['Im máximo %',*[n(100*v[2]) for v in scientific]],['Im cierre 2023 %',*[n(100*v[3]) for v in scientific]],
        ['Vf máximo %',*[n(100*v[4]) for v in scientific]],['Vf cierre 2023 %',*[n(100*v[5]) for v in scientific]],
        ['Bf cierre 2023 %',*[n(100*v[6]) for v in scientific]],
        ['lambda_f rango',*[f'{n(v[8])}–{n(v[9])}' for v in scientific]],
        ['lambda_m rango',*[f'{n(v[10])}–{n(v[11])}' for v in scientific]]])
    risk_table=table(
        ['Modelo','Año','Estado','Tasa','Tiempo local años','Progresión %','Recup./regresión %','Egreso %','Sin salida %'],
        [[v[0],v[1],v[2],n(v[3]),n(v[4]),*[f'{100*x:.3f}' for x in v[5:]]]
         for v in probabilities if v[0] in ('E1','E2') and v[1] in (2016,2019)])
    start_table=table(['Variante','Inicio','J_bal búsqueda','Convergencia conjunta','Estado/motivo','Integraciones','Segundos'],
        [[a,v['label'],n(v['J_bal']) if v['J_bal'] is not None else 'Sin candidato',v['success'],
            str(v['message']).replace('|','/'),v['actual_simulations'],f"{v['elapsed_seconds']:.2f}"] for a in ('E1','E2') for v in starts[a]])
    idrows=[]
    for a in ('E1','E2'):
        local=identifiers[a].get('B_temporal')
        if local:
            c=np.array(local['column_cosines']);idrows.append([a,n(local['condition']),n(c[3,4]),n(c[5,11]),n(c[6,11]),n(c[7,11]),n(c[0,8])])
    idtable=table(['Variante','Condición reescalada','cos beta_f–beta_m','cos a2–b2','cos a3–b2','cos a4–b2','cos If0–PL1'],idrows)
    budget_table=table(['Variante','Integraciones búsqueda/7800','Segundos búsqueda/1560','Fallos','Integraciones comprobación/140','Segundos comprobación/60'],
        [[a,budgets[a]['actual_simulations'],f"{budgets[a]['elapsed_seconds']:.3f}",budgets[a]['failed_simulations'],
            reserves[a]['actual_simulations'],f"{reserves[a]['elapsed_seconds']:.3f}"] for a in ('E1','E2')])
    numerical_table=table(['Variante','Balance máximo','Estado mínimo','Cuadratura normalizada','Continuidad 2022'],
        [[a,*[n(checks[a][k]) for k in ('max_balance_error','min_state','max_quadrature_error_normalized','state_continuity_2022_error')]] for a in ('E1','E2')])
    image_text='\n\n'.join(f'### {description}\n\n![{description}]({rel(figures/name)})' for name,description in inventory)
    improvement=100*(1-selected['E1']['J_bal']/selected['reference_D']['J_bal'])
    Iftext='prácticamente en la frontera cero' if full['E1'][0]<1e-8 else 'positivo en este candidato'
    scenario_cost=selected['E2']['J_bal']-selected['E1']['J_bal']
    text=f'''# Tr4 — Experimento E: cuatro bloques de transmisión

## Resultado y alcance

Se ejecutaron exclusivamente **E1 y E2**, dos calibraciones descriptivas independientes de doce parámetros con los cuatro bloques preespecificados. Las referencias B y D permanecen congeladas y no se reajustaron. Todos los años 2016–2023 forman parte del ajuste: **no existe validación temporal independiente**.

{objectives}

E1 cambia J_bal frente a D en {improvement:+.4f} % de reducción y sitúa If0={full['E1'][0]:.9g}, {Iftext}. E2 obtiene If0={full['E2'][0]:.9g} bajo el intervalo de escenario; su diferencia J_bal(E2)−J_bal(E1) es {scenario_cost:.9g}. No se presupone que estas búsquedas locales acotadas alcancen mínimos globales. El coste descriptivo del escenario no es una prueba de hipótesis ni un contraste de razón de verosimilitudes.

## Autorización y significado de E2

La investigadora autorizó expresamente «Sí: autorizar E2 como escenario condicionado a esa interpretación». Se aplica **0.021≤If0≤0.028 exclusivamente como restricción de escenario para infección fuera de L/H**, manteniendo pendiente la equivalencia documental de R521. El intervalo procede de la referencia preliminar 2.4 %, IC 95 % 2.1–2.8; no se convierte en una región determinista exacta de prevalencias verdaderas ni en una distribución posterior. La aprobación previa de C asignó el punto 0.024 a If, pero no resolvió documentalmente su denominador ni la inclusión de lesiones.

Por ello, que E2 cumpla el intervalo no demuestra compatibilidad con la población original de R521. Bf=If+L+H es el reservorio femenino transmisible de Tr4; si R521 corresponde a una infección agregada que incluye lesiones, no sería intercambiable con If. No se impuso una restricción sobre Bf ni se restaron lesiones al intervalo. Las referencias centrales no se sobrescribieron.

## Doce parámetros, semillas y condiciones iniciales

{params}

B y D se expresan en coordenadas E equivalentes para comparar: a3=a4=a2; B además tiene b2=1. Estos valores repetidos son identidades de parametrización, no parámetros adicionales estimados retrospectivamente. E1/E2 sí estiman doce coordenadas. Tasas en años⁻¹; If0/L0/H0 son fracciones y a2/a3/a4/b2 son factores adimensionales.

{seed_table}

{initials}

La semilla principal utiliza If0=0.024, L0=0.0062832 y H0=0.0007176 leídos de calculate_initial_conditions(coverage=0.). Las otras CI mantienen Vf0=0, Cf0 central≈0.000318 e Im0=0.05; Sf0=1−If0−L0−H0−Cf0 y Sm0=1−Im0. Las prevalencias centrales sólo inicializan la búsqueda; E1 no incluye prior, penalización o residuo de prevalencia. E2 cambia únicamente el dominio físico de If0, sin añadir residuos ni límites a L0/H0.

Los seis inicios de cada variante quedaron congelados antes de las búsquedas en execution_contract.json: tres con las CI centrales exactas y tasas de D, numéricas o B; tres con CI alternativas y tasas reproducibles. Las once coordenadas distintas de If0 son idénticas en los inicios emparejados E1/E2; las semillas alternativas E2 para If0 se fijaron en 0.0215/0.025/0.0275. No se usó el óptimo de E1 como semilla de E2. El [protocolo previo]({rel(f.PROTOCOL)}) detalla dominios, semillas, presupuestos y selección.

## Tasas por bloque y continuidad

{block_table}

Los factores a2, a3 y a4 multiplican directamente beta_f1 y beta_m1, **no se acumulan**. Cambios al inicio de 2019, 2020 y 2022. Las tres progresiones cambian sólo en 2019 mediante b2; no se crean nuevos cambios en 2020/2022. Recuperaciones gamma_f=0.72/gamma_m=1.36, regresiones rI=0.32/rL=0.22 y eficacia eV=0.93 permanecen iguales.

Se conservaron las ocho ecuaciones, LSODA, constant_population_differentiated y quinquenio_15_19 desde 2016, con calendarios y cierres originales. El proveedor se fija al año integrado incluso en su extremo final, dando el límite izquierdo de ese bloque; el siguiente año comienza con los mismos estados y las tasas nuevas. Se reinician sólo los cuatro acumuladores anuales. El punto 2024.0 es el cierre de 2023, sin extensión a otro año epidemiológico ni historia anterior a 2016.

## Datos, función objetivo y errores

Se usan exactamente las 31 observaciones femeninas SICAM: HPV/LSIL/HSIL 2016–2023 y CC 2017–2023. CC 2016 es predicción sin observación; no se inventa su conteo. No hay datos masculinos sintéticos ni residuos adicionales. La interpretación como casos nuevos asociados a HPV16 es el supuesto científico autorizado; la definición operativa original del registro sigue pendiente.

J_bal = suma_j suma_y [w_y/W_j] [(pred_yj−obs_yj)/s_j]², con W_j=suma_y w_y de los datos existentes de ese indicador. Escalas {inputs.observations.scales.tolist()}, pesos 1.0 en 2016–2019, 0.3 en 2020–2021 y 1.5 en 2022–2023. Se conserva la máscara, los denominadores anuales Pob_F y la pérdida lineal. J_raw y J_uniform se registran sin seleccionar por ellos. La normalización conserva las proporciones de pesos dentro de cada indicador.

Las predicciones son Pob_F(y) multiplicado por la integral anual de qf=beta_f Im/Nm·[Sf+0.07Vf], qL=PL·If, qH=PH·L y qC=PrC·H; las tasas temporales se aplican a ecuaciones y acumuladores. Son flujos brutos y pueden incluir reingresos; no son cambios netos de stock ni mediciones de prevalencia.

{metric_table}

{period_table}

Las tablas annual_comparison y los annual_predictions de cada modelo incluyen predicciones, errores absolutos/con signo y porcentuales por año; metrics_by_indicator_period incluye RMSE, MAE, MAPE, NRMSE ponderado y descomposición J_bal. Los periodos de ponderación particionan el objetivo; las vistas por bloques de transmisión 2016–2018/2019/2020–2021/2022–2023 también lo particionan, pero no deben sumarse con las primeras vistas ni con la vista adicional 2019–2023.

## Forma temporal y concordancia interanual

{table(['Modelo','Indicador','Signos concordantes','Pares','Indeterminados'],direction)}

Totales: {', '.join(a+': '+str(v[0])+'/'+str(v[1]) for a,v in direction_total.items())}. interannual_changes.csv conserva cambios en casos y porcentajes y diferencias con SICAM. Los signos con cambio menor que {resolution:.6g} casos se consideran indeterminados por precisión, no por umbral clínico; el umbral es dos veces la mayor diferencia normal/estricta. Mejorar signos no equivale a reproducir magnitudes.

Los bloques de 2020 y 2022 se decidieron antes de estos resultados y todos sus datos se ajustan. Una recuperación mejor representada no es una validación independiente ni evidencia de que cambió la transmisión biológica. Los factores pueden absorber cambios de tamizaje, detección o registro; no se añadieron mecanismos de observación ni se corrigieron los conteos SICAM.

## Estados, fuerzas y plausibilidad

{science_table}

Los rangos son extremos de la malla, no intervalos de confianza. Se revisan Im máximo/cierre, Vf máximo/cierre y la reserva Bf. Las fuerzas son lambda_f=beta_f Im/Nm y lambda_m=beta_m Bf/Nf; no probabilidades por pareja. La fuerza residual en vacunadas es 0.07 lambda_f y la susceptibilidad efectiva es Sf+0.07Vf. Partir de Vf0=0 no garantiza un stock posterior pequeño bajo el calendario fijo.

Mantener If0 positivo por restricción en E2 sólo demuestra cumplimiento del escenario. Deben valorarse conjuntamente las progresiones, lesiones iniciales, betas, reservorio masculino y forma temporal. No se declara epidemiológicamente aceptable un candidato por disminuir J; ninguna cota clínica nueva se añadió después de inspeccionar resultados. Los archivos candidates conservan las trayectorias estrictas finales de todos los inicios verificados, no sólo el seleccionado.

## Probabilidades con riesgos competitivos

{risk_table}

La tabla progression_competing_risks.csv contiene 96 filas para los cuatro modelos y ocho años. Para una persona en If/L/H al inicio del año, con progresión p, recuperación/regresión r y salida df(u)=df0+s·u, se integra p·exp[−(p+r+df0)u−s·u²/2] entre cero y uno. Se guardan también recuperación/regresión, egreso demográfico y no salida: suman uno. Son probabilidades de primera salida desde ese estado, sin regresiones/reingresos posteriores; no riesgo vital ni probabilidad acumulada de cáncer desde infección. El tiempo local 1/(p+r+df0) congela los riesgos iniciales y no representa tiempo total hasta CC.

## Identificabilidad acotada

{idtable}

Cada variante tiene un único Jacobiano físico local de 31×12, reescalado por max(|theta|,escala), con pasos unilaterales 0.001×max(|theta|,escala). Los pasos de If0 en E2 respetan el intervalo físico. Los cosenos son alineamiento de columnas de residuos, no correlaciones posteriores. Se conservan pasos, valores singulares, matriz y dirección más débil. Se deben interpretar restricciones activas, condiciones iniciales–progresiones y combinaciones entre transmisión y factores temporales; doce parámetros y 31 datos no garantizan identificación.

La condición depende del reescalado y el diagnóstico es local. No se calcularon perfiles, intervalos de confianza, MCMC ni sensibilidad amplia. Convergencia de varios inicios y rango numérico completo no demuestran unicidad, identificación estructural o plausibilidad. Im0 permanece condicionado externamente.

## Convergencia, presupuesto y precisión

{start_table}

{budget_table}

Los máximos por variante fueron 7800 integraciones/1560 s, seis inicios y 1300 integraciones por inicio. Bloques CI/tasas/conjunto de dimensiones 3/9/12, límites nfev 10/15/80, least_squares/TRF, pérdida lineal, transformaciones simplex/log1p y escalas heredadas. ftol=xtol=1e-7, gtol=1e-6; diferencias finitas 2e-5×max(coordenada,escala), con pasos factibles cerca de límites. Las integraciones para diferencias finitas también consumen presupuesto y no equivalen a nfev.

Selección previamente fijada: admisibilidad, precisión estricta, preferencia por convergencia conjunta y menor J_bal estricto dentro de esa categoría; orden de semilla resuelve empates. Agotamiento o fallo queda explícito y no se presenta como convergencia. Los límites no cambiaron tras ver resultados. J_raw no influyó en la selección y no se modificaron restricciones para mejorar E2.

{numerical_table}

LSODA de búsqueda rtol=1e-9/atol=1e-12 y max_step=0.2 años; comprobaciones estrictas 1e-11/1e-14, cuadratura independiente y presupuesto de 140 integraciones/60 s por variante. Los {len(endpoints)} extremos de acumulados coinciden con sus CSV anuales, diferencia máxima {summary['endpoint_error_cases']:.5g} casos. Cada acumulador inicia en cero cada año; SICAM sólo aporta totales anuales, sin trayectoria mensual inventada.

Las diez pruebas focalizadas pasaron: lectura central, semillas, doce coordenadas, dominio E2, mismos 31 residuos, anidamiento exacto y reproducción congelada de D, factores independientes/límites izquierdos, ecuaciones y flujos, continuidad anual, balances, no negatividad, vacunación desde 2016, acumuladores, cuadraturas y cachés separados. El primer intento de pruebas falló por usar en la prueba nueva p.d en lugar de p.J_d; no por un fallo del modelo. Se corrigió únicamente esa prueba, se conservaron ambos registros y las doce trayectorias de ambos intentos se cargaron a la reserva E1. E2 no repite ese preflight. No se modificaron pruebas históricas.

La preservación verifica por SHA-256 **{summary['preservation']['historical_files']} archivos históricos** y las copias de B/D. No se modificaron A/B/C/D/M3, SICAM, ecuaciones, prevalencias centrales, MATLAB, Tr6 o Tr8. No hubo integración anterior a 2016 ni otros experimentos.

## Archivos y figuras

Informe: `{report_path}`

Resultados: `{output}`

Figuras: `{figures}`

{table(['PNG generado','Contenido'],inventory)}

Se generaron las trece figuras solicitadas; ninguna categoría quedó omitida. En VS Code, Ctrl+P, pegar la ruta completa del PNG y Enter. Para el informe, abrir el Markdown y usar Ctrl+Shift+V. Los fondos indican pesos 1.0/0.3/1.5; las líneas de 2019/2020/2022 indican los límites de bloques, sin reinicialización. Todos los años son ajuste descriptivo.

{image_text}

## Revisión científica

Se detiene el trabajo después de E1/E2 y la comparación con B/D. Antes de autorizar otro experimento deben revisarse las tasas, reservas iniciales, restricciones activas y definición observacional. E2 es un escenario autorizado condicionado a R521, no un estado histórico validado. No se ejecutan modificaciones adicionales ni reconstrucciones.
'''
    with report_path.open('x',encoding='utf-8') as h:h.write(text)

# Preserve original qualified names for public APIs and historical pickle lookup.
write_report.__module__ = 'hpv.models.tr4.four_transmission_blocks_experiment_E_report'
