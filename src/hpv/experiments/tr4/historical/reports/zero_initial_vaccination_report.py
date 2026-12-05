"""Closed Tr4 orchestration; providers and numerical engines remain at their active locations."""
from __future__ import annotations
from importlib import import_module as _import_module

def _legacy():
    """Resolve original globals on use, avoiding import cycles and preserving mock destinations."""
    return _import_module('hpv.models.tr4.zero_initial_vaccination_report')

def write_report(output, report_path):
    output, report_path = (_legacy().Path(output), _legacy().Path(report_path))
    inputs = _legacy().z.prepare_inputs()
    selected = {a: _legacy().z.load(output / a / 'selected_solution.json') for a in _legacy().ARMS}
    theta = {a: _legacy().np.array([selected[a]['theta'][name] for name in _legacy().z.NAMES]) for a in _legacy().ARMS}
    initial = {a: {r['compartment']: float(r['initial']) for r in _legacy().read_csv(output / a / 'initial_conditions.csv')} for a in _legacy().ARMS}
    stocks = {a: _legacy().read_csv(output / a / 'trajectories.csv') for a in _legacy().ARMS}
    times = {a: _legacy().np.array([float(r['t']) for r in stocks[a]]) for a in _legacy().ARMS}
    x = {a: _legacy().np.array([[float(r[c]) for c in _legacy().STATES] for r in stocks[a]]) for a in _legacy().ARMS}
    data = {a: _legacy().read_csv(output / a / 'annual_predictions_2016_2023.csv') for a in _legacy().ARMS}
    lookup = {a: {(int(r['year']), r['indicator']): r for r in data[a]} for a in _legacy().ARMS}
    curves = {a: _legacy().read_csv(output / a / 'annual_accumulation_curves.csv') for a in _legacy().ARMS}
    contributions = {a: _legacy().read_csv(output / a / 'objective_contributions.csv') for a in _legacy().ARMS}
    parameters, ci = ([], [])
    for j, name in enumerate(_legacy().z.NAMES):
        parameters.append([name, *[float(theta[a][j]) for a in _legacy().ARMS], 'fraction' if j < 3 else 'dimensionless' if j == 5 else 'year^-1'])
    for name in _legacy().STATES:
        ci.append([name, *[initial[a][name] for a in _legacy().ARMS], 'estimated' if name in ('If', 'L', 'H') else 'balance' if name in ('Sf', 'Sm') else 'conditioned'])
    _legacy().z.write_csv(output / 'parameter_comparison.csv', ['parameter', *_legacy().ARMS, 'units'], parameters)
    _legacy().z.write_csv(output / 'initial_condition_comparison.csv', ['compartment', *_legacy().ARMS, 'status'], ci)
    metrics, periods, trends = ([], [], [])
    precision = []
    for a in _legacy().ARMS:
        precision.extend((r['max_difference_cases'] for r in _legacy().z.load(output / a / 'candidate_precision_checks.json') if r.get('passed')))
    resolution = 2 * max(precision)
    for a in _legacy().ARMS:
        for period, years in _legacy().PERIODS:
            for j, name in enumerate(_legacy().INDICATORS):
                rows = [r for r in data[a] if r['observed'] and int(r['year']) in years and (r['indicator'] == name)]
                error = _legacy().np.array([float(r['signed_error']) for r in rows])
                obs = _legacy().np.array([float(r['observed']) for r in rows])
                weight = _legacy().np.array([1.0 if int(r['year']) <= 2019 else 0.3 if int(r['year']) <= 2021 else 1.5 for r in rows])
                jb = sum((float(r['J_bal_contribution']) for r in contributions[a] if r['indicator'] == name and int(r['year']) in years))
                metrics.append([a, period, name, len(rows), float(_legacy().np.sqrt(_legacy().np.mean(error ** 2))), float(_legacy().np.mean(abs(error))), float(_legacy().np.mean(abs(error / obs)) * 100), float(_legacy().np.sqrt(_legacy().np.sum(weight * error ** 2) / sum(weight)) / inputs.observations.scales[j]), jb])
                periods.append([a, period, name, jb])
        for name in _legacy().INDICATORS:
            for y in range(2017, 2024):
                prev, current = (lookup[a][y - 1, name], lookup[a][y, name])
                if not prev['observed'] or not current['observed']:
                    continue
                do = float(current['observed']) - float(prev['observed'])
                dp = float(current['predicted']) - float(prev['predicted'])
                sign = int(_legacy().np.sign(dp)) if abs(dp) > resolution else None
                trends.append([a, name, y, do, dp, dp - do, 100 * (float(current['observed']) / float(prev['observed']) - 1), 100 * (float(current['predicted']) / float(prev['predicted']) - 1), sign == int(_legacy().np.sign(do)) if sign is not None else None])
    _legacy().z.write_csv(output / 'metrics_by_indicator_period.csv', ['model', 'period', 'indicator', 'n', 'RMSE_cases', 'MAE_cases', 'MAPE_percent', 'weighted_NRMSE', 'J_bal_contribution'], metrics)
    _legacy().z.write_csv(output / 'objective_period_contributions.csv', ['model', 'period', 'indicator', 'J_bal_contribution'], periods)
    _legacy().z.write_csv(output / 'interannual_changes.csv', ['model', 'indicator', 'year', 'observed_change_cases', 'predicted_change_cases', 'change_error_cases', 'observed_growth_percent', 'predicted_growth_percent', 'direction_agrees'], trends)
    direction = []
    for a in _legacy().ARMS:
        for name in _legacy().INDICATORS:
            rows = [r for r in trends if r[0] == a and r[1] == name]
            direction.append([a, name, sum((r[-1] is True for r in rows)), len(rows), sum((r[-1] is None for r in rows))])
    _legacy().z.write_csv(output / 'direction_agreement.csv', ['model', 'indicator', 'concordant', 'adjacent_pairs', 'indeterminate'], direction)
    comparison = []
    endpoint_checks = []
    for y in range(2016, 2024):
        for name in _legacy().INDICATORS:
            obs = lookup[_legacy().ARMS[0]][y, name]['observed']
            comparison.append([y, name, obs, *[float(lookup[a][y, name]['predicted']) for a in _legacy().ARMS]])
            for a in _legacy().ARMS:
                rows = [r for r in curves[a] if int(r['year']) == y]
                error = abs(float(rows[-1][name]) - float(lookup[a][y, name]['predicted']))
                assert float(rows[0][name]) == 0 and error < 1e-08
                endpoint_checks.append([a, y, name, error])
    _legacy().z.write_csv(output / 'annual_comparison.csv', ['year', 'indicator', 'observed', *_legacy().ARMS], comparison)
    _legacy().z.write_csv(output / 'comparison_endpoint_checks.csv', ['model', 'year', 'indicator', 'absolute_error_cases'], endpoint_checks)
    force_rows, prob_rows, rate_rows, stock_summary = ([], [], [], [])
    force = {}
    for a in _legacy().ARMS:
        conditioned = inputs if a == _legacy().ARMS[1] else _legacy().w.prepare_inputs()
        lf, lm, ve = ([], [], [])
        for t, state in zip(times[a], x[a]):
            p = _legacy().w.parameter_at(float(t), theta[a], conditioned)
            f = p.beta_f * state[7] / sum(state[6:])
            m = p.beta_m * sum(state[2:5]) / sum(state[:6])
            effective = state[0] + (1 - p.eV) * state[1]
            lf.append(f)
            lm.append(m)
            ve.append(effective)
            force_rows.append([a, 2016 + t, f, (1 - p.eV) * f, m, effective, state[1], sum(state[2:5]), state[7]])
        force[a] = dict(lf=_legacy().np.array(lf), lm=_legacy().np.array(lm), effective=_legacy().np.array(ve))
        for j, name in enumerate(_legacy().STATES):
            stock_summary.append([a, name, x[a][0, j], x[a][:, j].min(), x[a][:, j].max(), x[a][-1, j]])
        for y in range(2016, 2024):
            p = _legacy().w.parameter_at(y - 2016.0, theta[a], conditioned, annual_year=y)
            end = _legacy().w.parameter_at(y - 2015.0, theta[a], conditioned, annual_year=y)
            rate_rows.append([a, y, p.beta_f, p.beta_m, p.PL, p.PH, p.PrC])
            slope = end.J_df - p.J_df
            for name, progression, competing in (('If', p.PL, p.gamma_f), ('L', p.PH, p.r_I), ('H', p.PrC, p.r_L)):
                total = progression + competing + p.J_df
                survival = lambda u: _legacy().np.exp(-total * u - 0.5 * slope * u * u)
                integral = _legacy().quad(survival, 0, 1, epsabs=1e-13, epsrel=1e-12)[0]
                demo = _legacy().quad(lambda u: (p.J_df + slope * u) * survival(u), 0, 1, epsabs=1e-13)[0]
                fp, fc, stay = (progression * integral, competing * integral, survival(1))
                assert abs(fp + fc + demo + stay - 1) < 1e-12
                prob_rows.append([a, y, name, progression, 1 / total, fp, fc, demo, stay])
    _legacy().z.write_csv(output / 'forces_and_effective_susceptibility.csv', ['model', 'year', 'lambda_f', 'lambda_f_vaccinated', 'lambda_m', 'effective_susceptibility', 'Vf', 'Bf', 'Im'], force_rows)
    _legacy().z.write_csv(output / 'progression_competing_risks.csv', ['model', 'year', 'state', 'progression_rate', 'local_mean_first_exit_years', 'probability_progression', 'probability_recovery_or_regression', 'probability_demographic_exit', 'probability_no_exit'], prob_rows)
    _legacy().z.write_csv(output / 'rates_by_year.csv', ['model', 'year', 'beta_f', 'beta_m', 'PL', 'PH', 'PrC'], rate_rows)
    _legacy().z.write_csv(output / 'compartment_summary.csv', ['model', 'state', 'initial', 'minimum', 'maximum', 'closing_2023'], stock_summary)
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.ticker import MaxNLocator
    plt.rcParams.update({'font.size': 9, 'axes.spines.top': False, 'axes.spines.right': False})
    figures = output / 'figures'
    figures.mkdir(exist_ok=False)
    figure_descriptions = []

    def save(fig, name, description):
        fig.savefig(figures / (name + '.png'), dpi=170, bbox_inches='tight')
        plt.close(fig)
        figure_descriptions.append([name + '.png', description])

    def bands(ax):
        ax.axvspan(2016, 2020, color='#78a9d0', alpha=0.1)
        ax.axvspan(2020, 2022, color='#999999', alpha=0.12)
        ax.axvspan(2022, 2024, color='#e5b364', alpha=0.15)
        ax.axvline(2019, color='#8655a5', ls=':', lw=1, label='Cambio de beta: 2019')
        ax.axvline(2020, color='#888888', ls=':', lw=0.7)
        ax.axvline(2022, color='#a87516', ls=':', lw=0.7)
        ax.grid(alpha=0.2)

    def legend(fig, ax):
        h, l = ax.get_legend_handles_labels()
        fig.legend(h, l, loc='outside lower center', ncols=3)
    fig, axes = plt.subplots(2, 2, figsize=(12, 8), layout='constrained')
    for ax, name, title in zip(axes.flat, _legacy().INDICATORS, _legacy().TITLES):
        for a in _legacy().ARMS:
            ax.plot(range(2016, 2024), [float(lookup[a][y, name]['predicted']) for y in range(2016, 2024)], 'o-', color=_legacy().COLORS[a], label=_legacy().LABELS[a])
        years = [y for y in range(2016, 2024) if lookup[_legacy().ARMS[0]][y, name]['observed']]
        ax.scatter(years, [float(lookup[_legacy().ARMS[0]][y, name]['observed']) for y in years], color='black', marker='s', label='SICAM anual', zorder=4)
        bands(ax)
        ax.set(title=title, xlabel='Año', ylabel='Casos nuevos anuales', xlim=(2015.8, 2023.5), xticks=range(2016, 2024))
        ax.tick_params(axis='x', rotation=35)
    legend(fig, axes.flat[0])
    fig.suptitle('Ajustes descriptivos · pesos 1.0 / 0.3 / 1.5 · todos los años usados')
    save(fig, 'annual_incidence_M1B_vs_Vf0_zero', 'Incidencias anuales de los dos candidatos frente a SICAM.')
    fig, axes = plt.subplots(2, 2, figsize=(12, 8), layout='constrained')
    for ax, name, title in zip(axes.flat, _legacy().INDICATORS, _legacy().TITLES):
        for a in _legacy().ARMS:
            rows = [r for r in trends if r[0] == a and r[1] == name]
            ax.plot([r[2] for r in rows], [r[4] for r in rows], 'o-', color=_legacy().COLORS[a], label=_legacy().LABELS[a])
        rows = [r for r in trends if r[0] == _legacy().ARMS[0] and r[1] == name]
        ax.plot([r[2] for r in rows], [r[3] for r in rows], 's--', color='black', label='Cambio SICAM')
        bands(ax)
        ax.axhline(0, color='#777777', lw=0.8)
        ax.set(title=title, xlabel='Año final del par', ylabel='Cambio de casos frente al año previo', xlim=(2016.8, 2023.3))
    legend(fig, axes.flat[0])
    fig.suptitle('Cambios interanuales · diagnóstico, sin residuos adicionales')
    save(fig, 'interannual_changes_M1B_vs_Vf0_zero', 'Cambios interanuales de ambos modelos y SICAM.')
    for name, title in zip(_legacy().INDICATORS, _legacy().TITLES):
        fig, axes = plt.subplots(2, 4, figsize=(17, 8), layout='constrained')
        for ax, y in zip(axes.flat, range(2016, 2024)):
            finals = {}
            for a in _legacy().ARMS:
                rows = [r for r in curves[a] if int(r['year']) == y]
                values = [float(r[name]) for r in rows]
                ax.plot([float(r['month']) for r in rows], values, color=_legacy().COLORS[a], label=_legacy().LABELS[a])
                ax.scatter(12, values[-1], color=_legacy().COLORS[a], s=18, zorder=4)
                finals[a] = values[-1]
            obs = lookup[_legacy().ARMS[0]][y, name]['observed']
            if obs:
                observed = float(obs)
                ax.axhline(observed, color='black', ls='--', label='SICAM: total anual observado')
                annotation = f'SICAM {observed:,.0f}\nRef. {finals[_legacy().ARMS[0]]:,.0f} ({100 * (finals[_legacy().ARMS[0]] / observed - 1):+.1f}%)\nVf0=0 {finals[_legacy().ARMS[1]]:,.0f} ({100 * (finals[_legacy().ARMS[1]] / observed - 1):+.1f}%)'
            else:
                annotation = f'Sin observación SICAM\nRef. {finals[_legacy().ARMS[0]]:,.0f}\nVf0=0 {finals[_legacy().ARMS[1]]:,.0f}'
            ax.text(0.035, 0.96, annotation, transform=ax.transAxes, va='top', fontsize=8, bbox=dict(facecolor='white', alpha=0.84, edgecolor='none'))
            weight = 1 if y <= 2019 else 0.3 if y <= 2021 else 1.5
            ax.set(title=f'{y} · peso {weight:g}', xlabel='Meses desde inicio del año', ylabel='Casos nuevos acumulados', xlim=(0, 12), ylim=(0, None), xticks=(0, 3, 6, 9, 12))
            ax.set_facecolor('#f2f6fa' if y <= 2019 else '#f1f1f1' if y <= 2021 else '#fff6e6')
            ax.yaxis.set_major_locator(MaxNLocator(4))
            ax.grid(alpha=0.2)
        legend(fig, axes.flat[-1])
        fig.suptitle(f'{title} · acumuladores anuales · SICAM no es una trayectoria mensual')
        save(fig, name + '_annual_accumulation_M1B_vs_Vf0_zero', f'{title}: acumulación intranual, ocho paneles y referencia SICAM anual.')
    fig, axes = plt.subplots(2, 4, figsize=(17, 8), layout='constrained')
    for j, (ax, name) in enumerate(zip(axes.flat, _legacy().STATES)):
        for a in _legacy().ARMS:
            ax.plot(2016 + times[a], x[a][:, j], color=_legacy().COLORS[a], label=_legacy().LABELS[a])
        bands(ax)
        ax.set(title=name, xlabel='Año', ylabel='Fracción del mismo sexo', xlim=(2016, 2024))
        ax.ticklabel_format(axis='y', style='sci', scilimits=(-3, 3))
    legend(fig, axes.flat[0])
    fig.suptitle('Ocho estados continuos · 2024.0 indica sólo cierre de 2023')
    save(fig, 'eight_compartments_M1B_vs_Vf0_zero', 'Trayectorias de los ocho compartimentos normalizados por sexo.')
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.5), layout='constrained')
    for ax, key, title in zip(axes, ('lf', 'lm'), ('Fuerza de infección femenina', 'Fuerza de infección masculina')):
        for a in _legacy().ARMS:
            ax.plot(2016 + times[a], force[a][key], color=_legacy().COLORS[a], label=_legacy().LABELS[a])
        bands(ax)
        ax.set(title=title, xlabel='Año', ylabel='Tasa (años⁻¹)', xlim=(2016, 2024))
    legend(fig, axes[0])
    fig.suptitle('Fuerzas efectivas · no son probabilidades por pareja')
    save(fig, 'forces_of_infection_M1B_vs_Vf0_zero', 'Fuerzas de infección femenina y masculina calculadas sobre los estados guardados.')
    fig, axes = plt.subplots(1, 3, figsize=(14, 4.5), layout='constrained')
    for ax, state, title in zip(axes, ('If', 'L', 'H'), ('If → L', 'L → H', 'H → CC')):
        for a in _legacy().ARMS:
            rows = [r for r in prob_rows if r[0] == a and r[2] == state]
            ax.plot([r[1] for r in rows], [100 * r[5] for r in rows], 'o-', color=_legacy().COLORS[a], label=_legacy().LABELS[a])
        bands(ax)
        ax.set(title=title, xlabel='Año de inicio', ylabel='Probabilidad de primera progresión en un año (%)', xlim=(2016, 2023), ylim=(0, 100))
    legend(fig, axes[0])
    fig.suptitle('Riesgos competitivos · no equivalen a tasa anual × 100')
    save(fig, 'progression_probabilities_M1B_vs_Vf0_zero', 'Probabilidades anuales de primera progresión con recuperación/regresión y egreso competidores.')
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.5), layout='constrained')
    for a in _legacy().ARMS:
        axes[0].plot(2016 + times[a], x[a][:, 1], color=_legacy().COLORS[a], label=_legacy().LABELS[a])
        axes[1].plot(2016 + times[a], force[a]['effective'], color=_legacy().COLORS[a], label=_legacy().LABELS[a])
    for ax, title in zip(axes, ('Vf', 'Susceptibilidad efectiva: Sf + (1−eV)Vf')):
        bands(ax)
        ax.set(title=title, xlabel='Año', ylabel='Fracción femenina', xlim=(2016, 2024))
    legend(fig, axes[0])
    fig.suptitle('Estado vacunado y exposición femenina efectiva')
    save(fig, 'vaccination_effective_susceptibility_M1B_vs_Vf0_zero', 'Vf y susceptibles efectivos; incluye la diferencia inicial y la acumulación posterior.')
    fig, axes = plt.subplots(2, 3, figsize=(15, 8), layout='constrained')
    for ax, j, title in zip(axes.flat[:2], (2, 3), ('beta_f', 'beta_m')):
        for a in _legacy().ARMS:
            rows = [r for r in rate_rows if r[0] == a]
            ax.step([r[1] for r in rows] + [2024], [r[j] for r in rows] + [rows[-1][j]], where='post', color=_legacy().COLORS[a], label=_legacy().LABELS[a])
        bands(ax)
        ax.set(title=title, xlabel='Año', ylabel='años⁻¹', xlim=(2016, 2024))
    for ax, j, title in zip(axes[1], (4, 5, 6), ('PL', 'PH', 'PrC')):
        for a in _legacy().ARMS:
            rows = [r for r in rate_rows if r[0] == a]
            ax.plot([r[1] for r in rows], [r[j] for r in rows], color=_legacy().COLORS[a], label=_legacy().LABELS[a])
        bands(ax)
        ax.set(title=title, xlabel='Año', ylabel='años⁻¹', xlim=(2016, 2024))
    axes[0, 2].axis('off')
    axes[0, 2].text(0.05, 0.8, 'a2 (factor desde 2019)\n' + '\n'.join((f'{_legacy().LABELS[a]}: {theta[a][5]:.6g}' for a in _legacy().ARMS)), transform=axes[0, 2].transAxes)
    legend(fig, axes[0, 0])
    fig.suptitle('Tasas estimadas · progresiones constantes · cambio compartido de betas en 2019')
    save(fig, 'transmission_progression_rates_M1B_vs_Vf0_zero', 'Betas por periodo, a2 y las tres tasas de progresión constantes.')
    _legacy().z.write_csv(output / 'figure_inventory.csv', ['filename', 'description'], figure_descriptions)
    budget = _legacy().z.load(output / _legacy().ARMS[1] / 'computational_budget.json')
    diagnostics = _legacy().z.load(output / _legacy().ARMS[1] / 'diagnostic_budget.json')
    checks = _legacy().z.load(output / _legacy().ARMS[1] / 'numerical_checks.json')
    ident = _legacy().z.load(output / _legacy().ARMS[1] / 'identifiability.json')
    starts = _legacy().z.load(output / _legacy().ARMS[1] / 'multistart.json')
    scientific = []
    for a in _legacy().ARMS:
        bf = x[a][:, 2:5].sum(axis=1)
        scientific.append([a, float(x[a][0, 2]), float(x[a][:, 7].max()), float(x[a][-1, 7]), float(x[a][:, 1].max()), float(x[a][-1, 1]), float(bf[-1]), float(x[a][-1, 7] / bf[-1]), float(force[a]['lf'].min()), float(force[a]['lf'].max()), float(force[a]['lm'].min()), float(force[a]['lm'].max())])
    _legacy().z.write_csv(output / 'scientific_comparison.csv', ['model', 'If0', 'Im_max', 'Im_closing_2023', 'Vf_max', 'Vf_closing_2023', 'Bf_closing_2023', 'male_female_infectious_ratio_closing', 'lambda_f_min', 'lambda_f_max', 'lambda_m_min', 'lambda_m_max'], scientific)
    improvement = 100 * (1 - selected[_legacy().ARMS[1]]['J_bal'] / selected[_legacy().ARMS[0]]['J_bal'])
    total_direction = {a: (sum((r[2] for r in direction if r[0] == a)), sum((r[3] for r in direction if r[0] == a))) for a in _legacy().ARMS}
    summary = dict(J_bal_relative_reduction_percent=improvement, objectives={a: {key: selected[a][key] for key in ('J_bal', 'J_raw', 'J_uniform')} for a in _legacy().ARMS}, direction_agreement=total_direction, scientific_rows=scientific, search_budget=budget, diagnostic_budget=diagnostics, annual_endpoint_error_cases=max((r[-1] for r in endpoint_checks)), probability_sums_verified=True, historical_preservation=_legacy().z.verify_preservation(output), direction_resolution_cases=resolution, no_independent_validation=True, reference_refitted=False)
    _legacy().z.write_json(output / 'comparison_summary.json', summary)
    rel = lambda p: _legacy().os.path.relpath(p, report_path.parent).replace('\\', '/')
    model_header = ['Magnitud', 'M1-B archivado', 'M1 nuevo Vf0=0']
    objective_table = _legacy().table(model_header, [[key, *[_legacy().n(selected[a][key]) for a in _legacy().ARMS]] for key in ('J_bal', 'J_raw', 'J_uniform')])
    param_table = _legacy().table(['Parámetro', 'M1-B archivado', 'M1 nuevo', 'Unidades'], [[r[0], _legacy().n(r[1]), _legacy().n(r[2]), r[3]] for r in parameters])
    initial_table = _legacy().table(['Estado', 'M1-B archivado', 'M1 nuevo', 'Condición'], [[r[0], _legacy().n(r[1]), _legacy().n(r[2]), r[3]] for r in ci])
    scientific_table = _legacy().table(model_header, [['Im máximo, %', *[_legacy().n(100 * r[2]) for r in scientific]], ['Im cierre 2023, %', *[_legacy().n(100 * r[3]) for r in scientific]], ['Vf máximo, %', *[_legacy().n(100 * r[4]) for r in scientific]], ['Vf cierre 2023, %', *[_legacy().n(100 * r[5]) for r in scientific]], ['Bf cierre 2023, %', *[_legacy().n(100 * r[6]) for r in scientific]], ['Razón Im/Bf al cierre', *[_legacy().n(r[7]) for r in scientific]], ['lambda_f, rango años⁻¹', *[f'{_legacy().n(r[8])}–{_legacy().n(r[9])}' for r in scientific]], ['lambda_m, rango años⁻¹', *[f'{_legacy().n(r[10])}–{_legacy().n(r[11])}' for r in scientific]]])
    prob_table = _legacy().table(['Modelo', 'Año', 'Estado', 'Tasa progresión', 'Tiempo local, años', 'Progresión, %', 'Recup./regresión, %', 'Egreso, %', 'Sin salida, %'], [[r[0], r[1], r[2], _legacy().n(r[3]), _legacy().n(r[4]), *[f'{100 * v:.3f}' for v in r[5:]]] for r in prob_rows if r[1] in (2016, 2019)])
    metric_table = _legacy().table(['Modelo', 'Indicador', 'RMSE, casos', 'MAPE, %', 'J_bal aporte'], [[r[0], r[2], f'{r[4]:.1f}', f'{r[6]:.2f}', _legacy().n(r[8])] for r in metrics if r[1] == '2016-2023'])
    direction_table = _legacy().table(['Modelo', 'Indicador', 'Signos concordantes', 'Pares', 'Indeterminados'], direction)
    start_table = _legacy().table(['Inicio', 'J_bal búsqueda', 'Convergencia conjunta', 'Estado/motivo', 'Integraciones', 'Segundos'], [[r['label'], _legacy().n(r['J_bal']) if r['J_bal'] is not None else 'Sin candidato', r['success'], str(r['message']).replace('|', '/'), r['actual_simulations'], f"{r['elapsed_seconds']:.2f}"] for r in starts])
    image_text = '\n\n'.join((f'### {description}\n\n![{description}]({rel(figures / filename)})' for filename, description in figure_descriptions))
    inventory = _legacy().table(['PNG', 'Contenido'], figure_descriptions)
    if_complete = ident.get('status') == 'completed'
    idtext = 'El Jacobiano físico local reescalado tiene condición ' + _legacy().n(ident['B_temporal']['condition']) + '; el coseno entre columnas beta_f–beta_m es ' + _legacy().n(ident['B_temporal']['column_cosines'][3][4]) + '. Son diagnósticos locales dependientes del escalamiento, no intervalos ni prueba de identificación estructural.' if if_complete else 'Diagnóstico local incompleto: ' + str(ident.get('message', ident.get('status')))
    preservation = summary['historical_preservation']
    text = f"# Tr4: calibración M1 temporal con vacunación inicial nula\n\n## Resultado y alcance científico\n\nSe ejecutó **una única calibración nueva**, M1 temporal de nueve parámetros con Vf0=0 al inicio de 2016. El control es M1-B temporal archivado; no se reajustó. No se ejecutaron M3, M4 ni reconstrucciones anteriores a 2016.\n\nEl candidato nuevo procede del inicio **{selected[_legacy().ARMS[1]]['label']}**; convergencia conjunta: **{selected[_legacy().ARMS[1]]['converged']}**. La reducción relativa de J_bal frente al archivo es **{improvement:.3f} %** (un valor negativo indicaría empeoramiento). Todos los años 2016–2023 participaron: es un **ajuste descriptivo, sin validación temporal independiente**. Convergencia no implica óptimo global, identificación ni plausibilidad epidemiológica.\n\n{objective_table}\n\nSe conservan las 31 observaciones, CC 2016 ausente, escalas, pesos 1.0/0.3/1.5 y J_bal. Los cuatro acumuladores anuales son integrales de los flujos originales por el denominador Pob_F; no prevalencias ni incrementos netos de stocks. No se añadieron prevalencias, observaciones masculinas sintéticas o penalizaciones. J_raw y J_uniform son descriptivos y no seleccionaron el candidato.\n\n## Implementación y reproducibilidad\n\nEl módulo nuevo [zero_initial_vaccination_calibration.py]({rel(_legacy().z.ROOT / 'src/hpv/models/tr4/zero_initial_vaccination_calibration.py')}) prepara entradas mediante una sustitución explícita de Conditioning.vf0 por cero y conserva las demás entradas. Las transformaciones y las rutinas de optimización son las originales de M1-B, con el nuevo balance R=0.999682. No se editaron defaults centrales ni los módulos históricos. Los evaluadores y cachés pertenecen al experimento nuevo.\n\nLos seis vectores físicos se leyeron del common_configuration.json archivado (SHA-256 {_legacy().z.CONFIG_SHA}); las coordenadas internas se recalcularon. LSODA, demografía constant_population_differentiated, vacunación quinquenio_15_19, calendarios, cierres de 2021/2023 y eficacia siguen iguales. La vacunación se aplica desde el primer intervalo de 2016; no existe preintegración ni pulso inicial. Cf0=0.000318 e Im0=0.05 conservan condición externa; If0/L0/H0 fueron libres.\n\nDirectorio nuevo: `{output}`. Copia de referencia en M1_B_reference, con manifiesto verificable. Los detalles del contrato aprobado están en [la revisión científica]({rel(_legacy().z.CONTRACT)}). Versiones, semillas, observaciones, escalas, pesos, nodos, fuentes y protocolo congelado se guardaron en el directorio.\n\n## Parámetros y condiciones iniciales\n\n{param_table}\n\n{initial_table}\n\nIf es infección femenina fuera de L/H; el reservorio femenino transmisible es Bf=If+L+H. La referencia preliminar 2.4 % no se fijó ni se convirtió en pseudoobservación. If0 nuevo={_legacy().n(theta[_legacy().ARMS[1]][0])}. Si es muy inferior a las tolerancias de estado, sus últimos decimales carecen de interpretación epidemiológica; debe leerse como solución próxima al borde, sin afirmar ausencia real de infección. No se impuso un mínimo posterior para alejarlo del cero.\n\n## Ajuste, magnitudes y cambios de dirección\n\n{metric_table}\n\nDescomposición por periodos e indicador en objective_period_contributions.csv; errores y métricas en metrics_by_indicator_period.csv. Las contribuciones de los tres periodos de ponderación suman J_bal; los periodos por bloques de beta son vistas adicionales y no deben sumarse a los anteriores.\n\n{direction_table}\n\nConcordancia total de signos: referencia {total_direction[_legacy().ARMS[0]][0]}/{total_direction[_legacy().ARMS[0]][1]}, nuevo {total_direction[_legacy().ARMS[1]][0]}/{total_direction[_legacy().ARMS[1]][1]}. La dirección se declara indeterminada si el cambio no supera dos veces la mayor discrepancia de precisión normal/estricta ({resolution:.4g} casos). Es una resolución numérica, no un criterio clínico ni un residuo adicional. La tabla de cambios incluye errores en magnitud y crecimiento porcentual; acertar el signo no implica reproducir su tamaño.\n\n## Estados, infección y vacunación\n\n{scientific_table}\n\nLos rangos son extremos de la malla guardada, no intervalos de incertidumbre. El punto 2024.0 es exclusivamente el cierre de 2023. Las fuerzas son lambda_f=beta_f Im/Nm y lambda_m=beta_m Bf/Nf; la fuerza residual de vacunadas es 0.07 lambda_f. Un coeficiente grande no es un porcentaje de transmisión por pareja; debe juzgarse también su fuerza efectiva y su efecto sobre Im.\n\nEl stock inicial vacunal cero elimina la incompatibilidad matemática de generar Vf(2016)>0 desde una historia con kf=0 y sin vacunadas iniciales. **No prueba alcanzabilidad histórica de los demás estados.** La vacunación agregada sigue actuando sobre Sf; cambiar Vf0 no resuelve automáticamente la diferencia entre cobertura de cohorte y una tasa homogénea ni valida un máximo elevado de Vf. Se muestran ambos stocks y susceptibles efectivos para examinarlo.\n\nSi siguen presentes If0 próximo a cero, una población masculina alta o progresión rápida H→CC, deben conservarse como objeciones científicas, aun si mejora J_bal. La auditoría anterior explica los contrastes bibliográficos y las diferencias entre estados y registros: [plausibilidad epidemiológica]({rel(_legacy().z.ROOT / 'docs/tr4_epidemiological_plausibility.md')}). No se declara aceptación epidemiológica definitiva del nuevo candidato.\n\n## Progresiones y riesgos competitivos\n\n{prob_table}\n\nPara una persona en If/L/H el 1 de enero se calcula la **primera salida** en ese año. Sea p la progresión, r la recuperación/regresión competidora y df(u)=df(0)+s u según el calendario. Se usa S(u)=exp[−(p+r+df(0))u−s u²/2], F_prog=integral_0^1 p S(u)du y las integrales análogas de r y df; junto con S(1) suman uno. La tabla incluye el calendario dentro del año, no sólo el congelado inicial. El tiempo local 1/(p+r+df(0)) es una referencia con riesgos congelados, no una supervivencia exacta ni tiempo total hasta CC. Las regresiones son L→If y H→L; Cf sólo sale por mortalidad.\n\nLas 48 filas completas están en progression_competing_risks.csv. No se interpreta PL o PrC directamente como porcentaje anual. Cambios de tasas tras reestimación no se consideran evidencia de variación biológica real.\n\n## Identificabilidad, condicionantes y límites\n\n{idtext}\n\nLa incertidumbre de Im0, Cf0, recuperación, regresión, mortalidad, vacunación agregada y definición de casos SICAM no se propagó. La comparación deja libres CI, betas, a2 y progresiones: sus diferencias describen el cambio de condición inicial **permitiendo reestimación**, no el efecto aislado de una intervención real. Un mínimo local y la ponderación pueden redistribuir errores. Los pesos no identifican subregistro ni explican causalmente las diferencias pandémicas.\n\nNo se impusieron cotas epidemiológicas inventadas ni se fijó beta_m para obtener unicidad. Persisten posibles compensaciones If0–PL, L0–PH, H0–PrC y beta_f–beta_m. Una buena coincidencia de trayectorias puede provenir de combinaciones diferentes; no equivale a identificar nueve mecanismos.\n\n## Convergencia, presupuesto y verificaciones\n\n{start_table}\n\nLa búsqueda utilizó {budget['actual_simulations']} integraciones completas de ocho años de un máximo de 6000 y {budget['elapsed_seconds']:.2f} s de 1200; fallos registrados: {budget['failed_simulations']}. Los límites por inicio y bloque fueron 1000 y 10/15/80 evaluaciones. Los archivos start_*.json conservan nfev/njev, mensajes, optimalidad, estados, bloques y causas de terminación; no se interpreta agotamiento como convergencia.\n\nComprobaciones totales: {diagnostics['actual_simulations']}/120 integraciones y {diagnostics['elapsed_seconds']:.2f}/60 s, incluidas las pruebas previas, reproducción del control congelado, verificaciones estrictas y un Jacobiano local. No se hicieron perfiles, MCMC ni sensibilidad amplia. Los ajustes no se repitieron tras ver las métricas.\n\nLas pruebas focalizadas verificaron Vf0 exactamente cero, defaults intactos, semillas físicas, balance/transformaciones, datos/objetivo/calendario, vacunación desde 2016, separación de cachés, continuidad, no negatividad, reinicio de acumuladores y reproducción de referencia. Ver focused_tests.txt y preflight_budget.json.\n\nEl candidato estricto usa rtol=1e-11 y atol=1e-14: error máximo de balance={checks['max_balance_error']:.3g}; mínimo de estados/etapas del solver={checks['min_state']:.3g}; error de cuadratura normalizada={checks['max_quadrature_error_normalized']:.3g}; continuidad de 2022={checks['state_continuity_2022_error']:.3g}. Los extremos de las 64 curvas anuales de ambos modelos coinciden con sus CSV con diferencia máxima {summary['annual_endpoint_error_cases']:.3g} casos. Las probabilidades competidoras suman uno dentro de 1e-12.\n\nSe verificaron sin cambios {preservation['historical_files']} archivos históricos inventariados y {preservation['reference_files']} archivos de referencia copiados. Ver preservation_before.json, reference_manifest.json y preservation_checks.json. No se modificaron MATLAB, Tr6, Tr8, SICAM, ecuaciones o resultados anteriores.\n\n## Figuras y cómo abrirlas\n\nCarpeta completa de Windows:\n\n`{figures}`\n\n{inventory}\n\nEn Visual Studio Code, abrir la raíz del proyecto y navegar a esa carpeta en el Explorador; hacer clic en un PNG para visualizarlo. También puede usarse Ctrl+P y pegar su ruta completa. Para este informe, Ctrl+Shift+V abre la vista previa Markdown con las imágenes incrustadas. No se necesita volver a ejecutar Python para verlas. Los fondos distinguen pesos 1.0, 0.3 y 1.5; la línea vertical de 2019 marca el cambio de beta, no una reinicialización. SICAM en los acumulados es sólo una línea de total anual, nunca una trayectoria mensual inventada; CC 2016 no tiene observación.\n\n{image_text}\n\n## Cierre\n\nEl experimento queda congelado como exploratorio y descriptivo. Vf0=0 se respetó sin cambiar el calendario ni las ecuaciones. Los números anteriores permiten revisar si las tensiones previas disminuyen, persisten o se redistribuyen; una reducción de pérdida no sustituye esa revisión. Se detiene aquí, sin nuevas calibraciones ni reconstrucción anterior a 2016.\n"
    with report_path.open('x', encoding='utf-8') as f:
        f.write(text)
write_report.__module__ = 'hpv.models.tr4.zero_initial_vaccination_report'
