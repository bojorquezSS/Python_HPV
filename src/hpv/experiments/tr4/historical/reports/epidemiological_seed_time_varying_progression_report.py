"""Four-way fixed-artifact comparison; no fitting or ODE integration."""
from dataclasses import replace
from pathlib import Path
import os

import numpy as np
from scipy.integrate import quad

from hpv.models.tr4 import epidemiological_seed_time_varying_progression_calibration as f
from hpv.models.tr4 import time_varying_progression_calibration as m3
from hpv.models.tr4 import temporal_weighted_calibration as w
from hpv.models.tr4.zero_initial_vaccination_report import read_csv, table, n

ARMS=('reference_A','reference_B','reference_C','D_epidemiological_seed_M3')
LABELS={'reference_A':'A · M1, Vf0 positivo','reference_B':'B · M1, Vf0=0',
    'reference_C':'C · M1, CI fijas','D_epidemiological_seed_M3':'D · CI libres, progresión por bloques'}
COLORS={'reference_A':'#2864a5','reference_B':'#b17a22','reference_C':'#827692','D_epidemiological_seed_M3':'#c44048'}
STATES=w.COMPARTMENTS
TITLES=('HPV femenino','LSIL','HSIL','CC')
PERIODS=(('2016-2023',range(2016,2024)),('2016-2019',range(2016,2020)),
    ('2020-2021',range(2020,2022)),('2022-2023',range(2022,2024)),
    ('2016-2018',range(2016,2019)),('2019-2023',range(2019,2024)))


def write_report(output,report_path):
    output,report_path=Path(output),Path(report_path)
    inputs,central=f.prepare_inputs()
    selected={a:f.load(output/a/'selected_solution.json') for a in ARMS}
    full={a:np.r_[[selected[a]['theta'][k] for k in w.NAMES],1.] for a in ARMS[:2]}
    initial_C={r['compartment']:float(r['initial']) for r in read_csv(output/'reference_C/initial_conditions.csv')}
    full['reference_C']=np.r_[[initial_C[k] for k in ('If','L','H')],[selected['reference_C']['theta'][k] for k in f.fixed.NAMES],1.]
    full[ARMS[-1]]=np.array([selected[ARMS[-1]]['theta'][k] for k in f.NAMES])
    state_rows={a:read_csv(output/a/'trajectories.csv') for a in ARMS}
    time={a:np.array([float(r['t']) for r in state_rows[a]]) for a in ARMS}
    x={a:np.array([[float(r[k]) for k in STATES] for r in state_rows[a]]) for a in ARMS}
    initial={a:{r['compartment']:float(r['initial']) for r in read_csv(output/a/'initial_conditions.csv')} for a in ARMS}
    data={a:read_csv(output/a/'annual_predictions_2016_2023.csv') for a in ARMS}
    lookup={a:{(int(r['year']),r['indicator']):r for r in data[a]} for a in ARMS}
    curves={a:read_csv(output/a/'annual_accumulation_curves.csv') for a in ARMS}
    contributions={a:read_csv(output/a/'objective_contributions.csv') for a in ARMS}
    parameter_rows=[[name,*[float(full[a][j]) for a in ARMS],'fraction' if j<3 else 'dimensionless' if j in (5,9) else 'year^-1'] for j,name in enumerate(f.NAMES)]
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
            p=m3.parameter_at(float(t),full[a],base)
            l_f=p.beta_f*state[7]/sum(state[6:]);l_m=p.beta_m*sum(state[2:5])/sum(state[:6]);eff=state[0]+(1-p.eV)*state[1]
            lf.append(l_f);lm.append(l_m);effective.append(eff)
            points.append([a,2016+t,l_f,(1-p.eV)*l_f,l_m,eff,state[1],sum(state[2:5]),state[7]])
        force_rows[a]=points;force[a]=dict(lf=np.array(lf),lm=np.array(lm),effective=np.array(effective))
        for j,name in enumerate(STATES): stock_summary.append([a,name,x[a][0,j],x[a][:,j].min(),x[a][:,j].max(),x[a][-1,j]])
        for year in range(2016,2024):
            p=m3.parameter_at(float(year-2016),full[a],base,annual_year=year)
            end=m3.parameter_at(float(year-2015),full[a],base,annual_year=year)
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
    save(fig,'annual_incidence_A_B_C_D_SICAM','Incidencias anuales de A, B, C y D frente a SICAM.')
    fig,axes=plt.subplots(2,2,figsize=(12,8),layout='constrained')
    for ax,name,title in zip(axes.flat,f.INDICATORS,TITLES):
        for a in ARMS:
            r=[v for v in trends if v[0]==a and v[1]==name];ax.plot([v[2] for v in r],[v[4] for v in r],'o-',color=COLORS[a],label=LABELS[a])
        r=[v for v in trends if v[0]==ARMS[0] and v[1]==name];ax.plot([v[2] for v in r],[v[3] for v in r],'s--',color='black',label='Cambio SICAM')
        bands(ax);ax.axhline(0,color='#777777',lw=.8);ax.set(title=title,xlabel='Año final del par',ylabel='Cambio de casos frente al año anterior',xlim=(2016.8,2023.3))
    legend(fig,axes.flat[0]);fig.suptitle('Cambios interanuales · evaluación de magnitud y dirección')
    save(fig,'interannual_changes_A_B_C_D','Cambios interanuales de los cuatro candidatos y de los registros.')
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
            for tag,a in zip(('A','B','C','D'),ARMS):
                text+=f'\n{tag}: {finals[a]:,.0f}'
                if observed: text+=f' ({100*(finals[a]/float(observed)-1):+.1f}%)'
            ax.text(.035,.96,text,transform=ax.transAxes,va='top',fontsize=7.5,bbox=dict(facecolor='white',alpha=.86,edgecolor='none'))
            wt=1 if y<=2019 else .3 if y<=2021 else 1.5
            ax.set(title=f'{y} · peso {wt:g}',xlabel='Meses desde inicio del año',ylabel='Casos nuevos acumulados',xlim=(0,12),ylim=(0,None),xticks=(0,3,6,9,12))
            ax.set_facecolor('#f2f6fa' if y<=2019 else '#f1f1f1' if y<=2021 else '#fff6e6');ax.yaxis.set_major_locator(MaxNLocator(4));ax.grid(alpha=.2)
        legend(fig,axes.flat[-1],cols=2);fig.suptitle(f'{title} · acumuladores anuales · SICAM sólo aporta el total anual')
        save(fig,name+'_annual_accumulation_A_B_C_D',f'{title}: acumulación intranual en ocho paneles; totales SICAM sin trayectoria mensual inventada.')
    fig,axes=plt.subplots(2,4,figsize=(18,8),layout='constrained')
    for j,(ax,name) in enumerate(zip(axes.flat,STATES)):
        for a in ARMS: ax.plot(2016+time[a],x[a][:,j],color=COLORS[a],label=LABELS[a])
        bands(ax);ax.set(title=name,xlabel='Año',ylabel='Fracción del mismo sexo',xlim=(2016,2024));ax.ticklabel_format(axis='y',style='sci',scilimits=(-3,3))
    legend(fig,axes.flat[0]);fig.suptitle('Ocho estados continuos · 2024.0 es sólo cierre de 2023')
    save(fig,'eight_compartments_A_B_C_D','Evolución de los ocho compartimentos de los cuatro candidatos.')
    fig,axes=plt.subplots(1,2,figsize=(12,5),layout='constrained')
    for ax,key,title in zip(axes,('lf','lm'),('Fuerza de infección femenina','Fuerza de infección masculina')):
        for a in ARMS: ax.plot(2016+time[a],force[a][key],color=COLORS[a],label=LABELS[a])
        bands(ax);ax.set(title=title,xlabel='Año',ylabel='Tasa (años⁻¹)',xlim=(2016,2024))
    legend(fig,axes[0]);fig.suptitle('Fuerzas efectivas · no son probabilidades de transmisión por pareja')
    save(fig,'forces_of_infection_A_B_C_D','Fuerzas de infección femenina y masculina.')
    fig,axes=plt.subplots(1,2,figsize=(12,5),layout='constrained')
    for a in ARMS:
        axes[0].plot(2016+time[a],x[a][:,1],color=COLORS[a],label=LABELS[a]);axes[1].plot(2016+time[a],force[a]['effective'],color=COLORS[a],label=LABELS[a])
    for ax,title in zip(axes,('Vf','Sf + (1−eV)Vf')): bands(ax);ax.set(title=title,xlabel='Año',ylabel='Fracción femenina',xlim=(2016,2024))
    legend(fig,axes[0]);fig.suptitle('Vacunación y susceptibilidad efectiva')
    save(fig,'vaccination_effective_susceptibility_A_B_C_D','Evolución de Vf y susceptibilidad efectiva femenina.')
    fig,axes=plt.subplots(1,2,figsize=(12,5),layout='constrained')
    for ax,j,title in zip(axes,(2,3),('beta_f','beta_m')):
        for a in ARMS:
            r=[v for v in rates if v[0]==a];ax.step([v[1] for v in r]+[2024],[v[j] for v in r]+[r[-1][j]],where='post',color=COLORS[a],label=LABELS[a])
        bands(ax);ax.set(title=title,xlabel='Año',ylabel='Coeficiente (años⁻¹)',xlim=(2016,2024))
    legend(fig,axes[0]);fig.suptitle('Transmisión por bloques · cambio común desde 2019')
    save(fig,'transmission_by_period_A_B_C_D','Coeficientes de transmisión de ambos sexos por periodo.')
    fig,axes=plt.subplots(1,3,figsize=(15,5),layout='constrained')
    for ax,j,title in zip(axes,(4,5,6),('PL: If→L','PH: L→H','PrC: H→CC')):
        for a in ARMS:
            r=[v for v in rates if v[0]==a]
            ax.step([v[1] for v in r]+[2024],[v[j] for v in r]+[r[-1][j]],where='post',color=COLORS[a],label=LABELS[a])
        bands(ax);ax.set(title=title,xlabel='Año',ylabel='Tasa (años⁻¹)',xlim=(2016,2024))
    legend(fig,axes[0]);fig.suptitle('Progresiones: sólo D permite un cambio compartido desde 2019')
    save(fig,'progression_rates_by_period_A_B_C_D','PL, PH y PrC por periodo; escalones sin reinicialización de estados.')
    fig,axes=plt.subplots(1,3,figsize=(15,5),layout='constrained')
    for ax,state,title in zip(axes,('If','L','H'),('If→L','L→H','H→CC')):
        for a in ARMS:
            r=[v for v in probabilities if v[0]==a and v[2]==state]
            ax.plot([v[1] for v in r],[100*v[5] for v in r],'o-',color=COLORS[a],label=LABELS[a])
        bands(ax);ax.set(title=title,xlabel='Año de inicio',ylabel='Primera progresión anual (%)',ylim=(0,100),xlim=(2016,2023))
    legend(fig,axes[0]);fig.suptitle('Probabilidades de primera salida: progresión frente a riesgos competitivos')
    save(fig,'competitive_progression_probabilities_A_B_C_D','Probabilidades anuales de progresión con recuperación/regresión y salida demográfica.')
    seed_rows=[]
    for j,state in enumerate(STATES):
        seed=float(central.initial[j]);final=initial[ARMS[-1]][state]
        seed_rows.append([state,seed,final,final-seed,100*(final/seed-1) if seed else None,
            'estimated' if j in (2,3,4) else 'population_balance' if j in (0,6) else 'conditioned'])
    f.write_csv(output/'central_seed_vs_final_initial_conditions.csv',
        ['compartment','central_epidemiological_seed','D_final','signed_difference','percent_difference','status'],seed_rows)
    fig,axes=plt.subplots(1,3,figsize=(13,5),layout='constrained')
    for ax,j in zip(axes,(2,3,4)):
        state=STATES[j];seed=float(central.initial[j]);final=initial[ARMS[-1]][state]
        bars=ax.bar(['Semilla central','D estimado'],np.array([seed,final])*1e5,color=['#6b879b',COLORS[ARMS[-1]]])
        for bar,value in zip(bars,(seed,final)):
            ax.annotate(f'{value:.6g}',(bar.get_x()+bar.get_width()/2,bar.get_height()),ha='center',va='bottom',fontsize=9)
        ax.set(title=state+'0',ylabel='Personas por 100 000 mujeres',ylim=(0,seed*1e5*1.23 if final<=seed else final*1e5*1.23))
        ax.grid(axis='y',alpha=.2)
    fig.suptitle('Semillas epidemiológicas y CI estimadas · etiquetas en fracción femenina · sin restricción de proximidad')
    save(fig,'epidemiological_seeds_vs_estimated_CI_D','Comparación de If0, L0 y H0 centrales con los valores finales libres de D.')
    f.write_csv(output/'figure_inventory.csv',['filename','description'],inventory)

    model=output/ARMS[-1]
    budget=f.load(model/'computational_budget.json');diagnostic=f.load(model/'diagnostic_budget.json')
    checks=f.load(model/'numerical_checks.json');ident=f.load(model/'identifiability.json');starts=f.load(model/'multistart.json')
    local=ident.get('B_temporal',{})
    direction_total={a:[sum(r[2] for r in direction if r[0]==a),sum(r[3] for r in direction if r[0]==a)] for a in ARMS}
    ratios={a:selected[ARMS[-1]]['J_bal']/selected[a]['J_bal'] for a in ARMS[:-1]}
    summary=dict(objectives={a:{k:selected[a][k] for k in ('J_bal','J_raw','J_uniform')} for a in ARMS},
        D_to_reference_objective_ratios=ratios,direction_agreement=direction_total,scientific_rows=scientific,
        search_budget=budget,diagnostic_budget=diagnostic,free_initial_conditions=['If0','L0','H0'],free_parameters=10,
        initial_prevalences_used_as_seeds_only=True,initial_prevalence_residuals=0,
        endpoint_error_cases=max(r[-1] for r in endpoints),direction_resolution_cases=resolution,
        preservation=f.verify_preservation(output),no_independent_validation=True,references_refitted=False)
    f.write_json(output/'comparison_summary.json',summary)
    rel=lambda p:os.path.relpath(p,report_path.parent).replace('\\','/')
    objectives=table(['Objetivo','A','B','C','D'],[[k,*[n(selected[a][k]) for a in ARMS]] for k in ('J_bal','J_raw','J_uniform')])
    params=table(['Parámetro','A','B','C','D','Unidad'],[[r[0],*[n(v) for v in r[1:5]],r[5]] for r in parameter_rows])
    initials=table(['Estado','A','B','C','D'],[[r[0],*[n(v) for v in r[1:]]] for r in ci_rows])
    seeds_table=table(['Estado','Semilla central','D final','D − semilla','Diferencia %','Tratamiento'],
        [[r[0],n(r[1]),n(r[2]),n(r[3]),n(r[4]) if r[4] is not None else 'No definida: semilla cero',r[5]] for r in seed_rows])
    metric_table=table(['Modelo','Indicador','RMSE casos','MAPE %','Aporte J_bal'],
        [[r[0],r[2],f'{r[4]:.1f}',f'{r[6]:.2f}',n(r[8])] for r in metrics if r[1]=='2016-2023'])
    period_table=table(['Modelo','Periodo','Aporte J_bal'],[[a,p,n(sum(r[3] for r in periods if r[0]==a and r[1]==p))]
        for a in ARMS for p in ('2016-2019','2020-2021','2022-2023')])
    scientific_table=table(['Magnitud','A','B','C','D'],[
        ['Im máximo %',*[n(100*r[2]) for r in scientific]],['Im cierre 2023 %',*[n(100*r[3]) for r in scientific]],
        ['Vf máximo %',*[n(100*r[4]) for r in scientific]],['Vf cierre 2023 %',*[n(100*r[5]) for r in scientific]],
        ['Bf cierre 2023 %',*[n(100*r[6]) for r in scientific]],
        ['lambda_f rango',*[f'{n(r[8])}–{n(r[9])}' for r in scientific]],
        ['lambda_m rango',*[f'{n(r[10])}–{n(r[11])}' for r in scientific]]])
    prob_table=table(['Modelo','Año','Estado','Tasa','Tiempo local años','Progresión %','Recup./regresión %','Egreso %','Sin salida %'],
        [[r[0],r[1],r[2],n(r[3]),n(r[4]),*[f'{100*v:.3f}' for v in r[5:]]] for r in probabilities if r[1] in (2016,2019)])
    start_table=table(['Inicio','J_bal búsqueda','Convergencia conjunta','Estado/motivo','Integraciones','Segundos'],
        [[r['label'],n(r['J_bal']) if r['J_bal'] is not None else 'Sin candidato',r['success'],
            str(r['message']).replace('|','/'),r['actual_simulations'],f"{r['elapsed_seconds']:.2f}"] for r in starts])
    image_text='\n\n'.join(f'### {description}\n\n![{description}]({rel(figures/name)})' for name,description in inventory)
    if local:
        cosine=np.array(local['column_cosines'])
        idtext=(f"Condición del Jacobiano local reescalado: {n(local['condition'])}; "
            f"coseno de columnas beta_f–beta_m: {n(cosine[3,4])}; a2–b2: {n(cosine[5,9])}. "
            'Las columnas corresponden a los 31 residuos ponderados y diez parámetros físicos.')
    else: idtext='Diagnóstico local incompleto: '+str(ident.get('message',ident['status']))
    D=selected[ARMS[-1]];t=full[ARMS[-1]]
    text=f'''# Tr4: CI epidemiológicas como semillas y progresiones variables desde 2019

## Resultado y alcance

Se ejecutó **una única calibración nueva D de diez parámetros**, con If0/L0/H0 libres, Vf0=0 y factores compartidos a2 para transmisión y b2 para progresión desde 2019. El candidato numérico seleccionado procede de **{D['label']}**; convergencia conjunta: **{D['converged']}**. Las referencias A, B y C se copiaron con verificación SHA-256 y no se reajustaron. No se ejecutaron M4 ni reconstrucciones anteriores a 2016.

{objectives}

D reduce J_bal frente a B en **{100*(1-ratios['reference_B']):.4f} %**, y equivale a {ratios['reference_C']:.5g} veces C. Son mínimos locales de búsquedas acotadas y pérdidas descriptivas; no verosimilitudes ni pruebas de significación. J_raw y J_uniform se registran sin seleccionar por ellos. Las 31 observaciones de 2016–2023 forman parte de todos los ajustes: **no existe validación independiente**.

**A**: M1 con CI libres y Vf0 positivo; **B**: M1 con CI libres y Vf0=0; **C**: M1 con CI centrales fijas y Vf0=0; **D**: nuevo ajuste con CI libres desde semillas centrales y progresiones por bloques. D añade b2 respecto a B; frente a C, libera tres CI y añade b2, por lo que la diferencia no puede atribuirse sólo a progresiones temporales. Los inicios de D también difieren de los de B: la comparación de óptimos locales incluye la búsqueda y no aísla una mejora causal del mecanismo.

## CI: semillas, valores estimados y balance

La función central calculate_initial_conditions(coverage=0.) aporta la semilla principal: If0=0.024, L0=0.05280×0.119=0.0062832 y H0=0.00230×0.312=0.0007176. Im0=0.05, Cf0=0.000318 y Vf0=0 permanecen condicionados. Sf0=1−If0−L0−H0−Cf0; Sm0=1−Im0. La cobertura cero sólo afecta al stock inicial local; el calendario de vacunación sigue activo desde 2016. Fuente, valores predeterminados y sustitución explícita: central_seed_source.json.

{seeds_table}

{initials}

Las prevalencias son **semillas, sin prior, penalización, residuo o límite artificial de proximidad**. No se conservaron fijas durante el bloque conjunto. If0 representa infección fuera de L/H; Bf0=If0+L0+H0. La semilla Bf0 es 0.0310008; la interpretación epidemiológica de las referencias no se convierte en un dato medido SICAM. El estado final no se declara históricamente alcanzable.

## Parámetros y ecuaciones

{params}

Los valores de b2=1 para A/B/C son equivalencias de parametrización, no estimaciones; las CI de C son fijas. D estima los diez componentes; PL/PH/PrC de esta tabla son los del primer bloque. Desde el inicio de 2019 se aplican a2={t[5]:.7g} a ambas betas y b2={t[9]:.7g} a las tres progresiones, tanto en las ocho ecuaciones como en los acumuladores. No se reinicia ningún estado. Las tasas y coeficientes completos por año figuran en rates_by_year.csv.

LSODA, quinquenio_15_19, constant_population_differentiated, eV=0.93, recuperaciones gamma_f=0.72/gamma_m=1.36 y regresiones rI=0.32/rL=0.22 años⁻¹ permanecen iguales. No se cambiaron las ecuaciones, el operador de observación, las fuentes centralizadas o los calendarios. Los acumulados son Pob_F(y) por la integral anual de qf, PL(t)If, PH(t)L y PrC(t)H; no stocks ni diferencias netas.

## Ajuste por indicador y periodo

{metric_table}

{period_table}

El objetivo es J_bal = suma_j suma_y [w_y/W_j] [(pred_yj−obs_yj)/s_j]² sobre los datos existentes, W_j=suma_y w_y de ese indicador. Las escalas son {inputs.observations.scales.tolist()}; pesos 1.0 / 0.3 / 1.5 en 2016–2019 / 2020–2021 / 2022–2023. Se conservan esas proporciones y la máscara de 31 datos. CC 2016 se muestra como predicción sin observación y no aporta residuo. No se incluyeron datos masculinos sintéticos.

Los CSV metrics_by_indicator_period y objective_period_contributions incluyen RMSE, MAE, MAPE, NRMSE ponderado y descomposición de J_bal. Los tres periodos de ponderación particionan el objetivo; las vistas 2016–2018 y 2019–2023 se solapan con ellos y no deben sumarse de nuevo. annual_comparison.csv y los CSV de cada modelo conservan errores anuales y observaciones originales. El menor peso pandémico no estima ni corrige subregistro. El supuesto de casos nuevos asociados a HPV16 procede de la investigadora; la definición operativa del registro sigue pendiente de verificación documental.

## Concordancia temporal y forma

{table(['Modelo','Indicador','Signos concordantes','Pares','Indeterminados'],direction)}

Totales: {', '.join(a+': '+str(v[0])+'/'+str(v[1]) for a,v in direction_total.items())}. Las magnitudes de cambios y errores de crecimiento están en interannual_changes.csv. Un cambio menor que {resolution:.4g} casos (dos veces la mayor diferencia normal/estricta) se clasifica indeterminado por precisión; no es una tolerancia epidemiológica. Coincidencia de signo no implica reproducir el tamaño de la caída o recuperación. Ningún año se empleó después para cambiar pesos o restricciones.

## Estados y plausibilidad epidemiológica

{scientific_table}

Los rangos son extremos de la malla guardada, no intervalos de incertidumbre. El punto 2024.0 cierra 2023. Las fuerzas lambda_f=beta_f Im/Nm y lambda_m=beta_m(If+L+H)/Nf son tasas poblacionales; no probabilidades por pareja. La susceptibilidad efectiva es Sf+0.07Vf. Vf0=0 no asegura una acumulación posterior pequeña: el calendario aprobado mantiene tasas altas de vacunación al inicio del horizonte.

La aceptación epidemiológica no se deriva del J. Se deben revisar simultáneamente el alejamiento de las semillas, la prevalencia masculina, el stock vacunado y la rapidez de progresión. If0 pequeño puede compensar progresiones elevadas y fuentes posteriores de infección/regresión; no demuestra ausencia real de infección al inicio de 2016. Tampoco un salto b2 prueba un cambio biológico: detección, tamizaje y definición de diagnóstico pueden contribuir a la misma discrepancia observacional. No se añadieron factores de detección.

## Progresiones y riesgos competitivos

{prob_table}

La tabla completa progression_competing_risks.csv contiene 96 filas. Para una persona en If/L/H al inicio del año, con progresión p, recuperación/regresión r y df(u)=df0+s·u, S(u)=exp[−(p+r+df0)u−s·u²/2]. Se integra p·S(u) para la probabilidad de primera progresión, r·S(u) y df(u)·S(u) para los otros riesgos, más S(1) sin salida: suman uno. Es un cálculo de primera salida desde ese estado; no riesgo vital de cáncer ni probabilidad de cualquier progresión después de regresiones o reingresos. El tiempo 1/(p+r+df0) congela el riesgo inicial y no es duración total hasta CC. No se divide una tasa clínica de largo plazo por años para inventar un comparador anual.

## Identificabilidad y búsqueda

{idtext}

Se calculó un único Jacobiano local físico de 31×10 y su versión reescalada, con pasos unilaterales 0.001×max(|theta|,escala). Los parámetros próximos a cero requieren una interpretación de frontera. Ni el rango numérico completo, ni la convergencia, ni la similitud entre varios inicios demuestran identificación estructural. Se conservan matrices, pasos, valores singulares, cosenos y dirección más débil en identifiability.json. No hay intervalos, perfiles de verosimilitud, MCMC ni análisis amplio de sensibilidad.

Las compensaciones beta_f–beta_m, a2–b2 y CI–progresiones se examinan mediante este diagnóstico y los candidatos multistart; seis inicios no excluyen otros mínimos. Im0=0.05 sigue condicionando el reservorio masculino, y las CI no cuentan con observaciones de prevalencia en el objetivo.

{start_table}

Se predeclararon seis inicios físicos en execution_contract.json: tres con las CI centrales exactas y tasas de C, numéricas originales o B; tres con CI a 0.1, 0.5 y 1.5 veces las centrales y tasas reproducibles, incluyendo únicamente tasas del M3 archivado en el último. Las CI optimizadas históricas no reemplazaron la semilla principal. Valores, etiquetas y hashes de fuentes quedaron congelados antes de optimizar en el [protocolo]({rel(f.PROTOCOL)}).

Se reutilizó el optimizador M3: transformaciones simplex/log1p, trf, pérdida lineal, cotas de no negatividad y balance, diferencias finitas y escalas originales; ftol=xtol=1e-7 y gtol=1e-6. Bloques CI/tasas/conjunto de dimensiones 3/7/10, con límites de 10/15/80 evaluaciones. Las evaluaciones nfev no equivalen al número de integraciones: las aproximaciones del Jacobiano también consumen presupuesto. Hasta 1100 integraciones por inicio.

Búsqueda real: **{budget['actual_simulations']}/6600 integraciones**, **{budget['elapsed_seconds']:.3f}/1320 segundos**; fallos numéricos: {budget['failed_simulations']}. Reserva: **{diagnostic['actual_simulations']}/120 integraciones**, **{diagnostic['elapsed_seconds']:.3f}/60 segundos**, incluyendo cinco trayectorias de pruebas, verificaciones estrictas y el Jacobiano local. Cada inicio conserva sus motivos de terminación, nfev/njev y bloques. Agotamiento no se etiqueta como convergencia; selección: admisibilidad y precisión, preferencia por convergencia conjunta, J_bal estricto y orden, sin preferencia por cercanía a las semillas. La selección es numérica y no implica aceptación epidemiológica.

## Verificaciones y preservación

Las ocho pruebas focalizadas pasaron: lectura central y semillas; diez parámetros y CI libres; idénticos 31 residuos; cambio exacto de 2019 en ecuaciones y flujos; equivalencia exacta con M1 para b2=1; continuidad, balances y Vf0 cero con vacunación durante 2016; acumuladores e integrales independientes; reproducibilidad y cachés separados. Se reprodujo C con sus parámetros congelados, sin optimizarlo. No se cambiaron pruebas históricas.

El candidato se verificó con LSODA rtol=1e-11/atol=1e-14 (búsqueda 1e-9/1e-12, paso máximo 0.2 años): error máximo de balance {checks['max_balance_error']:.3g}, mínimo de estado {checks['min_state']:.3g}, error de cuadratura normalizado {checks['max_quadrature_error_normalized']:.3g}, continuidad de 2022 {checks['state_continuity_2022_error']:.3g}. Los 128 extremos de acumulados de A/B/C/D coinciden con sus incidencias anuales, diferencia máxima {summary['endpoint_error_cases']:.3g} casos; cada acumulador empieza en cero cada año. Las probabilidades suman uno dentro de 1e-12.

Se verificó la conservación por SHA-256 de **{summary['preservation']['historical_files']} archivos históricos** y las copias A/B/C. No se modificaron SICAM, ecuaciones, prevalencias centrales, MATLAB, Tr6, Tr8 o resultados anteriores. No hubo integración anterior a 2016 ni calibraciones adicionales.

## Ubicación y figuras

Informe: `{report_path}`

Resultados: `{output}`

Figuras: `{figures}`

{table(['Archivo PNG','Contenido'],inventory)}

Se generaron las trece figuras; ninguna categoría solicitada quedó omitida. En Visual Studio Code: **Ctrl+P**, pegar la ruta completa del PNG y pulsar Enter. Para el informe, abrir el Markdown y usar **Ctrl+Shift+V**. La línea de 2019 muestra el cambio de tasas y los fondos los periodos de ponderación; 2022–2023 también se ajustaron. En los paneles de acumulación, SICAM es sólo una línea de total anual observado, nunca una trayectoria mensual. CC 2016 dice «Sin observación SICAM».

{image_text}

## Revisión pendiente

Este candidato se conserva como resultado descriptivo exploratorio. Corresponde revisar sus compensaciones y plausibilidad antes de autorizar otro experimento. No se presenta como estado de enlace histórico definitivo. Se detiene la ejecución después de D y su comparación A/B/C.
'''
    with report_path.open('x',encoding='utf-8') as hfile:hfile.write(text)

# Preserve original qualified names for public APIs and historical pickle lookup.
write_report.__module__ = 'hpv.models.tr4.epidemiological_seed_time_varying_progression_report'
