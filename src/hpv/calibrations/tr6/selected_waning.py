"""Fixed F1/G transfer to Tr6: HPV16 waning, alpha=.01, central variant.

The 1% threshold is the specified scientific assumption, motivated by its
approximate agreement with the upper natural-infection antibody band (~65
EU/ml); it is not clinical proof of loss of immunity. SICAM observations and
the original fitted parameters are retained without genotype reallocation.
"""
import argparse
from dataclasses import asdict
from datetime import datetime, timedelta, timezone
from io import BytesIO
import json
from pathlib import Path

import numpy as np

from hpv.calibrations.tr4.selected import selected_simulation as selected
from hpv.calibrations.tr4.selected.comparison_sicam import (
    _prediction_csv, _require_empty, _validate_prediction,
)
from hpv.calibrations.tr4.shared.integration import f as engine
from hpv.models.tr6.equations import derivatives as tr6_derivatives
from hpv.models.tr6.parameters import Tr6Parameters
from hpv.parameters.waning import calculate_waning


OUTPUT = Path("results/Tr6/calibracion/F1_G_waning_HPV16_vs_SICAM")
ALPHA = .01
VARIANT = "central"
# Compare normalized states and accumulated incidences with the solver's strict
# tolerances, allowing tenfold numerical propagation and export roundoff.
EQUIVALENCE_RTOL = 1e-10
EQUIVALENCE_ATOL = 1e-13


def omega_rates():
    """Use the current deterministic waning calculation, never historical K."""
    waning = calculate_waning()
    hits = np.flatnonzero(waning.alpha == ALPHA)
    if len(hits) != 1:
        raise ValueError("The requested waning threshold must exist exactly")
    return {group: float(waning.omega_annual[group][hits[0]]) for group in ("A16", "B16")}


def parameter_provider(candidate, omega):
    """Preserve every instantaneous F1/G value, adding only annual omega.

    Conditioning constants stay fixed. Demography, annual vaccination and the
    four transmission/progression blocks remain controlled by the original
    providers, including their annual endpoint and segment closure policies.
    Tr6 has no male vaccine state or rate: male vaccination is absent.
    """
    if not np.isscalar(omega) or not np.isfinite(omega) or omega < 0:
        raise ValueError("omega must be a finite nonnegative annual rate")

    def provide(t, theta, phase_inputs, conditioning=None, year_index=None):
        # F1 and G already share this exact annual provider in the selected engine.
        original = engine.family.segment_parameter_at(
            t, theta, phase_inputs, conditioning, year_index,
        )
        return Tr6Parameters(**asdict(original), omega=float(omega))

    return provide


def simulate_transfer(candidate, omega, *, prediction_validator=None):
    candidate["module"].validate_theta(candidate["theta"], candidate["inputs"].conditioning)
    candidate["module"].check_scenario(candidate["theta"], candidate["calibration"])
    result = engine.simulate(
        candidate["theta"], candidate["inputs"], **candidate["tolerances"],
        dense=True, check_quadrature=True,
        parameter_provider=parameter_provider(candidate, omega),
        derivative_function=tr6_derivatives,
    )
    validator = _validate_prediction if prediction_validator is None else prediction_validator
    validator(candidate, result)
    return result


def verify_equivalence(candidate, reference, transferred):
    """Fail closed before positive omega; compare every sampled state/cell."""
    if not np.array_equal(reference["times"], transferred["times"]):
        raise ValueError("Tr4/Tr6 trajectory calendars differ; experiment stopped")
    obs = candidate["inputs"].observations
    differences = {}
    for name in ("states", "boundary_states", "annual_normalized", "counts"):
        actual, expected = transferred[name], reference[name]
        # Annual case counts have the original year-specific population scale.
        atol = EQUIVALENCE_ATOL * obs.denominators[:, None] if name == "counts" else EQUIVALENCE_ATOL
        if (
            actual.shape != expected.shape or not np.isfinite(actual).all()
            or not np.all(np.abs(actual - expected) <= atol + EQUIVALENCE_RTOL * np.abs(expected))
        ):
            raise ValueError("Tr4/Tr6 omega=0 equivalence failed: " + name)
        differences["max_abs_" + name] = float(np.max(np.abs(actual - expected)))
    return differences


def descriptive_errors(candidate, result):
    obs = candidate["inputs"].observations
    residuals = (result["counts"] - obs.counts)[obs.mask]
    if residuals.shape != (31,):
        raise ValueError("Exactly 31 observed cells must enter the errors")
    return dict(
        observations=31, MAE=float(np.mean(np.abs(residuals))),
        RMSE=float(np.sqrt(np.mean(residuals ** 2))),
        **candidate["module"].objectives(result["counts"], obs, "B_temporal"),
    )


def make_figure(label, obs, predictions, upper_limits, *, model="Tr6", calibrated=False, parameter_origin=None):
    from matplotlib.backends.backend_agg import FigureCanvasAgg
    from matplotlib.figure import Figure
    from matplotlib.ticker import FuncFormatter, MaxNLocator

    figure = Figure(figsize=(12, 8), facecolor="white")
    FigureCanvasAgg(figure)
    axes = figure.subplots(2, 2, sharex=True)
    figure.subplots_adjust(left=.095, right=.98, bottom=.19, top=.82, wspace=.25, hspace=.36)
    titles = ("a  HPV" if model == "Tr8" or calibrated else "a  HPV femenino", "b  LSIL", "c  HSIL", "d  CC")
    try:
        for j, (axis, title) in enumerate(zip(axes.flat, titles)):
            for group, color in (("A16", "#0072B2"), ("B16", "#009E73")):
                if group not in predictions:
                    continue
                series_label = f"{model}-{label}+{group}" if model == "Tr8" or calibrated else label + " + " + group
                axis.plot(obs.years, predictions[group][:, j], color=color,
                          linewidth=2.2, label=series_label)
            mask = obs.mask[:, j]
            axis.scatter(obs.years[mask], obs.counts[mask, j], color="black",
                         edgecolor="white", linewidth=.7, s=43, label="SICAM", zorder=3)
            if len(axis.collections[0].get_offsets()) != (8 if j < 3 else 7):
                raise ValueError("Incorrect SICAM marker count")
            if any(len(line.get_xdata()) != 8 for line in axis.lines):
                raise ValueError("Annual predictions must have exactly eight points")
            axis.set(xlim=(2015.7, 2023.3), ylim=(0, float(upper_limits[j])),
                     ylabel="Casos nuevos anuales", xlabel="AÃ±o")
            axis.set_title(title, loc="left", fontsize=12, fontweight="bold", pad=10)
            axis.set_xticks(obs.years)
            axis.tick_params(axis="both", labelsize=9)
            axis.tick_params(axis="x", labelbottom=True)
            axis.yaxis.set_major_locator(MaxNLocator(nbins=5, integer=True))
            axis.yaxis.set_major_formatter(FuncFormatter(lambda value, _: f"{value:,.0f}".replace(",", "\u2009")))
            axis.grid(axis="y", color="#DDE2E7", linewidth=.7)
            axis.set_axisbelow(True)
            for side in ("top", "right"):
                axis.spines[side].set_visible(False)
        figure.suptitle(f"{model}: {label} con pÃ©rdida de protecciÃ³n frente a SICAM", y=.965,
                       fontsize=17, fontweight="bold")
        parameter_note = parameter_origin or ("parÃ¡metros reestimados" if calibrated else "parÃ¡metros F1/G conservados")
        figure.text(.5, .905, "Omega HPV16 Â· Î± = 0.01 Â· variante central Â· " + parameter_note,
                    ha="center", fontsize=11, color="#46515C")
        handles, labels = axes.flat[0].get_legend_handles_labels()
        figure.legend(handles, labels, loc="lower center", bbox_to_anchor=(.5, .075),
                      ncol=3, frameon=False, fontsize=11)
        figure.text(.5, .035, "31 observaciones SICAM; CC de 2016 sin observaciÃ³n. Escalas verticales comunes entre F1 y G.",
                    ha="center", fontsize=9, color="#46515C")
        if any(axis.get_ylim() != (0., float(upper_limits[j])) for j, axis in enumerate(axes.flat)):
            raise ValueError("Figures must use the same panel limits")
        stream = BytesIO()
        figure.savefig(stream, format="png", dpi=300, facecolor="white")
        return stream.getvalue()
    finally:
        figure.clear()


def new_run_path():
    """Name a new run using Hermosillo time; microseconds distinguish runs."""
    stamp = datetime.now(timezone(timedelta(hours=-7))).strftime("%Y%m%d_%H%M%S_%f")
    return selected.ROOT / OUTPUT / ("run_" + stamp)


def run(vaccination_formulation="weighted_coverage"):
    destination = new_run_path()
    if destination.exists():
        raise FileExistsError("La carpeta de ejecuciÃ³n ya existe: " + str(destination))
    candidates = {label: selected.load_candidate(label, vaccination_formulation=vaccination_formulation) for label in ("F1", "G")}
    obs = candidates["F1"]["inputs"].observations
    other = candidates["G"]["inputs"].observations
    for name in ("years", "counts", "mask", "denominators"):
        if not np.array_equal(getattr(obs, name), getattr(other, name), equal_nan=True):
            raise ValueError("F1/G observations and denominators must agree")
    equivalence = {}
    # Both candidates must pass before any positive-omega integration.
    for label, candidate in candidates.items():
        reference = selected.simulate_candidate(candidate)
        transferred = simulate_transfer(candidate, 0.)
        equivalence[label] = verify_equivalence(candidate, reference, transferred)
        print("omega=0 " + label + ": " + json.dumps(equivalence[label]), flush=True)
    rates = omega_rates()
    results, errors, products = {}, {}, {}
    for label, candidate in candidates.items():
        for group, omega in rates.items():
            key = label + "_" + group
            results[key] = simulate_transfer(candidate, omega)
            errors[key] = dict(omega=omega, **descriptive_errors(candidate, results[key]))
            products[key + "_vs_SICAM.csv"] = _prediction_csv(candidate, results[key])
            print(key + ": " + json.dumps(errors[key]), flush=True)
    upper_limits = 1.08 * np.max(np.vstack([
        obs.counts[1:], np.nan_to_num(obs.counts[:1]),
        *(result["counts"] for result in results.values()),
    ]), axis=0)
    for label in candidates:
        predictions = {group: results[label + "_" + group]["counts"] for group in rates}
        products[label + "_A16_B16_vs_SICAM.png"] = make_figure(label, obs, predictions, upper_limits)
    destination.mkdir(parents=True, exist_ok=False)
    _require_empty(destination)
    for name, content in products.items():
        with (destination / name).open("xb") as stream:
            stream.write(content)
    return dict(vaccination_formulation=vaccination_formulation, output=str(destination), equivalence=equivalence, omega=rates,
                errors=errors, upper_limits=upper_limits.tolist(),
                numerical_checks={key: value["checks"] for key, value in results.items()})


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--vaccination-formulation", choices=("weighted_coverage", "weighted_rate"), default="weighted_coverage")
    args = parser.parse_args(argv)
    try:
        summary = run(args.vaccination_formulation)
    except (OSError, ValueError, RuntimeError, KeyError, ImportError, AssertionError) as exc:
        parser.exit(1, str(exc) + "\n")
    print(json.dumps(summary, ensure_ascii=True))


if __name__ == "__main__":
    main()
