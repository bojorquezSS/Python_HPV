"""Compare original Tr4 fits, recalibrated Tr6 fits and their Tr8 transfers.

All scientific data come exclusively from existing CSVs. No simulations,
parameter loading, optimization, or scientific JSON configuration is needed.
"""
import argparse
import csv
from io import BytesIO
import json
from pathlib import Path

import numpy as np

from . import comparison_tr4_tr6_tr8 as shared


OUTPUT = Path("results/vs_Tr4_Tr6_Tr8/calibration/F1_G_calibration_HPV16")
SOURCES = {
    "Tr4": Path("results/Tr4/calibracion/F1_G_vs_SICAM"),
    "Tr6": Path("results/Tr6/calibracion/F1_G_calibration_HPV16/run_20261112_184442"),
    "Tr8": Path("results/Tr8/calibracion/F1_G_calibration_HPV16/run_20261112_191450"),
}
ORIGINS = {"Tr4": "original_Tr4_calibration", "Tr6": "Tr6_calibration_with_fixed_omega",
           "Tr8": "calibrated_in_Tr6_transferred_to_Tr8"}
PAIRS = (("Tr6", "Tr4"), ("Tr8", "Tr4"), ("Tr8", "Tr6"))


def read_rows(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def observations_from_csv(path):
    """Use the SICAM columns already saved with the original Tr4 predictions."""
    years = np.arange(2016, 2024)
    expected = {(int(year), name): (i, j) for i, year in enumerate(years)
                for j, name in enumerate(shared.INDICATORS)}
    rows = read_rows(path)
    counts, mask = np.full((8, 4), np.nan), np.zeros((8, 4), bool)
    denominators = np.full(8, np.nan)
    seen = set()
    for row in rows:
        key = int(row["year"]), row["indicator"]
        if key not in expected or key in seen:
            raise ValueError("Unexpected or duplicate observation year/indicator")
        seen.add(key)
        i, j = expected[key]
        if row["included"] not in ("True", "False"):
            raise ValueError("Observation inclusion must be explicit")
        denominator = float(row["denominator"])
        if not np.isfinite(denominator) or denominator <= 0:
            raise ValueError("Population denominators must be finite and positive")
        if np.isfinite(denominators[i]) and denominators[i] != denominator:
            raise ValueError("Indicators must share their original annual denominator")
        denominators[i] = denominator
        included = row["included"] == "True"
        mask[i, j] = included
        if included:
            counts[i, j] = float(row["observed"])
            if not np.isfinite(counts[i, j]) or counts[i, j] < 0:
                raise ValueError("Observed counts must be finite and nonnegative")
        elif row["observed"] != "":
            raise ValueError("An absent observation must remain blank")
    wanted_mask = np.ones((8, 4), bool)
    wanted_mask[0, 3] = False
    if len(rows) != 32 or seen != set(expected) or not np.array_equal(mask, wanted_mask):
        raise ValueError("Expected 31 SICAM observations; CC 2016 must be absent")
    return dict(years=years, counts=counts, mask=mask, denominators=denominators)


def summary_rows(path, model):
    rows = read_rows(path)
    expected = {f"{model}-{candidate}-{group}" for candidate in shared.CANDIDATES for group in shared.GROUPS}
    if len(rows) != 4 or {row["scenario"] for row in rows} != expected:
        raise ValueError("The source must contain the four calibrated scenarios: " + str(path))
    if model == "Tr8" and any(row["origin"] != ORIGINS[model] or row["optimization_performed"] != "False" for row in rows):
        raise ValueError("Tr8 must be the transfer of Tr6 calibrations, not an independent fit")
    return {row["scenario"]: row for row in rows}


def load_data(tr4=None, tr6=None, tr8=None):
    overrides = dict(Tr4=tr4, Tr6=tr6, Tr8=tr8)
    sources = {model: Path(overrides[model]) if overrides[model] is not None else path for model, path in SOURCES.items()}
    sources = {model: (path if path.is_absolute() else shared.ROOT / path).resolve() for model, path in sources.items()}
    obs = observations_from_csv(sources["Tr4"] / "F1_predictions.csv")
    summaries = {"Tr6": summary_rows(sources["Tr6"] / "calibration_summary.csv", "Tr6"),
                 "Tr8": summary_rows(sources["Tr8"] / "transfer_summary.csv", "Tr8")}
    predictions, files, omegas = {}, {}, {}
    for candidate in shared.CANDIDATES:
        baseline_path = sources["Tr4"] / (candidate + "_predictions.csv")
        baseline = shared.load_predictions(baseline_path, obs)
        for group in shared.GROUPS:
            scenario = candidate + "_" + group
            predictions[scenario, "Tr4"], files[scenario, "Tr4"] = baseline, baseline_path
            for model in ("Tr6", "Tr8"):
                path = sources[model] / (scenario + "_predictions.csv")
                counts = shared.load_predictions(path, obs)
                summary = summaries[model][f"{model}-{candidate}-{group}"]
                metrics = shared.fit_metrics(counts, obs["counts"], obs["mask"])
                for metric in ("MAE", "RMSE", "MAPE_percent"):
                    if metrics[metric] != float(summary[metric]):
                        raise ValueError("Source metrics and predictions disagree: " + str(path))
                omega = float(summary["omega"])
                if not np.isfinite(omega) or omega <= 0:
                    raise ValueError("Source central omega must be a finite positive annual rate")
                if group in omegas and omegas[group] != omega:
                    raise ValueError("Central omega must agree across models and candidates")
                omegas[group] = omega
                predictions[scenario, model], files[scenario, model] = counts, path
    return sources, obs, predictions, files, omegas


def difference_metrics(first, second, years, indicator=None):
    """Model-to-model metrics use every annual prediction, including CC 2016.

    The global maximum is located in year/indicator coordinates before flattening
    is discarded. No year is singled out when all differences are exactly zero.
    """
    first, second, years = np.asarray(first), np.asarray(second), np.asarray(years)
    if first.shape != second.shape:
        raise ValueError("Model predictions must have the same shape")
    if first.ndim == 1 and first.shape == years.shape and indicator in shared.DISPLAY:
        point_years = years
        point_indicators = np.full(len(years), indicator)
    elif first.shape == (len(years), 4):
        point_years = np.repeat(years, 4)
        point_indicators = np.tile(shared.DISPLAY, len(years))
    else:
        raise ValueError("Expected annual indicator vectors or year-by-indicator arrays")
    metrics = shared.curve_metrics(first.ravel(), second.ravel(), point_years)
    maximum_index = int(np.argmax(np.abs(first.ravel() - second.ravel())))
    metrics.update(n_years=len(years), n_predictions=first.size,
                   indicator_max_abs_difference=str(point_indicators[maximum_index]) if metrics["max_abs_difference"] != 0 else "",
                   scope="all_annual_model_predictions")
    return metrics


def metric_tables(scenario, obs, predictions, files, omega):
    candidate, group = scenario.split("_")
    fit_rows, difference_rows = [], []
    for model in shared.MODELS:
        counts = predictions[scenario, model]
        common = dict(scenario=scenario, candidate=candidate, group=group, model=model,
                      origin=ORIGINS[model], omega=omega if model != "Tr4" else "")
        for j, indicator in enumerate(shared.DISPLAY):
            fit_rows.append(dict(common, indicator=indicator,
                **shared.fit_metrics(counts[:, j], obs["counts"][:, j], obs["mask"][:, j]),
                source_csv=str(files[scenario, model].relative_to(shared.ROOT))))
        fit_rows.append(dict(common, indicator="ALL",
            **shared.fit_metrics(counts, obs["counts"], obs["mask"]),
            source_csv=str(files[scenario, model].relative_to(shared.ROOT))))
    for first, second in PAIRS:
        common = dict(scenario=scenario, candidate=candidate, group=group, comparison=first + "-" + second)
        for j, indicator in enumerate(shared.DISPLAY):
            difference_rows.append(dict(common, indicator=indicator,
                **difference_metrics(predictions[scenario, first][:, j], predictions[scenario, second][:, j], obs["years"], indicator),
                source_first_csv=str(files[scenario, first].relative_to(shared.ROOT)),
                source_second_csv=str(files[scenario, second].relative_to(shared.ROOT))))
        difference_rows.append(dict(common, indicator="ALL",
            **difference_metrics(predictions[scenario, first], predictions[scenario, second], obs["years"]),
            source_first_csv=str(files[scenario, first].relative_to(shared.ROOT)),
            source_second_csv=str(files[scenario, second].relative_to(shared.ROOT))))
    return fit_rows, difference_rows


def make_figure(scenario, obs, predictions, limits, coincident):
    from matplotlib.backends.backend_agg import FigureCanvasAgg
    from matplotlib.figure import Figure
    from matplotlib.ticker import FuncFormatter, MaxNLocator

    candidate, group = scenario.split("_")
    figure = Figure(figsize=(12, 8), facecolor="white")
    FigureCanvasAgg(figure)
    axes = figure.subplots(2, 2, sharex=True)
    figure.subplots_adjust(left=.095, right=.98, bottom=.19, top=.82, wspace=.25, hspace=.36)
    try:
        for j, axis in enumerate(axes.flat):
            for model in shared.MODELS:
                axis.plot(obs["years"], predictions[scenario, model][:, j], label=model, **shared.MODEL_STYLES[model])
            mask = obs["mask"][:, j]
            axis.scatter(obs["years"][mask], obs["counts"][mask, j], label="SICAM", **shared.SICAM_STYLE)
            if (len(axis.lines) != 3 or any(len(line.get_xdata()) != 8 for line in axis.lines)
                    or len(axis.collections[0].get_offsets()) != (8 if j < 3 else 7)):
                raise ValueError("Each panel requires three model curves and the original SICAM observations")
            axis.set_title("abcd"[j] + "  " + shared.DISPLAY[j], loc="left", fontsize=12, fontweight="bold", pad=10)
            axis.set(xlim=(2015.7, 2023.3), ylim=(0, float(limits[j])), xlabel="Año", ylabel="Casos nuevos anuales")
            axis.set_xticks(obs["years"])
            axis.tick_params(labelsize=9, labelbottom=True)
            axis.yaxis.set_major_locator(MaxNLocator(nbins=5, integer=True))
            axis.yaxis.set_major_formatter(FuncFormatter(lambda value, _: f"{value:,.0f}".replace(",", "\u2009")))
            axis.grid(axis="y", color="#DDE2E7", linewidth=.7)
            axis.set_axisbelow(True)
            for side in ("top", "right"):
                axis.spines[side].set_visible(False)
            if axis.get_ylim() != (0., float(limits[j])):
                raise ValueError("Vertical limits must match in all four figures")
        figure.suptitle(f"{candidate} · {group}: Tr4, Tr6 y Tr8 frente a SICAM", y=.965, fontsize=17, fontweight="bold")
        figure.text(.5, .905, "Tr4: calibración original · Tr6: recalibrado con omega · Tr8: transferencia de Tr6",
                    ha="center", fontsize=10.5, color="#46515C")
        handles, labels = axes.flat[0].get_legend_handles_labels()
        figure.legend(handles, labels, loc="lower center", bbox_to_anchor=(.5, .075), ncol=4, frameon=False, fontsize=11)
        note = "Tr6 y Tr8 coinciden; Tr8 discontinuo. " if coincident else ""
        figure.text(.5, .035, note + "CC de 2016 sin observación. Escalas comunes por indicador.",
                    ha="center", fontsize=9, color="#46515C")
        stream = BytesIO()
        figure.savefig(stream, format="png", dpi=300, facecolor="white")
        return stream.getvalue()
    finally:
        figure.clear()


def run(tr4=None, tr6=None, tr8=None):
    sources, obs, predictions, files, omegas = load_data(tr4, tr6, tr8)
    limits = 1.08 * np.max(np.vstack([np.nan_to_num(obs["counts"]), *predictions.values()]), axis=0)
    products, overall, identical = {}, [], {}
    for candidate in shared.CANDIDATES:
        for group in shared.GROUPS:
            scenario = candidate + "_" + group
            fit_rows, difference_rows = metric_tables(scenario, obs, predictions, files, omegas[group])
            identical[scenario] = bool(np.array_equal(predictions[scenario, "Tr6"], predictions[scenario, "Tr8"]))
            products[scenario + "_vs_Tr4_Tr6_Tr8.png"] = make_figure(scenario, obs, predictions, limits, identical[scenario])
            products["metricas_vs_SICAM_" + scenario + ".csv"] = shared.csv_bytes(fit_rows)
            products["diferencias_entre_modelos_" + scenario + ".csv"] = shared.csv_bytes(difference_rows)
            overall.append(dict(scenario=scenario, **{row["model"]: row["MAPE_percent"] for row in fit_rows if row["indicator"] == "ALL"}))
    destination = shared.create_run_directory(OUTPUT)
    for name, content in products.items():
        with (destination / name).open("xb") as stream:
            stream.write(content)
    return dict(output=str(destination), sources={model: str(path) for model, path in sources.items()},
                global_MAPE_percent=overall, Tr6_Tr8_identical=identical, upper_limits=limits.tolist())


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    for model in ("tr4", "tr6", "tr8"):
        parser.add_argument("--" + model, type=Path, help="Existing calibrated prediction CSV directory")
    args = parser.parse_args(argv)
    try:
        summary = run(args.tr4, args.tr6, args.tr8)
    except (OSError, ValueError, KeyError, ImportError) as exc:
        parser.exit(1, str(exc) + "\n")
    print(json.dumps(summary, ensure_ascii=True))
    print("Carpeta run: " + summary["output"])
    for candidate in shared.CANDIDATES:
        for group in shared.GROUPS:
            print("Figura: " + str(Path(summary["output"]) / f"{candidate}_{group}_vs_Tr4_Tr6_Tr8.png"))


if __name__ == "__main__":
    main()
