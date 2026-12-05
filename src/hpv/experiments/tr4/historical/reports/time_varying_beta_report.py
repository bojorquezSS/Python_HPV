"""Read-only numerical reporting of frozen M1 artifacts; never integrates or fits."""
from pathlib import Path
import csv
import hashlib
import json
import os

import numpy as np

INDICATORS = ('HPV_f', 'LSIL', 'HSIL', 'CC')
LABELS = ('HPV femenino', 'LSIL', 'HSIL', 'CC')
STATES = ('Sf', 'Vf', 'If', 'L', 'H', 'Cf', 'Sm', 'Im')


def read_json(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))


def read_csv(path):
    with Path(path).open(encoding='utf-8-sig', newline='') as h:
        return list(csv.DictReader(h))


def write_csv(path, header, rows):
    with Path(path).open('x', encoding='utf-8', newline='') as h:
        writer = csv.writer(h)
        writer.writerow(header)
        writer.writerows(rows)


def table(header, rows):
    return '\n'.join(['| '+' | '.join(header)+' |', '| '+' | '.join(['---']*len(header))+' |',
                      *['| '+' | '.join(map(str, row))+' |' for row in rows]])


def write_report(output, report_path):
    output, report_path = Path(output), Path(report_path)
    config = read_json(output/'configuration.json')
    baseline = Path(config['baseline'])
    selected = read_json(output/'selected_solution.json')
    old = read_json(baseline/'selected_solution.json')
    theta, old_theta = selected['theta'], old['theta']
    annual = read_csv(output/'annual_predictions_2016_2023.csv')
    annual0 = read_csv(baseline/'annual_predictions_2016_2023.csv')
    curves = read_csv(output/'annual_accumulation_curves.csv')
    stocks = read_csv(output/'trajectories.csv')
    stocks0 = read_csv(baseline/'trajectories.csv')
    science = read_json(output/'scientific_diagnostics.json')
    ident = read_json(output/'identifiability.json')
    starts = read_json(output/'multistart.json')
    numerical = read_json(output/'numerical_checks.json')
    budget = read_json(output/'computational_budget.json')
    scales = {r['indicator']: float(r['scale_cases']) for r in read_csv(output/'training_scales.csv')}
    counts = {r['indicator']: int(r['n']) for r in read_csv(output/'training_scales.csv')}
    lookup = {(int(r['year']), r['indicator']): r for r in annual}
    lookup0 = {(int(r['year']), r['indicator']): r for r in annual0}
    metrics_rows, block_rows, comparison = [], [], []
    # Period contributions retain the six-year denominators, hence sum to J.
    for model, data in (('M0', annual0), ('M1', annual)):
        for period, years in (('2016-2018', range(2016, 2019)), ('2019-2021', range(2019, 2022))):
            for indicator in INDICATORS:
                rows = [r for r in data if int(r['year']) in years and r['indicator'] == indicator and r['observed']]
                errors = np.array([float(r['predicted'])-float(r['observed']) for r in rows])
                block_rows.append([model, period, indicator, len(rows), float(sum((errors/scales[indicator])**2)/counts[indicator]),
                                   float(np.sqrt(np.mean(errors**2))), float(np.mean(np.abs(errors)))])
        for phase in ('training', 'validation'):
            m = read_json((baseline if model == 'M0' else output)/f'metrics_{phase}.json')
            for indicator in INDICATORS:
                v = m[indicator]
                metrics_rows.append([model, phase, indicator, v['n'], v['RMSE'], v['MAE'], v['NRMSE'], v['MAPE']*100])
    for r in annual:
        key = int(r['year']), r['indicator']
        previous = lookup0[key]
        comparison.append([*key, r['phase'], r['observed'], previous['predicted'], r['predicted'],
                           r['signed_error'], r['absolute_error'], float(r['relative_error'])*100 if r['relative_error'] else ''])
    write_csv(output/'comparison_M0_M1_SICAM.csv', ['year', 'indicator', 'phase', 'observed', 'M0', 'M1', 'M1_signed_error', 'M1_absolute_error', 'M1_percent_error'], comparison)
    write_csv(output/'metrics_comparison.csv', ['model', 'phase', 'indicator', 'n', 'RMSE', 'MAE', 'NRMSE', 'MAPE_percent'], metrics_rows)
    write_csv(output/'training_period_metrics.csv', ['model', 'period', 'indicator', 'n', 'J_contribution_global_weights', 'RMSE', 'MAE'], block_rows)
    endpoint_rows = []
    for year in range(2016, 2024):
        rows = [r for r in curves if int(r['year']) == year]
        assert len(rows) == 101
        for indicator in INDICATORS:
            initial, endpoint = float(rows[0][indicator]), float(rows[-1][indicator])
            expected = float(lookup[year, indicator]['predicted'])
            error = abs(endpoint-expected)
            values = np.array([float(r[indicator]) for r in rows])
            assert initial == 0 and error <= 1e-8*max(1, abs(expected))
            assert np.min(np.diff(values)) >= -1e-7
            endpoint_rows.append([year, indicator, initial, endpoint, expected, error, True])
    write_csv(output/'accumulation_endpoint_checks.csv', ['year', 'indicator', 'start', 'curve_endpoint', 'annual_prediction', 'absolute_difference', 'passed'], endpoint_rows)

    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.ticker import MaxNLocator
    figures = output/'figures'
    figures.mkdir(exist_ok=False)
    plt.rcParams.update({'font.size': 9, 'axes.spines.top': False, 'axes.spines.right': False})

    def boundaries(ax):
        ax.axvline(2019, color='#6b4ba1', linestyle=':', lw=1.3, label='Cambio de betas: 2019')
        ax.axvline(2022, color='#b35c00', linestyle='--', lw=1.3, label='Evaluación desde 2022')
        ax.axvspan(2022, 2024, color='#f3b96e', alpha=.13)

    def save(fig, name):
        fig.savefig(figures/(name+'.png'), dpi=170, bbox_inches='tight')
        fig.savefig(figures/(name+'.pdf'), bbox_inches='tight')
        plt.close(fig)

    fig, axes = plt.subplots(2, 2, figsize=(12, 8), layout='constrained')
    for ax, indicator, label in zip(axes.flat, INDICATORS, LABELS):
        years = np.arange(2016, 2024)
        ax.plot(years, [float(lookup0[y, indicator]['predicted']) for y in years], 'o--', color='#777777', label='M0: betas constantes')
        ax.plot(years, [float(lookup[y, indicator]['predicted']) for y in years], 'o-', color='#1965b0', label='M1: factor compartido')
        for valid, color, marker in ((False, '#141414', 's'), (True, '#c56a00', 'D')):
            obs_years = [y for y in years if (y >= 2022) == valid and lookup[y, indicator]['observed']]
            ax.scatter(obs_years, [float(lookup[y, indicator]['observed']) for y in obs_years], c=color, marker=marker, zorder=5,
                       label='SICAM evaluación' if valid else 'SICAM entrenamiento')
        boundaries(ax)
        ax.set(title=label, xlabel='Año', ylabel='Casos nuevos anuales', xticks=years, xlim=(2015.8, 2023.5))
        ax.tick_params(axis='x', rotation=40)
        ax.yaxis.set_major_locator(MaxNLocator(5))
        ax.grid(alpha=.2)
    handles, labels = axes.flat[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc='outside lower center', ncols=3, fontsize=8)
    save(fig, 'annual_incidence_M0_M1_SICAM')

    # Direct dense augmented-integral output; no simulated monthly observations.
    for indicator, label in zip(INDICATORS, LABELS):
        fig, axes = plt.subplots(2, 4, figsize=(17, 8), layout='constrained')
        for ax, year in zip(axes.flat, range(2016, 2024)):
            rows = [r for r in curves if int(r['year']) == year]
            color = '#c56a00' if year >= 2022 else '#1965b0'
            phase = 'Evaluación' if year >= 2022 else 'Entrenamiento'
            months = [float(r['month']) for r in rows]
            vals = [float(r[indicator]) for r in rows]
            ax.plot(months, vals, color=color, label='Tr4 M1 acumulado')
            ax.scatter([12], [vals[-1]], color=color, zorder=5)
            rec = lookup[year, indicator]
            if rec['observed']:
                observed = float(rec['observed'])
                ax.axhline(observed, color='#222222', linestyle='--', label='SICAM: total anual observado')
                text = f'M1: {vals[-1]:,.1f}\nSICAM: {observed:,.0f}\nDiferencia: {100*(vals[-1]-observed)/observed:+.1f}%'
            else:
                text = f'M1: {vals[-1]:,.1f}\nSin observación SICAM'
            ax.text(.04, .96, text, transform=ax.transAxes, va='top', fontsize=8, bbox={'facecolor': 'white', 'alpha': .85, 'edgecolor': 'none'})
            ax.set(title=f'{year} · {phase}', xlabel='Meses desde inicio del año', ylabel='Casos nuevos acumulados', xlim=(0, 12), ylim=(0, None), xticks=[0, 3, 6, 9, 12])
            ax.grid(alpha=.2)
            ax.yaxis.set_major_locator(MaxNLocator(4))
        handles, labels = axes.flat[-1].get_legend_handles_labels()
        fig.legend(handles, labels, loc='outside lower center', ncols=2)
        fig.suptitle(f'{label} · acumulación anual de flujos originales · total SICAM sin trayectoria mensual')
        save(fig, f'{indicator}_annual_accumulation')

    fig, axes = plt.subplots(2, 4, figsize=(17, 8), layout='constrained')
    for ax, name in zip(axes.flat, STATES):
        ax.plot([float(r['year']) for r in stocks0], [float(r[name]) for r in stocks0], '--', color='#888888', label='M0')
        ax.plot([float(r['year']) for r in stocks], [float(r[name]) for r in stocks], color='#1965b0', label='M1')
        boundaries(ax)
        ax.set(title=name, xlabel='Año', ylabel='Fracción poblacional', xlim=(2016, 2024))
        ax.ticklabel_format(axis='y', style='sci', scilimits=(-3, 3))
        ax.grid(alpha=.2)
    handles, labels = axes.flat[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc='outside lower center', ncols=4)
    fig.suptitle('Ocho estados continuos · única CI en 2016 · curvas hasta cierre de 2023')
    save(fig, 'eight_compartments')

    fig, axes = plt.subplots(1, 2, figsize=(12, 4.5), layout='constrained')
    beta_rows = []
    for ax, direction in zip(axes, ('f', 'm')):
        b1, a2 = theta[f'beta_{direction}1'], theta['a2']
        b2 = b1*a2
        ax.step([2016, 2019, 2024], [b1, b2, b2], where='post', color='#1965b0', label='M1')
        ax.axhline(old_theta[f'beta_{direction}'], linestyle='--', color='#888888', label='M0')
        boundaries(ax)
        ax.set(title=f'beta_{direction}', xlabel='Año', ylabel='Coeficiente (año⁻¹)', xlim=(2016, 2024), ylim=(0, None))
        ax.grid(alpha=.2)
    fig.suptitle(f'Factor compartido a2={theta["a2"]:.5g} · sin nuevo cambio en 2022')
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc='outside lower center', ncols=4)
    save(fig, 'transmission_coefficients')
    for year in range(2016, 2024):
        factor = 1 if year < 2019 else theta['a2']
        beta_rows.append([year, 'training' if year < 2022 else 'validation', theta['beta_f1']*factor, theta['beta_m1']*factor, factor])
    write_csv(output/'transmission_by_year.csv', ['year', 'phase', 'beta_f', 'beta_m', 'factor'], beta_rows)

    def fmt(v):
        return f'{float(v):.7g}'

    rel = os.path.relpath(output, report_path.parent).replace('\\', '/')
    improvement = 100*(old['J']-selected['J'])/old['J']
    train_rows = [[r[2], *[fmt(x) for x in r[4:]]] for r in metrics_rows if r[0] == 'M1' and r[1] == 'training']
    validation_rows = []
    for indicator in INDICATORS:
        r0 = next(r for r in metrics_rows if r[:3] == ['M0', 'validation', indicator])
        r1 = next(r for r in metrics_rows if r[:3] == ['M1', 'validation', indicator])
        validation_rows.append([indicator, fmt(r0[-1]), fmt(r1[-1]), fmt(r0[-2]), fmt(r1[-2])])
    candidate_rows = [[r['label'], r['success'], fmt(r['J']) if r['J'] is not None else 'Sin candidato', r['actual_simulations'], *[fmt(x) for x in r['theta'][3:6]]] for r in starts if r['theta'] is not None]
    cosine = np.asarray(ident.get('column_cosines', np.zeros((9, 9))))
    names = config['names']
    pair_rows = [[names[a], names[b], fmt(cosine[a, b])] for a, b in ((3, 4), (3, 5), (4, 5), (0, 6), (1, 7), (2, 8))]
    durations = [[name, fmt(science['sojourn_times_years'][name]), fmt(100*science['first_exit_progression_1y'][name])] for name in ('If', 'L', 'H')]
    period_table = [[r[0], r[1], r[2], fmt(r[4]), fmt(r[5])] for r in block_rows]
    trajectory_rows = []
    for indicator in INDICATORS:
        observations = [float(lookup[y, indicator]['observed']) for y in (2022, 2023)]
        m1values = [float(lookup[y, indicator]['predicted']) for y in (2022, 2023)]
        trajectory_rows.append([indicator, *[fmt(v) for v in observations], *[fmt(v) for v in m1values], fmt(100*(m1values[1]/m1values[0]-1))])
    text = f'''# Tr4 — Resultados de M1 con transmisión por periodos

Fecha: 9 de noviembre de 2026. Experimento exploratorio autorizado **solo M1**. [Directorio de ejecución]({rel}/). No se ejecutó M2 ni se modificaron ecuaciones, observaciones, vacunación, demografía o resultados históricos.

## Resultado y alcance

M1 obtuvo J de entrenamiento **{selected['J']:.10g}**, frente a **{old['J']:.10g}** de M0: reducción de **{improvement:.3f}%** con un parámetro adicional. Candidato seleccionado: `{selected['label']}`; convergencia conjunta: **{selected['converged']}**. Esto mide ajuste condicionado al operador de observación y las entradas; no demuestra que la transmisión biológica cambiara en 2019 ni que los nueve parámetros estén identificados.

## Diseño, búsqueda y congelamiento

Se estimaron If0,L0,H0,beta_f1,beta_m1,a2,PL,PH,PrC con 23 celdas de 2016–2021; CC 2016 está ausente y excluido. Se utilizaron exactamente las escalas, pesos globales y mínimos cuadrados de M0: J=sum_j mean_y[((pred-observado)/media_entrenamiento_j)^2]. La comparación usa el M0 archivado, sin recalibrarlo. Sus seis inicios tuvieron 1796 integraciones; las oportunidades de búsqueda no son idénticas por dimensión y semillas, y no se afirma un óptimo global.

LSODA, rtol=1e-9, atol=1e-12 durante búsqueda; comprobación estricta a 1e-11/1e-14 y cuadratura independiente. Se conservaron los cierres demográficos de 2021 y 2023 y la vacunación quinquenio_15_19. Im0=0.05, Vf0 y Cf0 permanecen condicionados; Sf0 y Sm0 cierran balances. No se imponen techos clínicos inventados: CI en simplex no negativo, tasas y factor no negativos.

Se ejecutaron seis inicios reproducibles: M0 de entrenamiento embebido con a2=1 y cinco independientes. Cada inicio: CI, seis coordenadas de tasas/factor y finalmente nueve coordenadas conjuntas; máximos nfev 10/15/35. Presupuesto consumido: **{budget['actual_simulations']} / 3000** integraciones de entrenamiento, **{budget['elapsed_seconds']:.3f} / 600 s**. El presupuesto diagnóstico separado y las evaluaciones fijas de validación están archivados.

La selección privilegió candidatos conjuntos convergidos, numéricamente admisibles y precisos, y después menor J de entrenamiento. No se añadieron filtros clínicos tras observar resultados. Se congelaron solución, protocolo, reglas, fuentes, entradas y diagnóstico científico con SHA-256 antes de continuar desde el estado final de 2021. `selection_freeze_manifest.json` y `validation_freeze_check.json` verifican que no hubo reajuste. El diagnóstico clínico puede ser desfavorable aunque el candidato cumpla el contrato numérico.

{table(['Inicio', 'Convergió conjunto', 'J', 'Integraciones', 'beta_f1', 'beta_m1', 'a2'], candidate_rows)}

Los distintos finales se conservan en `candidate_parameters.csv`, `multistart.json` y cada `start_*.json`; converger varias veces a una solución no demuestra unicidad.

## Estimaciones y plausibilidad

{table(['Parámetro', 'Estimación M1'], [[name, fmt(theta[name])] for name in names])}

Segundo bloque: beta_f2={science['beta_f2']:.8g}, beta_m2={science['beta_m2']:.8g} año⁻¹; factor compartido={theta['a2']:.8g}, cambio relativo={100*(theta['a2']-1):+.3f}%. El factor es adimensional. Una beta poblacional no es una probabilidad de transmisión por pareja. No se compara directamente beta_m con 0.432 de HITCH ni se utilizan betas sintéticas masculinas.

If0={theta['If0']:.8g} debe interpretarse junto a la entrada por infección durante 2016 y la regresión desde L. SICAM se compara con integrales de flujos, no con stocks: el optimizador puede reducir If0 para limitar LSIL inicial y compensar mediante transmisión/PL. Un If0 cercano a cero sería una solución de frontera condicionada a este operador, no evidencia de ausencia de HPV16 en 2016. Las referencias preliminares son If0=.024, L0=.0062832, H0=.0007176, inciertas y sin penalización bibliográfica en este objetivo.

Reservorio masculino en entrenamiento: Im entre {science['training_Im_range'][0]:.7g} y {science['training_Im_range'][1]:.7g}; no hay observaciones masculinas para confirmarlo. Fuerzas de infección de entrenamiento: lambda_f entre {science['training_lambda_f_range'][0]:.7g} y {science['training_lambda_f_range'][1]:.7g}, lambda_m entre {science['training_lambda_m_range'][0]:.7g} y {science['training_lambda_m_range'][1]:.7g} año⁻¹. Estos rangos no sustituyen una validación externa.

{table(['Estado', 'Tiempo medio hasta primera salida (años)', 'Prob. progresar antes de otra salida en 1 año (%)'], durations)}

Los tiempos y probabilidades anteriores usan riesgos competitivos de 2016: PL+gamma_f+df; r_I+PH+df; r_L+PrC+df. Son primera salida manteniendo tasas locales, no duración total de enfermedad ni riesgo vital de CC. La regresión permite retornos y nuevos eventos. Una progresión H→CC rápida merece especial revisión: H agrega lesiones, mientras la evidencia clínica distingue grados, persistencia y tratamiento. No se declara plausibilidad solo porque las tasas sean positivas. La identificación de H con categorías SICAM y con cohortes clínicas continúa pendiente.

Como contexto externo, McCredie et al. observaron 31.3% de cáncer invasivo a 30 años entre 143 mujeres con CIN3 manejado solo mediante biopsia limitada; no es una tasa anual HPV16 ni una equivalencia directa con el H agregado de Tr4. Ese horizonte y la selección clínica justifican investigar una progresión que concentrase mucho riesgo en un año, sin convertir este estudio en una cota automática. [Estudio primario, 2008](https://pubmed.ncbi.nlm.nih.gov/18407790/). Kjær et al. estimaron riesgo de CIN3+ a largo plazo condicionado a persistencia de HPV16; este desenlace difiere de cáncer invasivo y de una transición aislada de Tr4. Su utilidad es orientar información externa compatible sobre persistencia/progresión, no fijar directamente PL, PH o PrC. [Cohorte primaria, 2010](https://pmc.ncbi.nlm.nih.gov/articles/PMC2950170/).

## Ajuste de entrenamiento por indicador y periodo

{table(['Indicador', 'RMSE', 'MAE', 'NRMSE', 'MAPE (%)'], train_rows)}

{table(['Modelo', 'Periodo', 'Indicador', 'Contribución J (pesos globales)', 'RMSE'], period_table)}

Las contribuciones de ambos periodos y cuatro indicadores suman el J de cada modelo; no se recalculan pesos por bloque. `metrics_comparison.csv` contiene además las métricas globales de M0. La figura permite examinar magnitudes y direcciones, no solo el total de error. El escalón en 2019 agrupa 2019–2021 con la misma beta: carece de un mecanismo específico para una caída aislada en 2020 y una recuperación posterior. Las lesiones y CC responden con memoria de los estados previos.

![Incidencias]({rel}/figures/annual_incidence_M0_M1_SICAM.png)

## Identificabilidad y condicionantes

Estado del diagnóstico local: `{ident.get('status')}`. Rango numérico del Jacobiano escalado: {ident.get('rank_machine')}; condición: {ident.get('condition')}. Diferencias físicas unilaterales de 0.001·max(|theta|,escala), residuos solo de entrenamiento; escalas, esquemas, valores singulares y dirección débil en `identifiability.json`.

{table(['Columna', 'Columna', 'Coseno local'], pair_rows)}

Las betas intervienen a través de un reservorio Im no observado y pueden compensarse entre sí. a2 modifica ambas simultáneamente desde 2019 y se relaciona con el estado heredado de 2018, las CI y progresiones. Un rango numérico completo no garantiza identificabilidad práctica; fronteras, escala, aproximación local y presupuesto limitan la interpretación. No se calcularon perfiles con reajuste, intervalos, inferencia bayesiana ni sensibilidad amplia. No se fija después ninguna beta para fabricar una solución única.

`Im0_dependence.json` muestra perturbaciones numéricas ±10% de Im0 con los nueve parámetros congelados, sin ajustar de nuevo: detectan dependencia local, no cuantifican incertidumbre bibliográfica ni resuelven la compensación. La reproducibilidad entre inicios y el Jacobiano se interpretan junto a este condicionamiento.

## Evaluación temporal retrospectiva 2022–2023

Se abrió después del congelamiento, con beta_f2/beta_m2 y continuidad exacta del estado. Estos años ya habían motivado el desarrollo de M1; por ello es una evaluación retrospectiva tras adaptación del modelo, no una validación ciega de toda la investigación. Sus errores no se usaron para escoger candidato, bloques, semillas o restricciones.

{table(['Indicador', 'MAPE M0 (%)', 'MAPE M1 (%)', 'NRMSE M0', 'NRMSE M1'], validation_rows)}

{table(['Indicador', 'SICAM 2022', 'SICAM 2023', 'M1 2022', 'M1 2023', 'Cambio M1 2022→2023 (%)'], trajectory_rows)}

Los ocho errores y su signo están en `comparison_M0_M1_SICAM.csv`. Una mejora en esta tabla no autoriza cambiar después la configuración. Las discrepancias también son compatibles con variación en detección, cobertura o registro; no se añadieron factores correctivos. Se mantiene el supuesto investigador de casos nuevos HPV16, pendiente de verificar definición operativa, genotipo y categorías en las fuentes originales.

## Acumulación anual y estados

Cada curva integra los flujos originales qf, PL·If, PH·L y PrC·H y multiplica por Pob_F del año. Los cuatro acumuladores comienzan en cero cada enero; los ocho estados nunca se reinicializan en 2019 ni 2022. Los 101 puntos por año se guardan directamente de la solución densa del sistema aumentado. La línea horizontal SICAM es exclusivamente el total anual observado; no existe una trayectoria mensual observada inferida. CC 2016 indica ausencia de observación.

{chr(10).join(f'![{label}]({rel}/figures/{indicator}_annual_accumulation.png)' for indicator, label in zip(INDICATORS, LABELS))}

![Compartimentos]({rel}/figures/eight_compartments.png)

![Transmisión]({rel}/figures/transmission_coefficients.png)

## Verificación y archivos

Los 32 finales de acumulación coinciden con las incidencias anuales guardadas; máxima diferencia={max(r[5] for r in endpoint_rows):.5g} casos. Continuidad exacta en 2022, no negatividad dentro de tolerancia y balances poblacionales comprobados. Error máximo de balance: entrenamiento={numerical['training']['max_balance_error']:.5g}, evaluación={numerical['validation']['max_balance_error']:.5g}. Precisión temporal de evaluación: {numerical['precision']['validation_precision_passed']}. El resultado a2=1 se prueba con igualdad de estados y conteos con M0 en las ocho anualidades, a dos tolerancias; el cierre de 2018 usa la beta izquierda.

Los artefactos incluyen parámetros y CI, entradas externas, semillas, registros por bloque, objetivos, Jacobiano, manifest de congelamiento, CSV de 801 estados y 808 acumulaciones anuales, métricas separadas y siete figuras PNG/PDF. `focused_tests.txt` registra pruebas sin optimización. `preservation_check.json` registra la comprobación final de archivos históricos. Las huellas de fuentes permiten detectar cambios posteriores a esta ejecución.

## Conclusiones para decidir el siguiente paso

Este único experimento comprueba la capacidad de M1 bajo los mismos condicionantes de M0. Debe juzgarse conjuntamente por mejora de entrenamiento, forma por indicador, recuperación retrospectiva, tasas competitivas e identificabilidad, no por J aislado. No proporciona estimaciones epidemiológicas definitivas.

Antes de otro ajuste, priorizar la verificación del operador SICAM y la información externa sobre infección/lesiones iniciales, reservorio masculino y tiempos de progresión con categorías compatibles. Si persisten fronteras o progresiones rápidas, una nueva flexibilidad de transmisión por sí sola no resolvería su interpretación. Cualquier cambio de observación, condicionamiento, restricciones bibliográficas o familia requiere un diseño y autorización nuevos. M2 no se implementó ni ejecutó en esta etapa.
'''
    with report_path.open('x', encoding='utf-8') as h:
        h.write(text)
    with (output/'results_report_frozen.md').open('x', encoding='utf-8') as h:
        h.write(text)
    return {'J_M0': old['J'], 'J_M1': selected['J'], 'training_improvement_percent': improvement,
            'figures': 7, 'endpoint_max_difference_cases': max(r[5] for r in endpoint_rows)}

# Preserve original qualified names for public APIs and historical pickle lookup.
read_json.__module__ = 'hpv.models.tr4.time_varying_beta_report'
read_csv.__module__ = 'hpv.models.tr4.time_varying_beta_report'
write_csv.__module__ = 'hpv.models.tr4.time_varying_beta_report'
table.__module__ = 'hpv.models.tr4.time_varying_beta_report'
write_report.__module__ = 'hpv.models.tr4.time_varying_beta_report'
