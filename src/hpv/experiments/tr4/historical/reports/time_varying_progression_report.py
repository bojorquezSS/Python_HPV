"""M1-B versus M3 descriptive report from frozen artifacts only: no integration or fitting."""
from pathlib import Path
import csv
import json
import os

import numpy as np

ARMS = ('M1_B_reference', 'M3')
INDICATORS = ('HPV_f', 'LSIL', 'HSIL', 'CC')
LABELS = ('HPV femenino', 'LSIL', 'HSIL', 'CC')
STATES = ('Sf', 'Vf', 'If', 'L', 'H', 'Cf', 'Sm', 'Im')
PERIODS = (('2016-2023', range(2016, 2024)), ('2016-2019', range(2016, 2020)),
           ('2020-2021', range(2020, 2022)), ('2022-2023', range(2022, 2024)),
           ('2016-2018', range(2016, 2019)), ('2019-2023', range(2019, 2024)))


def read_json(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))


def read_csv(path):
    with Path(path).open(encoding='utf-8', newline='') as h:
        return list(csv.DictReader(h))


def write_csv(path, header, rows):
    with Path(path).open('x', encoding='utf-8', newline='') as h:
        writer = csv.writer(h)
        writer.writerow(header)
        writer.writerows(rows)


def table(header, rows):
    return '\n'.join(['| '+' | '.join(header)+' |', '| '+' | '.join(['---']*len(header))+' |',
                      *['| '+' | '.join(map(str, r))+' |' for r in rows]])


def weight(year):
    return 1. if year <= 2019 else .3 if year <= 2021 else 1.5


def write_report(output, report_path):
    output, report_path = Path(output), Path(report_path)
    data = {a: read_csv(output/a/'annual_predictions_2016_2023.csv') for a in ARMS}
    lookup = {a: {(int(r['year']), r['indicator']): r for r in data[a]} for a in ARMS}
    selected = {a: read_json(output/a/'selected_solution.json') for a in ARMS}
    science = {a: read_json(output/a/'scientific_diagnostics.json') for a in ARMS}
    starts = {a: read_json(output/a/'multistart.json') for a in ARMS}
    scales = {r['indicator']: float(r['scale_cases']) for r in read_csv(output/'scales.csv')}
    n = {r['indicator']: int(r['n']) for r in read_csv(output/'scales.csv')}
    metrics, crossed, periods, trends, annual_comparison = [], [], [], [], []
    for a in ARMS:
        for period, years in PERIODS:
            for name in INDICATORS:
                rows = [r for r in data[a] if int(r['year']) in years and r['indicator'] == name and r['observed']]
                e = np.array([float(r['signed_error']) for r in rows])
                o = np.array([float(r['observed']) for r in rows])
                wt = np.array([weight(int(r['year'])) for r in rows])
                fit_w = wt
                rmse, mae = np.sqrt(np.mean(e*e)), np.mean(np.abs(e))
                metrics.append([a, period, name, len(rows), float(rmse), float(mae), float(rmse/scales[name]),
                                float(mae/scales[name]), float(np.mean(np.abs(e/o))*100),
                                float(np.sqrt(sum(fit_w*e*e)/sum(fit_w))), float(sum(fit_w*np.abs(e))/sum(fit_w)),
                                float(np.sqrt(sum(wt*e*e)/sum(wt))), float(sum(wt*np.abs(e))/sum(wt)),
                                float(np.sqrt(sum(wt*e*e)/sum(wt))/scales[name]),
                                float(sum(wt*np.abs(e))/sum(wt)/scales[name]), float(np.max(np.abs(e/o))*100)])
        for evaluation in ('uniform_descriptive', 'temporal_common'):
            j_bal, j_raw = 0., 0.
            for name in INDICATORS:
                rows = [r for r in data[a] if r['indicator'] == name and r['observed']]
                w = np.array([1. if evaluation == 'uniform_descriptive' else weight(int(r['year'])) for r in rows])
                e = np.array([float(r['signed_error'])/scales[name] for r in rows])
                j_bal += float(sum(w*e*e)/sum(w))
                j_raw += float(sum(w*e*e)/n[name])
            crossed.append([a, evaluation, j_bal, j_raw])
        parts = read_csv(output/a/'objective_contributions.csv')
        for period, years in PERIODS[1:]:
            for name in INDICATORS:
                sub = [r for r in parts if int(r['year']) in years and r['indicator'] == name]
                periods.append([a, period, name, len(sub), sum(float(r['J_bal_contribution']) for r in sub),
                                sum(float(r['J_raw_contribution']) for r in sub),
                                'weight_period' if period in ('2016-2019','2020-2021','2022-2023') else 'parameter_period'])
        precise = next(r for r in read_json(output/a/'candidate_precision_checks.json') if r['label'] == selected[a]['label'])
        # Diagnostic resolution derived from the measured coarse/strict discrepancy.
        resolution = 2*precise['max_difference_cases']
        for name in INDICATORS:
            for year in range(2017, 2024):
                previous, current = lookup[a][year-1, name], lookup[a][year, name]
                if not previous['observed'] or not current['observed']:
                    continue
                op, oc = float(previous['observed']), float(current['observed'])
                pp, pc = float(previous['predicted']), float(current['predicted'])
                dobs, dpred = oc-op, pc-pp
                sign_obs = int(np.sign(dobs))
                sign_pred = int(np.sign(dpred)) if abs(dpred) > resolution else None
                label = 'indeterminate_numerical' if sign_pred is None else 'increase' if sign_pred > 0 else 'decrease' if sign_pred < 0 else 'flat'
                transition = f'{year-1}-{year}'
                grouping = 'weight_boundary' if year in (2020, 2022) else '2016-2019' if year <= 2019 else '2020-2021' if year <= 2021 else '2022-2023'
                gp = 100*(pc/pp-1) if pp > 0 else None
                go = 100*(oc/op-1)
                trends.append([a, name, transition, grouping, dobs, dpred, dpred-dobs,
                               (dpred-dobs)/scales[name], go, gp, gp-go if gp is not None else None,
                               sign_obs, label, sign_pred == sign_obs if sign_pred is not None else None,
                               resolution, year == 2019])
    for r in data[ARMS[0]]:
        year, name = int(r['year']), r['indicator']
        b = lookup[ARMS[1]][year, name]
        annual_comparison.append([year, name, r['observed'], r['predicted'], b['predicted'],
                                  r['signed_error'], b['signed_error'], r['percent_error'], b['percent_error'], weight(year)])
    metric_header = ['arm', 'period', 'indicator', 'n', 'RMSE', 'MAE', 'NRMSE', 'NMAE', 'MAPE_percent',
                     'WRMSE_fit', 'WMAE_fit', 'WRMSE_temporal_common', 'WMAE_temporal_common',
                     'WNRMSE_temporal_common', 'WNMAE_temporal_common', 'max_absolute_percent_error']
    write_csv(output/'metrics_by_indicator_period.csv', metric_header, metrics)
    write_csv(output/'objective_cross_evaluation.csv', ['candidate', 'evaluation_weights', 'J_bal', 'J_raw_descriptive'], crossed)
    write_csv(output/'objective_period_contributions.csv', ['arm', 'period', 'indicator', 'n', 'J_bal_contribution', 'J_raw_contribution', 'partition'], periods)
    write_csv(output/'annual_comparison.csv', ['year', 'indicator', 'observed', 'M1B_predicted', 'M3_predicted',
              'M1B_signed_error', 'M3_signed_error', 'M1B_percent_error', 'M3_percent_error', 'scientific_weight'], annual_comparison)
    trend_header = ['arm', 'indicator', 'transition', 'group', 'observed_change_cases', 'predicted_change_cases',
                    'change_error_cases', 'normalized_change_error', 'observed_growth_percent', 'predicted_growth_percent',
                    'growth_error_percentage_points', 'observed_sign', 'predicted_direction', 'direction_agrees',
                    'numerical_direction_resolution_cases', 'beta_boundary']
    write_csv(output/'interannual_changes.csv', trend_header, trends)
    direction_rows = []
    for a in ARMS:
        for name in INDICATORS:
            rows = [r for r in trends if r[0] == a and r[1] == name]
            direction_rows.append([a, name, sum(r[13] is True for r in rows), len(rows), sum(r[13] is None for r in rows)])
    write_csv(output/'direction_agreement.csv', ['arm', 'indicator', 'concordant', 'adjacent_pairs', 'indeterminate'], direction_rows)
    transmission = []
    for a in ARMS:
        t = selected[a]['theta']
        for year in range(2016, 2024):
            f = 1. if year < 2019 else t['a2']
            transmission.append([a, year, t['beta_f1']*f, t['beta_m1']*f, f])
    write_csv(output/'transmission_by_year.csv', ['arm', 'year', 'beta_f', 'beta_m', 'factor'], transmission)

    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.ticker import MaxNLocator
    plt.rcParams.update({'font.size': 9, 'axes.spines.top': False, 'axes.spines.right': False})
    figures = output/'figures'
    figures.mkdir(exist_ok=False)
    colors = {ARMS[0]: '#777777', ARMS[1]: '#1967b3'}
    labels = {ARMS[0]: 'M1-B · referencia archivada', ARMS[1]: 'M3 · progresiones por periodo'}

    def bands(ax):
        ax.axvspan(2016, 2020, color='#82b0d2', alpha=.10)
        ax.axvspan(2020, 2022, color='#999999', alpha=.10)
        ax.axvspan(2022, 2024, color='#e7b865', alpha=.14)
        ax.axvline(2019, color='#76509b', linestyle=':', lw=1.2, label='Cambio de beta: 2019')
        ax.axvline(2020, color='#888888', linestyle=':', lw=.8)
        ax.axvline(2022, color='#a87516', linestyle=':', lw=.8)

    def save(fig, name):
        fig.savefig(figures/(name+'.png'), dpi=170, bbox_inches='tight')
        fig.savefig(figures/(name+'.pdf'), bbox_inches='tight')
        plt.close(fig)

    fig, axes = plt.subplots(2, 2, figsize=(12, 8), layout='constrained')
    for ax, name, label in zip(axes.flat, INDICATORS, LABELS):
        years = np.arange(2016, 2024)
        for a in ARMS:
            ax.plot(years, [float(lookup[a][y, name]['predicted']) for y in years], 'o-', color=colors[a], label=labels[a])
        observed = [y for y in years if lookup[ARMS[0]][y, name]['observed']]
        ax.scatter(observed, [float(lookup[ARMS[0]][y, name]['observed']) for y in observed], color='#111111', marker='s', label='SICAM observado', zorder=5)
        bands(ax)
        ax.set(title=label, xlabel='Año', ylabel='Casos nuevos anuales', xticks=years, xlim=(2015.8, 2023.5))
        ax.tick_params(axis='x', rotation=35)
        ax.grid(alpha=.2)
    handles, legend = axes.flat[0].get_legend_handles_labels()
    fig.legend(handles, legend, loc='outside lower center', ncols=4)
    fig.suptitle('M1-B frente a M3 · ajuste descriptivo 2016–2023 · pesos 1.0 / 0.3 / 1.5')
    save(fig, 'annual_incidence_M1B_M3_SICAM')

    fig, axes = plt.subplots(2, 2, figsize=(12, 8), layout='constrained')
    for ax, name, label in zip(axes.flat, INDICATORS, LABELS):
        for a in ARMS:
            rows = [r for r in trends if r[0] == a and r[1] == name]
            ax.plot([int(r[2][-4:]) for r in rows], [r[5] for r in rows], 'o-', color=colors[a], label=labels[a])
        rows = [r for r in trends if r[0] == ARMS[0] and r[1] == name]
        ax.plot([int(r[2][-4:]) for r in rows], [r[4] for r in rows], 's--', color='#111111', label='Cambio SICAM')
        ax.axhline(0, color='#777777', lw=.8)
        bands(ax)
        ax.set(title=label, xlabel='Año final del par consecutivo', ylabel='Cambio de casos frente al año previo', xlim=(2016.8, 2023.3))
        ax.grid(alpha=.2)
    handles, legend = axes.flat[0].get_legend_handles_labels()
    fig.legend(handles, legend, loc='outside lower center', ncols=4)
    fig.suptitle('Cambios interanuales · diagnósticos de forma, sin penalización adicional')
    save(fig, 'interannual_changes_M1B_M3_SICAM')

    curves = {a: read_csv(output/a/'annual_accumulation_curves.csv') for a in ARMS}
    for name, label in zip(INDICATORS, LABELS):
        fig, axes = plt.subplots(2, 4, figsize=(17, 8), layout='constrained')
        for ax, year in zip(axes.flat, range(2016, 2024)):
            finals = {}
            for a in ARMS:
                rows = [r for r in curves[a] if int(r['year']) == year]
                values = [float(r[name]) for r in rows]
                ax.plot([float(r['month']) for r in rows], values, color=colors[a], label=labels[a])
                ax.scatter([12], [values[-1]], color=colors[a], zorder=4, s=20)
                finals[a] = values[-1]
            rec = lookup[ARMS[0]][year, name]
            if rec['observed']:
                observed = float(rec['observed'])
                ax.axhline(observed, color='#222222', linestyle='--', label='SICAM: total anual observado')
                text = (f'SICAM: {observed:,.0f}\nM1-B: {finals[ARMS[0]]:,.0f} ({100*(finals[ARMS[0]]/observed-1):+.1f}%)'
                        f'\nM3: {finals[ARMS[1]]:,.0f} ({100*(finals[ARMS[1]]/observed-1):+.1f}%)')
            else:
                text = f'Sin observación SICAM\nM1-B: {finals[ARMS[0]]:,.0f}\nM3: {finals[ARMS[1]]:,.0f}'
            ax.text(.035, .96, text, transform=ax.transAxes, va='top', fontsize=8,
                    bbox={'facecolor': 'white', 'alpha': .85, 'edgecolor': 'none'})
            ax.set(title=f'{year} · peso={weight(year):g}', xlabel='Meses desde inicio del año', ylabel='Casos nuevos acumulados',
                   xlim=(0, 12), ylim=(0, None), xticks=[0, 3, 6, 9, 12])
            ax.yaxis.set_major_locator(MaxNLocator(4))
            ax.grid(alpha=.2)
        handles, legend = axes.flat[-1].get_legend_handles_labels()
        fig.legend(handles, legend, loc='outside lower center', ncols=3)
        fig.suptitle(f'{label} · acumuladores reinician cada año · SICAM solo aporta total anual')
        save(fig, f'{name}_annual_accumulation_M1B_M3')

    stocks = {a: read_csv(output/a/'trajectories.csv') for a in ARMS}
    fig, axes = plt.subplots(2, 4, figsize=(17, 8), layout='constrained')
    for ax, name in zip(axes.flat, STATES):
        for a in ARMS:
            ax.plot([float(r['year']) for r in stocks[a]], [float(r[name]) for r in stocks[a]], color=colors[a], label=labels[a])
        bands(ax)
        ax.set(title=name, xlabel='Año', ylabel='Fracción poblacional', xlim=(2016, 2024))
        ax.ticklabel_format(axis='y', style='sci', scilimits=(-3, 3))
        ax.grid(alpha=.2)
    handles, legend = axes.flat[0].get_legend_handles_labels()
    fig.legend(handles, legend, loc='outside lower center', ncols=3)
    fig.suptitle('Ocho estados continuos · única CI en 2016 · hasta cierre de 2023')
    save(fig, 'eight_compartments_M1B_M3')

    fig, axes = plt.subplots(1, 2, figsize=(12, 4.5), layout='constrained')
    for ax, direction in zip(axes, ('f', 'm')):
        for a in ARMS:
            t = selected[a]['theta']
            first = t[f'beta_{direction}1']
            ax.step([2016, 2019, 2024], [first, first*t['a2'], first*t['a2']], where='post', color=colors[a], label=labels[a])
        bands(ax)
        ax.set(title=f'beta_{direction}', xlabel='Año', ylabel='Coeficiente (año⁻¹)', xlim=(2016, 2024), ylim=(0, None))
        ax.grid(alpha=.2)
    handles, legend = axes[0].get_legend_handles_labels()
    fig.legend(handles, legend, loc='outside lower center', ncols=3)
    fig.suptitle('M1 · mismo factor en ambas betas desde 2019 · sin nuevos bloques')
    save(fig, 'transmission_coefficients_M1B_M3')

    external = {int(r['year']): float(r['df']) for r in read_csv(output/'external_input_nodes.csv')}
    progression_rows, risk_rows = [], []
    for a in ARMS:
        t = selected[a]['theta']
        c = read_json(output/a/'configuration.json')['conditioning']
        for period, year in (('2016-2018', 2016), ('2019-2023', 2019)):
            factor = 1. if year == 2016 else t.get('b2',1.)
            rates = np.array([t['PL'],t['PH'],t['PrC']])*factor
            hazards = rates + np.array([c['gamma_f'],c['r_I'],c['r_L']])+external[year]
            probabilities = rates/hazards*(-np.expm1(-hazards))
            progression_rows.append([a,period,year,*map(float,rates),factor])
            for i,state in enumerate(('If','L','H')):
                risk_rows.append([a,period,year,state,float(1/hazards[i]),float(probabilities[i]*100)])
    write_csv(output/'progression_by_period.csv',['model','period','reference_year','PL','PH','PrC','factor'],progression_rows)
    write_csv(output/'competitive_progression_risks.csv',['model','period','reference_year','state','sojourn_years','first_exit_progression_1y_percent'],risk_rows)
    fig,axes=plt.subplots(1,3,figsize=(15,4.5),layout='constrained')
    for ax,name in zip(axes,('PL','PH','PrC')):
        for a in ARMS:
            t=selected[a]['theta']
            b=t.get('b2',1.)
            ax.step([2016,2019,2024],[t[name],t[name]*b,t[name]*b],where='post',color=colors[a],label=labels[a])
        bands(ax)
        ax.set(title=name,xlabel='Año',ylabel='Tasa (año⁻¹)',xlim=(2016,2024),ylim=(0,None))
        ax.grid(alpha=.2)
    handles,legend=axes[0].get_legend_handles_labels()
    fig.legend(handles,legend,loc='outside lower center',ncols=3)
    fig.suptitle(f"Progresiones · factor compartido M3 b2={selected['M3']['theta']['b2']:.6g} desde 2019")
    save(fig,'progression_rates_M1B_M3')

    def f(x):
        return f'{float(x):.7g}'

    def link(path):
        return os.path.relpath(path, report_path.parent).replace('\\', '/')

    rel = link(output)
    primary_rows = [[a, selected[a]['label'], selected[a]['converged'], f(selected[a]['J_bal']),
                     f(selected[a]['J_raw']), f(selected[a]['J_uniform']), f(selected[a]['theta']['a2'])] for a in ARMS]
    parameters = [[name, f(selected[ARMS[0]]['theta'].get(name,1.)) + (' (fijo)' if name == 'b2' else ''), f(selected[ARMS[1]]['theta'][name])] for name in selected[ARMS[1]]['theta']]
    metric_table = [[r[0], r[2], *[f(v) for v in r[4:9]]] for r in metrics if r[1] == '2016-2023']
    period_table = [[r[0], r[1], r[2], r[3], f(r[4]), f(r[6]), f(r[8])] for r in metrics if r[1] != '2016-2023']
    start_table = [[a, r['label'], r['success'], f(r['J_bal']) if r['J_bal'] is not None else 'sin candidato', r['actual_simulations'], r['status']] for a in ARMS for r in starts[a]]
    scientific_table = [[a, f(science[a]['beta_f2']), f(science[a]['beta_m2']), f(science[a]['Im_range'][1]),
                         f(science[a]['Vf_range'][1]), f(science[a]['lambda_f_range'][1]), f(science[a]['lambda_m_range'][1])] for a in ARMS]
    risk_table = [[a, state, f(science[a]['sojourn_times_years'][state]), f(100*science[a]['first_exit_progression_1y'][state])] for a in ARMS for state in ('If', 'L', 'H')]
    ident_table = []
    for a in ARMS:
        ident = read_json(output/a/'identifiability.json')
        if ident['status'] == 'completed':
            for evaluate in ('A_uniform', 'B_temporal'):
                item = ident[evaluate]
                cos = item['column_cosines']
                ident_table.append([a, evaluate, item['rank_machine'], f(item['condition']), f(cos[3][4]), f(cos[3][5]), f(cos[4][5])])
        else:
            ident_table.append([a, ident['status'], '-', '-', '-', '-', '-'])
    last = [[r[0], r[1], f(r[8]), f(r[9]), r[12]] for r in trends if r[2] == '2022-2023']
    budget_table = []
    for a in ARMS:
        b = read_json(output/a/'computational_budget.json')
        d = read_json(output/a/'diagnostic_budget.json')
        budget_table.append([a, f"{b['actual_simulations']} / {b['declared']['max_simulations']}", f"{b['elapsed_seconds']:.3f} / {b['declared']['max_seconds']:g}", d['actual_simulations'], f(d['elapsed_seconds']), sum(r['success'] for r in starts[a])])
    improvement = 100*(1-selected['M3']['J_bal']/selected['M1_B_reference']['J_bal'])
    b_ident = read_json(output/'M3/identifiability.json')
    pair_rows=[]
    if b_ident['status']=='completed':
        for evaluate in ('A_uniform','B_temporal'):
            cos=b_ident[evaluate]['column_cosines']
            for i,j in ((3,4),(5,9),(0,6),(1,7),(2,8),(6,9),(7,9),(8,9)):
                pair_rows.append([evaluate,b_ident['parameter_names'][i],b_ident['parameter_names'][j],f(cos[i][j])])
    figure_specs = [
        ('annual_incidence_M1B_M3_SICAM.png','Incidencias anuales de los dos modelos frente a SICAM.'),
        ('interannual_changes_M1B_M3_SICAM.png','Cambios en casos entre años consecutivos.'),
        ('HPV_f_annual_accumulation_M1B_M3.png','HPV femenino: acumulación intranual en ocho paneles.'),
        ('LSIL_annual_accumulation_M1B_M3.png','LSIL: acumulación intranual en ocho paneles.'),
        ('HSIL_annual_accumulation_M1B_M3.png','HSIL: acumulación intranual en ocho paneles.'),
        ('CC_annual_accumulation_M1B_M3.png','CC: acumulación anual; 2016 sin observación SICAM.'),
        ('eight_compartments_M1B_M3.png','Los ocho estados continuos de 2016 a cierre de 2023.'),
        ('transmission_coefficients_M1B_M3.png','beta_f y beta_m por periodo y modelo.'),
        ('progression_rates_M1B_M3.png','PL, PH y PrC antes y después del cambio de 2019.')]
    write_csv(output/'figure_index.csv',['PNG','Windows_full_path','description'],
              [[name,str((figures/name).resolve()),description] for name,description in figure_specs])
    text = f'''# Tr4 — Resultados de progresiones variables M3 frente a M1-B

Fecha: 9 de noviembre de 2026. [Ejecución M3 nueva]({rel}/). **Ajuste descriptivo de las 31 observaciones femeninas 2016–2023; no existe validación temporal independiente.** Se ejecutó exclusivamente M3. M1-B se conserva como referencia archivada, sin reajuste; no se ejecutó M4 ni otra calibración posterior.

## Resultado numérico y alcance

M1-B tiene J_bal={selected['M1_B_reference']['J_bal']:.10g}; M3 obtuvo J_bal={selected['M3']['J_bal']:.10g}: reducción descriptiva de **{improvement:.3f}% bajo la misma función**. M3 incorpora b2={selected['M3']['theta']['b2']:.8g}; convergencia conjunta del candidato: **{selected['M3']['converged']}**. La mejora de una familia con un parámetro adicional no demuestra un cambio biológico real ni aceptación epidemiológica. La selección archivada es numérica; la interpretación científica debe examinar las tasas y compensaciones de ambas fases.

{table(['Modelo','Candidato','Convergió conjunto','J_bal temporal','J_raw descriptivo','J_uniforme descriptivo','a2'],primary_rows)}

## Contrato, comparabilidad y selección

Se conservaron exactamente observaciones, máscara, escalas, condicionantes y nodos externos de M1-B. Las escalas son 17180.125, 27568.5, 4144.875 y 22098/7 casos; hay 8/8/8/7 observaciones. CC 2016 se predice sin incorporar una observación reconstruida; no se usa incidencia masculina sintética. Pesos científicos 1.0 para 2016–2019, .3 para 2020–2021 y 1.5 para 2022–2023; W_j=7.6/7.6/7.6/6.6.

J_bal=sum_j sum_y[w_y·((pred-obs)/s_j)^2]/W_j y los 31 residuos llevan raíz cuadrada de w_y/W_j. J_raw es exclusivamente descriptivo, sin selección posterior. Las mismas predicciones se evalúan también con pesos uniformes para hacer visible el compromiso; los objetivos históricos de 23 observaciones no se comparan directamente.

{table(['Modelo','Función descriptiva común','J_bal','J_raw'],[[r[0],r[1],f(r[2]),f(r[3])] for r in crossed])}

M3 tiene diez coordenadas: If0,L0,H0,beta_f1,beta_m1,a2,PL1,PH1,PrC1,b2. Desde 2019 se aplican a2 a ambas betas y b2 a las tres progresiones, tanto en derivadas como en flujos. No se reinician los estados en 2019 ni 2022. Se mantuvieron las ocho ecuaciones originales, LSODA, demografía diferenciada, quinquenio_15_19, eficacia y calendarios, incluidos cierres demográficos de 2021 y 2023. Im0=.05 y los demás condicionantes permanecen fijos como referencias inciertas.

Los seis vectores iniciales son exactamente los del protocolo ponderado archivado, añadiendo b2=1. Se estimó conjuntamente todo 2016–2023 en bloques CI/tasas/conjunto con máximos 10/15/80 evaluaciones. La selección priorizó admisibilidad, precisión y convergencia conjunta, después menor J_bal; si nadie convergía, el mejor admisible quedaría provisional. No se inventaron cotas clínicas ni penalizaciones después del resultado. Fuente, contrato y solución se congelaron; `reference_manifest.json` verifica que las copias M1-B coinciden con los originales.

## Estimaciones y progresiones

{table(['Parámetro','M1-B','M3'],parameters)}

{table(['Modelo','Periodo','Nodo de referencia','PL','PH','PrC','Factor de progresión'],[[r[0],r[1],r[2],*[f(v) for v in r[3:]]] for r in progression_rows])}

Las betas/tasas tienen unidades año⁻¹; a2 y b2 son adimensionales. b2=1 en M1 es una restricción, no una estimación adicional. Las CI bibliográficas preliminares no entraron como observaciones ni se fijaron. Se guardan las CI completas y los cierres de ambos balances poblacionales.

{table(['Modelo','Periodo','Nodo','Estado','Tiempo hasta primera salida, años','Primera progresión en 1 año, %'],[[r[0],r[1],r[2],r[3],f(r[4]),f(r[5])] for r in risk_rows])}

Estos cálculos mantienen localmente el egreso del nodo indicado y suman riesgos competidores: PL+gamma_f+df, PH+r_I+df y PrC+r_L+df. No son riesgos vitales, tiempos totales hasta CC ni probabilidades exactas de un año que atraviese un cambio de parámetros. Multiplicar una tasa por b2 no multiplica linealmente su probabilidad de progresión.

{table(['Modelo','beta_f2','beta_m2','Im máximo','Vf máximo','lambda_f máxima','lambda_m máxima'],scientific_table)}

Se deben interpretar los stocks y la transmisión junto a las progresiones. If0 próximo a cero puede compensarse con entrada por infección/regresión y PL alta. Una beta poblacional no es una probabilidad por pareja. No se fijó beta_m a HITCH ni se utilizó su magnitud como único filtro. El reservorio masculino y el Vf agregado elevado siguen sin validación externa. [Contexto científico y fuentes revisadas](tr4_time_varying_progression_protocol.md).

## Errores por indicador y periodo

{table(['Modelo','Indicador','RMSE casos','MAE casos','NRMSE','NMAE','MAPE %'],metric_table)}

{table(['Modelo','Periodo','Indicador','n','RMSE casos','NRMSE','MAPE %'],period_table)}

`metrics_by_indicator_period.csv` conserva errores ponderados y no ponderados. Se muestran dos particiones temporales diferentes: periodos de ponderación 2016–2019/2020–2021/2022–2023 y periodos de parámetros 2016–2018/2019–2023. No se suman entre sí periodos superpuestos. `objective_period_contributions.csv` identifica la partición; cada partición por separado recupera el mismo J de cada candidato. No se ocultan los errores pandémicos.

![Incidencias]({rel}/figures/annual_incidence_M1B_M3_SICAM.png)

## Forma y cambios interanuales

{table(['Modelo','Indicador','Pares concordantes','Pares disponibles','Indeterminados numéricos'],direction_rows)}

{table(['Modelo','Indicador','Cambio SICAM 2022→2023 %','Cambio simulado %','Dirección simulada'],last)}

Los 27 pares por candidato excluyen el cambio CC 2016→2017 por falta de observación inicial. Los CSV muestran cambios en casos, errores normalizados, crecimientos y diferencias en puntos porcentuales. La resolución numérica del signo se deriva de la diferencia medida entre tolerancias; no es un umbral clínico. Los cambios no se añadieron como residuos. Todos estos años participaron en el ajuste.

![Cambios]({rel}/figures/interannual_changes_M1B_M3_SICAM.png)

## Identificabilidad y compensaciones

{table(['Candidato','Pesos del Jacobiano','Rango numérico','Condición escalada','Coseno beta_f/beta_m','Coseno beta_f/a2','Coseno beta_m/a2'],ident_table)}

{table(['Pesos del Jacobiano M3','Parámetro','Parámetro','Coseno local'],pair_rows)}

El Jacobiano físico M3 tiene 31 filas y diez columnas. Se usaron once trayectorias (centro y diez perturbaciones) dentro de la reserva de comprobación, sin perfiles, MCMC, reajustes auxiliares o sensibilidad amplia. Se evalúan las mismas perturbaciones con pesos temporales y uniformes. Los pasos y escalas están explícitos en el archivo. El Jacobiano archivado M1 tiene nueve columnas y se refiere a otro punto: no se comparan condiciones como si fueran una prueba estadística de familia.

Rango completo, seis inicios próximos o convergencia no demuestran identificación estructural ni precisión. Deben examinarse a2–b2, CI–progresiones y la transmisión direccional no observada en hombres. Un cambio de progresión también redistribuye If/L/H y afecta la fuerza masculina; no es una corrección de detección. La definición original de eventos SICAM y especificidad HPV16 siguen pendientes, manteniendo el supuesto autorizado y los conteos intactos.

## Convergencia y precisión

{table(['Modelo','Integraciones búsqueda / límite','Segundos / límite','Integraciones de comprobación','Segundos comprobación','Inicios conjuntos convergidos /6'],budget_table)}

{table(['Modelo','Inicio','Convergió conjunto','J_bal','Integraciones','Estado solver'],start_table)}

M1-B es referencia histórica (presupuesto 6000/1200 s); no se recalibró. M3 recibió 1100 integraciones por inicio, 6600 y 1320 s globales, con 10/15/80 evaluaciones por bloque, como se autorizó para su dimensión. Se distinguen mensajes ftol/xtol/gtol de límite de evaluaciones, tiempo o integraciones; ftol por sí solo no exige gtol ni prueba óptimo global. Se guardan cada motivo, optimalidad, fronteras y todos los finales.

La búsqueda usó LSODA rtol=1e-9, atol=1e-12; reevaluación estricta 1e-11/1e-14 y cuadratura independiente. Se exigió diferencia de casos/s_j≤1e-5 y de integral normalizada≤1e-8. La reserva de 120 trayectorias/60 s del protocolo se compartió entre precisión y diagnóstico local. Los 32 finales de acumuladores por modelo se verifican contra los CSV anuales. La equivalencia M3–M1 con b2=1 se prueba con las mismas entradas a dos tolerancias, incluyendo el candidato M1-B archivado.

## Acumulación anual, estados y parámetros

Cada acumulador comienza en cero cada enero; los ocho estados continúan. Los puntos intranuales proceden de los flujos originales integrados y multiplicados por Pob_F del año. La línea SICAM es el total anual observado, sin trayectoria mensual inventada. CC 2016 muestra únicamente las curvas simuladas.

{chr(10).join(f'![{label}]({rel}/figures/{name}_annual_accumulation_M1B_M3.png)' for name,label in zip(INDICATORS,LABELS))}

![Estados]({rel}/figures/eight_compartments_M1B_M3.png)

![Betas]({rel}/figures/transmission_coefficients_M1B_M3.png)

![Progresiones]({rel}/figures/progression_rates_M1B_M3.png)

## Dónde están las figuras y cómo abrirlas

Ruta completa de Windows:

```text
{str(figures.resolve())}
```

{table(['Archivo PNG','Qué representa'],figure_specs)}

También se guardó cada figura en PDF. En Visual Studio Code, abra esta carpeta del proyecto y navegue en el Explorador a la ruta indicada; haga clic en un PNG para abrir el visor de imágenes. También puede pulsar **Ctrl+P**, pegar la ruta completa de un PNG y pulsar Enter. Para ver todas las imágenes incrustadas, abra `docs/tr4_time_varying_progression_results.md` y pulse **Ctrl+Shift+V**. El nodo 2024 de estados/parámetros representa el cierre de 2023, no una observación ni una proyección adicional.

## Límites y cierre del experimento

Se conservan como candidatas numéricas las soluciones verificadas, sin declararlas epidemiológicamente aceptadas por menor J. Un b2 libre añade flexibilidad y puede absorber heterogeneidad o discrepancias de registro, pero mueve personas en las ecuaciones: no identifica un proceso de detección. El escalón es de 2019 y no un mecanismo pandémico de 2020–2021. No se modificaron vacunación, eficacia, CI condicionadas, datos, ecuaciones o resultados anteriores. La evaluación científica final debe considerar las tasas por periodo, tiempos competitivos, stocks e identificabilidad, además de las trayectorias.

La entrega se detiene al comparar M3 con M1-B. No se ejecutó M4 ni se realizaron calibraciones adicionales.
'''
    with report_path.open('x', encoding='utf-8') as h:
        h.write(text)
    with (output/'results_report.md').open('x', encoding='utf-8') as h:
        h.write(text)

# Preserve original qualified names for public APIs and historical pickle lookup.
read_json.__module__ = 'hpv.models.tr4.time_varying_progression_report'
read_csv.__module__ = 'hpv.models.tr4.time_varying_progression_report'
write_csv.__module__ = 'hpv.models.tr4.time_varying_progression_report'
table.__module__ = 'hpv.models.tr4.time_varying_progression_report'
weight.__module__ = 'hpv.models.tr4.time_varying_progression_report'
write_report.__module__ = 'hpv.models.tr4.time_varying_progression_report'
