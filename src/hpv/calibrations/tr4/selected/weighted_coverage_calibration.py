"""Re-estimate Tr4 F1/G using original constraints and weighted coverage only.

The autonomous selected scientific inputs supply observations and fixed inputs.
The original F/G maps, staged least-squares optimizer and LSODA engine supply
all scientific calculations; historical orchestration/exporters are not run.
"""
import argparse
import ast
import csv
from dataclasses import asdict
from datetime import datetime, timedelta, timezone
from io import StringIO
import json
from pathlib import Path
import time

import numpy as np

from hpv.calibrations.comparison_tr4_tr6_tr8 import csv_bytes, fit_metrics
from hpv.calibrations.tr4.shared.budget import Budget
from hpv.calibrations.tr4.shared.search.f import Evaluator, optimize_block
from hpv.parameters.initial_conditions import calculate_initial_conditions
from . import selected_simulation as science
from .comparison_sicam import _prediction_csv
from hpv.models.tr4.parameters import annual_vaccination_nodes
from .vaccination_simulation import plain
from .weighted_coverage_figures import write_saved_figures


FORMULATION = "weighted_coverage"
ARM = "B_temporal"
OUTPUT = Path("results/Tr4/calibracion")
SEARCH_TOLERANCES = dict(rtol=1e-9, atol=1e-12)
STABILITY_TOLERANCES = dict(rtol=2e-12, atol=2e-15)
SEED_POLICY = (
    "Six deterministic starts include the selected corresponding Tr4 solution, "
    "central CI with selected rates, original G literal numeric rates, original "
    "small/large CI and transient-factor perturbations (F1), and central F1 rates "
    "and 25%/75% positions in the original G CI box (G). Predecessor E/F2/archive "
    "rate vectors are not read: selected F1/G rates replace those unavailable "
    "seed rates. This preserves the initialization strategy, not the exact "
    "historical seed vectors. No seed is imposed as the fitted solution."
)


def load_candidates():
    return {label: science.load_candidate(label, vaccination_formulation=FORMULATION)
            for label in ("F1", "G")}


def original_numeric_rates():
    """Read the existing eleven literal rates/factors without archive I/O."""
    path = science.ROOT / "src/hpv/models/tr4/joint_epidemiological_CI_experiment_G.py"
    tree = ast.parse(path.read_text(encoding="utf-8"))
    function = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "initializations")
    assignment = next(n for n in ast.walk(function) if isinstance(n, ast.Assign)
                      and any(isinstance(t, ast.Name) and t.id == "numeric" for t in n.targets))
    rates = np.asarray([ast.literal_eval(n) for n in assignment.value.slice.elts[1:]], float)
    if rates.shape != (11,):
        raise ValueError("Expected eleven original numeric rates/factors")
    return rates


def initializations(candidate, candidates):
    module, conditioning = candidate["module"], candidate["inputs"].conditioning
    central = calculate_initial_conditions()
    ci = np.asarray([central.pf[name] for name in ("CI_If", "CI_L", "CI_H")])
    primary = candidate["theta"].copy()
    central_rates = primary.copy()
    central_rates[:3] = ci
    numeric = np.r_[ci, original_numeric_rates()]
    if candidate["calibration"] == "F1":
        transient = central_rates.copy()
        transient[12:] = [.5*primary[11], 1.5*primary[11]]
        small = central_rates.copy()
        small[:3] = .1*ci
        small[6:8], small[11], small[12:] = [.8, 1.2], .8, [.8, 1.2]
        large = central_rates.copy()
        large[:3] = 1.5*ci
        starts = list(zip(("selected_F1", "central_selected_rates", "central_numeric_rates",
                           "transient_progressions", "small_CI", "large_CI"),
                          (primary, central_rates, numeric, transient, small, large)))
    else:
        central_f1 = candidates["F1"]["theta"].copy()
        central_f1[:3] = ci
        low, high = primary.copy(), primary.copy()
        low[:3], high[:3] = module.LOWER+.25*module.WIDTH, module.LOWER+.75*module.WIDTH
        starts = list(zip(("selected_G", "central_F1_rates", "central_selected_rates",
                           "central_numeric_rates", "lower_quartile_CI", "upper_quartile_CI"),
                          (primary, central_f1, central_rates, numeric, low, high)))
    for _, theta in starts:
        module.validate_theta(theta, conditioning)
        module.check_scenario(theta, candidate["calibration"])
        np.testing.assert_allclose(module.decode(module.encode(theta, conditioning), conditioning),
                                   theta, rtol=1e-14, atol=1e-16)
    return starts


def simulate(candidate, theta, *, strict=False, budget=None, tighter=False):
    if candidate.get("vaccination_formulation") != FORMULATION:
        raise ValueError("This experiment requires weighted_coverage exclusively")
    module, inputs = candidate["module"], candidate["inputs"]
    module.validate_theta(theta, inputs.conditioning)
    module.check_scenario(theta, candidate["calibration"])
    tolerances = STABILITY_TOLERANCES if tighter else candidate["tolerances"] if strict else SEARCH_TOLERANCES
    return module.simulate(theta, inputs, **tolerances, dense=strict or tighter,
                           check_quadrature=strict or tighter, budget=budget)


def validate_solution(candidate, theta, result):
    module, inputs = candidate["module"], candidate["inputs"]
    module.validate_theta(theta, inputs.conditioning)
    module.check_scenario(theta, candidate["calibration"])
    states, counts = result["states"], result["counts"]
    if (states.shape != (801, 8) or counts.shape != (8, 4)
            or not np.isfinite(states).all() or not np.isfinite(counts).all()
            or np.min(states) < -20*candidate["tolerances"]["atol"] or np.any(counts < 0)):
        raise ValueError("Final states or annual predictions are inadmissible")
    np.testing.assert_array_equal(states[0], module.initial_state(theta, inputs.conditioning))
    if states[0, 1] != 0 or inputs.conditioning.vf0 != 0:
        raise ValueError("Vf0 must remain zero")
    nf, nm = states[:, :6].sum(axis=1), states[:, 6:].sum(axis=1)
    if np.max(np.abs(np.r_[nf-1, nm-1])) > 1e-9:
        raise ValueError("Dense differentiated population balances failed")
    np.testing.assert_array_equal(counts, result["annual_normalized"]*inputs.observations.denominators[:, None])
    curves = np.asarray(result["annual_curves"])
    for i, year in enumerate(inputs.observations.years):
        annual = curves[curves[:, 0] == year, 2:]
        np.testing.assert_array_equal(annual[0], np.zeros(4))
        np.testing.assert_array_equal(annual[-1], counts[i])
        if np.min(np.diff(annual, axis=0)) < -1e-7:
            raise ValueError("Annual accumulators decreased")
    if result["checks"]["max_quadrature_error_normalized"] > 1e-8:
        raise ValueError("Quadrature and annual accumulators disagree")
    return dict(result["checks"], max_female_balance_error=float(np.max(abs(nf-1))),
                max_male_balance_error=float(np.max(abs(nm-1))), min_state=float(np.min(states)),
                final_Sf_percent=float(100*states[-1, 0]/nf[-1]),
                final_Vf_percent=float(100*states[-1, 1]/nf[-1]),
                final_calendar_time=2024.)


def metrics_rows(candidate, result):
    obs = candidate["inputs"].observations
    rows = [dict(period="2016-2023", indicator=name,
                 **fit_metrics(result["counts"][:, j], obs.counts[:, j], obs.mask[:, j]),
                 J_bal="", J_raw="", J_uniform="")
            for j, name in enumerate(("HPV", "LSIL", "HSIL", "CC"))]
    rows.append(dict(period="2016-2023", indicator="ALL",
                     **fit_metrics(result["counts"], obs.counts, obs.mask),
                     **candidate["module"].objectives(result["counts"], obs, ARM)))
    for start, end in ((2020, 2021), (2022, 2023)):
        index = (obs.years >= start) & (obs.years <= end)
        for j, name in enumerate(("HPV", "LSIL", "HSIL", "CC")):
            rows.append(dict(period=f"{start}-{end}", indicator=name,
                **fit_metrics(result["counts"][index, j], obs.counts[index, j], obs.mask[index, j]),
                J_bal="", J_raw="", J_uniform=""))
        rows.append(dict(period=f"{start}-{end}", indicator="ALL",
            **fit_metrics(result["counts"][index], obs.counts[index], obs.mask[index]),
            J_bal="", J_raw="", J_uniform=""))
    return rows


def preflight(candidates):
    outcomes = {}
    for label, candidate in candidates.items():
        module, inputs = candidate["module"], candidate["inputs"]
        if len(module.NAMES) != 14 or inputs.observations.mask.sum() != 31 or inputs.observations.mask[0, 3]:
            raise ValueError("Exactly fourteen coordinates and 31 observations are required")
        np.testing.assert_array_equal(inputs.observations.years, np.arange(2016, 2024))
        np.testing.assert_array_equal(module.weights(inputs.observations, ARM), [1, 1, 1, 1, .3, .3, 1.5, 1.5])
        np.testing.assert_array_equal(candidate["vaccination_nodes"]["k_f"],
            annual_vaccination_nodes(inputs.observations.years, vaccination_formulation=FORMULATION)["k_f"])
        if np.any(candidate["vaccination_nodes"]["k_m"] != 0):
            raise ValueError("Male vaccination must be zero")
        initializations(candidate, candidates)
        baseline = simulate(candidate, candidate["theta"], strict=True)
        checks = validate_solution(candidate, candidate["theta"], baseline)
        residual = module.residual_from_counts(baseline["counts"], inputs.observations, ARM)
        assert residual.shape == (31,)
        assert residual@residual == module.objectives(baseline["counts"], inputs.observations, ARM)["J_bal"]
        outcomes[label] = baseline
        print(f"Preflight {label}: weighted_coverage, 14 parÃ¡metros, 31 observaciones, balance={checks['max_balance_error']:.3g}", flush=True)
    return outcomes


def calibrate(candidate, starts):
    module, inputs, label = candidate["module"], candidate["inputs"], candidate["calibration"]
    policy = dict(module.BUDGET)
    budget = Budget(max_simulations=policy["max_simulations"], seconds=policy["max_seconds"])
    def model(theta, current_inputs, budget=None):
        if current_inputs is not inputs:
            raise ValueError("Calibration inputs changed")
        return simulate(candidate, theta, budget=budget)
    evaluator = Evaluator(inputs, ARM, budget, label, adapter=module, simulate_fn=model)
    records, finalists = [], []
    for order, (name, seed) in enumerate(starts):
        if budget.simulations >= policy["max_simulations"] or time.perf_counter()-budget.started >= policy["max_seconds"]:
            records.append(dict(label=name, theta_initial=seed, status="not_started_global_budget", success=False))
            continue
        before, started = budget.simulations, time.perf_counter()
        evaluator.start_limit = min(policy["max_simulations"], before+policy["simulations_per_start"])
        current, best, blocks, initial_J = seed.copy(), None, [], None
        print(f"Inicio {label}: {name}", flush=True)
        try:
            initial_J = evaluator.physical(seed)["J"]
        except (RuntimeError, ValueError, FloatingPointError, OverflowError):
            pass
        for block, indices, nfev in zip(("CI", "rates", "joint"),
                                        (range(3), range(3, 14), range(14)), policy["block_nfev"]):
            record, item = optimize_block(evaluator, current, indices, block, nfev, adapter=module)
            blocks.append(record)
            if item is not None:
                current, best = item["theta"], item
            if record["numerical_failure"] or budget.simulations >= evaluator.start_limit or time.perf_counter()-budget.started >= policy["max_seconds"]:
                break
        success = bool(blocks and blocks[-1]["label"] == "joint" and blocks[-1]["success"])
        status = ("converged" if success else "numerical_failure" if any(b["numerical_failure"] for b in blocks)
                  else "budget_exhausted" if any(b["budget_exhausted"] for b in blocks) else "not_converged")
        record = dict(label=name, order=order, theta_initial=seed, J_bal_initial=initial_J,
                      theta=best["theta"] if best else None, J_bal=best["J"] if best else None,
                      success=success, status=status, blocks=blocks,
                      actual_simulations=budget.simulations-before, elapsed_seconds=time.perf_counter()-started)
        records.append(record)
        if best is not None:
            finalists.append((record, best))
        print(f"Fin {label} {name}: J_bal={record['J_bal']} estado={status}, simulaciones={record['actual_simulations']}", flush=True)
    search_seconds = time.perf_counter()-budget.started
    precision, checked = [], []
    diagnostic = Budget(max_simulations=policy["diagnostic_max_simulations"], seconds=policy["diagnostic_max_seconds"])
    for record, item in finalists:
        diagnostic.reserve()
        try:
            strict = simulate(candidate, item["theta"], strict=True, budget=diagnostic)
            checks = validate_solution(candidate, item["theta"], strict)
            error = float(np.max(abs(strict["counts"]-item["result"]["counts"])/inputs.observations.scales))
            if error > 1e-5:
                raise ValueError("Strict/search discrepancy exceeds the original 1e-5 indicator-scale tolerance")
            objective = module.objectives(strict["counts"], inputs.observations, ARM)["J_bal"]
            precision.append(dict(label=record["label"], passed=True, max_difference_scale=error, J_bal=objective))
            checked.append((record, item["theta"], strict, checks, objective))
        except (RuntimeError, ValueError, AssertionError, FloatingPointError, OverflowError) as exc:
            precision.append(dict(label=record["label"], passed=False, error=str(exc)))
    if not checked:
        raise RuntimeError("No strictly validated solution for "+label)
    checked.sort(key=lambda value: (not value[0]["success"], value[4], value[0]["order"]))
    record, theta, result, checks, objective = checked[0]
    tighter = simulate(candidate, theta, tighter=True)
    validate_solution(candidate, theta, tighter)
    prediction_error = float(np.max(abs(tighter["counts"]-result["counts"])))
    scaled_error = float(np.max(abs(tighter["counts"]-result["counts"])/inputs.observations.scales))
    state_error = float(np.max(abs(tighter["states"]-result["states"])))
    if scaled_error > 1e-6 or state_error > 1e-7:
        raise ValueError("Final solution is sensitive to stricter LSODA tolerances")
    stability = dict(tighter_tolerances=STABILITY_TOLERANCES, max_case_difference=prediction_error,
                     max_indicator_scale_difference=scaled_error, max_state_difference=state_error,
                     allowed_indicator_scale_difference=1e-6, allowed_state_difference=1e-7,
                     rationale="One millionth of the original indicator mean; one ten-millionth of normalized population; tighter than original search/strict 1e-5 scale check")
    details = dict(converged=record["success"], provisional=not record["success"], status=record["status"],
                   selected_start=record["label"], selected_solver_message=record["blocks"][-1]["message"],
                   J_bal=objective, actual_simulations=budget.simulations, elapsed_seconds=search_seconds,
                   budget=policy, starts=records, strict_precision_checks=precision,
                   numerical_checks=checks, stability=stability,
                   selection="Strictly validated joint-converged candidates first, then lowest strict J_bal; otherwise provisional minimum; seed order breaks ties")
    return theta, result, details


def create_run_directory(label, stamp):
    parent = science.ROOT/OUTPUT/label
    parent.mkdir(parents=True, exist_ok=True)
    suffix = 0
    while True:
        folder = parent/("run_"+stamp+("" if suffix == 0 else f"_{suffix:02d}"))
        try:
            folder.mkdir(exist_ok=False)
        except FileExistsError:
            suffix += 1
            continue
        return folder


def export(candidate, baseline, theta, result, details, stamp):
    module, inputs, label = candidate["module"], candidate["inputs"], candidate["calibration"]
    trajectory = []
    for t, state in zip(result["times"], result["states"]):
        nf, nm = float(state[:6].sum()), float(state[6:].sum())
        trajectory.append(dict(t=float(t), year=float(2016+t), **dict(zip(module.COMPARTMENTS, state)),
                               Nf=nf, Nm=nm, Sf_percent=100*state[0]/nf, Vf_percent=100*state[1]/nf))
    annual = list(csv.DictReader(StringIO(_prediction_csv(candidate, result).decode("utf-8"))))
    for index, row in enumerate(annual):
        i, j = divmod(index, 4)
        row.update(predicted_before_recalibration=float(baseline["counts"][i, j]),
                   residual_SICAM=float(row["predicted"])-float(row["observed"]) if row["observed"] else "")
    lower, upper = module.coordinate_bounds(inputs.conditioning, label)
    parameter_rows = [dict(parameter=name, initial_selected=float(old), recalibrated=float(new),
                           coordinate_lower=float(lower[i]), coordinate_upper=float(upper[i]) if np.isfinite(upper[i]) else "unbounded")
                      for i, (name, old, new) in enumerate(zip(module.NAMES, candidate["theta"], theta))]
    blocks = []
    for block in candidate["scientific_configuration"]["calendar"]["parameter_blocks"]:
        year = block["start_year"]
        p = module.parameter_at(float(year-2016), theta, inputs, annual_year=year)
        transmission = block["transmission_multiplier"]
        progression = block["progression_multiplier"]
        blocks.append(dict(start_year=year, end_year_exclusive=block["end_year_exclusive"],
            transmission_multiplier=theta[module.NAMES.index(transmission)] if isinstance(transmission, str) else transmission,
            progression_multiplier=theta[module.NAMES.index(progression)] if isinstance(progression, str) else progression,
            beta_f=p.beta_f, beta_m=p.beta_m, PL=p.PL, PH=p.PH, PrC=p.PrC))
    nodes = candidate["vaccination_nodes"]
    vaccination = [dict(year=int(y), coverage_f=float(nodes["coverage_f"][i]), w=float(nodes["weights"][i]),
                       c_f=float(nodes["effective_coverage_f"][i]), k_f=float(nodes["k_f"][i]),
                       P15_19_f=int(nodes["P15_19_f"][i]), P15_49_f=int(nodes["P15_49_f"][i]), k_m=0.)
                   for i, y in enumerate(nodes["years"])]
    config = dict(model="Tr4", scenario=label, vaccination_formulation=FORMULATION,
                  parameters=dict(zip(module.NAMES, theta)), selected_start_parameters=dict(zip(module.NAMES, candidate["theta"])),
                  initial_state=dict(zip(module.COMPARTMENTS, result["states"][0])), conditioning=asdict(inputs.conditioning),
                  demography_mode=module.MODE, method="LSODA", search_tolerances=SEARCH_TOLERANCES,
                  strict_tolerances=candidate["tolerances"], max_step=.2,
                  optimizer=dict(method="trf", loss="linear", ftol=1e-7, xtol=1e-7, gtol=1e-6,
                                 jacobian_step="Original 2e-5*max(abs(z), coordinate_scale) inward at upper bounds",
                                 free_parameters=list(module.NAMES), coordinate_scales=module.COORDINATE_SCALES,
                                 rate_scales=module.RATE_SCALES),
                  seed_policy=SEED_POLICY, source=str(science.SCIENTIFIC_CONFIGURATION),
                  calendar=candidate["scientific_configuration"]["calendar"],
                  provider_segments=[asdict(s) for s in inputs.segments],
                  observation_processing=candidate["scientific_configuration"]["observation_processing"],
                  observations=asdict(inputs.observations), vaccination_flow="k_f*Sf; k_f=-ln(1-w*c); T=1 year; no second weight",
                  male_vaccination=0., initial_condition_policy=candidate["scientific_configuration"]["candidates"][label]["initial_condition_policy"],
                  epidemiological_plausibility="Numerical convergence does not establish epidemiological plausibility or confidence regions",
                  fit=details)
    products = {"trayectorias.csv":csv_bytes(trajectory), "incidencias_anuales.csv":csv_bytes(annual),
                "parametros.csv":csv_bytes(parameter_rows), "tasas_por_bloques.csv":csv_bytes(blocks),
                "vacunacion_anual.csv":csv_bytes(vaccination), "metricas.csv":csv_bytes(metrics_rows(candidate, result)),
                "configuracion.json":json.dumps(plain(config), indent=2, ensure_ascii=False, allow_nan=False).encode("utf-8")}
    folder = create_run_directory(label, stamp)
    (folder/"figuras").mkdir()
    for name, content in products.items():
        with (folder/name).open("xb") as stream:
            stream.write(content)
    print(f"Resultado {label}: {folder}", flush=True)
    print(json.dumps(plain(dict(scenario=label, parameters=dict(zip(module.NAMES, theta)),
                               converged=details["converged"], J_bal=details["J_bal"],
                               metrics=metrics_rows(candidate, result), checks=details["numerical_checks"],
                               stability=details["stability"])), ensure_ascii=True), flush=True)
    return folder


def run(labels=("F1", "G")):
    candidates = load_candidates()
    baselines = preflight(candidates)
    stamp = datetime.now(timezone(timedelta(hours=-7))).strftime("%Y%m%d_%H%M%S")
    print("Estrategia de puntos iniciales: "+SEED_POLICY, flush=True)
    folders = {}
    for label in labels:
        candidate = candidates[label]
        theta, result, details = calibrate(candidate, initializations(candidate, candidates))
        folders[label] = str(export(candidate, baselines[label], theta, result, details, stamp))
    write_saved_figures(folders)
    return folders


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--scenario", choices=("F1", "G", "both"), default="both")
    args = parser.parse_args(argv)
    try:
        output = run(("F1", "G") if args.scenario == "both" else (args.scenario,))
    except (OSError, ValueError, RuntimeError, AssertionError, KeyError) as exc:
        parser.exit(1, str(exc)+"\n")
    print(json.dumps(output, ensure_ascii=True))


if __name__ == "__main__":
    main()
