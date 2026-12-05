"""Tr6-calibrated F1/G solutions transferred unchanged to Tr8; no optimization."""
import argparse
from dataclasses import asdict, replace
from datetime import datetime, timedelta, timezone
from io import BytesIO
import json
from pathlib import Path

import numpy as np

from hpv.calibrations.tr6.calibrate_selected_waning import validate_strict
from hpv.calibrations.comparison_tr4_tr6_tr8 import csv_bytes, fit_metrics, load_predictions
from hpv.utils.vaccination import VACCINATION_FORMULATIONS
from . import selected_waning as tr8


SOURCE = Path("results/Tr6/calibracion/F1_G_calibration_HPV16/run_20261114_121125")
OUTPUT = Path("results/Tr8/calibracion/F1_G_calibration_HPV16")
STATUS = "calibrated_in_Tr6_transferred_to_Tr8"


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def validate_prediction(candidate, result):
    """Validate fitted coordinates, not the original Tr4 parameter values."""
    validate_strict(candidate, candidate["theta"], result)


def load_solutions(source, *, vaccination_formulation="weighted_coverage"):
    """Read every optimized/fixed value from the specified Tr6 run, no fallback."""
    if vaccination_formulation not in VACCINATION_FORMULATIONS:
        raise ValueError("Invalid vaccination_formulation")
    root = tr8.tr6.selected.ROOT
    source = (source if source.is_absolute() else root / source).resolve()
    saved = read_json(source / "optimization_results.json")
    method = saved["methodology"]
    recorded_formulation = method.get("vaccination_formulation", "weighted_rate")
    if recorded_formulation != vaccination_formulation:
        raise ValueError("Source vaccination formulation is " + recorded_formulation
                         + "; requested " + vaccination_formulation
                         + ". Historical weighted_rate requires explicit selection")
    input_path = (root / method["inputs"]).resolve()
    if input_path != tr8.tr6.selected.SCIENTIFIC_CONFIGURATION.resolve():
        raise ValueError("Unsupported Tr6 scientific input resource; refusing default substitution")
    if (method["alpha"] != .01 or method["variant"] != "central"
            or method["omega_fixed"] is not True or method["arm"] != "B_temporal"
            or method["max_step"] != .2):
        raise ValueError("Tr6 source hypothesis or integration contract differs")
    rates = tr8.tr6.omega_rates()
    solutions = {}
    for label in ("F1", "G"):
        template = tr8.tr6.selected.load_candidate(label,
            vaccination_formulation=vaccination_formulation)
        if (method["calendar"] != template["scientific_configuration"]["calendar"]
                or method["strict_tolerances"] != template["tolerances"]):
            raise ValueError("Tr6 provider calendar or strict tolerances differ")
        for group in ("A16", "B16"):
            key = label + "_" + group
            path = source / (key + "_parameters.json")
            spec = read_json(path)
            module = template["module"]
            if spec.get("vaccination_formulation", "weighted_rate") != template["vaccination_formulation"]:
                raise ValueError("Source vaccination formulation differs between methodology and parameters: " + key)
            if (spec["model"] != "Tr6" or spec["candidate"] != label or spec["group"] != group
                    or spec["alpha"] != .01 or spec["omega_variant"] != "central"
                    or spec["omega_fixed"] != rates[group]
                    or spec["parameter_names"] != list(module.NAMES)
                    or set(spec["parameters"]) != set(module.NAMES)):
                raise ValueError("Tr6 source requires all fourteen named optimized parameters: " + key)
            theta = np.array([spec["parameters"][name] for name in module.NAMES], float)
            theta.setflags(write=False)
            # Fixed values are loaded, not replaced by central or Tr8 defaults.
            conditioning = type(template["inputs"].conditioning)(**spec["conditioning"])
            if (spec["conditioning"] != method["fixed_conditioning"] or conditioning.eV != .93
                    or conditioning.vf0 != 0. or module.MODE != "constant_population_differentiated"):
                raise ValueError("Source fixed values or demography are inconsistent")
            inputs = replace(template["inputs"], conditioning=conditioning)
            candidate = dict(template, theta=theta, inputs=inputs,
                             tolerances=dict(method["strict_tolerances"]))
            module.validate_theta(theta, conditioning)
            module.check_scenario(theta, label)
            np.testing.assert_array_equal(module.initial_state(theta, conditioning), spec["initial_state"])
            details = saved["calibrations"][key]
            if details["omega"] != spec["omega_fixed"]:
                raise ValueError("Source omega differs between results and parameters")
            obs = inputs.observations
            observation_arrays = {"years": obs.years, "counts": obs.counts,
                                  "mask": obs.mask, "denominators": obs.denominators}
            counts = load_predictions(source / (key + "_predictions.csv"), observation_arrays)
            metrics = dict(tr8.tr6.descriptive_errors(candidate, {"counts": counts}),
                           MAPE_percent=fit_metrics(counts, obs.counts, obs.mask)["MAPE_percent"])
            for metric in ("J_bal", "MAE", "RMSE", "MAPE_percent"):
                if metrics[metric] != details[metric]:
                    raise ValueError("Saved Tr6 metrics differ from saved predictions: " + key)
            solutions[key] = dict(candidate=candidate, omega=spec["omega_fixed"], parameters=spec,
                                  source_parameters=path, source_counts=counts, source_details=details)
    return source, solutions


def compare_saved_counts(candidate, actual, expected):
    tolerance = (tr8.tr6.EQUIVALENCE_ATOL * candidate["inputs"].observations.denominators[:, None]
                 + tr8.tr6.EQUIVALENCE_RTOL * np.abs(expected))
    if actual.shape != (8, 4) or not np.isfinite(actual).all() or not np.all(np.abs(actual - expected) <= tolerance):
        raise ValueError("Reintegrated predictions differ significantly from the saved Tr6 solution")
    return float(np.max(np.abs(actual - expected)))


def evaluate(solutions):
    """All four cases must pass before any output folder or figure is created."""
    results, rows = {}, []
    for key, solution in solutions.items():
        candidate, omega = solution["candidate"], solution["omega"]
        reference = tr8.tr6.simulate_transfer(candidate, omega, prediction_validator=validate_prediction)
        baseline_error = compare_saved_counts(candidate, reference["counts"], solution["source_counts"])
        transferred = tr8.simulate_transfer(candidate, omega, prediction_validator=validate_prediction)
        differences = tr8.verify_equivalence(candidate, reference, transferred)
        saved_error = compare_saved_counts(candidate, transferred["counts"], solution["source_counts"])
        obs = candidate["inputs"].observations
        metrics = dict(tr8.tr6.descriptive_errors(candidate, transferred),
                       MAPE_percent=fit_metrics(transferred["counts"], obs.counts, obs.mask)["MAPE_percent"])
        for metric in ("J_bal", "MAE", "RMSE", "MAPE_percent"):
            np.testing.assert_allclose(metrics[metric], solution["source_details"][metric],
                                       rtol=tr8.tr6.EQUIVALENCE_RTOL, atol=1e-8)
        checks = transferred["checks"]
        row = dict(scenario="Tr8-" + key.replace("_", "-"), origin=STATUS, optimization_performed=False,
                   vaccination_formulation=candidate["vaccination_formulation"],
                   omega=omega, source_calibration_converged=solution["parameters"]["converged"],
                   **metrics, **differences, max_abs_reintegrated_Tr6_vs_saved=baseline_error,
                   max_abs_Tr8_vs_saved_Tr6=saved_error,
                   max_balance_error=checks["max_balance_error"],
                   max_abs_Nf_minus_1=float(np.max(np.abs(transferred["states"][:, :6].sum(axis=1)-1.))),
                   max_abs_Nm_minus_1=float(np.max(np.abs(transferred["states"][:, 6:].sum(axis=1)-1.))),
                   max_quadrature_error_normalized=checks["max_quadrature_error_normalized"])
        results[key] = transferred
        rows.append(row)
        print(key + ": " + json.dumps(row), flush=True)
    return results, rows


def create_run_directory():
    parent = tr8.tr6.selected.ROOT / OUTPUT
    parent.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(timezone(timedelta(hours=-7))).strftime("%Y%m%d_%H%M%S")
    index = 0
    while True:
        destination = parent / ("run_" + stamp + ("" if index == 0 else f"_{index:02d}"))
        try:
            destination.mkdir(exist_ok=False)
        except FileExistsError:
            index += 1
            continue
        return destination


def make_figure(label, group, obs, counts, limits):
    """Render the existing four incidence panels with native UTF-8 Tr8 labels."""
    from matplotlib.backends.backend_agg import FigureCanvasAgg
    from matplotlib.figure import Figure
    from matplotlib.ticker import FuncFormatter, MaxNLocator

    figure = Figure(figsize=(12, 8), facecolor="white")
    FigureCanvasAgg(figure)
    axes = figure.subplots(2, 2, sharex=True)
    figure.subplots_adjust(left=.095, right=.98, bottom=.19, top=.82, wspace=.25, hspace=.36)
    try:
        color = "#0072B2" if group == "A16" else "#009E73"
        for j, (axis, title) in enumerate(zip(axes.flat, ("a  HPV femenino", "b  LSIL", "c  HSIL", "d  CC"))):
            axis.plot(obs.years, counts[:, j], color=color, linewidth=2.2,
                      label=f"Tr8-{label}+{group}")
            mask = obs.mask[:, j]
            axis.scatter(obs.years[mask], obs.counts[mask, j], color="black", edgecolor="white",
                         linewidth=.7, s=43, label="SICAM", zorder=3)
            axis.set(xlim=(2015.7, 2023.3), ylim=(0, float(limits[j])),
                     ylabel="Casos nuevos anuales", xlabel="Año")
            axis.set_title(title, loc="left", fontsize=12, fontweight="bold", pad=10)
            axis.set_xticks(obs.years)
            axis.tick_params(axis="both", labelsize=9, labelbottom=True)
            axis.yaxis.set_major_locator(MaxNLocator(nbins=5, integer=True))
            axis.yaxis.set_major_formatter(FuncFormatter(lambda value, _: f"{value:,.0f}".replace(",", "\u2009")))
            axis.grid(axis="y", color="#DDE2E7", linewidth=.7)
            axis.set_axisbelow(True)
            for side in ("top", "right"):
                axis.spines[side].set_visible(False)
        figure.suptitle(f"Tr8: {label} con pérdida de protección frente a SICAM", y=.965,
                       fontsize=17, fontweight="bold")
        figure.text(.5, .905,
                    "Omega HPV16 · α = 0.01 · variante central · calibrados en Tr6 · transferidos a Tr8",
                    ha="center", fontsize=11, color="#46515C")
        handles, labels = axes.flat[0].get_legend_handles_labels()
        figure.legend(handles, labels, loc="lower center", bbox_to_anchor=(.5, .075),
                      ncol=3, frameon=False, fontsize=11)
        figure.text(.5, .035,
                    "31 observaciones SICAM; CC de 2016 sin observación. Escalas verticales comunes entre F1 y G.",
                    ha="center", fontsize=9, color="#46515C")
        stream = BytesIO()
        figure.savefig(stream, format="png", dpi=300, facecolor="white")
        return stream.getvalue()
    finally:
        figure.clear()


def run(source=SOURCE, *, vaccination_formulation="weighted_coverage"):
    source, solutions = load_solutions(source, vaccination_formulation=vaccination_formulation)
    results, rows = evaluate(solutions)
    first = next(iter(solutions.values()))["candidate"]
    obs = first["inputs"].observations
    limits = 1.08 * np.max(np.vstack([np.nan_to_num(obs.counts), *(result["counts"] for result in results.values())]), axis=0)
    products = {"transfer_summary.csv": csv_bytes(rows)}
    metric_rows = []
    for key, solution in solutions.items():
        label, group = key.split("_")
        candidate, result = solution["candidate"], results[key]
        parameters = dict(model="Tr8", candidate=label, group=group, origin=STATUS,
                          vaccination_formulation=candidate["vaccination_formulation"],
                          quinquennia=list(candidate["vaccination_nodes"]["quinquennia"]), target_years=1.,
                          vaccination_flow="k_f*Sf; no additional population weight",
                          optimization_performed=False, source_Tr6_run=str(source),
                          source_Tr6_parameters=str(solution["source_parameters"]),
                          source_calibration_converged=solution["parameters"]["converged"],
                          source_calibration_status=solution["parameters"]["status"],
                          alpha=.01, omega_variant="central", omega_fixed=solution["omega"],
                          k_m=0., Vm0=0., parameter_names=list(candidate["module"].NAMES),
                          parameters=solution["parameters"]["parameters"], conditioning=asdict(candidate["inputs"].conditioning),
                          compartments=["Sf", "Vf", "If", "L", "H", "Cf", "Sm", "Vm", "Im"],
                          initial_state=result["states"][0].tolist(), strict_tolerances=candidate["tolerances"],
                          max_step=.2, demography_mode="constant_population_differentiated",
                          scientific_inputs="src/hpv/calibrations/tr4/selected/scientific_configuration.json",
                          state_comparison_tolerances=dict(rtol=tr8.tr6.EQUIVALENCE_RTOL, atol=tr8.tr6.EQUIVALENCE_ATOL),
                          incidence_comparison_atol="normalized atol multiplied by the original annual denominator")
        products[key + "_parameters.json"] = json.dumps(parameters, ensure_ascii=False, indent=2, allow_nan=False).encode("utf-8")
        products[key + "_predictions.csv"] = tr8.tr6._prediction_csv(candidate, result)
        for indicator in ("global", *candidate["module"].INDICATORS):
            mask = obs.mask.copy()
            if indicator != "global":
                mask[:, np.arange(4) != candidate["module"].INDICATORS.index(indicator)] = False
            metric_rows.append(dict(scenario="Tr8-" + key.replace("_", "-"), indicator=indicator,
                                    **fit_metrics(result["counts"], obs.counts, mask)))
        products[key + "_vs_SICAM.png"] = make_figure(label, group, obs, result["counts"], limits)
    products["fit_metrics.csv"] = csv_bytes(metric_rows)
    nodes = first["vaccination_nodes"]
    configuration = dict(
        origin=STATUS, optimization_performed=False, source_Tr6_run=str(source),
        vaccination_formulation=vaccination_formulation,
        vaccination_flow="k_f*Sf; no additional population weight", k_m=0., Vf0=0., Vm0=0.,
        vaccination_nodes={name: value.tolist() if isinstance(value, np.ndarray) else value
                           for name, value in nodes.items()},
        method="LSODA", **first["tolerances"], max_step=.2, dense=True, check_quadrature=True,
        demography_mode=first["module"].MODE,
        calendar=first["scientific_configuration"]["calendar"],
        observation_processing=first["scientific_configuration"]["observation_processing"],
        conditioning=asdict(first["inputs"].conditioning),
        demographic_segments=[dict(years=segment.observations.years.tolist(),
                                   demographic=segment.demographic.tolist())
                              for segment in first["inputs"].segments],
        source_methodology=read_json(source / "optimization_results.json")["methodology"],
        numerical_checks={key: result["checks"] for key, result in results.items()},
    )
    products["configuration.json"] = json.dumps(configuration, ensure_ascii=False, indent=2,
                                                allow_nan=False).encode("utf-8")
    destination = create_run_directory()
    for name, content in products.items():
        with (destination / name).open("xb") as stream:
            stream.write(content)
    return dict(output=str(destination), source=str(source), origin=STATUS,
                vaccination_formulation=vaccination_formulation, optimization_performed=False, solutions=rows)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=SOURCE, help="Explicit source Tr6 calibration run; must match the requested vaccination formulation")
    parser.add_argument("--vaccination-formulation", choices=VACCINATION_FORMULATIONS,
                        default="weighted_coverage", help="Historical weighted_rate requires explicit selection")
    args = parser.parse_args(argv)
    try:
        summary = run(args.source, vaccination_formulation=args.vaccination_formulation)
    except (OSError, ValueError, RuntimeError, KeyError, ImportError, AssertionError) as exc:
        parser.exit(1, "Transfer stopped: " + str(exc) + "\n")
    print(json.dumps(summary, ensure_ascii=True))
    destination = Path(summary["output"])
    print("Soluciones calibradas en Tr6 y transferidas a Tr8; ninguna optimización nueva.")
    print("Carpeta run: " + str(destination))
    for label in ("F1", "G"):
        for group in ("A16", "B16"):
            print("Figura: " + str(destination / f"{label}_{group}_vs_SICAM.png"))


if __name__ == "__main__":
    main()
