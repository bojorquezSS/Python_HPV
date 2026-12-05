"""Compare existing Tr4/Tr6/Tr8 prediction CSVs; no model integration or fitting."""
import argparse
import csv
from datetime import datetime, timedelta, timezone
from io import BytesIO, StringIO
import json
from pathlib import Path
import re

import numpy as np


ROOT = Path(__file__).resolve().parents[3]
OUTPUT = Path("results/vs_Tr4_Tr6_Tr8/calibration/F1_G_waning_HPV16_vs_SICAM")
TR4 = Path("results/Tr4/calibracion/F1_G_vs_SICAM")
WANING = "calibracion/F1_G_waning_HPV16_vs_SICAM"
INDICATORS = ("HPV_f", "LSIL", "HSIL", "CC")
DISPLAY = ("HPV", "LSIL", "HSIL", "CC")
MODELS = ("Tr4", "Tr6", "Tr8")
GROUPS = ("A16", "B16")
CANDIDATES = ("F1", "G")
COLORS = {"Tr4": "#0072B2", "Tr6": "#D55E00", "Tr8": "#009E73"}
MODEL_STYLES = {
    model: dict(color=COLORS[model], linewidth=3.2 if model == "Tr6" else 1.9,
                linestyle="--" if model == "Tr8" else "-", zorder=2 if model == "Tr6" else 3)
    for model in MODELS
}
SICAM_STYLE = dict(color="black", s=28, edgecolor="white", linewidth=.6, zorder=4)


def latest_complete_run(parent):
    required = {f"{label}_{group}_vs_SICAM.csv" for label in CANDIDATES for group in GROUPS}
    candidates = [path for path in parent.iterdir() if path.is_dir()
                  and re.fullmatch(r"run_\d{8}_\d{6}(?:_\d+)?", path.name)
                  and all((path / name).is_file() for name in required)]
    if not candidates:
        raise FileNotFoundError("No complete dated run found in " + str(parent))
    return max(candidates, key=lambda path: tuple(int(part) for part in path.name[4:].split("_")))


def observations():
    path = ROOT / "src/hpv/calibrations/tr4/selected/scientific_configuration.json"
    spec = json.loads(path.read_text(encoding="utf-8"))["inputs"]["observations"]
    result = {key: np.asarray(spec[key], dtype=bool if key == "mask" else int if key == "years" else float)
              for key in ("years", "counts", "mask", "denominators")}
    if (not np.array_equal(result["years"], np.arange(2016, 2024))
            or result["counts"].shape != (8, 4) or result["mask"].shape != (8, 4)
            or result["mask"].sum() != 31 or result["mask"][0, 3]
            or not np.array_equal(np.isfinite(result["counts"]), result["mask"])):
        raise ValueError("Expected the original 31 SICAM observations, with CC 2016 absent")
    return result


def load_predictions(path, obs):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.DictReader(stream))
    expected = {(int(year), indicator): (i, j) for i, year in enumerate(obs["years"])
                for j, indicator in enumerate(INDICATORS)}
    seen, counts = set(), np.empty((8, 4))
    for row in rows:
        key = (int(row["year"]), row["indicator"])
        if key not in expected or key in seen:
            raise ValueError("Unexpected or duplicate year/indicator: " + str(path))
        seen.add(key)
        i, j = expected[key]
        included = bool(obs["mask"][i, j])
        if (row["included"] != str(included)
                or float(row["denominator"]) != obs["denominators"][i]):
            raise ValueError("Observation mask or denominator differs: " + str(path))
        if ((included and float(row["observed"]) != obs["counts"][i, j])
                or (not included and row["observed"] != "")):
            raise ValueError("SICAM observations differ: " + str(path))
        counts[i, j] = float(row["predicted"])
    if len(rows) != 32 or seen != set(expected) or not np.isfinite(counts).all() or np.any(counts < 0):
        raise ValueError("Expected 32 finite nonnegative predictions: " + str(path))
    return counts


def fit_metrics(predicted, observed, mask):
    predicted, observed, mask = np.asarray(predicted), np.asarray(observed), np.asarray(mask, bool)
    if predicted.shape != observed.shape or mask.shape != observed.shape or not np.isfinite(predicted).all():
        raise ValueError("Invalid metric inputs")
    valid = mask & np.isfinite(observed)
    if not valid.any():
        raise ValueError("At least one observed point is required")
    residual = predicted[valid] - observed[valid]
    nonzero = valid & (observed != 0)
    mape = float(100 * np.mean(np.abs((predicted[nonzero] - observed[nonzero]) / observed[nonzero]))) if nonzero.any() else ""
    return dict(n_observations=int(valid.sum()), n_MAPE=int(nonzero.sum()),
                MAE=float(np.mean(np.abs(residual))), RMSE=float(np.sqrt(np.mean(residual**2))),
                MAPE_percent=mape)


def curve_metrics(first, second, years):
    delta = np.asarray(first) - np.asarray(second)
    if delta.shape != np.asarray(years).shape or not np.isfinite(delta).all():
        raise ValueError("Curve comparisons require finite aligned annual predictions")
    return dict(n_years=len(delta), MAE=float(np.mean(np.abs(delta))),
                RMSE=float(np.sqrt(np.mean(delta**2))), max_abs_difference=float(np.max(np.abs(delta))),
                year_max_abs_difference=int(years[np.argmax(np.abs(delta))]) if np.any(delta != 0) else "")


def csv_bytes(rows):
    stream = StringIO(newline="")
    writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
    writer.writeheader()
    writer.writerows(rows)
    return stream.getvalue().encode("utf-8")


def comparison_figure(group, obs, predictions, limits, coincident):
    from matplotlib.backends.backend_agg import FigureCanvasAgg
    from matplotlib.figure import Figure
    from matplotlib.ticker import FuncFormatter, MaxNLocator

    figure = Figure(figsize=(18, 8.5), facecolor="white")
    FigureCanvasAgg(figure)
    axes = figure.subplots(2, 4, sharex=True)
    figure.subplots_adjust(left=.065, right=.985, bottom=.19, top=.82, wspace=.32, hspace=.42)
    try:
        for i, candidate in enumerate(CANDIDATES):
            for j, indicator in enumerate(DISPLAY):
                axis = axes[i, j]
                for model in MODELS:
                    values = predictions[group, candidate, model]
                    axis.plot(obs["years"], values[:, j], label=model, **MODEL_STYLES[model])
                mask = obs["mask"][:, j]
                axis.scatter(obs["years"][mask], obs["counts"][mask, j], label="SICAM", **SICAM_STYLE)
                if len(axis.lines) != 3 or any(len(line.get_xdata()) != 8 for line in axis.lines):
                    raise ValueError("Each panel requires three annual model curves")
                if len(axis.collections[0].get_offsets()) != (8 if j < 3 else 7):
                    raise ValueError("Incorrect SICAM marker count")
                axis.set_title(f"{candidate} · {indicator}", loc="left", fontsize=12, fontweight="bold", pad=10)
                axis.set(xlim=(2015.7, 2023.3), ylim=(0, float(limits[j])),
                         xlabel="Año", ylabel="Casos nuevos anuales")
                axis.set_xticks(obs["years"])
                axis.tick_params(labelsize=8, labelbottom=True)
                axis.yaxis.set_major_locator(MaxNLocator(nbins=5, integer=True))
                axis.yaxis.set_major_formatter(FuncFormatter(lambda value, _: f"{value:,.0f}".replace(",", "\u2009")))
                axis.grid(axis="y", color="#DDE2E7", linewidth=.7)
                axis.set_axisbelow(True)
                for side in ("top", "right"):
                    axis.spines[side].set_visible(False)
                if axis.get_ylim() != (0., float(limits[j])):
                    raise ValueError("Panel scales must agree between candidates and groups")
        figure.suptitle(f"Grupo {group}: Tr4, Tr6 y Tr8 frente a SICAM", y=.965, fontsize=19, fontweight="bold")
        figure.text(.5, .905, "F1 y G · 2016–2023 · α = 0.01 · omega central en Tr6 y Tr8 · vacunación masculina nula",
                    ha="center", fontsize=12, color="#46515C")
        handles, labels = axes[0, 0].get_legend_handles_labels()
        figure.legend(handles, labels, loc="lower center", bbox_to_anchor=(.5, .075), ncol=4, frameon=False, fontsize=12)
        note = "Tr6 y Tr8 coinciden; Tr8 se muestra con línea discontinua. " if coincident else ""
        figure.text(.5, .035, note + "CC de 2016 sin observación. Escalas comunes por indicador en ambas figuras.",
                    ha="center", fontsize=10, color="#46515C")
        stream = BytesIO()
        figure.savefig(stream, format="png", dpi=300, facecolor="white")
        if len(figure.axes) != 8:
            raise ValueError("Expected eight panels")
        return stream.getvalue()
    finally:
        figure.clear()


def create_run_directory(output=None):
    parent = ROOT / (OUTPUT if output is None else Path(output))
    parent.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(timezone(timedelta(hours=-7))).strftime("%Y%m%d_%H%M%S")
    index = 0
    while True:
        path = parent / ("run_" + stamp + ("" if index == 0 else f"_{index:02d}"))
        try:
            path.mkdir(exist_ok=False)
        except FileExistsError:
            index += 1
            continue
        return path


def run(tr4=None, tr6=None, tr8=None):
    sources = {"Tr4": Path(tr4) if tr4 is not None else ROOT / TR4,
               "Tr6": Path(tr6) if tr6 is not None else latest_complete_run(ROOT / "results/Tr6" / WANING),
               "Tr8": Path(tr8) if tr8 is not None else latest_complete_run(ROOT / "results/Tr8" / WANING)}
    sources = {model: (path if path.is_absolute() else ROOT / path).resolve()
               for model, path in sources.items()}
    obs, predictions, files = observations(), {}, {}
    # Load each original Tr4 series only once; the same baseline enters both groups.
    for candidate in CANDIDATES:
        baseline_path = sources["Tr4"] / (candidate + "_predictions.csv")
        counts = load_predictions(baseline_path, obs)
        for group in GROUPS:
            predictions[group, candidate, "Tr4"] = counts
            files[group, candidate, "Tr4"] = baseline_path
            for model in ("Tr6", "Tr8"):
                path = sources[model] / f"{candidate}_{group}_vs_SICAM.csv"
                predictions[group, candidate, model] = load_predictions(path, obs)
                files[group, candidate, model] = path
    limits = 1.08 * np.max(np.vstack([np.nan_to_num(obs["counts"]), *predictions.values()]), axis=0)
    products, overall, difference_summary = {}, {}, {}
    for group in GROUPS:
        fit_rows, difference_rows = [], []
        for candidate in CANDIDATES:
            for model in MODELS:
                counts = predictions[group, candidate, model]
                common = dict(group=group, candidate=candidate, model=model)
                for j, indicator in enumerate(DISPLAY):
                    fit_rows.append(dict(common, indicator=indicator,
                        **fit_metrics(counts[:, j], obs["counts"][:, j], obs["mask"][:, j]),
                        source_csv=str(files[group, candidate, model].relative_to(ROOT))))
                metrics = fit_metrics(counts, obs["counts"], obs["mask"])
                fit_rows.append(dict(common, indicator="ALL", **metrics,
                    source_csv=str(files[group, candidate, model].relative_to(ROOT))))
                overall[group + "_" + candidate + "_" + model] = metrics
            for first, second in (("Tr6", "Tr4"), ("Tr8", "Tr4"), ("Tr8", "Tr6")):
                for j, indicator in enumerate(DISPLAY):
                    difference_rows.append(dict(group=group, candidate=candidate, indicator=indicator,
                        comparison=first + "-" + second,
                        **curve_metrics(predictions[group, candidate, first][:, j],
                                        predictions[group, candidate, second][:, j], obs["years"])))
        coincident = all(np.array_equal(predictions[group, candidate, "Tr6"], predictions[group, candidate, "Tr8"])
                         for candidate in CANDIDATES)
        products[f"grupo_{group}_vs_Tr4_Tr6_Tr8.png"] = comparison_figure(group, obs, predictions, limits, coincident)
        products[f"metricas_vs_SICAM_{group}.csv"] = csv_bytes(fit_rows)
        products[f"diferencias_entre_modelos_{group}.csv"] = csv_bytes(difference_rows)
        difference_summary[group] = {candidate: {
            comparison: max(row["max_abs_difference"] for row in difference_rows
                            if row["candidate"] == candidate and row["comparison"] == comparison)
            for comparison in ("Tr6-Tr4", "Tr8-Tr4", "Tr8-Tr6")
        } for candidate in CANDIDATES}
    destination = create_run_directory()
    for name, content in products.items():
        with (destination / name).open("xb") as stream:
            stream.write(content)
    return dict(output=str(destination), sources={model: str(path) for model, path in sources.items()},
                overall=overall, max_curve_differences=difference_summary, upper_limits=limits.tolist())


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    for model in ("tr4", "tr6", "tr8"):
        parser.add_argument("--" + model, type=Path, help="Existing prediction directory; no simulations")
    args = parser.parse_args(argv)
    try:
        summary = run(args.tr4, args.tr6, args.tr8)
    except (OSError, ValueError, KeyError, ImportError) as exc:
        parser.exit(1, str(exc) + "\n")
    print(json.dumps(summary, ensure_ascii=True))
    destination = Path(summary["output"])
    print("Carpeta run: " + str(destination))
    for group in GROUPS:
        print("Figura: " + str(destination / f"grupo_{group}_vs_Tr4_Tr6_Tr8.png"))


if __name__ == "__main__":
    main()
