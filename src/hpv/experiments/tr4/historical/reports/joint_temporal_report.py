"""Informe descriptivo de artefactos de calibración temporal de Tr4.

Importar este módulo no lee resultados, integra ecuaciones ni ajusta parámetros.
``write_report`` utiliza exclusivamente los artefactos guardados por el calibrador.
Las figuras son nuevas; la actualización del informe autorizado conserva primero
una copia literal de su versión anterior dentro de la ejecución nueva.
"""
from pathlib import Path
import csv
import json
import math
import os


PARAMETERS = ("If0", "L0", "H0", "beta_f", "beta_m", "PL", "PH", "PrC")
INDICATORS = ("HPV_f", "LSIL", "HSIL", "CC")
STATES = ("Sf", "Vf", "If", "L", "H", "Cf", "Sm", "Im")
ARTIFACTS = (
    "configuration.json", "multistart.json", "selected_solution.json",
    "metrics_training.json", "metrics_validation.json",
    "annual_predictions_2016_2023.csv", "trajectories.csv",
    "scientific_diagnostics.json", "identifiability.json",
    "numerical_checks.json", "validation_freeze_check.json",
)


def _float(value):
    try:
        return float(value)
    except (TypeError, ValueError):
        return float("nan")


def _number(value, digits=8):
    if isinstance(value, bool):
        return "Sí" if value else "No"
    numeric = _float(value)
    if math.isnan(numeric):
        return "—"
    if math.isinf(numeric):
        return "∞" if numeric > 0 else "−∞"
    return f"{numeric:.{digits}g}"


def _cell(value):
    return str(value).replace("|", "\\|").replace("\r", " ").replace("\n", " ")


def _table(header, rows):
    return "\n".join([
        "| " + " | ".join(map(_cell, header)) + " |",
        "| " + " | ".join("---" for _ in header) + " |",
        *("| " + " | ".join(map(_cell, row)) + " |" for row in rows),
    ])


def _compact(value):
    if isinstance(value, (dict, list, tuple)):
        return json.dumps(value, ensure_ascii=False, default=str)
    if value is None:
        return "No registrado"
    if isinstance(value, bool):
        return "Sí" if value else "No"
    return str(value)


def _flatten(value, prefix=""):
    rows = []
    if isinstance(value, dict):
        for key, item in value.items():
            label = f"{prefix}.{key}" if prefix else str(key)
            rows.extend(_flatten(item, label))
    else:
        rows.append((prefix, _compact(value)))
    return rows


def _link(path, report_path):
    relative = os.path.relpath(Path(path).resolve(), report_path.parent.resolve())
    return relative.replace("\\", "/")


def _read_json(source, name):
    with (source / name).open(encoding="utf-8-sig") as handle:
        return json.load(handle)


def _read_csv(source, name):
    with (source / name).open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def _candidate_vector(record, names):
    theta = record.get("theta")
    if isinstance(theta, dict):
        return [_float(theta.get(name)) for name in names]
    if isinstance(theta, (list, tuple)) and len(theta) == len(names):
        return [_float(value) for value in theta]
    return None


def _year_set(values):
    """Acepta un calendario explícito o dos extremos inclusivos guardados."""
    years = [int(value) for value in values]
    if len(years) == 2 and years[1] > years[0] + 1:
        return set(range(years[0], years[1] + 1))
    return set(years)


def _finite_candidates(records, names):
    result = []
    for record in records:
        vector = _candidate_vector(record, names)
        if (math.isfinite(_float(record.get("J"))) and vector is not None
                and all(math.isfinite(value) for value in vector)):
            result.append(record)
    return result


def _csv_errors(annual, years, indicator):
    values = []
    for row in annual:
        observed = _float(row.get("observed"))
        predicted = _float(row.get("predicted"))
        if (int(row["year"]) in years and row["indicator"] == indicator
                and math.isfinite(observed) and observed > 0
                and math.isfinite(predicted)):
            values.append(abs(predicted - observed) / observed)
    return values


def _metric_rows(metrics, annual, years):
    rows = []
    for name in INDICATORS:
        item = metrics.get(name, {})
        errors = _csv_errors(annual, years, name)
        rows.append([
            name, item.get("n", len(errors)), _number(item.get("RMSE")),
            _number(item.get("MAE")), _number(item.get("NRMSE")),
            _number(item.get("NMAE")),
            _number(100 * sum(errors) / len(errors) if errors else None),
            _number(100 * max(errors) if errors else None),
        ])
    return rows


def _family_tables(candidates, names):
    if not candidates:
        return "No hay candidatas con objetivo y parámetros finitos registrados."
    best = min(_float(record["J"]) for record in candidates)
    sections = []
    for margin in (0.01, 0.05):
        members = [record for record in candidates
                   if _float(record["J"]) <= best * (1 + margin)]
        converged = [record for record in members if record.get("success") is True]
        rows = []
        for index, name in enumerate(names):
            values = [_candidate_vector(record, names)[index] for record in members]
            values_c = [_candidate_vector(record, names)[index] for record in converged]
            rows.append([
                name, _number(min(values)), _number(max(values)),
                _number(min(values_c) if values_c else None),
                _number(max(values_c) if values_c else None),
            ])
        labels = ", ".join(str(record.get("label", "sin etiqueta")) for record in members)
        sections.append(
            f"Dentro del {100 * margin:g}% del menor J de entrenamiento: "
            f"{len(members)} registros, {len(converged)} declarados convergidos. "
            f"Etiquetas: {labels}.\n\n" + _table(
                ["Parámetro", "Mínimo, todos", "Máximo, todos",
                 "Mínimo, convergidos", "Máximo, convergidos"], rows))
    return "\n\n".join(sections)


def _figures(source, annual, trajectories, selected, diagnostics, names):
    """Crea figuras estáticas a partir de tablas, sin reevaluar el modelo."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    directory = source / "figures"
    directory.mkdir(exist_ok=False)
    paths = []

    def save(fig, stem):
        try:
            for extension in ("png", "pdf"):
                path = directory / f"{stem}.{extension}"
                fig.savefig(path, dpi=180, bbox_inches="tight")
                paths.append(path)
        finally:
            plt.close(fig)

    selected_status = ("convergencia declarada" if selected.get("converged")
                       else "sin convergencia declarada")
    fig, axes = plt.subplots(2, 2, figsize=(12, 8), constrained_layout=True)
    for ax, indicator in zip(axes.flat, INDICATORS):
        rows = sorted((row for row in annual if row["indicator"] == indicator),
                      key=lambda row: int(row["year"]))
        ax.axvspan(2022, 2023.45, color="tab:orange", alpha=.08)
        ax.axvline(2022, color="0.4", linestyle="--", linewidth=1,
                   label="Inicio de validación")
        ax.plot([int(row["year"]) for row in rows],
                [_float(row["predicted"]) for row in rows],
                "o-", color="tab:blue", markersize=4,
                label="Modelo congelado")
        for years, marker, color, label in (
            (range(2016, 2022), "s", "black", "SICAM: entrenamiento"),
            (range(2022, 2024), "D", "tab:orange", "SICAM: validación"),
        ):
            measured = [row for row in rows if int(row["year"]) in years
                        and math.isfinite(_float(row.get("observed")))]
            ax.plot([int(row["year"]) for row in measured],
                    [_float(row["observed"]) for row in measured],
                    marker, color=color, markersize=5, label=label)
        ax.set(title=indicator, xlabel="Año", ylabel="Casos nuevos anuales equivalentes",
               xlim=(2015.6, 2023.45), xticks=list(range(2016, 2024)))
        ax.tick_params(axis="x", rotation=45)
        ax.grid(alpha=.2)
        ax.legend(fontsize=7)
    fig.suptitle(f"Tr4: incidencias anuales; {selected_status}")
    save(fig, "annual_incidence")

    fig, axes = plt.subplots(4, 2, figsize=(12, 12), constrained_layout=True)
    time = [_float(row.get("year")) for row in trajectories]
    for ax, state in zip(axes.flat, STATES):
        ax.axvspan(2022, 2024, color="tab:orange", alpha=.08)
        ax.axvline(2022, color="0.4", linestyle="--", linewidth=1)
        ax.plot(time, [_float(row.get(state)) for row in trajectories], color="tab:blue")
        ax.set(title=state, xlabel="Año", ylabel="Stock normalizado")
        ax.grid(alpha=.2)
    fig.suptitle("Tr4: stocks de la trayectoria seleccionada; no son incidencias SICAM")
    save(fig, "compartment_stocks")

    fig, axes = plt.subplots(1, 2, figsize=(13, 5), constrained_layout=True)
    singular = [_float(value) for value in diagnostics.get("singular_values", [])]
    shown = [(index + 1, value) for index, value in enumerate(singular)
             if math.isfinite(value) and value > 0]
    if shown:
        axes[0].semilogy(*zip(*shown), "o-", color="tab:blue")
    axes[0].set(title="Valores singulares del Jacobiano escalado",
                xlabel="Índice singular", ylabel="Valor singular")
    axes[0].grid(alpha=.2)
    matrix = diagnostics.get("column_cosines", [])
    if len(matrix) == len(names) and all(len(row) == len(names) for row in matrix):
        shown_matrix = [[_float(value) for value in row] for row in matrix]
        plotted = axes[1].imshow(shown_matrix, vmin=-1, vmax=1, cmap="coolwarm")
        axes[1].set_xticks(range(len(names)), names, rotation=45, ha="right")
        axes[1].set_yticks(range(len(names)), names)
        axes[1].set_title("Cosenos de columnas; no correlaciones de estimadores")
        fig.colorbar(plotted, ax=axes[1], shrink=.85)
    else:
        axes[1].text(.5, .5, "Matriz de cosenos no disponible", ha="center", va="center")
        axes[1].set_axis_off()
    save(fig, "local_identifiability")
    return paths


def write_report(source, report_path):
    """Lee artefactos reales y devuelve las rutas del MD y seis figuras nuevas.

    Esta función no selecciona ni modifica parámetros, ni usa la validación para
    escoger candidatas. ``source/figures`` debe ser un destino nuevo. Se permite
    actualizar ``tr4_joint_calibration_results.md``, conservando antes sus bytes
    en ``source/report_before.md``; otros informes existentes se rechazan.
    Las métricas principales se leen de sus JSON; MAPE y máximo error relativo
    en porcentaje se obtienen de las observaciones/predicciones CSV.
    """
    source, report_path = Path(source), Path(report_path)
    if report_path.exists() and report_path.name != "tr4_joint_calibration_results.md":
        raise FileExistsError(report_path)
    if report_path.exists() and (source / "report_before.md").exists():
        raise FileExistsError(source / "report_before.md")
    if (source / "figures").exists():
        raise FileExistsError(source / "figures")
    missing = [name for name in ARTIFACTS if not (source / name).is_file()]
    if missing:
        raise FileNotFoundError("Missing report artifacts: " + ", ".join(missing))
    configuration = _read_json(source, "configuration.json")
    records = _read_json(source, "multistart.json")
    selected = _read_json(source, "selected_solution.json")
    training = _read_json(source, "metrics_training.json")
    validation = _read_json(source, "metrics_validation.json")
    scientific = _read_json(source, "scientific_diagnostics.json")
    identifiability = _read_json(source, "identifiability.json")
    checks = _read_json(source, "numerical_checks.json")
    freeze = _read_json(source, "validation_freeze_check.json")
    annual = _read_csv(source, "annual_predictions_2016_2023.csv")
    trajectories = _read_csv(source, "trajectories.csv")
    names = tuple(configuration.get("names", PARAMETERS))
    if names != PARAMETERS or not isinstance(records, list):
        raise ValueError("The report requires the declared eight-parameter order and a multistart list")
    if set(selected.get("theta", {})) != set(names):
        raise ValueError("Selected theta must contain the eight named parameters")
    if not annual or not trajectories:
        raise ValueError("Annual predictions and trajectories must be nonempty")
    candidates = _finite_candidates(records, names)
    training_years = _year_set(configuration.get("training_years", range(2016, 2022)))
    validation_years = _year_set(configuration.get("validation_years", range(2022, 2024)))
    if training_years != set(range(2016, 2022)) or validation_years != {2022, 2023}:
        raise ValueError("The report requires training 2016-2021 and validation 2022-2023")
    annual_keys = [(int(row["year"]), row["indicator"]) for row in annual]
    if len(set(annual_keys)) != len(annual_keys):
        raise ValueError("Duplicate annual prediction cells")
    expected = {(year, name) for year in range(2016, 2024) for name in INDICATORS}
    observed_expected = expected - {(2016, "CC")}
    measured = {(int(row["year"]), row["indicator"]) for row in annual
                if math.isfinite(_float(row.get("observed")))}
    if not observed_expected.issubset(set(annual_keys)) or measured != observed_expected:
        raise ValueError("Expected 31 registered female cells, excluding CC 2016")
    if not set(annual_keys).issubset(expected):
        raise ValueError("Unexpected annual prediction cell")
    if any(not math.isfinite(_float(row.get("predicted"))) for row in annual):
        raise ValueError("Nonfinite annual predictions")
    best = min(candidates, key=lambda item: _float(item["J"])) if candidates else None
    converged = [record for record in candidates if record.get("success") is True]
    best_converged = min(converged, key=lambda item: _float(item["J"])) if converged else None
    candidate_rows = []
    for record in records:
        mask = record.get("active_coordinate_mask", record.get("active_mask"))
        active = record.get("active_physical_bounds")
        candidate_rows.append([
            record.get("label", "—"), _number(record.get("J")),
            _number(record.get("success")) if isinstance(record.get("success"), bool) else "No registrado",
            _number(record.get("budget_exhausted")) if isinstance(record.get("budget_exhausted"), bool) else "No registrado",
            record.get("status", "—"), record.get("nfev", "—"),
            record.get("actual_simulations", "—"), _compact(mask), _compact(active),
        ])
    observations_rows = []
    for row in sorted(annual, key=lambda item: (int(item["year"]), INDICATORS.index(item["indicator"]))):
        observed, predicted = _float(row.get("observed")), _float(row.get("predicted"))
        residual = predicted - observed if math.isfinite(observed) else None
        relative = 100 * residual / observed if math.isfinite(observed) and observed > 0 else None
        observations_rows.append([
            row["year"], "Entrenamiento" if int(row["year"]) in training_years else "Validación",
            row["indicator"], _number(observed), _number(predicted),
            _number(residual), _number(abs(residual) if residual is not None else None), _number(relative),
        ])
    initial = scientific.get("initial_state", {})
    reference = scientific.get("bibliographic_initial_reference", {})
    bounds_rows = [
        [name, _number(selected["theta"][name]),
         "Cantidad normalizada" if name.endswith("0") else "año⁻¹"]
        for name in names
    ]
    reference_rows = [
        [name, _number(reference.get(name)), _number(selected["theta"][name])]
        for name in ("If0", "L0", "H0")
    ]
    physiology = [[name, _number(scientific.get(name))]
                  for name in ("Bf0", "lambda_f0", "lambda_m0")]
    physiology.extend([[f"Permanencia inicial {name}, años", _number(value)]
                       for name, value in scientific.get("sojourn_times_years", {}).items()])
    physiology.extend([[f"Primera salida progresiva desde {name} en 1 año", _number(value)]
                       for name, value in scientific.get("first_exit_progression_1y", {}).items()])
    cosine_rows = []
    matrix = identifiability.get("column_cosines", [])
    if len(matrix) == len(names) and all(len(row) == len(names) for row in matrix):
        pairs = [(abs(_float(matrix[i][j])), i, j, _float(matrix[i][j]))
                 for i in range(len(names)) for j in range(i + 1, len(names))
                 if math.isfinite(_float(matrix[i][j]))]
        cosine_rows = [[names[i], names[j], _number(value)]
                       for _, i, j, value in sorted(pairs, reverse=True)[:8]]
    selected_text = ("La candidata seleccionada tiene convergencia declarada."
                     if selected.get("converged") else
                     "**La candidata seleccionada no tiene convergencia declarada; se presenta como resultado exploratorio.**")
    best_text = (f"El menor J finito registrado es {_number(best['J'])}, de `{best.get('label')}` "
                f"(convergencia declarada: {_number(best.get('success'))})." if best else
                "No se registró una candidata con objetivo y parámetros finitos.")
    converged_text = (f"El menor J entre registros declarados convergidos es {_number(best_converged['J'])}, "
                      f"de `{best_converged.get('label')}`." if best_converged else
                      "No hay registros con objetivo finito y convergencia declarada.")
    if freeze.get("matches") is True:
        freeze_text = "El chequeo guardado confirma coincidencia de la configuración/solución congelada antes y después de la validación."
    else:
        freeze_text = "**El chequeo guardado no acredita coincidencia del congelamiento; no puede darse por verificada la separación de validación.**"
    extra_artifacts = tuple(name for name in (
        "input_provenance.json", "candidate_precision_checks.json",
        "selection_freeze_manifest.json", "Im0_dependence.json",
        "training_scales.csv", "candidate_parameters.csv",
        "initial_conditions.csv", "estimated_parameters.csv",
    ) if (source / name).is_file())
    sources_table = _table(["Artefacto", "Archivo"], [
        [name, f"[abrir](<{_link(source / name, report_path)}>)"]
        for name in ARTIFACTS + extra_artifacts
    ])
    previous_report = None
    if report_path.exists():
        previous_report = source / "report_before.md"
        with previous_report.open("xb") as handle:
            handle.write(report_path.read_bytes())
    plot_paths = _figures(source, annual, trajectories, selected, identifiability, names)
    figure_links = {}
    for stem in ("annual_incidence", "compartment_stocks", "local_identifiability"):
        png, pdf = source / "figures" / f"{stem}.png", source / "figures" / f"{stem}.pdf"
        figure_links[stem] = (f"![{stem}](<{_link(png, report_path)}>)\n\n"
                              f"[PNG](<{_link(png, report_path)}>) · [PDF](<{_link(pdf, report_path)}>)")
    metric_header = ["Indicador", "n", "RMSE, casos", "MAE, casos", "NRMSE", "NMAE", "MAPE, %", "Máx. error relativo absoluto, %"]
    objective = configuration.get("objective", "J = Σ_j [Σ_y ((predicción−observación)/s_j)² / n_j], con s_j igual a la media observada del entrenamiento y n_j el número de celdas de entrenamiento del indicador; pesos por serie iguales a uno")
    scales_rows = _read_csv(source, "training_scales.csv") if (source / "training_scales.csv").is_file() else []
    scales_text = (_table(["Indicador", "n entrenamiento", "Escala, casos"], [
        [row.get("indicator"), row.get("n"), _number(row.get("scale_cases"))]
        for row in scales_rows]) if scales_rows else "Consultar las escalas guardadas en configuración/artefactos.")
    freeze_hash = selected.get("freeze_sha256")
    hash_text = (f"Huella global guardada en la solución: `{freeze_hash}`." if freeze_hash else
                 "No se registra una huella global única en la solución; las huellas por archivo aparecen en el chequeo de congelamiento y en su manifiesto cuando está disponible.")
    dependence = (_read_json(source, "Im0_dependence.json")
                  if (source / "Im0_dependence.json").is_file() else None)
    dependence_text = (_table(["Dependencia de Im0", "Resultado registrado"], _flatten(dependence))
                       if dependence is not None else
                       "No se guardó una evaluación adicional de dependencia respecto de Im0.")
    training_count = sum(1 for year, _ in measured if year in training_years)
    validation_count = sum(1 for year, _ in measured if year in validation_years)
    text = f"""# Tr4 — Resultados de calibración conjunta y validación temporal

Fecha del estudio: 9 de noviembre de 2026. Informe generado exclusivamente desde artefactos guardados; no vuelve a integrar, optimizar ni seleccionar parámetros usando validación.

## 1. Resultado y alcance

Candidata seleccionada: **{_compact(selected.get('label'))}**. Objetivo de entrenamiento registrado: **J={_number(selected.get('J'))}**. {selected_text}

Regla de selección registrada: {_compact(selected.get('selection_rule'))}.

{best_text} {converged_text} Estos extremos describen el multistart guardado. La selección final aplica además sus verificaciones estrictas de precisión y utiliza su J reevaluado; un registro finito no queda aprobado numéricamente por figurar en estas tablas. Un final que agotó el presupuesto y un mínimo declarado convergido se distinguen expresamente; ninguno acredita un mínimo global.

Entrenamiento: 2016–2021, {training_count} celdas femeninas registradas. Validación temporal: 2022–2023, {validation_count} celdas. CC 2016 no es una observación y está excluido. Los datos masculinos sintéticos no cuentan como observaciones. Las incidencias HPV16/lesiones se interpretan conforme al supuesto científico de la investigadora; la definición operativa y tipificación documental originales siguen siendo limitaciones.

El diagnóstico no asigna plausibilidad epidemiológica por defecto a una candidata de bajo error. Las CI estimadas no son prevalencias observadas y las referencias bibliográficas son preliminares. `Im0=0.05` permanece condicionado: separar ambas betas o alcanzar un rango numérico completo no elimina esa dependencia externa.

## 2. Configuración, parámetros y condiciones iniciales

Se mantienen las ocho ecuaciones de Tr4, vacunación `quinquenio_15_19`, demografía `constant_population_differentiated` e integración LSODA. El artefacto de configuración es la referencia para calendario, tolerancias, objetivo, condicionantes y presupuesto:

{_table(['Campo', 'Configuración registrada'], _flatten(configuration))}

Parámetros seleccionados:

{_table(['Parámetro', 'Valor', 'Unidad'], bounds_rows)}

Estado inicial guardado; `Sf0` y `Sm0` proceden de los balances:

{_table(['Compartimento', 'Cantidad normalizada'], [[name, _number(initial.get(name))] for name in STATES])}

Contraste de las CI libres con referencias bibliográficas, sin convertir estas en observaciones exactas:

{_table(['CI', 'Referencia preliminar', 'Seleccionada'], reference_rows)}

`Vf0`, `Cf0`, `Im0` y las tasas externas permanecen condicionadas según `configuration.json`; esta decisión corresponde al presente experimento y no excluye su estimación en etapas posteriores. El estado normalizado no debe multiplicarse por una población y presentarse como nuevos casos anuales.

## 3. Ajuste de entrenamiento y evaluación de validación

Objetivo principal: {_compact(objective)}. RMSE y MAE se reproducen de los artefactos; NRMSE y NMAE son divisiones por las medias observadas del entrenamiento, conservadas en validación. MAPE y máximo error relativo de estas tablas se calculan en porcentaje desde el CSV, sin utilizar CC 2016. Las escalas guardadas son:

{scales_text}

### Entrenamiento 2016–2021

{_table(metric_header, _metric_rows(training, annual, training_years))}

### Validación 2022–2023

{_table(metric_header, _metric_rows(validation, annual, validation_years))}

{figure_links['annual_incidence']}

La línea vertical marca el inicio de validación. Los puntos son conteos registrados; las curvas representan integrales anuales de flujos sobre la trayectoria. La predicción CC 2016, si aparece, carece de observación comparable y no participa en el objetivo.

Resultados por año e indicador; error firmado = predicción − observación:

{_table(['Año', 'Fase', 'Indicador', 'Observado', 'Predicho', 'Error firmado', 'Error absoluto', 'Error relativo, %'], observations_rows)}

La validación contiene solo dos años. Su resultado no demuestra generalización a otras poblaciones, estabilidad de parámetros ni efectos causales de vacunación. La caída de 2020 está en entrenamiento; su reproducción no constituye validación externa y no separa por sí sola cambios biológicos de cambios de detección. Deben revisarse los cuatro indicadores y los errores por año, además del objetivo agregado.

## 4. Trayectorias y lectura epidemiológica

{figure_links['compartment_stocks']}

Estos ocho paneles muestran stocks normalizados con escalas propias. No son incidencias SICAM ni observaciones adicionales. Las trayectorias masculinas y vacunales son resultados condicionados del modelo.

Diagnósticos epidemiológicos guardados:

{_table(['Cantidad', 'Valor'], physiology)}

`Bf0=If0+L0+H0` es la carga femenina inicial compuesta del modelo, no una prevalencia conjunta observada. Las fuerzas de infección iniciales `lambda_f0` y `lambda_m0` están en año⁻¹.

Las tasas están en año⁻¹. La permanencia inicial en If/L/H corresponde al inverso de la suma de todos sus riesgos de salida bajo las tasas iniciales; no es el tiempo total hasta cáncer. La probabilidad de primera salida progresiva en un año considera riesgos competitivos con esas tasas congeladas; no es un riesgo vital ni una probabilidad de toda la cadena con regresiones. Las betas son coeficientes: sus fuerzas de infección y los estados que las multiplican también deben examinarse.

Diagnósticos adicionales, reproducidos sin clasificación clínica automática:

{_table(['Campo', 'Valor registrado'], _flatten({key: value for key, value in scientific.items() if key not in ('initial_state', 'bibliographic_initial_reference', 'sojourn_times_years', 'first_exit_progression_1y', 'Bf0', 'lambda_f0', 'lambda_m0')}))}

Una comparación clínica exige compatibilidad entre HPV16, HSIL agregado, CIN2/CIN3, edades y atención/tratamiento. El ajuste no resuelve esas diferencias ni transforma un límite operativo en una cota clínica. El diagnóstico científico previo documenta estas limitaciones.

## 5. Inicios, presupuesto, límites y familias de candidatas

{_table(['Etiqueta', 'J entrenamiento', 'Convergió', 'Agotó presupuesto', 'Estado', 'nfev', 'Simulaciones registradas', 'Máscara de coordenadas', 'Límites físicos registrados'], candidate_rows)}

Mensajes de terminación y registros por bloques:

{_table(['Etiqueta', 'Mensaje', 'Bloques registrados'], [[record.get('label', '—'), _compact(record.get('message')), _compact(record.get('blocks'))] for record in records])}

La máscara de coordenadas no se interpreta automáticamente como un límite epidemiológico físico. Los límites activos deben analizarse en la parametrización registrada. Ausencia de un registro de actividad no equivale a ausencia de fronteras. Una tasa mayor que uno no es una probabilidad inválida; tampoco un valor dentro de una caja de búsqueda queda validado biológicamente.

{_family_tables(candidates, names)}

Los rangos anteriores describen un conjunto finito de finales guardados, incluidos refinamientos que pueden depender de semillas anteriores. No son intervalos de confianza, muestras posteriores ni una prueba de unicidad. Las candidatas no convergidas conservan su condición y la selección de familia utiliza únicamente J de entrenamiento.

## 6. Identificabilidad local, precisión y congelamiento

Rango numérico de máquina registrado: **{_compact(identifiability.get('rank_machine'))}**. Condición del Jacobiano escalado: **{_number(identifiability.get('condition'))}**. Estos diagnósticos dependen de la escala, el punto, las fronteras y los condicionantes; no acreditan identificación estructural, intervalos finitos o separación global de las ocho incógnitas.

{figure_links['local_identifiability']}

Cosenos de mayor magnitud entre columnas, cuando están disponibles:

{_table(['Parámetro 1', 'Parámetro 2', 'Coseno'], cosine_rows)}

Dirección singular más débil y escalas registradas:

{_table(['Campo', 'Valor'], [[key, _compact(identifiability.get(key))] for key in ('parameter_names', 'parameter_scales', 'weakest_direction', 'singular_values', 'ranks_relative')])}

Un coseno cercano a ±1 señala respuestas locales parecidas u opuestas, no una correlación estadística estimada. Deben considerarse las compensaciones CI–progresión y `Im0–beta_f–beta_m`; `Im0` está fijado en este experimento. Serían necesarios perfiles con los restantes parámetros reestimados o información externa adicional si se requieren conclusiones inferenciales sobre esas direcciones.

Dependencia adicional respecto de Im0, cuando se guardó; una perturbación con los otros parámetros congelados no es un perfil ni un intervalo de confianza:

{dependence_text}

Comprobaciones numéricas registradas; se muestran también fallos o precisiones no disponibles, sin sustituirlos por resultados favorables:

{_table(['Comprobación', 'Resultado'], _flatten(checks))}

{freeze_text}

{_table(['Congelamiento', 'Registro'], _flatten(freeze))}

{hash_text} La coincidencia de huellas respalda integridad del artefacto; la exclusión de validación del objetivo y de la selección debe comprobarse además en el protocolo, configuración y ejecución.

## 7. Interpretación, límites y siguientes decisiones

El resultado constituye una calibración exploratoria condicionada. Debe valorarse conjuntamente el ajuste de las cuatro series, los años con discrepancias, las tasas y CI, las fronteras, la terminación del optimizador y la precisión de integración. No se declara un ajuste aceptable ni parámetros epidemiológicamente plausibles únicamente por el valor de J.

Las cuestiones pendientes incluyen definición operativa SICAM, especificidad documental por genotipo, población de referencia, alteraciones de detección en 2020, información masculina independiente y compatibilidad clínica de estados/regresiones. La referencia bibliográfica de CI puede orientar contrastes posteriores; no obliga a conservar sus valores ni autoriza interpretar la estimación como una observación nueva.

No se deben modificar parámetros después de consultar validación para mejorar esas ocho celdas y conservar la denominación de validación del mismo experimento. Una extensión del bloque libre, cambio de cotas científicas u operador de observación corresponde a otro protocolo explícito. Este generador no ejecuta calibraciones adicionales, MCMC ni proyecciones nuevas.

## 8. Trazabilidad y artefactos

{sources_table}

Las figuras PNG y PDF se producen directamente a partir de predicciones, trayectorias y diagnósticos guardados. No se importan módulos de optimización ni simulación para generar este informe. Los resultados anteriores no se sobrescriben; cuando se actualiza el informe autorizado, su versión anterior se conserva literalmente en `report_before.md` dentro de esta ejecución.
"""
    report_path.parent.mkdir(parents=True, exist_ok=True)
    with report_path.open("w" if previous_report else "x", encoding="utf-8", newline="\n") as handle:
        handle.write(text)
    return {"report": str(report_path), "figures": [str(path) for path in plot_paths],
            "previous_report": str(previous_report) if previous_report else None}



# Preserve original qualified names for public APIs and historical pickle lookup.
_float.__module__ = 'hpv.models.tr4.joint_temporal_report'
_number.__module__ = 'hpv.models.tr4.joint_temporal_report'
_cell.__module__ = 'hpv.models.tr4.joint_temporal_report'
_table.__module__ = 'hpv.models.tr4.joint_temporal_report'
_compact.__module__ = 'hpv.models.tr4.joint_temporal_report'
_flatten.__module__ = 'hpv.models.tr4.joint_temporal_report'
_link.__module__ = 'hpv.models.tr4.joint_temporal_report'
_read_json.__module__ = 'hpv.models.tr4.joint_temporal_report'
_read_csv.__module__ = 'hpv.models.tr4.joint_temporal_report'
_candidate_vector.__module__ = 'hpv.models.tr4.joint_temporal_report'
_year_set.__module__ = 'hpv.models.tr4.joint_temporal_report'
_finite_candidates.__module__ = 'hpv.models.tr4.joint_temporal_report'
_csv_errors.__module__ = 'hpv.models.tr4.joint_temporal_report'
_metric_rows.__module__ = 'hpv.models.tr4.joint_temporal_report'
_family_tables.__module__ = 'hpv.models.tr4.joint_temporal_report'
_figures.__module__ = 'hpv.models.tr4.joint_temporal_report'
write_report.__module__ = 'hpv.models.tr4.joint_temporal_report'

from hpv.utils.result_paths import PROJECT_ROOT

def _legacy_main():
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', required=True, type=Path)
    parser.add_argument('--report', required=True, type=Path)
    arguments = parser.parse_args()
    result = write_report(arguments.source, arguments.report)
    print(json.dumps(result, ensure_ascii=False))

if __name__ == "__main__":
    _legacy_main()
