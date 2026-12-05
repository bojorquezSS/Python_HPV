"""Compare the fixed selected Tr4 F1/G candidates with the 31 SICAM observations."""
import argparse
import csv
from io import BytesIO, StringIO
from pathlib import Path

import numpy as np

from .selected_simulation import ROOT, load_candidate, simulate_candidate


OUTPUT = Path("results/Tr4/calibracion/F1_G_vs_SICAM")
FIGURE_NAME = "comparison_F1_G_SICAM.png"
COLORS = {"F1": "#0072B2", "G": "#D55E00"}


def _require_empty(destination):
    if destination.exists() and (
        not destination.is_dir() or any(destination.iterdir())
    ):
        raise FileExistsError(
            "El destino ya contiene archivos o entradas; no se sobrescribirÃ¡: "
            + str(destination)
        )


def _validate_prediction(candidate, result):
    """Check existing annual accumulators and quadrature without new integration."""
    obs = candidate["inputs"].observations
    counts = np.asarray(result["counts"])
    if counts.shape != (8, 4) or not np.isfinite(counts).all() or np.any(counts < 0):
        raise ValueError("Se requieren 32 predicciones anuales finitas y no negativas")
    states = np.asarray(result["states"])
    if (
        states.ndim != 2 or states.shape[1] != 8
        or not np.isfinite(states).all() or np.any(states < -1e-10)
    ):
        raise ValueError("Estados de simulaciÃ³n invÃ¡lidos")
    selected = candidate["scientific_configuration"]["candidates"][candidate["calibration"]]
    theta = [selected["parameters"][name] for name in candidate["module"].NAMES]
    if not np.array_equal(candidate["theta"], theta) or not np.array_equal(
        states[0], selected["initial_state"]
    ):
        raise ValueError("Los parÃ¡metros o el estado inicial seleccionado cambiaron")
    curves = np.asarray(result["annual_curves"])
    if curves.ndim != 2 or curves.shape[1] != 6 or not np.isfinite(curves).all():
        raise ValueError("Acumuladores anuales invÃ¡lidos")
    for i, year in enumerate(obs.years):
        annual = curves[curves[:, 0] == year, 2:]
        if (
            len(annual) < 2 or not np.array_equal(annual[0], np.zeros(4))
            or not np.array_equal(annual[-1], counts[i])
            or np.any(np.diff(annual, axis=0) < -1e-7)
        ):
            raise ValueError(f"Acumuladores y predicciones inconsistentes en {year}")
    error = result["checks"]["max_quadrature_error_normalized"]
    if not np.isfinite(error) or error >= 1e-8:
        raise ValueError("La cuadratura no confirma las incidencias anuales")


def _prediction_csv(candidate, result):
    """Export the engine's annual case counts with their original denominators."""
    obs = candidate["inputs"].observations
    stream = StringIO(newline="")
    writer = csv.writer(stream)
    writer.writerow(("year", "indicator", "denominator", "observed", "predicted", "included"))
    for i, year in enumerate(obs.years):
        for j, indicator in enumerate(candidate["module"].INDICATORS):
            included = bool(obs.mask[i, j])
            writer.writerow((
                int(year), indicator, float(obs.denominators[i]),
                float(obs.counts[i, j]) if included else "",
                float(result["counts"][i, j]), included,
            ))
    return stream.getvalue().encode("utf-8")


def _figure_png(observations, predictions):
    from matplotlib.backends.backend_agg import FigureCanvasAgg
    from matplotlib.figure import Figure
    from matplotlib.ticker import FuncFormatter, MaxNLocator

    figure = Figure(figsize=(12, 8), facecolor="white")
    FigureCanvasAgg(figure)
    axes = figure.subplots(2, 2, sharex=True)
    figure.subplots_adjust(left=.095, right=.98, bottom=.19, top=.82, wspace=.25, hspace=.36)
    titles = ("a  HPV femenino", "b  LSIL", "c  HSIL", "d  CC")
    years = observations.years
    handles = None
    try:
        for j, (axis, title) in enumerate(zip(axes.flat, titles)):
            lines = [axis.plot(
                years, predictions[label][:, j], color=COLORS[label],
                linestyle="-" if label == "F1" else "--", linewidth=2.2,
                label=label, zorder=2,
            )[0] for label in ("F1", "G")]
            included = observations.mask[:, j]
            observed = axis.scatter(
                years[included], observations.counts[included, j],
                color="#222222", edgecolor="white", linewidth=.7, s=43,
                label="SICAM", zorder=3,
            )
            if len(lines) != 2 or len(observed.get_offsets()) != (8 if j < 3 else 7):
                raise ValueError("La figura debe mostrar dos candidatos y 31 observaciones")
            handles = [observed, *lines]
            axis.set_title(title, loc="left", fontsize=12, fontweight="bold", pad=10)
            axis.set(xlim=(2015.7, 2023.3), ylim=(0, None), ylabel="Casos anuales", xlabel="A\u00f1o")
            axis.set_xticks(years)
            axis.tick_params(axis="both", labelsize=9)
            axis.tick_params(axis="x", labelbottom=True)
            axis.yaxis.set_major_locator(MaxNLocator(nbins=5, integer=True))
            axis.yaxis.set_major_formatter(FuncFormatter(lambda value, _: f"{value:,.0f}".replace(",", "\u2009")))
            axis.grid(axis="y", color="#DDE2E7", linewidth=.7)
            axis.set_axisbelow(True)
            for side in ("top", "right"):
                axis.spines[side].set_visible(False)
        figure.suptitle("Tr4: candidatos F1 y G frente a SICAM", y=.965, fontsize=18, fontweight="bold")
        figure.text(.5, .905, "Incidencia anual \u00b7 2016\u20132023 \u00b7 par\u00e1metros seleccionados fijos", ha="center", fontsize=11, color="#46515C")
        figure.legend(handles, ("SICAM", "F1", "G"), loc="lower center", bbox_to_anchor=(.5, .075), ncol=3, frameon=False, fontsize=11)
        figure.text(.5, .035, "31 observaciones SICAM. CC de 2016 sin observaci\u00f3n. Denominadores y flujos anuales originales.", ha="center", fontsize=9, color="#46515C")
        stream = BytesIO()
        figure.savefig(stream, format="png", dpi=300, facecolor="white")
        content = stream.getvalue()
        if len(figure.axes) != 4 or not content.startswith(b"\x89PNG\r\n\x1a\n"):
            raise ValueError("No se obtuvo una figura PNG de cuatro paneles")
        return content
    finally:
        figure.clear()


def run(vaccination_formulation="weighted_coverage"):
    """Simulate each fixed candidate once and write only the three requested files."""
    destination = ROOT / OUTPUT
    _require_empty(destination)
    candidates = {label: load_candidate(label, vaccination_formulation=vaccination_formulation) for label in ("F1", "G")}
    obs = candidates["F1"]["inputs"].observations
    other = candidates["G"]["inputs"].observations
    for name in ("years", "counts", "denominators", "mask"):
        if not np.array_equal(getattr(obs, name), getattr(other, name), equal_nan=True):
            raise ValueError("F1 y G deben utilizar las mismas observaciones y denominadores")
    if (
        not np.array_equal(obs.years, np.arange(2016, 2024))
        or int(obs.mask.sum()) != 31 or obs.mask[0, 3]
    ):
        raise ValueError("Se requieren las 31 observaciones SICAM, sin CC de 2016")
    results = {}
    for label, candidate in candidates.items():
        results[label] = simulate_candidate(candidate)
        _validate_prediction(candidate, results[label])
    products = {
        f"{label}_predictions.csv": _prediction_csv(candidate, results[label])
        for label, candidate in candidates.items()
    }
    products[FIGURE_NAME] = _figure_png(obs, {label: result["counts"] for label, result in results.items()})
    _require_empty(destination)
    destination.mkdir(parents=True, exist_ok=True)
    _require_empty(destination)
    for name, content in products.items():
        with (destination / name).open("xb") as stream:
            stream.write(content)
    return destination


def replot_saved(source):
    """Redraw saved comparison CSVs with current headings; never simulate or fit."""
    from datetime import datetime, timedelta, timezone
    from types import SimpleNamespace
    from pathlib import Path

    source = Path(source)
    source = (source if source.is_absolute() else ROOT / source).resolve()
    if not source.is_relative_to(ROOT):
        raise ValueError("Saved comparison must be inside the project")
    names = ("incidencias_anuales_comparadas.csv", "metricas_por_indicador_y_globales.csv")
    contents = {name: (source / name).read_bytes() for name in names}
    rows = list(csv.DictReader(StringIO(contents[names[0]].decode("utf-8-sig"))))
    indicators = ("HPV_f", "LSIL", "HSIL", "CC")
    years = np.arange(2016, 2024)
    lookup = {(int(r["year"]), r["indicator"]): r for r in rows}
    if len(rows) != 32 or set(lookup) != {(int(y), k) for y in years for k in indicators}:
        raise ValueError("Expected 32 distinct annual prediction cells")
    counts = np.full((8, 4), np.nan)
    mask = np.zeros((8, 4), bool)
    predictions = {label: np.empty((8, 4)) for label in ("F1", "G")}
    for i, year in enumerate(years):
        for j, indicator in enumerate(indicators):
            row = lookup[int(year), indicator]
            included = not (year == 2016 and indicator == "CC")
            if row["included"] != str(included) or row["units"] != "cases/year":
                raise ValueError("Observation mask or incidence units differ")
            if not included and row["SICAM"] != "":
                raise ValueError("CC 2016 must remain unobserved")
            mask[i, j] = included
            if included:
                counts[i, j] = float(row["SICAM"])
            for label in predictions:
                predictions[label][i, j] = float(row[label])
    if not np.isfinite(counts[mask]).all() or any(not np.isfinite(v).all() or np.any(v < 0) for v in predictions.values()):
        raise ValueError("Invalid annual incidence values")
    png = _figure_png(SimpleNamespace(years=years, counts=counts, mask=mask), predictions)
    stamp = datetime.now(timezone(timedelta(hours=-7))).strftime("%Y%m%d_%H%M%S_%f")
    destination = ROOT / OUTPUT / ("run_" + stamp)
    destination.mkdir(parents=True, exist_ok=False)
    for name, content in {FIGURE_NAME: png, **contents}.items():
        with (destination / name).open("xb") as stream:
            stream.write(content)
    return destination


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--vaccination-formulation", choices=("weighted_coverage", "weighted_rate"), default="weighted_coverage")
    parser.add_argument("--from-saved", type=str, help="Redraw a saved comparison run without simulation or calibration")
    args = parser.parse_args(argv)
    try:
        destination = replot_saved(args.from_saved) if args.from_saved else run(args.vaccination_formulation)
    except (OSError, ValueError, RuntimeError, KeyError, ImportError) as exc:
        parser.exit(1, str(exc) + "\n")
    print("ComparaciÃ³n F1/Gâ€“SICAM creada: " + str(destination / FIGURE_NAME))


if __name__ == "__main__":
    main()
