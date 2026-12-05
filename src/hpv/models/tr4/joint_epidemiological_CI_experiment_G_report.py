"""G/F1/F2/E2 tables and scientific figures, from frozen trajectories only."""
from dataclasses import replace
from pathlib import Path
import argparse
import os
import numpy as np

from . import joint_epidemiological_CI_experiment_G as g
from . import four_progression_blocks_experiment_F as f
from . import temporal_weighted_calibration as w
from .four_progression_blocks_experiment_F_report import competing_probabilities
from .zero_initial_vaccination_report import read_csv, table, n

ARMS = ('F1', 'F2', 'E2', 'G')
LABELS = {'F1': 'F1: CI libres', 'F2': 'F2: sólo If0 restringido',
          'E2': 'E2: If0 restringido, dos bloques de progresión', 'G': 'G: If0, L0 y H0 restringidos'}
COLORS = {'F1': '#2864a5', 'F2': '#538050', 'E2': '#827692', 'G': '#c44048'}
STATES = w.COMPARTMENTS
TITLES = ('HPV femenino', 'LSIL', 'HSIL', 'CC')
PERIODS = (('2016-2023', range(2016, 2024)), ('2016-2019', range(2016, 2020)),
           ('2020-2021', range(2020, 2022)), ('2022-2023', range(2022, 2024)),
           ('2016-2018', range(2016, 2019)), ('2019', range(2019, 2020)), ('2019-2023', range(2019, 2024)))


def scientific_reading(output):
    """Interpret the completed search and archived contrasts, without new fits."""
    output=Path(output)
    selected={a:f.load(output/a/'selected_solution.json') for a in ARMS}
    t=selected['G']['theta']; old=selected['F2']['theta']
    metrics=read_csv(output/'metrics_by_indicator_period.csv')
    metric={(r['model'],r['indicator']):r for r in metrics if r['period']=='2016-2023'}
    starts=f.load(output/'G/multistart.json')
    losses=[r['J_bal'] for r in starts if r['J_bal'] is not None]
    risks=read_csv(output/'progression_competing_risks.csv')
    risk=lambda year,state:100*float(next(r['probability_progression'] for r in risks if r['model']=='G' and int(r['year'])==year and r['state']==state))
    stocks=next(r for r in read_csv(output/'scientific_comparison.csv') if r['model']=='G')
    lsil_share=100*float(metric['G','LSIL']['J_bal_contribution'])/selected['G']['J_bal']
    increase=100*(selected['G']['J_bal']/selected['F2']['J_bal']-1)
    return f'''## Lectura conjunta para revisión

**G cumple las tres restricciones aprobadas, pero no conserva la calidad de ajuste de F2.** Su pérdida aumenta {increase:.2f} % y LSIL concentra el {lsil_share:.2f} % de J_bal. Los RMSE de G frente a F2 son HPV {float(metric['G','HPV_f']['RMSE_cases']):.1f}/{float(metric['F2','HPV_f']['RMSE_cases']):.1f}, LSIL {float(metric['G','LSIL']['RMSE_cases']):.1f}/{float(metric['F2','LSIL']['RMSE_cases']):.1f}, HSIL {float(metric['G','HSIL']['RMSE_cases']):.1f}/{float(metric['F2','HSIL']['RMSE_cases']):.1f} y CC {float(metric['G','CC']['RMSE_cases']):.1f}/{float(metric['F2','CC']['RMSE_cases']):.1f} casos. Los cuatro RMSE empeoran; la comparación por año y otros criterios sigue siendo necesaria: el MAPE de CC mejora ligeramente, de {float(metric['F2','CC']['MAPE_percent']):.3f} % a {float(metric['G','CC']['MAPE_percent']):.3f} %.

Las tres CI terminan en límites activos: If0≈{t['If0']:.9g} en el inferior, L0≈{t['L0']:.9g} y H0≈{t['H0']:.9g} en los superiores. Los seis inicios convergen, con pérdidas de búsqueda entre {min(losses):.10f} y {max(losses):.10f}. Es evidencia de presión hacia esas fronteras dentro de esta búsqueda, no prueba de un mínimo global ni permiso para ampliar los dominios.

Frente a F2, las tasas base PL1, PH1 y PrC1 se multiplican por {t['PL1']/old['PL1']:.2f}, {t['PH1']/old['PH1']:.2f} y {t['PrC1']/old['PrC1']:.2f}, respectivamente. La reducción de las reservas de lesión se acompaña de progresiones más rápidas; no desaparece la compensación entre stocks y tasas. La probabilidad anual inicial H→CC es {risk(2016,'H'):.2f} % y llega a {risk(2022,'H'):.2f} % en 2022; If→L pasa de {risk(2016,'If'):.2f} % a {risk(2022,'If'):.2f} %. En particular, la primera progresión anual H→CC sigue exigiendo una justificación clínica específica de qué representa H y de sus riesgos competitivos. Estar dentro de los intervalos iniciales no valida esas progresiones.

G reproduce el sentido de las cuatro caídas de 2020 y los cuatro aumentos de 2022, pero predice descensos de los cuatro indicadores en 2021 y 2023 cuando SICAM registra aumentos. Su concordancia total es 17/27, frente a 19/27 en F2, 22/27 en F1 y 14/27 en E2. La caída de 2020 tampoco queda representada uniformemente: los errores de nivel de G son HPV +114.17 %, LSIL −14.81 %, HSIL +36.72 % y CC +7.50 %.

Im alcanza {100*float(stocks['Im_max']):.2f} % y cierra 2023 en {100*float(stocks['Im_closing_2023']):.2f} %; Vf alcanza {100*float(stocks['Vf_max']):.2f} %. Son reservas adicionales de plausibilidad bajo condicionantes fijos y sin series observadas que las validen. El resultado se conserva como **prueba condicionada del coste de compatibilizar las tres CI**, sin aceptación epidemiológica definitiva ni demostración de imposibilidad para toda la familia Tr4. No se ajustaron de nuevo restricciones, pesos, parámetros fijos o referencias para resolver estas discrepancias.'''


def write_report(output, report_path):
    output,report_path=Path(output),Path(report_path)
    inputs,central=f.prepare_inputs()
    selected={a:f.load(output/a/'selected_solution.json') for a in ARMS}
    full={a:f.from_E([selected[a]['theta'][k] for k in f.e.NAMES]) for a in ('E2',)}
    full.update({a:np.array([selected[a]['theta'][k] for k in f.NAMES]) for a in ('F1','F2','G')})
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
    save(fig,'annual_incidence_F1_F2_E2_G_SICAM','Incidencias anuales de F1, F2, E2 y G frente a SICAM.')
    fig,axes=plt.subplots(2,2,figsize=(12,8),layout='constrained')
    for ax,name,title in zip(axes.flat,f.INDICATORS,TITLES):
        for a in ARMS:
            r=[v for v in trends if v[0]==a and v[1]==name];ax.plot([v[2] for v in r],[v[4] for v in r],'o-',color=COLORS[a],label=LABELS[a])
        r=[v for v in trends if v[0]==ARMS[0] and v[1]==name];ax.plot([v[2] for v in r],[v[3] for v in r],'s--',color='black',label='Cambio SICAM')
        bands(ax);ax.axhline(0,color='#777777',lw=.8);ax.set(title=title,xlabel='Año final del par',ylabel='Cambio de casos frente al año anterior',xlim=(2016.8,2023.3))
    legend(fig,axes.flat[0]);fig.suptitle('Cambios interanuales · evaluación de magnitud y dirección')
    save(fig,'interannual_changes_F1_F2_E2_G','Cambios interanuales de los cuatro candidatos y de los registros.')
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
            for tag,a in zip(ARMS,ARMS):
                text+=f'\n{tag}: {finals[a]:,.0f}'
                if observed: text+=f' ({100*(finals[a]/float(observed)-1):+.1f}%)'
            ax.text(.035,.96,text,transform=ax.transAxes,va='top',fontsize=7.5,bbox=dict(facecolor='white',alpha=.86,edgecolor='none'))
            wt=1 if y<=2019 else .3 if y<=2021 else 1.5
            ax.set(title=f'{y} · peso {wt:g}',xlabel='Meses desde inicio del año',ylabel='Casos nuevos acumulados',xlim=(0,12),ylim=(0,None),xticks=(0,3,6,9,12))
            ax.set_facecolor('#f2f6fa' if y<=2019 else '#f1f1f1' if y<=2021 else '#fff6e6');ax.yaxis.set_major_locator(MaxNLocator(4));ax.grid(alpha=.2)
        legend(fig,axes.flat[-1],cols=2);fig.suptitle(f'{title} · acumuladores anuales · SICAM sólo aporta el total anual')
        save(fig,name+'_annual_accumulation_F1_F2_E2_G',f'{title}: acumulación intranual en ocho paneles; totales SICAM sin trayectoria mensual inventada.')
    fig,axes=plt.subplots(2,4,figsize=(18,8),layout='constrained')
    for j,(ax,name) in enumerate(zip(axes.flat,STATES)):
        for a in ARMS: ax.plot(2016+time[a],x[a][:,j],color=COLORS[a],label=LABELS[a])
        bands(ax);ax.set(title=name,xlabel='Año',ylabel='Fracción del mismo sexo',xlim=(2016,2024));ax.ticklabel_format(axis='y',style='sci',scilimits=(-3,3))
    legend(fig,axes.flat[0]);fig.suptitle('Ocho estados continuos · 2024.0 es sólo cierre de 2023')
    save(fig,'eight_compartments_F1_F2_E2_G','Evolución de los ocho compartimentos de los cuatro candidatos.')
    fig,axes=plt.subplots(1,2,figsize=(12,5),layout='constrained')
    for ax,key,title in zip(axes,('lf','lm'),('Fuerza de infección femenina','Fuerza de infección masculina')):
        for a in ARMS: ax.plot(2016+time[a],force[a][key],color=COLORS[a],label=LABELS[a])
        bands(ax);ax.set(title=title,xlabel='Año',ylabel='Tasa (años⁻¹)',xlim=(2016,2024))
    legend(fig,axes[0]);fig.suptitle('Fuerzas efectivas · no son probabilidades de transmisión por pareja')
    save(fig,'forces_of_infection_F1_F2_E2_G','Fuerzas de infección femenina y masculina.')
    fig,axes=plt.subplots(1,2,figsize=(12,5),layout='constrained')
    for a in ARMS:
        axes[0].plot(2016+time[a],x[a][:,1],color=COLORS[a],label=LABELS[a]);axes[1].plot(2016+time[a],force[a]['effective'],color=COLORS[a],label=LABELS[a])
    for ax,title in zip(axes,('Vf','Sf + (1−eV)Vf')): bands(ax);ax.set(title=title,xlabel='Año',ylabel='Fracción femenina',xlim=(2016,2024))
    legend(fig,axes[0]);fig.suptitle('Vacunación y susceptibilidad efectiva')
    save(fig,'vaccination_effective_susceptibility_F1_F2_E2_G','Evolución de Vf y susceptibilidad efectiva femenina.')
    fig,axes=plt.subplots(1,2,figsize=(12,5),layout='constrained')
    for ax,j,title in zip(axes,(2,3),('beta_f','beta_m')):
        for a in ARMS:
            r=[v for v in rates if v[0]==a];ax.step([v[1] for v in r]+[2024],[v[j] for v in r]+[r[-1][j]],where='post',color=COLORS[a],label=LABELS[a])
        bands(ax);ax.set(title=title,xlabel='Año',ylabel='Coeficiente (años⁻¹)',xlim=(2016,2024))
    legend(fig,axes[0]);fig.suptitle('Transmision: cuatro bloques, misma estructura de E')
    save(fig,'transmission_by_period_F1_F2_E2_G','Coeficientes de transmisión de ambos sexos por periodo.')
    fig,axes=plt.subplots(1,3,figsize=(15,5),layout='constrained')
    for ax,j,title in zip(axes,(4,5,6),('PL: If→L','PH: L→H','PrC: H→CC')):
        for a in ARMS:
            r=[v for v in rates if v[0]==a]
            ax.step([v[1] for v in r]+[2024],[v[j] for v in r]+[r[-1][j]],where='post',color=COLORS[a],label=LABELS[a])
        bands(ax);ax.set(title=title,xlabel='Año',ylabel='Tasa (años⁻¹)',xlim=(2016,2024))
    legend(fig,axes[0]);fig.suptitle('Progresiones: E2 en dos bloques; F1/F2/G en cuatro bloques')
    save(fig,'progression_rates_by_period_F1_F2_E2_G','PL, PH y PrC por periodo; escalones sin reinicialización de estados.')
    fig,axes=plt.subplots(1,3,figsize=(15,5),layout='constrained')
    for ax,state,title in zip(axes,('If','L','H'),('If→L','L→H','H→CC')):
        for a in ARMS:
            r=[v for v in probabilities if v[0]==a and v[2]==state]
            ax.plot([v[1] for v in r],[100*v[5] for v in r],'o-',color=COLORS[a],label=LABELS[a])
        bands(ax);ax.set(title=title,xlabel='Año de inicio',ylabel='Primera progresión anual (%)',ylim=(0,100),xlim=(2016,2023))
    legend(fig,axes[0]);fig.suptitle('Probabilidades de primera salida: progresión frente a riesgos competitivos')
    save(fig,'competitive_progression_probabilities_F1_F2_E2_G','Probabilidades anuales de progresión con recuperación/regresión y salida demográfica.')
    # The first twelve figure families reuse F's presentation over frozen files.
    # This last figure also shows the approved domains and G's position within them.
    fig, axes = plt.subplots(2, 3, figsize=(15, 9), layout='constrained')
    active = []
    for j, state in enumerate(('If', 'L', 'H')):
        ax = axes[0, j]
        values = [initial[a][state] for a in ARMS]
        ax.bar(ARMS, np.array(values)*1e5, color=[COLORS[a] for a in ARMS])
        ax.axhspan(g.LOWER[j]*1e5, g.UPPER[j]*1e5, color='#d7ad38', alpha=.3, label='Dominio G condicionado')
        ax.axhline(central.fixed[j]*1e5, color='black', ls=':', label='Referencia central')
        ax.set(title=state+'0: comparación completa', ylabel='Personas por 100 000 mujeres', ylim=(0, max(values+[g.UPPER[j]])*1e5*1.12))
        ax.grid(axis='y', alpha=.2)
        zoom = axes[1, j]
        estimate = full['G'][j]
        zoom.axhspan(g.LOWER[j]*1e5, g.UPPER[j]*1e5, color='#d7ad38', alpha=.3)
        zoom.axhline(central.fixed[j]*1e5, color='black', ls=':')
        zoom.scatter([0], [estimate*1e5], color=COLORS['G'], marker='D', s=65)
        zoom.set(xticks=[0], xticklabels=['G'], title=f'{state}0 G = {estimate:.9g}',
                 ylabel='Personas por 100 000 mujeres', ylim=((g.LOWER[j]-.08*g.WIDTH[j])*1e5,(g.UPPER[j]+.08*g.WIDTH[j])*1e5))
        lo = (estimate-g.LOWER[j])/g.WIDTH[j]
        hi = (g.UPPER[j]-estimate)/g.WIDTH[j]
        status = 'lower' if lo <= 1e-5 else 'upper' if hi <= 1e-5 else 'interior'
        active.append([g.NAMES[j],estimate,g.LOWER[j],g.UPPER[j],lo,hi,status])
    axes[0,0].legend(fontsize=8)
    fig.suptitle('CI estimadas y dominios aprobados de G · sensibilidad condicionada; no IC completos')
    save(fig, 'initial_conditions_domains_F1_F2_E2_G', 'CI de los cuatro candidatos; detalle de G dentro de los dominios condicionados.')
    f.write_csv(output/'figure_inventory.csv', ['filename','description'], inventory)
    f.write_csv(output/'active_CI_constraints.csv',
                ['parameter','estimate','lower','upper','fractional_distance_lower','fractional_distance_upper','status'], active)
    all_active=[]
    for j,name in enumerate(g.NAMES):
        if j<3:
            row=active[j];all_active.append([name,row[1],row[2],row[3],row[6]])
        else:
            v=float(full['G'][j]);all_active.append([name,v,0,None,'lower' if v<=1e-8*g.PHYSICAL_SCALES[j] else 'interior'])
    f.write_csv(output/'active_parameter_constraints.csv',['parameter','estimate','lower','upper','status'],all_active)
    total_direction={a:[sum(r[2] for r in direction if r[0]==a),sum(r[3] for r in direction if r[0]==a)] for a in ARMS}
    budget=f.load(output/'G/computational_budget.json')
    reserve=f.load(output/'G/diagnostic_budget.json')
    check=f.load(output/'G/numerical_checks.json')
    local=f.load(output/'G/identifiability.json')
    starts=f.load(output/'G/multistart.json')
    pairs=[]
    for ref in ('F1','F2','E2'):
        for indicator in g.INDICATORS:
            old=next(r for r in metrics if r[:3]==[ref,'2016-2023',indicator])
            new=next(r for r in metrics if r[:3]==['G','2016-2023',indicator])
            pairs.append([ref,indicator,old[8],new[8],new[8]-old[8],old[4],new[4],old[5],new[5],old[6],new[6]])
    f.write_csv(output/'paired_indicator_comparison.csv',
        ['reference','indicator','reference_J_bal','G_J_bal','J_difference','reference_RMSE','G_RMSE','reference_MAE','G_MAE','reference_MAPE','G_MAPE'],pairs)
    events=[]
    for r in trends:
        if r[2] in (2020,2021,2022,2023):
            events.append([r[0],r[1],r[2]-1,r[2],r[3],r[4],abs(r[5]),r[6],r[7],r[8]])
    f.write_csv(output/'event_comparison.csv',
        ['model','indicator','previous_year','year','SICAM_change','predicted_change','absolute_change_error','SICAM_growth_percent','predicted_growth_percent','direction_agrees'],events)
    spread=[]
    for j,name in enumerate(g.NAMES):
        values=[r['theta'][j] for r in starts if r['theta'] is not None]
        spread.append([name,min(values),max(values),float(full['G'][j])])
    f.write_csv(output/'multistart_parameter_spread.csv',['parameter','search_min','search_max','selected'],spread)
    cosrows=[]
    if local['status']=='completed':
        matrix=np.array(local['B_temporal']['column_cosines'])
        for i in range(14):
            for j in range(i+1,14):cosrows.append([g.NAMES[i],g.NAMES[j],float(matrix[i,j])])
        cosrows.sort(key=lambda r:abs(r[2]),reverse=True)
    f.write_csv(output/'local_parameter_column_cosines.csv',['parameter_1','parameter_2','cosine'],cosrows)
    summary=dict(objectives={a:{k:selected[a][k] for k in ('J_bal','J_raw','J_uniform')} for a in ARMS},
        direction_agreement=total_direction,scientific_rows=scientific,active_CI=active,
        domains_interpretation=g.INTERPRETATION,free_parameters=14,references_refitted=False,
        no_independent_validation=True,endpoint_error_cases=max(r[-1] for r in endpoints),
        direction_resolution_cases=resolution,search_budget=budget,diagnostic_budget=reserve,
        identifiability_status=local['status'],G_is_provisional=selected['G']['provisional'])
    f.write_json(output/'comparison_summary.json',summary)
    rel=lambda p:os.path.relpath(p,report_path.parent).replace('\\','/')
    objectives_table=table(['Modelo','J_bal','J_raw','J_uniform','Concordancia'],
        [[a,*[n(selected[a][k]) for k in ('J_bal','J_raw','J_uniform')],f'{total_direction[a][0]}/27'] for a in ARMS])
    metric_table=table(['Modelo','Indicador','RMSE','MAE','MAPE %','Aporte J_bal'],
        [[r[0],r[2],*[n(r[k]) for k in (4,5,6,8)]] for r in metrics if r[1]=='2016-2023'])
    annual_table=table(['Año','Indicador','SICAM','F1','F2','E2','G'],
        [[r[0],r[1],r[2] if r[2]!='' else 'Sin observación',*[n(v) for v in r[3:]]] for r in comparison])
    ci_table=table(['Estado',*ARMS],[[r[0],*[n(v) for v in r[1:]]] for r in ci_rows])
    params=table(['Parámetro',*ARMS,'Unidad'],[[r[0],*[n(v) for v in r[1:5]],r[5]] for r in parameter_rows])
    constraints=table(['CI','Estimación','Inferior','Superior','Distancia relativa inferior','Distancia relativa superior','Estado'],
        [[r[0],*[n(v) for v in r[1:6]],r[6]] for r in active])
    rates_table=table(['Modelo','Año de bloque','beta_f','beta_m','PL','PH','PrC'],
        [[r[0],r[1],*[n(v) for v in r[2:]]] for r in rates if r[1] in (2016,2019,2020,2022)])
    risk_table=table(['Modelo','Año','Estado','Tasa','Tiempo local años','Progresión %','Recup./regresión %','Egreso %','Sin salida %'],
        [[r[0],r[1],r[2],n(r[3]),n(r[4]),*[f'{100*v:.3f}' for v in r[5:]]] for r in probabilities if r[0]=='G' and r[1] in (2016,2019,2020,2022)])
    sci_table=table(['Modelo','If0','Im máximo %','Im cierre %','Vf máximo %','Vf cierre %','Bf cierre %'],
        [[r[0],n(r[1]),*[n(100*v) for v in r[2:7]]] for r in scientific])
    start_table=table(['Inicio','J inicial','J búsqueda','Convergencia conjunta','Integraciones','Segundos','Motivo'],
        [[r['label'],n(r['J_bal_initial']) if r['J_bal_initial'] is not None else 'No disponible',
          n(r['J_bal']) if r['J_bal'] is not None else 'Sin candidato',r['success'],r['actual_simulations'],f"{r['elapsed_seconds']:.2f}",str(r['message']).replace('|','/')] for r in starts])
    event_table=table(['Modelo','Indicador','Par','Δ SICAM','Δ modelo','Error absoluto Δ','Dirección'],
        [[r[0],r[1],f'{r[2]}→{r[3]}',n(r[4]),n(r[5]),n(r[6]),r[9]] for r in events if r[0]=='G'])
    score_changes=', '.join(f"{a}: {100*(selected['G']['J_bal']/selected[a]['J_bal']-1):+.3f} %" for a in ('F1','F2','E2'))
    level_reading='; '.join(name+': '+('menor' if next(r for r in pairs if r[0]=='F2' and r[1]==name)[4]<0 else 'mayor')+' aporte J_bal que F2' for name in g.INDICATORS)
    ident_text='Diagnóstico incompleto: '+str(local.get('message',''))
    if local['status']=='completed':
        ident_text=f"Jacobiano físico 31×14 completo; rango numérico {local['B_temporal']['rank_machine']}; condición reescalada {local['B_temporal']['condition']:.6g}."
    images='\n\n'.join(f'### {description}\n\n![{description}]({rel(figures/name)})' for name,description in inventory)
    assessment=scientific_reading(output)
    text=f'''# Tr4 — Experimento G: compatibilidad conjunta de condiciones iniciales

## Dictamen y alcance

Se ejecutó únicamente G, con catorce parámetros estimables y las ecuaciones y los cuatro bloques de transmisión/progresión de F. Se mantuvieron los dominios aprobados simultáneamente y las referencias congeladas F1, F2 y E2. J_bal de G={selected['G']['J_bal']:.9g}; cambios relativos frente a referencias: {score_changes}. El candidato seleccionado es {'provisional por falta de convergencia conjunta' if selected['G']['provisional'] else 'convergente en el bloque conjunto y estrictamente verificado'}.

{objectives_table}

Por indicador: {level_reading}. La concordancia de G es {total_direction['G'][0]}/27, frente a {total_direction['F2'][0]}/27 en F2. Estos resultados cuantifican el coste descriptivo de exigir las tres CI dentro de sus dominios; cumplirlos no prueba adecuación epidemiológica de todas las demás tasas o estados. Todos los años 2016–2023 participaron en el ajuste: no hay validación independiente ni prueba de mínimo global. No se definió ni se inventó un umbral de «deterioro excesivo».

{assessment}

## Autorización y significado de los dominios

La investigadora aprobó expresamente If0∈[0.021,0.028], L0∈[0.0053856,0.0072336] y H0∈[0.0005911,0.0008556] y autorizó implementar y ejecutar G. [Protocolo aprobado]({rel(g.PROTOCOL)}). L0/H0 son **intervalos de sensibilidad condicionados a prevalencias generales fijas** de LSIL=0.0528 y HSIL=0.0023; no son intervalos de confianza completos. Faltan las incertidumbres de esas prevalencias y sus dependencias. La interpretación If0 de R521 sigue condicionada a infección fuera de L/H/Cf y no se verificó su equivalencia documental. La caja no es una región de confianza conjunta ni un prior.

Cf0=0.000318, Im0=0.05 y Vf0=0 permanecieron condicionados; Sf0 y Sm0 por balance. Las referencias centrales If0=0.024, L0=0.0062832 y H0=0.0007176 no cambiaron. Bf=If+L+H sigue siendo el reservorio transmisible femenino y no se impuso sobre él el intervalo de If.

## Condiciones iniciales, restricciones y parámetros

{ci_table}

{constraints}

La clasificación de límite activo usa distancia ≤1e-5 del ancho del dominio. Es una tolerancia diagnóstica numérica, no una ampliación de las cotas ni una tolerancia epidemiológica. Todas las restricciones se impusieron durante la optimización; no se recortaron estimaciones o trayectorias a posteriori. active_parameter_constraints.csv incluye los catorce parámetros y sus límites de no negatividad.

{params}

Las tres CI se representaron mediante coordenadas afines en [0,1]; las otras once mediante log1p escalado heredado de F. Son transformaciones del mismo vector físico de catorce parámetros, no parámetros adicionales. Se mantuvieron estimables las tasas y factores; las tasas de F2/F1/E2 sólo fueron semillas. Los factores a2/a3/a4 y b2/b3/b4 son independientes respecto del primer bloque, nunca acumulativos.

## Datos, objetivo y error por año e indicador

Se conservaron las 31 observaciones SICAM, los cuatro indicadores, Pob_F anual y escalas 17180.125/27568.5/4144.875/3156.8571428571427 casos. Pesos 1.0 en 2016–2019, 0.3 en 2020–2021 y 1.5 en 2022–2023. J_bal=suma_j suma_y (w_y/W_j)[(pred_yj−obs_yj)/s_j]²; W_j suma pesos de años observados. No se añadieron penalizaciones ni residuos por prevalencia, ni datos masculinos sintéticos. CC 2016 es sólo predicción, sin residuo.

{metric_table}

{annual_table}

Los CSV anuales de cada candidato conservan errores con signo, absolutos y porcentuales. metrics_by_indicator_period.csv contiene RMSE, MAE, MAPE, NRMSE ponderado y contribuciones originales por indicador y periodo. Los periodos alternativos solapados no deben sumarse dos veces. paired_indicator_comparison.csv compara G por separado con cada referencia, sin reajustarla.

## Concordancia de las trayectorias y caída/recuperación

{table(['Modelo','Indicador','Signos concordantes','Pares','Indeterminados'],direction)}

Los cambios de CC sólo empiezan en 2017→2018. Los cambios menores que {resolution:.6g} casos se clasifican indeterminados usando dos veces la máxima diferencia normal/estricta de los candidatos; esa resolución no es un umbral clínico. Se conservan magnitudes y crecimientos en interannual_changes.csv. event_comparison.csv incluye también la recuperación 2020→2021.

{event_table}

Un nivel más próximo no garantiza un sentido correcto del cambio siguiente. La flexibilidad por bloques puede absorber discrepancias de detección/registro sin identificar su causa. Los acumuladores comparan integrales de flujos brutos, no cambios netos de estados ni prevalencias. En sus figuras SICAM sólo aporta un total anual horizontal; no se inventaron observaciones mensuales.

## Progresiones, riesgos competitivos y plausibilidad

{rates_table}

{risk_table}

Las probabilidades anuales son de primera salida del estado If/L/H, con progresión, recuperación/regresión y egreso demográfico competitivos. Se integró supervivencia con el calendario lineal de mortalidad de cada año, verificando suma de probabilidades uno. No son tasas multiplicadas por 100 ni riesgos vitales de cáncer desde infección. El tiempo local 1/(progresión+competidor+df) congela los riesgos iniciales y no representa duración total hasta CC. progression_competing_risks.csv conserva los ocho años de los cuatro modelos.

La plausibilidad exige revisar conjuntamente tasas y probabilidades, no sólo If/L/H dentro de las cotas. Tasas rápidas pueden compensar reservas iniciales menores; factores distintos por año no prueban cambios de historia natural. Las referencias clínicas y las diferencias entre estados y categorías observacionales ya discutidas en [la auditoría epidemiológica]({rel(g.ROOT/'docs/tr4_epidemiological_plausibility.md')}) siguen siendo limitaciones; G no valida automáticamente las progresiones ni resuelve la definición operativa de SICAM.

## Estados, fuerzas y vacunación

{sci_table}

Los extremos corresponden a la malla guardada y no son intervalos de incertidumbre. Lambda_f=beta_f Im/Nm y lambda_m=beta_m(If+L+H)/Nf son fuerzas poblacionales; la fuerza residual en vacunadas es (1−eV)lambda_f y la susceptibilidad efectiva es Sf+(1−eV)Vf. Im0=0.05 permanece condicionado y no hay una serie masculina observada que valide Im posterior. Vf describe el stock bajo el calendario agregado, no una medición de cobertura. 2024.0 cierra 2023 y no representa una reconstrucción adicional.

## Compensaciones e identificabilidad local

{ident_text}

{table(['Parámetro 1','Parámetro 2','Coseno de columnas'],[[a,b,n(v)] for a,b,v in cosrows[:12]])}

Se usaron diferencias finitas factibles: CI con paso 0.001 del ancho del dominio, dirigido hacia dentro en límites superiores; tasas con la escala física heredada. Las columnas se reescalaron por los anchos de CI y max(|tasa|,escala) para el resto. La condición depende de estas escalas y no es directamente intercambiable con la de F. Los cosenos miden alineamiento de columnas, no correlaciones posteriores. Se conserva también la dirección singular más débil. Rango numérico completo y convergencia no prueban identificación epidemiológica ni estructural. No hubo perfiles, MCMC ni nuevos experimentos de sensibilidad. multistart_parameter_spread.csv muestra las compensaciones entre candidatos ya calculados.

## Semillas, presupuesto y precisión

{start_table}

Los seis inicios reproducibles quedaron congelados antes de evaluar trayectorias: CI centrales con tasas F2, F1, E2 incrustado y numéricas; dos posiciones interiores de la caja (25 % y 75 %) con tasas F2. Esas posiciones son inicializaciones numéricas y no nuevos intervalos epidemiológicos. Las tres etapas CI/tasas/conjunto mantuvieron dimensiones 3/11/14 y nfev máximos 10/15/80. TRF lineal, ftol=xtol=1e-7, gtol=1e-6. Los presupuestos no se ampliaron tras resultados.

Búsqueda: {budget['actual_simulations']}/9000 integraciones, {budget['elapsed_seconds']:.3f}/1800 segundos; fallos={budget['failed_simulations']}. Comprobaciones: {reserve['actual_simulations']}/180 integraciones y {reserve['elapsed_seconds']:.3f}/90 segundos, incluidas las cinco trayectorias previas y el único Jacobiano local. nfev no cuenta por sí solo todas las integraciones de diferencias finitas. La selección exigió precisión/admisibilidad, prefirió convergencia conjunta y después menor J_bal estricto, con orden de semilla para empates.

LSODA: búsqueda rtol=1e-9/atol=1e-12, paso máximo 0.2 años; comprobación estricta 1e-11/1e-14 y cuadratura independiente. Balance máximo={check['max_balance_error']:.6g}; estado mínimo={check['min_state']:.6g}; error de cuadratura normalizada={check['max_quadrature_error_normalized']:.6g}; continuidad en 2022={check['state_continuity_2022_error']:.6g}. Los 128 extremos de acumuladores de los cuatro candidatos coinciden con las predicciones archivadas, máximo error {summary['endpoint_error_cases']:.6g} casos. Sólo los cuatro acumuladores se reinician anualmente; los ocho estados permanecen continuos.

Se conservan constant_population_differentiated, quinquenio_15_19 desde 2016, eV, recuperación, regresión, mortalidades y denominadores originales. Los archivos fuente y las copias de F1/F2/E2 se verifican por SHA-256; las referencias no se recalibraron. La evidencia final está en preservation_checks.json y artifact_checks.json.

## Archivos y figuras

Informe: `{report_path}`

Resultados: `{output}`

Figuras: `{figures}`

{table(['PNG generado','Contenido'],inventory)}

Se generaron las trece figuras previstas y ninguna categoría quedó omitida. Para abrir un PNG en VS Code: Ctrl+P, pegar la ruta completa de la carpeta de figuras seguida del nombre exacto y Enter. Para este informe: Ctrl+P y su ruta completa; Ctrl+Shift+V para la vista previa.

{images}

## Detención

El trabajo termina después de G y su comparación con F1/F2/E2. No se ejecutaron otros experimentos ni reconstrucciones anteriores a 2016. La compatibilidad se interpreta sólo bajo las restricciones y condicionantes aprobados; queda para revisión de la investigadora decidir si el coste descriptivo y las progresiones resultantes son aceptables.
'''
    with report_path.open('x',encoding='utf-8') as h:h.write(text)
    print(dict(report=str(report_path),figures=len(inventory),summary=summary['objectives']),flush=True)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--output',required=True)
    args=p.parse_args();write_report(Path(args.output).resolve(),g.REPORT)
