"""Fixed F1/G simulations changing only Tr4's annual vaccination formulation."""
import argparse
import csv
from dataclasses import asdict
from datetime import datetime, timedelta, timezone
from io import BytesIO, StringIO
import json
from pathlib import Path

import numpy as np

from hpv.calibrations.comparison_tr4_tr6_tr8 import csv_bytes, fit_metrics, load_predictions
from . import selected_simulation as science
from .comparison_sicam import _prediction_csv, _validate_prediction
from .vaccination_formulations import VACCINATION_FORMULATIONS, with_vaccination_formulation


OUTPUT = Path("results/Tr4/simulacion")
PREVIOUS = Path("results/Tr4/calibracion/F1_G_vs_SICAM")
TITLES = ("HPV", "LSIL", "HSIL", "CC")


def replay_check(candidate, default, explicit):
    differences = {}
    for field in ("times", "states", "boundary_states", "counts", "annual_normalized", "annual_curves"):
        first, second = np.asarray(default[field]), np.asarray(explicit[field])
        np.testing.assert_array_equal(first, second)
        differences["max_abs_" + field] = float(np.max(np.abs(first - second)))
    obs = candidate["inputs"].observations
    old = load_predictions(science.ROOT / PREVIOUS / (candidate["calibration"] + "_predictions.csv"),
                           dict(years=obs.years, counts=obs.counts, mask=obs.mask, denominators=obs.denominators))
    maximum = float(np.max(np.abs(explicit["counts"] - old)))
    if maximum > 1e-8:
        raise ValueError("weighted_rate does not reproduce the saved original annual predictions")
    differences["max_abs_saved_predictions"] = maximum
    return differences


def metrics_rows(candidate, baseline, result, formulation):
    obs = candidate["inputs"].observations
    rows = []
    variants = [("weighted_rate", baseline), (formulation, result)] if formulation != "weighted_rate" else [(formulation, result)]
    for name, outcome in variants:
        for j, indicator in enumerate(TITLES):
            rows.append(dict(vaccination_formulation=name, period="2016-2023", indicator=indicator,
                             **fit_metrics(outcome["counts"][:, j], obs.counts[:, j], obs.mask[:, j]),
                             J_bal="", J_raw="", J_uniform=""))
        rows.append(dict(vaccination_formulation=name, period="2016-2023", indicator="ALL",
                         **fit_metrics(outcome["counts"], obs.counts, obs.mask),
                         **candidate["module"].objectives(outcome["counts"], obs, "B_temporal")))
        for start, end in ((2020, 2021), (2022, 2023)):
            selected = (obs.years >= start) & (obs.years <= end)
            rows.append(dict(vaccination_formulation=name, period=f"{start}-{end}", indicator="ALL",
                             **fit_metrics(outcome["counts"][selected], obs.counts[selected], obs.mask[selected]),
                             J_bal="", J_raw="", J_uniform=""))
    return rows


def figure_bytes(candidate, baseline, result, formulation, *, baseline_label="weighted_rate",
                 result_label=None, context="parÃ¡metros fijos"):
    from matplotlib.backends.backend_agg import FigureCanvasAgg
    from matplotlib.figure import Figure
    from matplotlib.ticker import FuncFormatter

    years = result["times"] + 2016
    old_years = baseline["times"] + 2016
    label = candidate["calibration"]
    result_label = formulation if result_label is None else result_label
    products = {}

    def new(shape, size):
        figure = Figure(figsize=size, facecolor="white")
        FigureCanvasAgg(figure)
        axes = figure.subplots(*shape, squeeze=False)
        return figure, axes

    def setup(axis, title, ylabel):
        axis.set(title=title, xlabel="AÃ±o", ylabel=ylabel)
        axis.grid(alpha=.22)
        for side in ("top", "right"):
            axis.spines[side].set_visible(False)

    def save(figure, name, title):
        try:
            figure.suptitle(title, fontsize=15, fontweight="bold")
            figure.tight_layout(rect=(0, .01, 1, .94))
            stream = BytesIO()
            figure.savefig(stream, format="png", dpi=300, facecolor="white")
            products[name] = stream.getvalue()
        finally:
            figure.clear()

    figure, axes = new((4, 2), (11, 12))
    for j, (compartment, axis) in enumerate(zip(candidate["module"].COMPARTMENTS, axes.flat)):
        axis.plot(old_years, baseline["states"][:, j], color="#777777", linestyle="--", label=baseline_label)
        axis.plot(years, result["states"][:, j], color="#0072B2", label=result_label)
        setup(axis, compartment, "PoblaciÃ³n normalizada")
        axis.legend(fontsize=8)
    save(figure, "compartimentos.png", f"Tr4-{label}: ocho compartimentos Â· {context}")

    obs = candidate["inputs"].observations
    figure, axes = new((2, 2), (12, 8))
    for j, (indicator, axis) in enumerate(zip(TITLES, axes.flat)):
        axis.axvspan(2019.5, 2021.5, color="#E9EDF1", zorder=0)
        axis.plot(obs.years, baseline["counts"][:, j], color="#777777", linestyle="--", label=baseline_label)
        axis.plot(obs.years, result["counts"][:, j], color="#0072B2", marker="o", markersize=4, label=result_label)
        mask = obs.mask[:, j]
        axis.scatter(obs.years[mask], obs.counts[mask, j], color="black", s=28, label="SICAM", zorder=4)
        if len(axis.collections[0].get_offsets()) != (8 if j < 3 else 7):
            raise ValueError("Incorrect SICAM marker count")
        setup(axis, indicator, "Casos nuevos anuales")
        axis.set_xticks(obs.years)
        axis.set_ylim(bottom=0)
        axis.yaxis.set_major_formatter(FuncFormatter(lambda value, _: f"{value:,.0f}".replace(",", "\u2009")))
        axis.legend(fontsize=8)
    save(figure, "incidencias_vs_SICAM.png", f"Tr4-{label}: incidencias anuales Â· 2020â€“2021 sombreado")

    female = result["states"][:, :6].sum(axis=1)
    old_female = baseline["states"][:, :6].sum(axis=1)
    figure, axes = new((1, 2), (12, 4.8))
    for j, axis in enumerate(axes.flat):
        axis.plot(old_years, 100*baseline["states"][:, j]/old_female, color="#777777", linestyle="--", label=baseline_label)
        axis.plot(years, 100*result["states"][:, j]/female, color="#0072B2" if j == 0 else "#009E73", label=result_label)
        setup(axis, ("$S_f$", "$V_f$")[j], "% de la poblaciÃ³n femenina")
        axis.legend()
    sf_context = "mismas CI y parÃ¡metros" if context == "parÃ¡metros fijos" else context
    save(figure, "Sf_Vf.png", f"Tr4-{label}: susceptibles y vacunadas Â· {sf_context}")

    figure, axes = new((1, 2), (12, 4.8))
    for axis, bounds, title in zip(axes.flat, (slice(0, 6), slice(6, 8)), ("Nf", "Nm")):
        axis.plot(old_years, baseline["states"][:, bounds].sum(axis=1), color="#777777", linestyle="--", label=baseline_label)
        values = result["states"][:, bounds].sum(axis=1)
        axis.plot(years, values, color="#0072B2", label=result_label)
        setup(axis, title, "PoblaciÃ³n normalizada")
        axis.set_ylim(1-1e-6, 1+1e-6)
        axis.ticklabel_format(axis="y", style="plain", useOffset=False)
        axis.legend()
        axis.text(.02, .04, f"MÃ¡x. |{title}âˆ’1| = {np.max(np.abs(values-1)):.2e}", transform=axis.transAxes, fontsize=9)
    save(figure, "poblaciones_totales.png", f"Tr4-{label}: conservaciÃ³n Â· constant_population_differentiated")
    return products


def create_run_directory(label, stamp):
    parent = science.ROOT / OUTPUT / label
    parent.mkdir(parents=True, exist_ok=True)
    index = 0
    while True:
        folder = parent / ("run_" + stamp + ("" if index == 0 else f"_{index:02d}"))
        try:
            folder.mkdir(exist_ok=False)
        except FileExistsError:
            index += 1
            continue
        return folder


def plain(value):
    if isinstance(value, np.ndarray):
        return plain(value.tolist())
    if isinstance(value, np.generic):
        return plain(value.item())
    if isinstance(value, float) and not np.isfinite(value):
        return None
    if isinstance(value, dict):
        return {key: plain(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [plain(item) for item in value]
    return value


def run(vaccination_formulation="weighted_coverage"):
    if vaccination_formulation not in VACCINATION_FORMULATIONS:
        raise ValueError("Invalid vaccination_formulation")
    outcomes = {}
    # All replay/numerical checks pass before results are written.
    for label in ("F1", "G"):
        original = science.load_candidate(label, vaccination_formulation="weighted_rate")
        legacy = with_vaccination_formulation(original, vaccination_formulation="weighted_rate")
        current = with_vaccination_formulation(original, vaccination_formulation=vaccination_formulation)
        default = science.simulate_candidate(original)
        baseline = science.simulate_candidate(legacy)
        replay = replay_check(original, default, baseline)
        result = science.simulate_candidate(original, vaccination_formulation=vaccination_formulation)
        _validate_prediction(original, result)
        np.testing.assert_array_equal(original["theta"], current["theta"])
        np.testing.assert_array_equal(result["states"][0], default["states"][0])
        female = result["states"][:, :6].sum(axis=1)
        male = result["states"][:, 6:].sum(axis=1)
        if np.max(np.abs(female-1)) > 1e-9 or np.max(np.abs(male-1)) > 1e-9:
            raise ValueError("Dense population conservation failed")
        final = result["states"][-1]
        old_final = baseline["states"][-1]
        summary = dict(scenario=label, vaccination_formulation=vaccination_formulation,
                       final_calendar_time=2024., final_Sf_percent=float(100*final[0]/female[-1]),
                       final_Vf_percent=float(100*final[1]/female[-1]),
                       baseline_final_Sf_percent=float(100*old_final[0]/old_final[:6].sum()),
                       baseline_final_Vf_percent=float(100*old_final[1]/old_final[:6].sum()),
                       max_state_difference=float(np.max(np.abs(result["states"]-baseline["states"]))),
                       max_annual_case_difference=float(np.max(np.abs(result["counts"]-baseline["counts"]))),
                       max_female_balance_error=float(np.max(np.abs(female-1))),
                       max_male_balance_error=float(np.max(np.abs(male-1))),
                       weighted_rate_replay=replay,
                       metrics=metrics_rows(original, baseline, result, vaccination_formulation))
        outcomes[label] = (current, baseline, result, summary)
        print(label + ": " + json.dumps(plain(summary)), flush=True)
    stamp = datetime.now(timezone(timedelta(hours=-7))).strftime("%Y%m%d_%H%M%S")
    paths = {}
    for label, (candidate, baseline, result, summary) in outcomes.items():
        obs, nodes = candidate["inputs"].observations, candidate["vaccination_nodes"]
        rows = []
        for t, state in zip(result["times"], result["states"]):
            nf, nm = float(state[:6].sum()), float(state[6:].sum())
            rows.append(dict(t=float(t), year=float(2016+t), **dict(zip(candidate["module"].COMPARTMENTS, map(float, state))),
                             Nf=nf, Nm=nm, Sf_percent=100*float(state[0])/nf, Vf_percent=100*float(state[1])/nf))
        annual = list(csv.DictReader(StringIO(_prediction_csv(candidate, result).decode("utf-8"))))
        for index, row in enumerate(annual):
            i, j = divmod(index, 4)
            before, after = float(baseline["counts"][i, j]), float(result["counts"][i, j])
            row.update(predicted_weighted_rate=before, change_cases=after-before,
                       change_percent=100*(after-before)/before if before else "",
                       residual_SICAM=after-float(row["observed"]) if row["observed"] else "")
        vaccination = [dict(year=int(year), coverage_f=float(nodes["coverage_f"][i]),
                            P15_19_f=int(nodes["P15_19_f"][i]), P15_49_f=int(nodes["P15_49_f"][i]),
                            w=float(nodes["weights"][i]), c_f=float(nodes["effective_coverage_f"][i]),
                            k_f=float(nodes["k_f"][i]), k_f_weighted_rate=float(nodes["k_f_weighted_rate"][i]),
                            k_m=0., T_years=1., vaccination_formulation=vaccination_formulation)
                       for i, year in enumerate(nodes["years"])]
        configuration = dict(scenario=label, model="Tr4", scientific_source=str(science.SCIENTIFIC_CONFIGURATION),
                             parameters=dict(zip(candidate["module"].NAMES, candidate["theta"])),
                             initial_state=result["states"][0], conditioning=asdict(candidate["inputs"].conditioning),
                             vaccination_formulation=vaccination_formulation, target_years=1.,
                             vaccination_formula="-ln(1-w*c)/T" if vaccination_formulation == "weighted_coverage" else "w*(-ln(1-c)/T)",
                             vaccination_flow="k_f*Sf; no additional weight", male_vaccination=0.,
                             demography_mode=candidate["module"].MODE, method="LSODA", **candidate["tolerances"], max_step=.2,
                             calendar=candidate["scientific_configuration"]["calendar"],
                             provider_segments=[asdict(segment) for segment in candidate["inputs"].segments],
                             observations=31, predicted_cells=32, numerical_checks=result["checks"],
                             outcome=summary, optimizer_called=False, recalibrated=False)
        figures = figure_bytes(candidate, baseline, result, vaccination_formulation)
        products = {"trayectorias.csv": csv_bytes(rows), "incidencias_anuales.csv": csv_bytes(annual),
                    "vacunacion_anual.csv": csv_bytes(vaccination), "metricas.csv": csv_bytes(summary["metrics"]),
                    "configuracion.json": json.dumps(plain(configuration), indent=2, ensure_ascii=False, allow_nan=False).encode("utf-8")}
        folder = create_run_directory(label, stamp)
        (folder / "figuras").mkdir()
        for name, content in products.items():
            with (folder / name).open("xb") as stream:
                stream.write(content)
        for name, content in figures.items():
            with (folder / "figuras" / name).open("xb") as stream:
                stream.write(content)
        paths[label] = str(folder)
        print("Resultado " + label + ": " + str(folder), flush=True)
    return dict(outputs=paths, outcomes={label: value[3] for label, value in outcomes.items()})


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--vaccination-formulation", choices=VACCINATION_FORMULATIONS, default="weighted_coverage")
    args = parser.parse_args(argv)
    try:
        summary = run(args.vaccination_formulation)
    except (OSError, ValueError, RuntimeError, KeyError, ImportError, AssertionError) as exc:
        parser.exit(1, str(exc) + "\n")
    print(json.dumps(plain(summary), ensure_ascii=True))


if __name__ == "__main__":
    main()
