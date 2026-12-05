"""
   SBS - 28/10/2026

   VISUALIZACIÓN DEL DECAIMIENTO DE ANTICUERPOS HPV
   
   Generar y exportar las curvas de anticuerpos de los ocho grupos HPV.

   Procedimiento:
    Utiliza las mediciones experimentales y las K calculadas en waning.py
    para representar curvas exponenciales, intervalos de confianza,
    umbrales de protección y cruces del 1 %.

    Permite comparar las K históricas con las recalculadas y exportar
    figuras PNG, datos CSV y configuraciones JSON.

    Integración:
    Obtiene los cálculos de waning.py y utiliza funciones de hpv.utils
    para estilos gráficos, colores y operaciones auxiliares.

Originales: 
    Matlab/4 - Perdida de inmunidad/CaidaDeAnticuerpos.m,
    f_Graf_CaidaAnticuerpos.m, Auto_CaidaDeAnticuerpos.m y
    f_Graf_CaidaAnticuerposVS.m. 
"""
import argparse                             # Herramientas para interpretar argumentos de la terminal.
import csv                                  # Lectura y escritura de archivos CSV.
from dataclasses import dataclass           # Definición de estructuras para agrupar datos.
from datetime import datetime, timezone     # Fecha y zona horaria para identificar cada ejecución.
import json                                 # Lectura y escritura de archivos JSON.
from pathlib import Path                    # Manejo de rutas y directorios.
from uuid import uuid4                      # Generación de identificadores únicos para las carpetas de resultados.

import numpy as np                          # Operaciones numéricas y manejo de arreglos.

from hpv.parameters import waning as w      # Datos experimentales y cálculos de decaimiento de anticuerpos.
from hpv.utils.colors import hex_to_rgb     # Conversión de colores hexadecimales a valores RGB.
from hpv.utils.numerics import matlab_round # Redondeo numérico compatible con MATLAB.

# Configuración de figuras, estilos y exportación de gráficas.
from hpv.utils.plotting import FigureStyle, create_figure, plotting_style, save_figure

# Fuentes disponibles para seleccionar las constantes de decaimiento K.
# historical: valores antiguos conservados para comparación.
# recalculated: valores estimados nuevamente desde los datos experimentales.
K_SOURCES = ("historical", "recalculated")

# Procedimientos disponibles para generar las gráficas.
# caida: representación principal del decaimiento de anticuerpos.
# auto-compat: representación alternativa de compatibilidad histórica.
WORKFLOWS = ("caida", "auto-compat")

# Colores MATLAB observados en las figuras disponibles; no se cambia la paleta científica.
DATA_COLOR = hex_to_rgb("#D95319")
MODEL_COLOR = hex_to_rgb("#EDB120")
STYLE = FigureStyle(figsize=(10, 6), label_size=16, tick_size=13,
                    legend_size=12, title_size=14, line_width=2, axes_width=.5)

# Agrupa mediciones, curvas, procedencia de K y procedimiento gráfico seleccionado.
@dataclass
class AntibodyPlotData:
    measurements: w.AntibodyMeasurements
    curves: w.LegacyAntibodyCurves
    k_source: str
    workflow: str


# Prepara cálculos existentes con una elección explícita del conjunto de K.
def prepare_data(*, k_source="recalculated", workflow="caida",
                 measurements=None, fit_inputs=None) -> AntibodyPlotData:
    if k_source not in K_SOURCES or workflow not in WORKFLOWS:
        raise ValueError("Seleccione k_source y workflow reconocidos.")
    measured = w.original_measurements() if measurements is None else measurements
    # La rama histórica es una comparación del snapshot antiguo; no el resultado MATLAB actualizado.
    # El ajuste usa A/C hasta 61 meses y B/D hasta 48, antes de la medición posterior al booster.
    rates = (w.legacy_decay_rates_monthly() if k_source == "historical"
             else w.fit_exponential_decay(fit_inputs).K_monthly)
    # Auto usa 7:60; Caida usa 7:150, siempre en meses y con paso mensual.
    times = np.arange(7, 61 if workflow == "auto-compat" else 151, dtype=float)
    curves = w.legacy_antibody_curves(measured, rates, times)
    return AntibodyPlotData(measured, curves, k_source, workflow)


# Escribe etiquetas junto a umbrales ya calculados.
def _horizontal_label(ax, value, text, color):
    ax.text(.995, value, text, color=color, ha="right", va="bottom",
            transform=ax.get_yaxis_transform(), fontsize=10)


# Coloca etiquetas junto a las líneas verticales.
def _vertical_label(ax, value, text, color):
    ax.text(value, .99, text, color=color, rotation=90, ha="left", va="top",
            transform=ax.get_xaxis_transform(), fontsize=10, clip_on=True)


# Dibuja un grupo utilizando resultados previamente preparados.; no recalcula K, curvas ni indicadores.
def plot_antibodies(data: AntibodyPlotData, group="A16", *, style=STYLE):
    if group not in w.GROUPS:
        raise ValueError("Grupo HPV no reconocido.")
    m, c = data.measurements, data.curves
    times = m.td["m" if group[0] in ("A", "B") else "n"]
    values, lower, upper = m.GTM[group], m.ICL[group], m.ICH[group]
    if not (np.shape(times) == np.shape(values) == np.shape(lower) == np.shape(upper)):
        raise ValueError("Mediciones, tiempos e intervalos deben tener la misma forma.")
    if np.shape(c.model[group]) != np.shape(c.t_months):
        raise ValueError("Curva y tiempos deben tener la misma forma.")
    main = data.workflow == "caida"
    # Las llamadas B16/B18 sitúan el booster en 60; la medición final es del mes 61.
    booster = group in ("B16", "B18")
    with plotting_style(style, rc={"font.family": "sans-serif"}):
        fig = create_figure(style, dpi=100)
        fig.set_label(f"{data.workflow}:{group}:K={data.k_source}")
        ax = fig.subplots()
        fig.subplots_adjust(left=.11, right=.98, bottom=.14, top=.9)
        band = ax.fill_between(times, lower, upper, color=(.85,.85,.85),
                               linewidth=0, label="95% IC" if main else "IC 95%")
        band.set_gid("confidence_interval")
        points = ax.scatter(times, values, s=80, color=DATA_COLOR,
                            edgecolors="none", zorder=3,
                            label="Experimental data" if main else "Datos experimentales")
        points.set_gid("experimental_data")
        line, = ax.plot(c.t_months, c.model[group], color=MODEL_COLOR,
                        linewidth=style.line_width, label="Model" if main else "Modelo")
        line.set_gid("antibody_curve")
        ax.set_yscale("log")
        # Aproxima los límites automáticos MATLAB con potencias completas de diez.
        positives = np.concatenate((values, lower, upper, c.model[group],
                                    np.array([c.protect.Down, c.protect.Up, c.protect.Nat])))
        positives = positives[np.isfinite(positives) & (positives > 0)]
        if not len(positives):
            raise ValueError("La escala logarítmica requiere datos positivos.")
        lo, hi = np.floor(np.log10(positives.min())), np.ceil(np.log10(positives.max()))
        ax.set_ylim(10.**lo, 10.**(hi if hi > lo else hi+1))
        ax.set_xlim(min(0., float(np.min(times)), float(c.t_months[0])),
                    max(float(np.max(times)), float(c.t_months[-1])))
        natural = ax.axhline(c.protect.Nat, color="red", linestyle="--",
                             linewidth=style.line_width)
        natural.set_gid("natural_threshold")
        _horizontal_label(ax, c.protect.Nat,
                          "Reduction in the risk of reinfection: 30–36%." if main
                          else "Natural immunity level", "red")
        if main:
            for threshold, text, color in ((c.protect.alpha1[group], "1%", "blue"),
                                           (c.protect.alpha5[group], "5%", (0,.6,0))):
                h = ax.axhline(threshold, color=color, linestyle="--",
                               linewidth=style.line_width)
                h.set_gid("relative_"+text)
                _horizontal_label(ax, threshold, text, color)
            # HPV16 y HPV18 muestran el cruce calculado con el umbral del 1 %.
            # La coordenada está en meses desde el inicio del estudio, no desde el pico.
            if group in c.t_cross_months:
                cross = c.t_cross_months[group]
                v = ax.axvline(cross, color="blue", linestyle="--",
                               linewidth=style.line_width)
                v.set_gid("crossing")
                _vertical_label(ax, cross, "Cross", "blue")
        if booster:
            ax.scatter(60, values[-1], s=150, color=hex_to_rgb("#7E2F8E"),
                       edgecolors="none", zorder=4).set_gid("booster_data")
            ax.axvline(60, color=".3", linestyle="--", linewidth=1).set_gid("booster")
            _vertical_label(ax, 60, "Booster", ".3")
        ax.axvline(7, color=".3", linestyle="--", linewidth=1).set_gid("peak")
        _vertical_label(ax, 7, "Pico", ".3")
        if not booster:
            ax.axvline(float(np.max(times)), color=".3", linestyle="--",
                       linewidth=1).set_gid("last_measurement")
        if main:
            # Se conservan coordenadas en meses: solo las etiquetas muestran años redondeados.
            from matplotlib.ticker import MaxNLocator, FuncFormatter
            ax.xaxis.set_major_locator(MaxNLocator(nbins=4, steps=[1,2,2.5,5,10]))
            ax.xaxis.set_major_formatter(FuncFormatter(
                lambda x, pos: str(int(matlab_round(x/12)))))
            ax.set_xlabel("Time (years)")
            ax.set_ylabel("GTM (EU/ml)")
            name = (f"{group[0]} (HPV {group[1:]})" if group[0] in ("A","B")
                    else f"grupo {group[0]} (HPV {group[1:]})")
            ax.set_title("Antibody decline in group "+name, fontweight="bold")
            detectable = ax.axhspan(c.protect.Down, c.protect.Up,
                                    facecolor=(1,.85,.85), alpha=.4,
                                    edgecolor="none", zorder=-1, label="Detectable range")
            detectable.set_gid("detectable_range")
            ax.legend(handles=[detectable, band, points, line], loc="upper right",
                      framealpha=1, fancybox=False, edgecolor=".2")
        else:
            ax.set_xlabel("Tiempo (meses)")
            ax.set_ylabel("GTM (¿Unidades ELISA?)")
            ax.set_title(f"Caída de anticuerpos del grupo {group[0]} (HPV {group[1:]})")
            ax.legend(handles=[band, points, line], loc="best",
                      framealpha=1, fancybox=False)
        ax.grid(True, which="major", color=".85", linewidth=.6)
        ax.grid(True, which="minor", axis="y", color=".82", linestyle=":", linewidth=.5)
    return fig


# Verifica que las dos variantes HPV usen exactamente los mismos datos y tiempos.
def _check_comparison_inputs(historical, recalculated):
    if historical.k_source != "historical" or recalculated.k_source != "recalculated":
        raise ValueError("La comparación requiere K históricas y recalculadas, en ese orden.")
    if historical.workflow != recalculated.workflow:
        raise ValueError("Ambas curvas deben usar el mismo procedimiento.")
    times = np.asarray(historical.curves.t_months, dtype=float)
    other = np.asarray(recalculated.curves.t_months, dtype=float)
    if (times.ndim != 1 or not times.size or not np.all(np.isfinite(times))
            or not np.array_equal(times, other) or np.any(np.diff(times) <= 0)):
        raise ValueError("Ambas curvas requieren una malla temporal idéntica, finita y creciente.")
    if historical.measurements.t_peak_months != recalculated.measurements.t_peak_months:
        raise ValueError("Ambas variantes deben conservar el mismo origen temporal del pico.")
    for kind in ("GTM", "ICL", "ICH", "td"):
        first, second = getattr(historical.measurements, kind), getattr(recalculated.measurements, kind)
        if set(first) != set(second) or any(not np.array_equal(first[g], second[g]) for g in first):
            raise ValueError("Los datos experimentales deben ser idénticos entre variantes.")
    for g in w.GROUPS:
        for data in (historical, recalculated):
            values = np.asarray(data.curves.model[g], dtype=float)
            if values.shape != times.shape or not np.all(np.isfinite(values)):
                raise ValueError(f"Curva no finita o dimensión incompatible para {g}.")
            if not np.isfinite(data.curves.K_monthly[g]):
                raise ValueError(f"K no finita para {g}.")
    return times


# Compara parámetros K y diferencias de curvas HPV sin declarar una variante verdadera.
def compare_antibody_curves(historical, recalculated):
    """
    Ocho grupos; diferencias en escala original EU/mL, no en logaritmos.

    MAE y RMSE son promedios sobre los puntos evaluados, sin ponderación temporal.
    El porcentaje de K usa abs(K histórica) como denominador; cero devuelve None.
    El mes máximo es un máximo muestreado; en empate se conserva el primero.
    """
    times = _check_comparison_inputs(historical, recalculated)
    rows = []
    for g in w.GROUPS:
        kh = float(historical.curves.K_monthly[g])
        kr = float(recalculated.curves.K_monthly[g])
        difference = (np.asarray(recalculated.curves.model[g], dtype=float)
                      - np.asarray(historical.curves.model[g], dtype=float))
        absolute = np.abs(difference)
        maximum_index = int(np.argmax(absolute))
        k_absolute = abs(kr-kh)
        rows.append({
            "group": g,
            "K_historical_month_inverse": kh,
            "K_recalculated_month_inverse": kr,
            "K_absolute_error_month_inverse": k_absolute,
            "K_relative_error_percent": 100*k_absolute/abs(kh) if kh != 0 else None,
            "curve_mae_EU_per_mL": float(np.mean(absolute)),
            "curve_rmse_EU_per_mL": float(np.sqrt(np.mean(difference**2))),
            "curve_max_absolute_difference_EU_per_mL": float(absolute[maximum_index]),
            "max_difference_month": float(times[maximum_index]),
            "evaluation_points": int(times.size),
            "start_month": float(times[0]),
            "end_month": float(times[-1]),
        })
    return rows


# Presenta por separado errores relativos de K y diferencias absolutas de curvas HPV.
def format_comparison(rows):
    lines = [
        "Comparación de variantes: K histórica es referencia de cálculo, no valor verdadero.",
        "Grupo  K_hist[mes^-1] K_recalc[mes^-1] |dK|[mes^-1] Err.K[%] MAE[EU/mL] RMSE[EU/mL] Max[EU/mL] Mes",
    ]
    for row in rows:
        percentage = row["K_relative_error_percent"]
        percent_text = "n/d" if percentage is None else f"{percentage:.4f}"
        lines.append(
            f'{row["group"]:5} {row["K_historical_month_inverse"]:14.10f} '
            f'{row["K_recalculated_month_inverse"]:16.10f} '
            f'{row["K_absolute_error_month_inverse"]:13.10f} {percent_text:>8} '
            f'{row["curve_mae_EU_per_mL"]:10.4f} {row["curve_rmse_EU_per_mL"]:11.4f} '
            f'{row["curve_max_absolute_difference_EU_per_mL"]:10.4f} '
            f'{row["max_difference_month"]:g}')
    lines.append("MAE/RMSE/máximo: diferencias entre curvas, no errores frente a observaciones.")
    return "\n".join(lines)


# Superpone curvas HPV ya calculadas, identificando la K usada en cada leyenda.
def plot_comparison(historical, recalculated, group="A16", *, style=STYLE):
    times = _check_comparison_inputs(historical, recalculated)
    if group not in w.GROUPS:
        raise ValueError("Grupo HPV no reconocido.")
    if any(np.any(np.asarray(data.curves.model[group]) <= 0)
           for data in (historical, recalculated)):
        raise ValueError("La gráfica logarítmica requiere curvas positivas.")
    with plotting_style(style):
        fig = create_figure(style, dpi=100)
        fig.set_label(f"{historical.workflow}:{group}:K=historical_vs_recalculated")
        ax = fig.subplots()
        fig.subplots_adjust(left=.11, right=.98, bottom=.14, top=.9)
        for data, color, linestyle, name in (
                (historical, MODEL_COLOR, "-", "histórica"),
                (recalculated, hex_to_rgb("#0072BD"), "--", "recalculada")):
            k = data.curves.K_monthly[group]
            line, = ax.plot(times, data.curves.model[group], color=color, linestyle=linestyle,
                            label=f"K {name} = {k:.8f} mes^-1")
            line.set_gid("curve_"+data.k_source)
        ax.set(xlabel="Tiempo (meses)", ylabel="GTM (EU/mL)", yscale="log",
               title=f"Comparación de curvas HPV: {group}")
        ax.legend(loc="best", framealpha=1, fancybox=False)
        ax.grid(True, which="major", color=".85")
    return fig


# Exporta una ejecución independiente sin sobrescribir carpetas o figuras anteriores.
def export_run(*, groups=("A16",), k_source="recalculated", workflow="caida",
               output="results/antibodies", dpi=300, compare=False, overlay=False):
    if not groups or any(g not in w.GROUPS for g in groups):
        raise ValueError("Seleccione al menos un grupo HPV válido.")
    if k_source not in (*K_SOURCES, "both"):
        raise ValueError("Conjunto de K no reconocido.")
    if not np.isfinite(dpi) or dpi <= 0:
        raise ValueError("dpi debe ser positivo y finito.")
    sources = K_SOURCES if k_source == "both" else (k_source,)
    datasets = [prepare_data(k_source=s, workflow=workflow) for s in sources]
    comparison_rows = None
    comparison_pair = None
    if compare or overlay:
        # Reutiliza los cálculos ya preparados y obtiene solo la variante faltante.
        available = {data.k_source: data for data in datasets}
        for source in K_SOURCES:
            if source not in available:
                available[source] = prepare_data(k_source=source, workflow=workflow)
        comparison_pair = (available["historical"], available["recalculated"])
        comparison_rows = compare_antibody_curves(*comparison_pair)
    run = Path(output)/("run_"+datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S_%fZ")+"_"+uuid4().hex[:8])
    run.mkdir(parents=True, exist_ok=False)
    records = []
    for data in datasets:
        for group in dict.fromkeys(groups):
            fig = plot_antibodies(data, group)
            name = f"{workflow}_{group}_K-{data.k_source}.png"
            save_figure(fig, run/name, dpi=dpi, metadata={
                "Title": name, "Description": json.dumps({
                    "K_source": data.k_source, "K_monthly": data.curves.K_monthly[group],
                    "workflow": workflow}, ensure_ascii=False)})
            fig.clear()
        # Los archivos de resultados identifican el calendario del estudio, no tiempo desde el pico.
        records.append({"k_source": data.k_source, "K_monthly": data.curves.K_monthly,
                        "time_reference": "months_since_study_start",
                        "P_reference_month": data.measurements.t_peak_months,
                        "t_months": data.curves.t_months.tolist(),
                        "crossing_months": data.curves.t_cross_months,
                        "measurements": {g: {"times_months": data.measurements.td["m" if g[0] in ("A","B") else "n"].tolist(),
                                             "GTM": data.measurements.GTM[g].tolist(),
                                             "ICL": data.measurements.ICL[g].tolist(),
                                             "ICH": data.measurements.ICH[g].tolist()} for g in groups}})
    with (run/"curves.csv").open("x", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(("k_source","group","time_months","time_years","GTM_model"))
        for data in datasets:
            for g in dict.fromkeys(groups):
                writer.writerows((data.k_source,g,float(t),float(y),float(a))
                                  for t,y,a in zip(data.curves.t_months,data.curves.t_years,data.curves.model[g]))
    comparison_info = None
    if comparison_rows is not None:
        # El CSV siempre incluye los ocho grupos, aunque se dibuje solo una selección.
        with (run/"comparison.csv").open("x", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=list(comparison_rows[0]))
            writer.writeheader()
            writer.writerows(comparison_rows)
        comparison_info = {
            "csv": "comparison.csv", "groups": list(w.GROUPS),
            "t_months": comparison_pair[0].curves.t_months.tolist(),
            "K_monthly": {data.k_source: data.curves.K_monthly for data in comparison_pair},
            "curve_units": "EU/mL", "K_units": "month^-1",
            "relative_K_reference": "abs(historical K); not assumed true",
            "curve_metrics": "linear-scale pointwise differences; not residuals to measurements",
            "maximum_policy": "first sampled month in a tie; not a continuous-time maximum",
            "undefined_K_relative_error": "empty CSV field if historical K is zero",
            "overlay": bool(overlay),
        }
        if overlay:
            for group in dict.fromkeys(groups):
                fig = plot_comparison(*comparison_pair, group)
                name = f"{workflow}_{group}_K-comparison.png"
                save_figure(fig, run/name, dpi=dpi, metadata={
                    "Title": name, "Description": json.dumps({
                        "K_sources": list(K_SOURCES),
                        "K_monthly": {data.k_source: data.curves.K_monthly[group]
                                      for data in comparison_pair}}, ensure_ascii=False)})
                fig.clear()
    with (run/"configuration.json").open("x", encoding="utf-8") as handle:
        json.dump({"workflow": workflow, "groups": list(dict.fromkeys(groups)), "dpi": dpi,
                   "datasets": records, "comparison": comparison_info, "notes": [
                       "Recalculated K with month-61 measurements are the default; historical K are an archived comparison only.",
                       "Los ocho grupos HPV usan cruces con protect.alpha1 (1 %), en meses desde el inicio del estudio.",
                       "All curves use study months: P is measured at month 7; C/D have no fictitious baseline measurement.",
                       "auto-compat uses the nine-argument VS helper; the current Auto call is incompatible.",
                       "Rendering, automatic limits and tick locations are approximations; no exact visual equivalence claim."
                   ]}, handle, indent=2, ensure_ascii=False)
    return run


# Coordina la selección explícita de grupos, K y exportación desde la terminal.
# Interpreta las opciones de terminal, ejecuta la exportación y muestra sus resultados
def main(argv=None):
    parser = argparse.ArgumentParser(description="Figuras originales de anticuerpos HPV y variante de K recalculada.")
    parser.add_argument("--groups", nargs="+", default=["A16"], choices=(*w.GROUPS,"all"))
    parser.add_argument("--k-source", default="recalculated", choices=(*K_SOURCES,"both"))
    parser.add_argument("--workflow", default="caida", choices=WORKFLOWS)
    parser.add_argument("--output", default="results/antibodies")
    parser.add_argument("--dpi", type=float, default=300)
    parser.add_argument("--compare", action="store_true",
                        help="Exporta comparison.csv para los ocho grupos y muestra la tabla.")
    parser.add_argument("--overlay", action="store_true",
                        help="Añade figuras superpuestas para los grupos seleccionados; implica --compare.")
    args = parser.parse_args(argv)
    groups = w.GROUPS if "all" in args.groups else tuple(args.groups)
    run = export_run(groups=groups, k_source=args.k_source, workflow=args.workflow,
                     output=args.output, dpi=args.dpi, compare=args.compare, overlay=args.overlay)
    print(f"Figuras HPV guardadas en: {run.resolve()}")
    print(f"Procedimiento: {args.workflow}; K: {args.k_source}")
    if args.compare or args.overlay:
        with (run/"comparison.csv").open(newline="", encoding="utf-8") as handle:
            rows = list(csv.DictReader(handle))
        for row in rows:
            for key in row:
                if key != "group":
                    row[key] = float(row[key]) if row[key] else None
        print(format_comparison(rows))
        print(f"Comparación numérica: {(run/'comparison.csv').resolve()}")
    return 0

# Ejecuta la interfaz de terminal únicamente cuando este archivo
# se inicia directamente, no cuando se importa desde otro módulo.
# main() procesa las opciones, genera las figuras y exporta resultados.
# SystemExit comunica al sistema el código de salida de main().
if __name__ == "__main__":
    raise SystemExit(main())

# # END # #