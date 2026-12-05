"""Selected F1/G transfer to Tr8 with HPV16 waning and no male vaccination.

All scientific inputs and annual integration are reused from the Tr6 transfer.
Only the ninth state Vm=0 and the Tr8 parameter k_m=0 are introduced. The
alpha=.01 central waning hypothesis does not establish clinical loss of immunity.
"""
import argparse
from dataclasses import asdict
from datetime import datetime, timedelta, timezone
import json
from pathlib import Path

import numpy as np

from hpv.calibrations.tr6 import selected_waning as tr6
from hpv.models.tr8.equations import derivatives as tr8_derivatives
from hpv.models.tr8.parameters import Tr8Parameters


OUTPUT = Path("results/Tr8/calibracion/F1_G_waning_HPV16_vs_SICAM")
SHARED = np.array([0, 1, 2, 3, 4, 5, 6, 8])
# The same tenfold propagation allowance as the Tr6 transfer: normalized
# atol=1e-13, rtol=1e-10; annual case atol is multiplied by its denominator.
# Vm has an exact invariant zero; its absolute allowance is also 1e-13.
VM_ATOL = tr6.EQUIVALENCE_ATOL


def parameter_provider(candidate, omega):
    original = tr6.parameter_provider(candidate, omega)

    def provide(t, theta, phase_inputs, conditioning=None, year_index=None):
        p = original(t, theta, phase_inputs, conditioning, year_index)
        return Tr8Parameters(**asdict(p), k_m=0.)

    return provide


def initial_vector(candidate):
    state = candidate["module"].initial_state(candidate["theta"], candidate["inputs"].conditioning)
    return np.insert(state, 7, 0.)


def incidence_flows(state, parameters):
    """The original four female incidence flows on the shared states."""
    return tr6.engine.family.incidence_flows(np.asarray(state)[SHARED], parameters)


def shared_result(result):
    return dict(result, states=result["states"][:, SHARED],
                boundary_states=result["boundary_states"][:, SHARED])


def simulate_transfer(candidate, omega, *, prediction_validator=None):
    candidate["module"].validate_theta(candidate["theta"], candidate["inputs"].conditioning)
    candidate["module"].check_scenario(candidate["theta"], candidate["calibration"])
    result = tr6.engine.simulate(
        candidate["theta"], candidate["inputs"], **candidate["tolerances"],
        dense=True, check_quadrature=True, initial_vector=initial_vector(candidate),
        parameter_provider=parameter_provider(candidate, omega),
        derivative_function=tr8_derivatives, incidence_function=incidence_flows,
    )
    # Includes dense samples and all annual boundaries, without clipping Vm.
    max_vm = float(max(np.max(np.abs(result["states"][:, 7])),
                       np.max(np.abs(result["boundary_states"][:, 7]))))
    if not np.isfinite(max_vm) or max_vm > VM_ATOL:
        raise ValueError("Tr8 Vm must remain zero with km=0 and Vm0=0")
    result["checks"]["max_abs_Vm"] = max_vm
    validator = tr6._validate_prediction if prediction_validator is None else prediction_validator
    validator(candidate, shared_result(result))
    return result


def verify_equivalence(candidate, reference, transferred):
    if not np.isfinite(transferred["states"]).all():
        raise ValueError("Tr8 contains nonfinite states")
    max_vm = float(max(np.max(np.abs(transferred["states"][:, 7])),
                       np.max(np.abs(transferred["boundary_states"][:, 7]))))
    if not np.isfinite(max_vm) or max_vm > VM_ATOL:
        raise ValueError("Tr6/Tr8 equivalence failed: Vm is not zero")
    try:
        differences = tr6.verify_equivalence(candidate, reference, shared_result(transferred))
    except ValueError as exc:
        raise ValueError("Tr6/Tr8 equivalence failed; no figures will be generated: " + str(exc)) from exc
    return dict(differences, max_abs_Vm=max_vm)


def create_run_directory():
    """Reserve a new directory atomically; seconds in Hermosillo local time."""
    parent = tr6.selected.ROOT / OUTPUT
    parent.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(timezone(timedelta(hours=-7))).strftime("%Y%m%d_%H%M%S")
    index = 0
    while True:
        suffix = "" if index == 0 else f"_{index:02d}"
        destination = parent / ("run_" + stamp + suffix)
        try:
            destination.mkdir(exist_ok=False)
        except FileExistsError:
            index += 1
            continue
        return destination


def run(vaccination_formulation="weighted_coverage"):
    candidates = {label: tr6.selected.load_candidate(label, vaccination_formulation=vaccination_formulation) for label in ("F1", "G")}
    obs = candidates["F1"]["inputs"].observations
    other = candidates["G"]["inputs"].observations
    for name in ("years", "counts", "mask", "denominators"):
        if not np.array_equal(getattr(obs, name), getattr(other, name), equal_nan=True):
            raise ValueError("F1/G must retain identical SICAM data and denominators")
    rates = tr6.omega_rates()
    results, equivalence = {}, {}
    # Validate all four actual scenarios against Tr6 before creating any figure.
    for label, candidate in candidates.items():
        for group, omega in rates.items():
            key = label + "_" + group
            reference = tr6.simulate_transfer(candidate, omega)
            result = simulate_transfer(candidate, omega)
            equivalence[key] = verify_equivalence(candidate, reference, result)
            results[key] = result
            print("Tr6/Tr8 " + key + ": " + json.dumps(equivalence[key]), flush=True)
    errors, products = {}, {}
    for label, candidate in candidates.items():
        for group in rates:
            key = label + "_" + group
            errors[key] = tr6.descriptive_errors(candidate, results[key])
            products[key + "_vs_SICAM.csv"] = tr6._prediction_csv(candidate, results[key])
            print(key + ": " + json.dumps(errors[key]), flush=True)
    upper_limits = 1.08 * np.max(np.vstack([
        obs.counts[1:], np.nan_to_num(obs.counts[:1]),
        *(result["counts"] for result in results.values()),
    ]), axis=0)
    for label in candidates:
        predictions = {group: results[label + "_" + group]["counts"] for group in rates}
        products[label + "_A16_B16_vs_SICAM.png"] = tr6.make_figure(
            label, obs, predictions, upper_limits, model="Tr8",
        )
    destination = create_run_directory()
    for name, content in products.items():
        with (destination / name).open("xb") as stream:
            stream.write(content)
    return dict(vaccination_formulation=vaccination_formulation, output=str(destination), omega=rates, equivalence=equivalence,
                errors=errors, upper_limits=upper_limits.tolist(),
                numerical_checks={key: result["checks"] for key, result in results.items()})


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--vaccination-formulation", choices=("weighted_coverage", "weighted_rate"), default="weighted_coverage")
    args = parser.parse_args(argv)
    try:
        summary = run(args.vaccination_formulation)
    except (OSError, ValueError, RuntimeError, KeyError, ImportError, AssertionError) as exc:
        parser.exit(1, str(exc) + "\n")
    print(json.dumps(summary, ensure_ascii=True))
    destination = Path(summary["output"])
    print("Carpeta run: " + str(destination))
    for label in ("F1", "G"):
        print("Figura: " + str(destination / (label + "_A16_B16_vs_SICAM.png")))


if __name__ == "__main__":
    main()
