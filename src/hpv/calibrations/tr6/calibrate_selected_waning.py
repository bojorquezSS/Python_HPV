"""Four independent bounded least-squares Tr6 F1/G fits with fixed HPV16 omega.

Reuse selected scientific inputs, their coordinate maps, objective, annual
engine and original staged TRF optimizer. No historical result files are read.
"""
import argparse
import ast
from dataclasses import asdict
from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
import time

import numpy as np

from hpv.calibrations.tr4.shared import budget as budget_module
from hpv.calibrations.tr4.shared.search.f import Evaluator, optimize_block
from hpv.calibrations.comparison_tr4_tr6_tr8 import csv_bytes, fit_metrics
from hpv.parameters.initial_conditions import calculate_initial_conditions
from . import selected_waning as transfer


OUTPUT = Path("results/Tr6/calibracion/F1_G_calibration_HPV16")
SEARCH_TOLERANCES = dict(rtol=1e-9, atol=1e-12)
ARM = "B_temporal"
SEED_ADAPTATION = (
    "Primary start is the corresponding autonomous selected Tr4 F1/G solution. "
    "Archived predecessor rate vectors (E1/E2/F2 and common_configuration) are "
    "not read; unavailable rates are replaced by the corresponding selected "
    "F1/G rates. Recoverable central CI, 25%/75% G box positions, original "
    "numeric rates and explicit progression/transmission perturbations are "
    "retained. Six starts and original search budgets are preserved. This is "
    "a documented transfer of the initialization strategy, not an exact "
    "reproduction of the historical multistart seeds."
)


def plain(value):
    if isinstance(value, np.ndarray):
        return value.tolist()
    if isinstance(value, np.generic):
        return value.item()
    if isinstance(value, dict):
        return {str(key): plain(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [plain(item) for item in value]
    return value


def write_json(path, value):
    with path.open("x", encoding="utf-8") as stream:
        json.dump(plain(value), stream, indent=2, ensure_ascii=False, allow_nan=False)


def original_numeric_rates():
    """Recover the literal numeric start from the original G source, no archives."""
    path = transfer.selected.ROOT / "src/hpv/models/tr4/joint_epidemiological_CI_experiment_G.py"
    tree = ast.parse(path.read_text(encoding="utf-8"))
    function = next(node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == "initializations")
    assignment = next(node for node in ast.walk(function) if isinstance(node, ast.Assign)
                      and any(isinstance(target, ast.Name) and target.id == "numeric" for target in node.targets))
    # np.r_[central.fixed, <eleven literal original rates/factors>].
    items = assignment.value.slice.elts
    rates = np.asarray([ast.literal_eval(item) for item in items[1:]], float)
    if rates.shape != (11,):
        raise ValueError("Original numeric seed must have exactly eleven rate coordinates")
    return rates


def initializations(candidate, all_candidates):
    module, c = candidate["module"], candidate["inputs"].conditioning
    central = calculate_initial_conditions()
    ci = np.array([central.pf[name] for name in ("CI_If", "CI_L", "CI_H")])
    primary = candidate["theta"].copy()
    central_rates = primary.copy()
    central_rates[:3] = ci
    numeric = np.r_[ci, original_numeric_rates()]
    if candidate["calibration"] == "F1":
        transient = central_rates.copy()
        transient[12:] = [.5 * primary[11], 1.5 * primary[11]]
        small = central_rates.copy()
        small[:3] = .1 * ci
        small[6:8], small[11], small[12:] = [.8, 1.2], .8, [.8, 1.2]
        large = central_rates.copy()
        large[:3] = 1.5 * ci
        starts = list(zip(("selected_Tr4_F1", "central_selected_F1_rates", "central_numeric_rates",
                           "central_transient_progressions", "alternative_small_CI_transferred_rates",
                           "alternative_large_CI_transferred_rates"),
                          (primary, central_rates, numeric, transient, small, large)))
    else:
        central_F1 = all_candidates["F1"]["theta"].copy()
        central_F1[:3] = ci
        lower, upper = primary.copy(), primary.copy()
        lower[:3] = module.LOWER + .25 * module.WIDTH
        upper[:3] = module.LOWER + .75 * module.WIDTH
        starts = list(zip(("selected_Tr4_G", "central_selected_F1_rates", "central_selected_G_rates",
                           "central_numeric_rates", "lower_quartile_selected_G_rates", "upper_quartile_selected_G_rates"),
                          (primary, central_F1, central_rates, numeric, lower, upper)))
    for _, theta in starts:
        module.validate_theta(theta, c)
        module.check_scenario(theta, candidate["calibration"])
        np.testing.assert_allclose(module.decode(module.encode(theta, c), c), theta, rtol=1e-14, atol=1e-16)
    return starts


def simulate(candidate, theta, omega, *, strict=False, budget=None):
    module = candidate["module"]
    module.validate_theta(theta, candidate["inputs"].conditioning)
    module.check_scenario(theta, candidate["calibration"])
    tolerances = candidate["tolerances"] if strict else SEARCH_TOLERANCES
    return transfer.engine.simulate(
        theta, candidate["inputs"], **tolerances, dense=strict,
        check_quadrature=strict, budget=budget,
        parameter_provider=transfer.parameter_provider(candidate, omega),
        derivative_function=transfer.tr6_derivatives,
    )


def validate_strict(candidate, theta, result):
    module, inputs = candidate["module"], candidate["inputs"]
    module.validate_theta(theta, inputs.conditioning)
    module.check_scenario(theta, candidate["calibration"])
    counts, states, checks = result["counts"], result["states"], result["checks"]
    if (counts.shape != (8, 4) or not np.isfinite(counts).all() or np.any(counts < 0)
            or states.shape != (801, 8) or not np.isfinite(states).all()
            or np.min(states) < -20 * candidate["tolerances"]["atol"]
            or checks["max_balance_error"] > 1e-9
            or checks["max_quadrature_error_normalized"] > 1e-8):
        raise ValueError("Strict numerical admissibility checks failed")
    np.testing.assert_array_equal(states[0], module.initial_state(theta, inputs.conditioning))
    np.testing.assert_array_equal(counts, result["annual_normalized"] * inputs.observations.denominators[:, None])
    curves = np.asarray(result["annual_curves"])
    for i, year in enumerate(inputs.observations.years):
        annual = curves[curves[:, 0] == year, 2:]
        np.testing.assert_array_equal(annual[0], np.zeros(4))
        np.testing.assert_array_equal(annual[-1], counts[i])
        if np.min(np.diff(annual, axis=0)) < -1e-7:
            raise ValueError("Annual incidence accumulators must be nondecreasing")


def preflight(candidates):
    checks = {}
    for label, candidate in candidates.items():
        module, inputs = candidate["module"], candidate["inputs"]
        names = candidate["scientific_configuration"]["parameter_names"]
        if len(names) != 14 or list(module.NAMES) != names:
            raise ValueError("Exactly the fourteen original independent coordinates are required")
        np.testing.assert_array_equal(candidate["theta"], [candidate["scientific_configuration"]["candidates"][label]["parameters"][name] for name in names])
        np.testing.assert_array_equal(module.weights(inputs.observations, ARM), [1., 1., 1., 1., .3, .3, 1.5, 1.5])
        if inputs.observations.mask.sum() != 31 or inputs.observations.mask[0, 3]:
            raise ValueError("The objective must contain exactly 31 observations")
        reference = transfer.selected.simulate_candidate(candidate)
        transferred = simulate(candidate, candidate["theta"], 0., strict=True)
        validate_strict(candidate, candidate["theta"], transferred)
        differences = transfer.verify_equivalence(candidate, reference, transferred)
        residual = module.residual_from_counts(transferred["counts"], inputs.observations, ARM)
        if residual.shape != (31,):
            raise ValueError("Expected exactly 31 residuals")
        np.testing.assert_allclose(residual @ residual, module.objectives(transferred["counts"], inputs.observations, ARM)["J_bal"], rtol=0, atol=0)
        initializations(candidate, candidates)
        lower, upper = module.coordinate_bounds(inputs.conditioning, label)
        checks[label] = dict(differences, residual_count=31, parameters=names,
                             coordinate_lower=lower, coordinate_upper=[float(v) if np.isfinite(v) else "unbounded" for v in upper],
                             coordinate_scales=module.COORDINATE_SCALES,
                             rate_scales=module.RATE_SCALES,
                             Tr4_reference_metrics=fit_metrics(reference["counts"], inputs.observations.counts, inputs.observations.mask),
                             Tr4_reference_objectives=module.objectives(reference["counts"], inputs.observations, ARM))
        print("Preflight " + label + ": " + json.dumps(differences), flush=True)
    # G must not silently impose its box on F1 or admit the selected F1 CI.
    try:
        candidates["G"]["module"].validate_theta(candidates["F1"]["theta"], candidates["F1"]["inputs"].conditioning)
    except ValueError:
        pass
    else:
        raise ValueError("G restrictions are not being applied")
    return checks


def convergence_status(record):
    if record["success"]:
        return "converged"
    if any(block["numerical_failure"] for block in record["blocks"]):
        return "numerical_failure"
    if any(block["budget_exhausted"] for block in record["blocks"]):
        return "budget_exhausted"
    return "not_converged"


def calibrate(candidate, omega, starts):
    module, inputs, label = candidate["module"], candidate["inputs"], candidate["calibration"]
    policy = dict(module.BUDGET)
    budget = budget_module.Budget(max_simulations=policy["max_simulations"], seconds=policy["max_seconds"])
    def model(theta, current_inputs, budget=None):
        if current_inputs is not inputs:
            raise ValueError("Calibration inputs must remain fixed")
        return simulate(candidate, theta, omega, budget=budget)
    evaluator = Evaluator(inputs, ARM, budget, label, adapter=module, simulate_fn=model)
    records, finalists = [], []
    for order, (seed_label, seed) in enumerate(starts):
        if budget.simulations >= policy["max_simulations"] or time.perf_counter() - budget.started >= policy["max_seconds"]:
            records.append(dict(label=seed_label, order=order, status="not_started_global_budget", success=False))
            continue
        before, started = budget.simulations, time.perf_counter()
        evaluator.start_limit = min(policy["max_simulations"], before + policy["simulations_per_start"])
        current, final, blocks, initial_J = seed.copy(), None, [], None
        print(f"Inicio {label} omega={omega:.12g}: {seed_label}", flush=True)
        try:
            initial_J = evaluator.physical(seed)["J"]
        except (RuntimeError, ValueError, FloatingPointError, OverflowError):
            pass
        for name, indices, max_nfev in zip(("CI", "rates", "joint"), (range(3), range(3, 14), range(14)), policy["block_nfev"]):
            record, item = optimize_block(evaluator, current, indices, name, max_nfev, adapter=module)
            blocks.append(record)
            if item is not None:
                current, final = item["theta"], item
            if record["numerical_failure"] or budget.simulations >= evaluator.start_limit or time.perf_counter() - budget.started >= policy["max_seconds"]:
                break
        record = dict(label=seed_label, order=order, theta_initial=seed, J_bal_initial=initial_J,
                      theta=final["theta"] if final else None, J_bal=final["J"] if final else None,
                      success=bool(blocks and blocks[-1]["label"] == "joint" and blocks[-1]["success"]),
                      blocks=blocks, actual_simulations=budget.simulations-before,
                      elapsed_seconds=time.perf_counter()-started)
        record["status"] = convergence_status(record)
        records.append(record)
        if final is not None:
            finalists.append((record, final))
        print(f"Fin {label} {seed_label}: J_bal={record['J_bal']} estado={record['status']} simulaciones={record['actual_simulations']}", flush=True)
    search_seconds = time.perf_counter() - budget.started
    diagnostic = budget_module.Budget(max_simulations=policy["diagnostic_max_simulations"], seconds=policy["diagnostic_max_seconds"])
    checked, precision = [], []
    for record, item in sorted(finalists, key=lambda value: (not value[0]["success"], value[1]["J"], value[0]["order"])):
        try:
            diagnostic.reserve()
            strict = simulate(candidate, item["theta"], omega, strict=True, budget=diagnostic)
            validate_strict(candidate, item["theta"], strict)
            normalized_difference = float(np.max(np.abs(strict["counts"] - item["result"]["counts"]) / inputs.observations.scales))
            if normalized_difference > 1e-5:
                raise ValueError("Strict/search prediction difference exceeds the original 1e-5 scale tolerance")
            metrics = dict(transfer.descriptive_errors(candidate, strict),
                           MAPE_percent=fit_metrics(strict["counts"], inputs.observations.counts, inputs.observations.mask)["MAPE_percent"])
            precision.append(dict(label=record["label"], passed=True, max_difference_scale=normalized_difference,
                                  J_bal=metrics["J_bal"], checks=strict["checks"]))
            checked.append((record, item["theta"], strict, metrics))
        except (RuntimeError, ValueError, AssertionError, FloatingPointError, OverflowError) as exc:
            precision.append(dict(label=record["label"], passed=False, error=str(exc)))
    if not checked:
        raise RuntimeError("No strictly verified Tr6 solution: " + label)
    checked.sort(key=lambda value: (not value[0]["success"], value[3]["J_bal"], value[0]["order"]))
    record, theta, result, metrics = checked[0]
    details = dict(omega=omega, selected_start=record["label"], converged=record["success"],
                   status=record["status"], provisional=not record["success"],
                   selected_solver_message=record["blocks"][-1]["message"],
                   actual_simulations=budget.simulations, elapsed_seconds=search_seconds,
                   declared_budget=policy, starts=records, strict_precision_checks=precision,
                   diagnostic_simulations=diagnostic.simulations, **metrics)
    return theta, result, details


def create_run_directory():
    parent = transfer.selected.ROOT / OUTPUT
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


def run(vaccination_formulation="weighted_coverage"):
    candidates = {label: transfer.selected.load_candidate(label, vaccination_formulation=vaccination_formulation) for label in ("F1", "G")}
    checks = preflight(candidates)
    rates = transfer.omega_rates()
    destination = create_run_directory()
    methodology = dict(vaccination_formulation=vaccination_formulation, seed_adaptation=SEED_ADAPTATION, omega_fixed=True, alpha=transfer.ALPHA,
                       variant=transfer.VARIANT, arm=ARM, search_tolerances=SEARCH_TOLERANCES,
                       strict_tolerances=candidates["F1"]["tolerances"], max_step=.2,
                       optimizer=dict(method="trf", loss="linear", ftol=1e-7, xtol=1e-7, gtol=1e-6,
                                      jacobian="Original feasible forward/backward differences: 2e-5*max(abs(z), coordinate_scale)"),
                       selection="Strictly verified joint-converged candidates first, then minimum strict J_bal; otherwise provisional minimum strict J_bal; seed order breaks ties",
                       inputs="src/hpv/calibrations/tr4/selected/scientific_configuration.json",
                       epidemiological_acceptance="Not established by numerical convergence",
                       fixed_conditioning=asdict(candidates["F1"]["inputs"].conditioning),
                       calendar=candidates["F1"]["scientific_configuration"]["calendar"])
    summary, fits, results = [], {}, {}
    print("Carpeta run: " + str(destination), flush=True)
    print("Adaptación de semillas: " + SEED_ADAPTATION, flush=True)
    for label, candidate in candidates.items():
        starts = initializations(candidate, candidates)
        for group, omega in rates.items():
            key = label + "_" + group
            theta, result, details = calibrate(candidate, omega, starts)
            fits[key], results[key] = details, result
            parameters = dict(vaccination_formulation=vaccination_formulation, model="Tr6", candidate=label, group=group, alpha=transfer.ALPHA,
                              omega_variant=transfer.VARIANT, omega_fixed=omega,
                              parameter_names=candidate["module"].NAMES,
                              parameters=dict(zip(candidate["module"].NAMES, theta)),
                              initial_state=result["states"][0], conditioning=asdict(candidate["inputs"].conditioning),
                              converged=details["converged"], status=details["status"],
                              selected_start=details["selected_start"],
                              Tr4_reference_parameters=dict(zip(candidate["module"].NAMES, candidate["theta"])),
                              epidemiological_acceptance="Not established")
            write_json(destination / (key + "_parameters.json"), parameters)
            with (destination / (key + "_predictions.csv")).open("xb") as stream:
                stream.write(transfer._prediction_csv(candidate, result))
            summary.append(dict(scenario="Tr6-" + label + "-" + group, omega=omega,
                                J_bal=details["J_bal"], MAE=details["MAE"], RMSE=details["RMSE"],
                                MAPE_percent=details["MAPE_percent"], converged=details["converged"],
                                status=details["status"], selected_start=details["selected_start"],
                                actual_simulations=details["actual_simulations"], elapsed_seconds=details["elapsed_seconds"],
                                **dict(zip(candidate["module"].NAMES, map(float, theta)))))
            print("Resultado " + key + ": " + json.dumps(plain(summary[-1])), flush=True)
    obs = candidates["F1"]["inputs"].observations
    upper_limits = 1.08 * np.max(np.vstack([np.nan_to_num(obs.counts), *(result["counts"] for result in results.values())]), axis=0)
    for label in candidates:
        for group in rates:
            key = label + "_" + group
            content = transfer.make_figure(label, obs, {group: results[key]["counts"]}, upper_limits, calibrated=True)
            with (destination / (key + "_vs_SICAM.png")).open("xb") as stream:
                stream.write(content)
    with (destination / "calibration_summary.csv").open("xb") as stream:
        stream.write(csv_bytes(summary))
    write_json(destination / "optimization_results.json", dict(methodology=methodology, preflight=checks, calibrations=fits))
    return dict(output=str(destination), omega=rates, calibrations=summary)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--vaccination-formulation", choices=("weighted_coverage", "weighted_rate"), default="weighted_coverage")
    args = parser.parse_args(argv)
    try:
        summary = run(args.vaccination_formulation)
    except (OSError, ValueError, RuntimeError, KeyError, ImportError, AssertionError) as exc:
        parser.exit(1, "Calibration failed: " + str(exc) + "\n")
    print(json.dumps(plain(summary), ensure_ascii=True))
    print("Carpeta run: " + summary["output"])
    for label in ("F1", "G"):
        for group in ("A16", "B16"):
            print("Figura: " + str(Path(summary["output"]) / (label + "_" + group + "_vs_SICAM.png")))


if __name__ == "__main__":
    main()
