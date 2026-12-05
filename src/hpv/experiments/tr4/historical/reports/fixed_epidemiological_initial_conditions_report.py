"""Three-way fixed-artifact comparison; no fitting or ODE integration."""
from dataclasses import replace
from pathlib import Path
import os

import numpy as np
from scipy.integrate import quad

from hpv.models.tr4 import fixed_epidemiological_initial_conditions_calibration as f
from hpv.models.tr4 import temporal_weighted_calibration as w
from hpv.models.tr4.zero_initial_vaccination_report import read_csv, table, n

ARMS=('reference_A','reference_B','fixed_CI_M1')
LABELS={'reference_A':'A · CI libres, Vf0 positivo','reference_B':'B · CI libres, Vf0=0','fixed_CI_M1':'Nuevo · CI epidemiológicas fijas'}
COLORS={'reference_A':'#2864a5','reference_B':'#b17a22','fixed_CI_M1':'#c44048'}
STATES=w.COMPARTMENTS
TITLES=('HPV femenino','LSIL','HSIL','CC')
PERIODS=(('2016-2023',range(2016,2024)),('2016-2019',range(2016,2020)),
    ('2020-2021',range(2020,2022)),('2022-2023',range(2022,2024)),
    ('2016-2018',range(2016,2019)),('2019-2023',range(2019,2024)))


def write_report(output,report_path):
    output,report_path=Path(output),Path(report_path)
    inputs=f.prepare_inputs()
    selected={a:f.load(output/a/'selected_solution.json') for a in ARMS}
    full={a:np.array([selected[a]['theta'][k] for k in w.NAMES]) for a in ARMS[:2]}
    full[ARMS[2]]=f.expand(np.array([selected[ARMS[2]]['theta'][k] for k in f.NAMES]),inputs)
    state_rows={a:read_csv(output/a/'trajectories.csv') for a in ARMS}
    time={a:np.array([float(r['t']) for r in state_rows[a]]) for a in ARMS}
    x={a:np.array([[float(r[k]) for k in STATES] for r in state_rows[a]]) for a in ARMS}
    initial={a:{r['compartment']:float(r['initial']) for r in read_csv(output/a/'initial_conditions.csv')} for a in ARMS}
    data={a:read_csv(output/a/'annual_predictions_2016_2023.csv') for a in ARMS}
    lookup={a:{(int(r['year']),r['indicator']):r for r in data[a]} for a in ARMS}
    curves={a:read_csv(output/a/'annual_accumulation_curves.csv') for a in ARMS}
    contributions={a:read_csv(output/a/'objective_contributions.csv') for a in ARMS}
    parameter_rows=[[name,*[float(full[a][j+3]) for a in ARMS],'dimensionless' if j==2 else 'year^-1'] for j,name in enumerate(f.NAMES)]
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
            p=w.parameter_at(float(t),full[a],base)
            l_f=p.beta_f*state[7]/sum(state[6:]);l_m=p.beta_m*sum(state[2:5])/sum(state[:6]);eff=state[0]+(1-p.eV)*state[1]
            lf.append(l_f);lm.append(l_m);effective.append(eff)
            points.append([a,2016+t,l_f,(1-p.eV)*l_f,l_m,eff,state[1],sum(state[2:5]),state[7]])
        force_rows[a]=points;force[a]=dict(lf=np.array(lf),lm=np.array(lm),effective=np.array(effective))
        for j,name in enumerate(STATES): stock_summary.append([a,name,x[a][0,j],x[a][:,j].min(),x[a][:,j].max(),x[a][-1,j]])
        for year in range(2016,2024):
            p=w.parameter_at(float(year-2016),full[a],base,annual_year=year)
            end=w.parameter_at(float(year-2015),full[a],base,annual_year=year)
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
        ax.axvline(2019,color='#8555a4',ls=':',lw=1,label='Cambio de beta: 2019');ax.axvline(2020,color='#888888',ls=':',lw=.7);ax.axvline(2022,color='#a87516',ls=':',lw=.7);ax.grid(alpha=.2)
    def legend(fig,ax,cols=3):
        handles,labels=ax.get_legend_handles_labels();fig.legend(handles,labels,loc='outside lower center',ncols=cols)
    fig,axes=plt.subplots(2,2,figsize=(12,8),layout='constrained')
    for ax,name,title in zip(axes.flat,f.INDICATORS,TITLES):
        for a in ARMS: ax.plot(range(2016,2024),[float(lookup[a][y,name]['predicted']) for y in range(2016,2024)],'o-',color=COLORS[a],label=LABELS[a])
        ys=[y for y in range(2016,2024) if lookup[ARMS[0]][y,name]['observed']]
        ax.scatter(ys,[float(lookup[ARMS[0]][y,name]['observed']) for y in ys],color='black',marker='s',label='SICAM anual',zorder=5)
        bands(ax);ax.set(title=title,xlabel='Año',ylabel='Casos nuevos anuales',xlim=(2015.8,2023.5),xticks=range(2016,2024));ax.tick_params(axis='x',rotation=35)
    legend(fig,axes.flat[0]);fig.suptitle('Comparación descriptiva · mismos 31 datos y pesos 1.0 / 0.3 / 1.5')
    save(fig,'annual_incidence_A_B_fixed_CI_SICAM','Incidencias anuales de A, B y CI fijas frente a SICAM.')
    fig,axes=plt.subplots(2,2,figsize=(12,8),layout='constrained')
    for ax,name,title in zip(axes.flat,f.INDICATORS,TITLES):
        for a in ARMS:
            r=[v for v in trends if v[0]==a and v[1]==name];ax.plot([v[2] for v in r],[v[4] for v in r],'o-',color=COLORS[a],label=LABELS[a])
        r=[v for v in trends if v[0]==ARMS[0] and v[1]==name];ax.plot([v[2] for v in r],[v[3] for v in r],'s--',color='black',label='Cambio SICAM')
        bands(ax);ax.axhline(0,color='#777777',lw=.8);ax.set(title=title,xlabel='Año final del par',ylabel='Cambio de casos frente al año anterior',xlim=(2016.8,2023.3))
    legend(fig,axes.flat[0]);fig.suptitle('Cambios interanuales · evaluación de magnitud y dirección')
    save(fig,'interannual_changes_A_B_fixed_CI','Cambios interanuales de los tres candidatos y de los registros.')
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
            for tag,a in zip(('A','B','Fijas'),ARMS):
                text+=f'\n{tag}: {finals[a]:,.0f}'
                if observed: text+=f' ({100*(finals[a]/float(observed)-1):+.1f}%)'
            ax.text(.035,.96,text,transform=ax.transAxes,va='top',fontsize=7.5,bbox=dict(facecolor='white',alpha=.86,edgecolor='none'))
            wt=1 if y<=2019 else .3 if y<=2021 else 1.5
            ax.set(title=f'{y} · peso {wt:g}',xlabel='Meses desde inicio del año',ylabel='Casos nuevos acumulados',xlim=(0,12),ylim=(0,None),xticks=(0,3,6,9,12))
            ax.set_facecolor('#f2f6fa' if y<=2019 else '#f1f1f1' if y<=2021 else '#fff6e6');ax.yaxis.set_major_locator(MaxNLocator(4));ax.grid(alpha=.2)
        legend(fig,axes.flat[-1],cols=2);fig.suptitle(f'{title} · acumuladores anuales · SICAM sólo aporta el total anual')
        save(fig,name+'_annual_accumulation_A_B_fixed_CI',f'{title}: acumulación intranual en ocho paneles; totales SICAM sin trayectoria mensual inventada.')
    fig,axes=plt.subplots(2,4,figsize=(18,8),layout='constrained')
    for j,(ax,name) in enumerate(zip(axes.flat,STATES)):
        for a in ARMS: ax.plot(2016+time[a],x[a][:,j],color=COLORS[a],label=LABELS[a])
        bands(ax);ax.set(title=name,xlabel='Año',ylabel='Fracción del mismo sexo',xlim=(2016,2024));ax.ticklabel_format(axis='y',style='sci',scilimits=(-3,3))
    legend(fig,axes.flat[0]);fig.suptitle('Ocho estados continuos · 2024.0 es sólo cierre de 2023')
    save(fig,'eight_compartments_A_B_fixed_CI','Evolución de los ocho compartimentos de los tres candidatos.')
    fig,axes=plt.subplots(1,2,figsize=(12,5),layout='constrained')
    for ax,key,title in zip(axes,('lf','lm'),('Fuerza de infección femenina','Fuerza de infección masculina')):
        for a in ARMS: ax.plot(2016+time[a],force[a][key],color=COLORS[a],label=LABELS[a])
        bands(ax);ax.set(title=title,xlabel='Año',ylabel='Tasa (años⁻¹)',xlim=(2016,2024))
    legend(fig,axes[0]);fig.suptitle('Fuerzas efectivas · no son probabilidades de transmisión por pareja')
    save(fig,'forces_of_infection_A_B_fixed_CI','Fuerzas de infección femenina y masculina.')
    fig,axes=plt.subplots(2,3,figsize=(15,8),layout='constrained')
    for ax,j,title in zip(axes[0],(4,5,6),('PL','PH','PrC')):
        for a in ARMS:
            r=[v for v in rates if v[0]==a];ax.plot([v[1] for v in r],[v[j] for v in r],color=COLORS[a],label=LABELS[a])
        bands(ax);ax.set(title=title,xlabel='Año',ylabel='Tasa (años⁻¹)',xlim=(2016,2023))
    for ax,state,title in zip(axes[1],('If','L','H'),('If→L','L→H','H→CC')):
        for a in ARMS:
            r=[v for v in probabilities if v[0]==a and v[2]==state];ax.plot([v[1] for v in r],[100*v[5] for v in r],'o-',color=COLORS[a],label=LABELS[a])
        bands(ax);ax.set(title=title,xlabel='Año de inicio',ylabel='Primera progresión anual (%)',ylim=(0,100),xlim=(2016,2023))
    legend(fig,axes[0,0]);fig.suptitle('Tasas constantes y probabilidades con riesgos competitivos')
    save(fig,'progression_rates_probabilities_A_B_fixed_CI','PL, PH, PrC y probabilidades anuales de primera progresión.')
    fig,axes=plt.subplots(1,2,figsize=(12,5),layout='constrained')
    for a in ARMS:
        axes[0].plot(2016+time[a],x[a][:,1],color=COLORS[a],label=LABELS[a]);axes[1].plot(2016+time[a],force[a]['effective'],color=COLORS[a],label=LABELS[a])
    for ax,title in zip(axes,('Vf','Sf + (1−eV)Vf')): bands(ax);ax.set(title=title,xlabel='Año',ylabel='Fracción femenina',xlim=(2016,2024))
    legend(fig,axes[0]);fig.suptitle('Vacunación y susceptibilidad efectiva')
    save(fig,'vaccination_effective_susceptibility_A_B_fixed_CI','Evolución de Vf y susceptibilidad efectiva femenina.')
    fig,axes=plt.subplots(1,2,figsize=(12,5),layout='constrained')
    for ax,j,title in zip(axes,(2,3),('beta_f','beta_m')):
        for a in ARMS:
            r=[v for v in rates if v[0]==a];ax.step([v[1] for v in r]+[2024],[v[j] for v in r]+[r[-1][j]],where='post',color=COLORS[a],label=LABELS[a])
        bands(ax);ax.set(title=title,xlabel='Año',ylabel='Coeficiente (años⁻¹)',xlim=(2016,2024))
    legend(fig,axes[0]);fig.suptitle('Transmisión por bloques · cambio común desde 2019')
    save(fig,'transmission_by_period_A_B_fixed_CI','Coeficientes de transmisión de ambos sexos por periodo.')
    f.write_csv(output/'figure_inventory.csv',['filename','description'],inventory)

    budget=f.load(output/'fixed_CI_M1/computational_budget.json');diagnostic=f.load(output/'fixed_CI_M1/diagnostic_budget.json')
    checks=f.load(output/'fixed_CI_M1/numerical_checks.json');ident=f.load(output/'fixed_CI_M1/identifiability.json');starts=f.load(output/'fixed_CI_M1/multistart.json')
    direction_total={a:[sum(r[2] for r in direction if r[0]==a),sum(r[3] for r in direction if r[0]==a)] for a in ARMS}
    ratios={a:selected[ARMS[2]]['J_bal']/selected[a]['J_bal'] for a in ARMS[:2]}
    summary=dict(objectives={a:{k:selected[a][k] for k in ('J_bal','J_raw','J_uniform')} for a in ARMS},
        fixed_to_reference_objective_ratios=ratios,direction_agreement=direction_total,scientific_rows=scientific,
        search_budget=budget,diagnostic_budget=diagnostic,all_initial_conditions_fixed=True,
        endpoint_error_cases=max(r[-1] for r in endpoints),direction_resolution_cases=resolution,
        preservation=f.verify_preservation(output),no_independent_validation=True,references_refitted=False)
    f.write_json(output/'comparison_summary.json',summary)
    rel=lambda p:os.path.relpath(p,report_path.parent).replace('\\','/')
    h=['Magnitud','A: CI libres/Vf positivo','B: CI libres/Vf cero','Nuevo: CI fijas']
    objectives=table(h,[[k,*[n(selected[a][k]) for a in ARMS]] for k in ('J_bal','J_raw','J_uniform')])
    params=table(['Parámetro','A','B','Nuevo','Unidad'],[[r[0],*[n(v) for v in r[1:4]],r[4]] for r in parameter_rows])
    initials=table(['Estado','A','B','Nuevo, fijo'],[[r[0],*[n(v) for v in r[1:]]] for r in ci_rows])
    metric_table=table(['Modelo','Indicador','RMSE casos','MAPE %','Aporte J_bal'],[[r[0],r[2],f'{r[4]:.1f}',f'{r[6]:.2f}',n(r[8])] for r in metrics if r[1]=='2016-2023'])
    period_table=table(['Modelo','Periodo','Aporte J_bal'],[[a,p,n(sum(r[3] for r in periods if r[0]==a and r[1]==p))] for a in ARMS for p in ('2016-2019','2020-2021','2022-2023')])
    initial_fit=table(['Indicador','SICAM 2016','A','B','Nuevo'],[[name,lookup[ARMS[0]][2016,name]['observed'] or 'Sin observación',*[n(float(lookup[a][2016,name]['predicted'])) for a in ARMS]] for name in f.INDICATORS])
    scientific_table=table(h,[['Im máximo %',*[n(100*r[2]) for r in scientific]],['Im cierre 2023 %',*[n(100*r[3]) for r in scientific]],
        ['Vf máximo %',*[n(100*r[4]) for r in scientific]],['Vf cierre 2023 %',*[n(100*r[5]) for r in scientific]],
        ['Bf cierre 2023 %',*[n(100*r[6]) for r in scientific]],['lambda_f rango',*[f'{n(r[8])}–{n(r[9])}' for r in scientific]],
        ['lambda_m rango',*[f'{n(r[10])}–{n(r[11])}' for r in scientific]]])
    prob_table=table(['Modelo','Año','Estado','Tasa','Tiempo local años','Progresión %','Recup./regresión %','Egreso %','Sin salida %'],
        [[r[0],r[1],r[2],n(r[3]),n(r[4]),*[f'{100*v:.3f}' for v in r[5:]]] for r in probabilities if r[1] in (2016,2019)])
    start_table=table(['Inicio','J_bal búsqueda','Convergencia conjunta','Estado/motivo','Integraciones','Segundos'],
        [[r['label'],n(r['J_bal']) if r['J_bal'] is not None else 'Sin candidato',r['success'],str(r['message']).replace('|','/'),r['actual_simulations'],f"{r['elapsed_seconds']:.2f}"] for r in starts])
    image_text='\n\n'.join(f'### {description}\n\n![{description}]({rel(figures/name)})' for name,description in inventory)
    idtext=('Condición local reescalada: '+n(ident['condition'])+'; coseno beta_f–beta_m: '+n(ident['column_cosines'][0][1])+'. No son intervalos de confianza ni prueba de identificación estructural.' if ident['status']=='completed' else 'Diagnóstico local incompleto: '+str(ident.get('message','')))
    text=f'''# Tr4: M1 temporal con condiciones iniciales epidemiológicas fijas

## Resultado y alcance

Se ejecutó una sola calibración nueva de **seis parámetros**, con las ocho CI epidemiológicas fijas y Vf0=0. El candidato numérico seleccionado procede de **{selected[ARMS[2]]['label']}**; convergencia conjunta: {selected[ARMS[2]]['converged']}. Las referencias A y B se copiaron y reprodujeron con parámetros congelados, sin reajustarlas. No se ejecutaron M3, M4, progresiones variables ni reconstrucciones anteriores a 2016.

{objectives}

El J_bal nuevo equivale a {ratios[ARMS[0]]:.4g} veces A y {ratios[ARMS[1]]:.4g} veces B. Son pérdidas descriptivas, no verosimilitudes ni pruebas de significación. Los tres candidatos utilizan las mismas 31 observaciones, escalas, pesos y operador de incidencia. Todos los años 2016–2023 participaron: **no existe validación temporal independiente**.

## Contrato, fuentes y parámetros

Las CI se obtuvieron mediante la función central calculate_initial_conditions(coverage=0.), conservando los valores epidemiológicos originales. Se usaron sus productos de prevalencia y su balance mediante el constructor de M1; no se copiaron las CI óptimas de calibraciones. El cambio local de cobertura afecta sólo al stock inicial; no modifica el calendario de vacunación. Fuente y valores originales: central_initial_conditions_source.json.

{initials}

El nuevo estado fijo es `(0.9686812,0,0.024,0.0062832,0.0007176,0.000318,0.95,0.05)`, con sumas uno por sexo. If0 significa infección fuera de L/H; Bf0=If0+L0+H0=0.0310008, es decir 3.10008 %. El 2.4 % se fija como If0 por el contrato autorizado de este experimento; el ajuste no verifica documentalmente esa interpretación. Las CI son condicionantes aprobados, no nuevos datos exactos medidos por SICAM.

{params}

Las betas cambian por el factor compartido a2 desde 2019; PL/PH/PrC siguen constantes pero se estimaron de nuevo, sin cotas derivadas de sus óptimos anteriores. Ninguna CI forma parte de las seis coordenadas libres. Se conservan gamma_f=0.72, gamma_m=1.36, rI=0.32, rL=0.22 años⁻¹, eV=0.93, Cf0/Im0, calendarios y cierres. LSODA, quinquenio_15_19 y constant_population_differentiated reutilizan las ocho ecuaciones originales.

El [protocolo previo]({rel(f.PROTOCOL)}) fija semillas y presupuesto; execution_contract.json quedó guardado antes de las pruebas. Se usaron las tasas de los óptimos A/B, la semilla numérica y tres colas de tasas independientes del common_configuration original; sus CI no se copiaron. Seis coordenadas log1p, pérdida lineal, trf y escalas de tasas M1; no se reutilizaron las coordenadas internas de CI del ajuste anterior.

## Ajuste inicial, global y por periodo

{initial_fit}

CC 2016 es sólo predicción y no aporta residuo ni dato reconstruido. Las incidencias son Pob_F multiplicado por la integral anual de qf, PL·If, PH·L y PrC·H; no diferencias netas ni prevalencias. Los acumuladores se reinician anualmente y los estados permanecen continuos.

{metric_table}

{period_table}

Las métricas detalladas se guardan por indicador y por periodos de ponderación y transmisión. Los primeros tres periodos de la tabla particionan cada objetivo; las vistas por bloques de beta en el CSV no deben sumarse de nuevo a ellos. El peso 0.3 reduce influencia de residuos pandémicos, pero no estima ni corrige subregistro. J_raw y J_uniform se registraron sin seleccionar por ellos.

## Trayectorias y cambios interanuales

{table(['Modelo','Indicador','Signos concordantes','Pares','Indeterminados'],direction)}

Totales: A {direction_total[ARMS[0]][0]}/{direction_total[ARMS[0]][1]}, B {direction_total[ARMS[1]][0]}/{direction_total[ARMS[1]][1]}, CI fijas {direction_total[ARMS[2]][0]}/{direction_total[ARMS[2]][1]}. El CSV conserva cambios en casos, crecimientos porcentuales y diferencias de magnitud. Un cambio menor que dos veces la mayor discrepancia de precisión normal/estricta ({resolution:.4g} casos) se clasifica numéricamente indeterminado; no es un criterio clínico ni un término adicional del ajuste.

Las figuras muestran las caídas y recuperaciones y permiten distinguir coincidencia de signo de coincidencia de magnitud. No se modificaron después las CI, el calendario, los pesos o el modelo para mejorar años particulares. La historia de detección sigue siendo una hipótesis separada del mecanismo biológico de Tr4.

## Estados, transmisión, vacunación y plausibilidad

{scientific_table}

Los rangos son extremos de malla, no incertidumbre. El punto 2024.0 es sólo cierre de 2023. Las fuerzas son lambda_f=beta_f·Im/Nm y lambda_m=beta_m·(If+L+H)/Nf; vacunadas tienen fuerza 0.07 lambda_f. Un coeficiente de transmisión no es probabilidad por pareja. Los CSV incluyen las fuerzas, susceptibles efectivos, Vf y stocks por sexo.

La fijación de If0/L0/H0 altera reservas iniciales y exige que las tasas compensen bajo la misma incidencia observacional. La familia nueva es un subconjunto de la familia B de nueve parámetros: su mínimo global sería mayor o igual que el mínimo global de B; aquí se comparan búsquedas locales acotadas, sin afirmar mínimos globales. A tiene además otra condición vacunal, por lo que su comparación incluye ese cambio científico.

Un mejor o peor J no demuestra por sí solo plausibilidad. También deben revisarse el reservorio masculino, la duración de lesiones, posibles reingresos al mismo flujo, el significado clínico de H/Cf y la correspondencia entre progresión biológica y nuevos diagnósticos SICAM. La fijación de CI no demuestra que sean históricamente alcanzables o que sus referencias usen el mismo universo de observación. No se modificaron esos significados en esta ejecución.

## Progresiones: tasas y riesgos competitivos

{prob_table}

Para un estado ocupado el 1 de enero, p es la progresión, r la recuperación/regresión y df(u)=df(0)+s·u. Se calcula S(u)=exp[−(p+r+df(0))u−s·u²/2] y F_prog=integral_0^1 p·S(u)du, más las probabilidades de salida por r, df y no salida. Suman uno; no se equipara una tasa con porcentaje anual. Los tiempos locales 1/(p+r+df(0)) congelan el riesgo inicial y no son supervivencia ni tiempo total hasta CC. La tabla completa contiene 72 filas; L→If y H→L son regresiones, no necesariamente eliminación de HPV.

{idtext}

El Jacobiano adicional se limita a las seis tasas con CI invariantes. No hay perfiles, MCMC, intervalos ni sensibilidad amplia. La identificación de las CI no se evaluó porque están fijadas; reducir la dimensión no añade datos de prevalencia ni elimina automáticamente compensaciones entre tasas.

## Convergencia, presupuesto y pruebas

{start_table}

Búsqueda: {budget['actual_simulations']}/6000 integraciones completas, {budget['elapsed_seconds']:.2f}/1200 s; fallos {budget['failed_simulations']}; comprobaciones del estado inicial en cada evaluación completa: {budget['initial_state_verifications']}. Hasta 1000 integraciones por inicio; bloques de 15 y 80 evaluaciones de las seis tasas. No hubo bloque de CI. Los archivos start_*.json distinguen convergencia, agotamiento, fallo, nfev/njev, optimalidad y estados; convergencia no equivale a unicidad o aceptación epidemiológica.

Reserva de comprobación: {diagnostic['actual_simulations']}/120 integraciones y {diagnostic['elapsed_seconds']:.2f}/60 s, incluyendo pruebas con trayectorias fijas, reproducción de ambas referencias, verificaciones estrictas y un Jacobiano local. Los óptimos A/B no se reajustaron. Se conserva el resultado peor si lo hubiera, sin repetir el experimento ni alterar CI.

Las pruebas focalizadas verificaron lectura central, productos L0/H0/Cf0, Vf0 cero, dimensión seis, estado invariante frente a tasas/cachés, balances, observaciones y residuos, vacunación desde 2016, continuidad, positividad, reinicio anual de acumuladores, precisión y reproducción. Ver focused_tests.txt y preflight_budget.json; no se modificaron pruebas históricas.

Verificación estricta LSODA a rtol=1e-11/atol=1e-14: error de balance {checks['max_balance_error']:.3g}; mínimo de estado {checks['min_state']:.3g}; cuadratura independiente normalizada {checks['max_quadrature_error_normalized']:.3g}; continuidad 2022 {checks['state_continuity_2022_error']:.3g}. Los 96 extremos anuales de los tres candidatos coinciden con sus CSV, diferencia máxima {summary['endpoint_error_cases']:.3g} casos. Se comprobaron probabilidades dentro de 1e-12.

El manifiesto de preservación verifica {summary['preservation']['historical_files']} archivos históricos intactos y las copias de ambas referencias. No se modificaron SICAM, ecuaciones, prevalencias centrales, MATLAB, Tr6, Tr8 o resultados anteriores. Semillas, CI, tasas, métricas, fuentes, logs, cuadraturas y diagnósticos se guardaron en el directorio nuevo.

## Ubicación de resultados y figuras

Informe: `{report_path}`

Resultados: `{output}`

Figuras: `{figures}`

{table(['PNG generado','Contenido'],inventory)}

Se generaron las once figuras; ninguna categoría solicitada quedó omitida. En Visual Studio Code, Ctrl+P y pegar la ruta completa de un PNG lo abre. Para ver este informe con las figuras incrustadas, abrir el Markdown y usar Ctrl+Shift+V. Los fondos distinguen pesos 1.0/0.3/1.5 y la línea de 2019 marca el cambio de betas, sin reinicialización. En los acumulados, SICAM sólo es el total anual horizontal; no se inventa una serie mensual y CC 2016 se indica sin observación.

{image_text}

## Cierre

El candidato se conserva como resultado exploratorio condicionado a las CI fijas aprobadas. Corresponde revisar en conjunto sus tasas, errores, forma e interpretación; no se altera el contrato para reducir el error ni se da por probado un estado histórico defendible. Se detiene la ejecución tras esta única calibración y su comparación, sin nuevas familias ni reconstrucciones.
'''
    with report_path.open('x',encoding='utf-8') as hfile: hfile.write(text)

# Preserve original qualified names for public APIs and historical pickle lookup.
write_report.__module__ = 'hpv.models.tr4.fixed_epidemiological_initial_conditions_report'
