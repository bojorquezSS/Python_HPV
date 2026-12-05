"""Descriptive A/B report from frozen artifacts only: no integration or fitting."""
from pathlib import Path
import csv
import json
import os

import numpy as np

ARMS = ('A_uniform', 'B_temporal')
INDICATORS = ('HPV_f', 'LSIL', 'HSIL', 'CC')
LABELS = ('HPV femenino', 'LSIL', 'HSIL', 'CC')
STATES = ('Sf', 'Vf', 'If', 'L', 'H', 'Cf', 'Sm', 'Im')
PERIODS = (('2016-2023', range(2016, 2024)), ('2016-2019', range(2016, 2020)),
           ('2020-2021', range(2020, 2022)), ('2022-2023', range(2022, 2024)))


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
                fit_w = np.ones(len(rows)) if a == ARMS[0] else wt
                rmse, mae = np.sqrt(np.mean(e*e)), np.mean(np.abs(e))
                metrics.append([a, period, name, len(rows), float(rmse), float(mae), float(rmse/scales[name]),
                                float(mae/scales[name]), float(np.mean(np.abs(e/o))*100),
                                float(np.sqrt(sum(fit_w*e*e)/sum(fit_w))), float(sum(fit_w*np.abs(e))/sum(fit_w)),
                                float(np.sqrt(sum(wt*e*e)/sum(wt))), float(sum(wt*np.abs(e))/sum(wt)),
                                float(np.sqrt(sum(wt*e*e)/sum(wt))/scales[name]),
                                float(sum(wt*np.abs(e))/sum(wt)/scales[name]), float(np.max(np.abs(e/o))*100)])
        for evaluation in ARMS:
            j_bal, j_raw = 0., 0.
            for name in INDICATORS:
                rows = [r for r in data[a] if r['indicator'] == name and r['observed']]
                w = np.array([1. if evaluation == ARMS[0] else weight(int(r['year'])) for r in rows])
                e = np.array([float(r['signed_error'])/scales[name] for r in rows])
                j_bal += float(sum(w*e*e)/sum(w))
                j_raw += float(sum(w*e*e)/n[name])
            crossed.append([a, evaluation, j_bal, j_raw])
        parts = read_csv(output/a/'objective_contributions.csv')
        for period, years in PERIODS[1:]:
            for name in INDICATORS:
                sub = [r for r in parts if int(r['year']) in years and r['indicator'] == name]
                periods.append([a, period, name, len(sub), sum(float(r['J_bal_contribution']) for r in sub),
                                sum(float(r['J_raw_contribution']) for r in sub)])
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
    write_csv(output/'objective_period_contributions.csv', ['arm', 'period', 'indicator', 'n', 'J_bal_contribution', 'J_raw_contribution'], periods)
    write_csv(output/'annual_comparison.csv', ['year', 'indicator', 'observed', 'A_predicted', 'B_predicted',
              'A_signed_error', 'B_signed_error', 'A_percent_error', 'B_percent_error', 'B_scientific_weight'], annual_comparison)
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
    colors = {ARMS[0]: '#1967b3', ARMS[1]: '#c44b32'}
    labels = {ARMS[0]: 'A · uniforme', ARMS[1]: 'B · temporal'}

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
    fig.suptitle('Ajuste descriptivo 2016–2023 · pesos B: 1.0 / 0.3 / 1.5 · todos los años utilizados')
    save(fig, 'annual_incidence_A_B_SICAM')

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
    save(fig, 'interannual_changes_A_B_SICAM')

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
                text = (f'SICAM: {observed:,.0f}\nA: {finals[ARMS[0]]:,.0f} ({100*(finals[ARMS[0]]/observed-1):+.1f}%)'
                        f'\nB: {finals[ARMS[1]]:,.0f} ({100*(finals[ARMS[1]]/observed-1):+.1f}%)')
            else:
                text = f'Sin observación SICAM\nA: {finals[ARMS[0]]:,.0f}\nB: {finals[ARMS[1]]:,.0f}'
            ax.text(.035, .96, text, transform=ax.transAxes, va='top', fontsize=8,
                    bbox={'facecolor': 'white', 'alpha': .85, 'edgecolor': 'none'})
            ax.set(title=f'{year} · peso B={weight(year):g}', xlabel='Meses desde inicio del año', ylabel='Casos nuevos acumulados',
                   xlim=(0, 12), ylim=(0, None), xticks=[0, 3, 6, 9, 12])
            ax.yaxis.set_major_locator(MaxNLocator(4))
            ax.grid(alpha=.2)
        handles, legend = axes.flat[-1].get_legend_handles_labels()
        fig.legend(handles, legend, loc='outside lower center', ncols=3)
        fig.suptitle(f'{label} · acumuladores reinician cada año · SICAM solo aporta total anual')
        save(fig, f'{name}_annual_accumulation_A_B')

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
    save(fig, 'eight_compartments_A_B')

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
    save(fig, 'transmission_coefficients_A_B')

    def f(x):
        return f'{float(x):.7g}'

    def link(path):
        return os.path.relpath(path, report_path.parent).replace('\\', '/')

    rel = link(output)
    primary_rows = [[a, selected[a]['label'], selected[a]['converged'], f(selected[a]['J_bal']),
                     f(selected[a]['J_raw']), f(selected[a]['J_uniform']), f(selected[a]['theta']['a2'])] for a in ARMS]
    parameters = [[name, *[f(selected[a]['theta'][name]) for a in ARMS]] for name in selected[ARMS[0]]['theta']]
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
            for evaluate in ARMS:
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
        budget_table.append([a, b['actual_simulations'], f(b['elapsed_seconds']), d['actual_simulations'], f(d['elapsed_seconds']), sum(r['success'] for r in starts[a])])
    text = f'''# Tr4 — Calibración descriptiva A/B con ponderación temporal

Fecha: 9 de noviembre de 2026. [Ejecución nueva]({rel}/). **Todos los años 2016–2023 forman parte de ambas calibraciones. No existe validación independiente ni un conjunto reservado en este experimento.** Se ejecutó exclusivamente M1, con nueve parámetros y cambio compartido en 2019; las ocho ecuaciones, SICAM, vacunación, demografía y resultados históricos se conservaron.

## Diseño y selección

A utiliza pesos uniformes y B los pesos científicos 1.0 (2016–2019), 0.3 (2020–2021), 1.5 (2022–2023). Ambas búsquedas emplean las mismas 31 celdas, medias completas como escalas, condicionantes, seis semillas físicas, calendarios y tolerancias. CC 2016 no se reconstruye ni se incorpora como observación; no se utiliza incidencia masculina sintética. Im0=.05 sigue condicionado.

El objetivo principal es **J_bal=sum_j sum_y[w_y·((pred-obs)/s_j)^2]/sum_y w_y**, con residuos multiplicados por raíz cuadrada de w_y/W_j. J_raw utiliza n_j en lugar de W_j y es exclusivamente descriptivo. La selección nunca utilizó J_raw. Con A, J_bal=J_raw. Los pesos son prioridades exploratorias, sin interpretación como varianzas o detección medida.

Se preservaron los cierres demográficos de 2021 y 2023 y la vacunación quinquenio_15_19. Las dos vistas técnicas de entradas se concatenan sin reiniciar estados y sin reservar observaciones: cada evaluación física comprende los ocho años. CI solo en 2016; PL/PH/PrC constantes y estimables; beta_f2=a2·beta_f1 y beta_m2=a2·beta_m1 desde 2019 hasta cierre de 2023.

La regla predeclarada exige admisibilidad y precisión, prefiere convergencia conjunta y después menor J_bal; si nadie converge, el mejor candidato solo es provisional. **Una selección numérica no equivale a aceptación epidemiológica.** No se inventaron límites o penalizaciones después de observar resultados. `common_configuration.json`, `design_freeze_manifest.json` y los manifiestos por brazo guardan contrato, selección y huellas.

{table(['Brazo', 'Candidato', 'Convergió conjunto', 'J_bal propio', 'J_raw descriptivo', 'J uniforme común', 'a2'], primary_rows)}

## Comparación con funciones comunes

{table(['Candidato', 'Pesos de evaluación', 'J_bal', 'J_raw descriptivo'], [[r[0], r[1], f(r[2]), f(r[3])] for r in crossed])}

Los J propios de A y B corresponden a funciones diferentes y no se comparan directamente como prueba de superioridad. Esta matriz y las métricas comunes permiten examinar el compromiso. Los J históricos de M0/M1 se calcularon con 23 observaciones y otras escalas; no se comparan directamente con los nuevos. Las ocho observaciones antes reservadas ahora participan explícitamente en ambos ajustes descriptivos.

## Ajuste global y por periodo

{table(['Brazo', 'Indicador', 'RMSE casos', 'MAE casos', 'NRMSE', 'NMAE', 'MAPE (%)'], metric_table)}

{table(['Brazo', 'Periodo', 'Indicador', 'n', 'RMSE casos', 'NRMSE', 'MAPE (%)'], period_table)}

`metrics_by_indicator_period.csv` incluye además errores ponderados bajo los pesos propios y bajo pesos temporales comunes, con sus normalizaciones. Los errores relativos anuales y sus signos están en `annual_comparison.csv`; las contribuciones por periodo suman el J de cada brazo. 2020–2021 permanece visible en tablas, curvas y métricas no ponderadas.

![Incidencias anuales]({rel}/figures/annual_incidence_A_B_SICAM.png)

## Cambios de dirección y magnitud

{table(['Brazo', 'Indicador', 'Pares concordantes', 'Pares disponibles', 'Indeterminados numéricos'], direction_rows)}

{table(['Brazo', 'Indicador', 'Cambio SICAM 2022→2023 (%)', 'Cambio simulado (%)', 'Dirección simulada'], last)}

Se evaluaron 27 pares por candidato: siete por HPV/LSIL/HSIL y seis por CC. `interannual_changes.csv` informa cambios en casos, errores de cambio normalizados, crecimientos y errores en puntos porcentuales. Los pares 2019→2020 y 2021→2022 tienen etiqueta de frontera de ponderación; 2018→2019 se identifica por el cambio de beta. Los cambios son diagnósticos de forma y no residuos adicionales. La resolución numérica del signo proviene del doble de la discrepancia máxima medida entre tolerancias del candidato, no de un umbral clínico.

![Cambios interanuales]({rel}/figures/interannual_changes_A_B_SICAM.png)

## Parámetros, CI y plausibilidad

{table(['Parámetro', 'A uniforme', 'B temporal'], parameters)}

{table(['Brazo', 'beta_f2', 'beta_m2', 'Im máximo', 'Vf máximo', 'lambda_f máxima', 'lambda_m máxima'], scientific_table)}

{table(['Brazo', 'Estado', 'Tiempo hasta primera salida (años)', 'Primera progresión en 1 año (%)'], risk_table)}

Las probabilidades usan riesgos competitivos iniciales: PL+gamma_f+df, r_I+PH+df, r_L+PrC+df. No son tiempos totales hasta cáncer ni riesgos vitales. Las CI bibliográficas preliminares (.024, .0062832, .0007176) no se fijaron ni entraron como observaciones. Se guardan los balances y los estados condicionados. Los indicadores de frontera de `scientific_diagnostics.json` usan 1e-8 exclusivamente como señal numérica, sin considerarlo una cota clínica.

Se deben evaluar las CI, la rapidez de progresión, la asimetría entre betas, las fuerzas de infección y el reservorio masculino conjuntamente. Una beta poblacional no es una probabilidad por pareja; no se fija beta_m a HITCH para fabricar unicidad. Un valor de a2 no demuestra un cambio real de transmisión: puede compensar vacunación, CI o discrepancias del operador de observación. Vf elevado sigue siendo una consecuencia del esquema agregado conservado, sin confirmación de equivalencia con cobertura real. [Evaluación científica y contexto bibliográfico previos](tr4_time_varying_beta_results.md).

Se conserva el supuesto investigador de casos nuevos HPV16; siguen pendientes la definición operativa y la tipificación originales. Los flujos biológicos pueden diferir de primeras detecciones o diagnósticos, y los retornos entre estados permiten nuevos eventos. Reducir el peso de 2020–2021 no identifica ni corrige documentalmente ese problema. No se añadieron factores de detección o pérdida de inmunidad.

## Identificabilidad y compensaciones

{table(['Candidato', 'Pesos del Jacobiano', 'Rango numérico', 'Condición escalada', 'Coseno beta_f/beta_m', 'Coseno beta_f/a2', 'Coseno beta_m/a2'], ident_table)}

Se calculó un Jacobiano físico local por candidato con nueve perturbaciones y una trayectoria central, dentro del presupuesto adicional. Las mismas predicciones perturbadas permiten evaluar filas con pesos uniformes y temporales, sin nuevas optimizaciones. Pasos 0.001·max(|theta|,escala física), diferencias unilaterales y escalas explícitas en `identifiability.json`. Es una comprobación focalizada, sin MCMC, perfiles, reajuste de Im0 ni sensibilidad amplia.

La condición y cosenos dependen de punto, escala, pesos y aproximación. Rango completo o convergencia no demuestran identificación práctica/estructural ni precisión de a2. Se conserva el condicionamiento a Im0, recuperación/regresión y entradas externas; no se estimaron intervalos ni errores estándar a partir de la pérdida. Todos los finales permiten examinar si hay parámetros distintos con trayectorias parecidas sin declarar unicidad por repetición entre semillas.

## Convergencia, presupuesto y precisión

{table(['Brazo', 'Integraciones búsqueda /6000', 'Segundos /1200', 'Integraciones comprobación /120', 'Segundos /60', 'Inicios conjuntos convergidos /6'], budget_table)}

{table(['Brazo', 'Inicio', 'Convergió conjunto', 'J_bal', 'Integraciones', 'Estado solver'], start_table)}

Los bloques CI/tasas/conjunto tienen máximos 10/15/80 evaluaciones, 1000 integraciones por inicio y los mismos límites globales para A/B. nfev no incluye todas las integraciones de diferencias finitas; se informa el contador real. Estado cero o interrupción por tiempo/integraciones no se etiqueta como convergencia. Los registros `start_*.json` contienen mensajes, optimalidad y fronteras. Un criterio ftol/xtol del solver se distingue de una garantía de óptimo global.

La búsqueda usó LSODA 1e-9/1e-12. Todos los candidatos finales se reevaluaron hasta donde permitió el presupuesto a 1e-11/1e-14 con cuadratura independiente; se exigió cambio de casos/escala ≤1e-5 y discrepancia normalizada de integral ≤1e-8. Los registros de precisión y motivos de exclusión están guardados por brazo. Los parámetros seleccionados se congelaron antes de preparar la comparación, sin ajustes posteriores.

## Acumulados anuales y estados

Los 101 puntos por año proceden directamente de los cuatro acumuladores de los flujos originales, multiplicados por Pob_F del año. Cada acumulador reinicia en cero; los ocho estados continúan. Los 32 finales por brazo se verifican frente a su CSV anual; CC 2016 se simula sin observación.

{chr(10).join(f'![{label}]({rel}/figures/{name}_annual_accumulation_A_B.png)' for name, label in zip(INDICATORS, LABELS))}

Las líneas horizontales SICAM son exclusivamente totales anuales observados. No se inventó una trayectoria mensual SICAM ni se utilizaron observaciones para modificar los acumuladores. Todas las anualidades son parte del ajuste; las bandas indican pesos, no validación.

![Ocho estados]({rel}/figures/eight_compartments_A_B.png)

![Betas por periodo]({rel}/figures/transmission_coefficients_A_B.png)

## Archivos y límites de interpretación

El directorio común guarda observaciones, escalas, pesos científicos/efectivos, entradas, semillas y protocolo congelado; cada brazo guarda parámetros, CI, finales de todos los inicios, predicciones, estados, acumuladores, presupuestos, comprobaciones e identificabilidad. Las comparaciones son CSV y ocho figuras PNG/PDF. `focused_tests.txt` registra las pruebas de candidatos fijos con optimización bloqueada. La auditoría final documenta preservación, huellas, pesos, selección y precisión.

La ponderación modifica la prioridad de errores, no la estructura biológica ni el proceso de registro. Este experimento permite comparar dos ajustes descriptivos condicionados; no identifica causas de la pandemia, no prueba que 1/.3/1.5 sean pesos verdaderos y no proporciona validación independiente. La evaluación experta final de estos resultados debe distinguir una trayectoria más cercana de un candidato epidemiológicamente aceptado. La entrega termina aquí; no se ejecutó M2 ni otra modificación posterior.
'''
    with report_path.open('x', encoding='utf-8') as h:
        h.write(text)
    with (output/'results_report.md').open('x', encoding='utf-8') as h:
        h.write(text)

# Preserve original qualified names for public APIs and historical pickle lookup.
read_json.__module__ = 'hpv.models.tr4.temporal_weighted_report'
read_csv.__module__ = 'hpv.models.tr4.temporal_weighted_report'
write_csv.__module__ = 'hpv.models.tr4.temporal_weighted_report'
table.__module__ = 'hpv.models.tr4.temporal_weighted_report'
weight.__module__ = 'hpv.models.tr4.temporal_weighted_report'
write_report.__module__ = 'hpv.models.tr4.temporal_weighted_report'
