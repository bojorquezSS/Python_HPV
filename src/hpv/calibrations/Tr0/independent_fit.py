"""Shared constrained multi-start fit: Tr0 parameters, annual incidence, fixed noise.

No selected Tr4 values enter initialization, objective or tie-breaking. The
optional penalty is a numerical minimum-initial-burden sensitivity, not a prior.
"""
from dataclasses import asdict
from pathlib import Path
import csv
import json
import numpy as np
from .Tr0_eA import experiment as ea
from .Tr0_eA.plotting import comparison_figure
from .annual_incidence import annual_incidence, OPERATOR, FLOWS

VERSION = "constraints_only_multistart_v2"
REGULARIZATION = "lambda*((If0/0.5)**2+(Im0/0.5)**2+(Cf0/0.5)**2); no parameter center, no rate penalty"


def mode_name(strength):
    return "unregularized" if strength == 0 else "regularized_lambda_"+f"{strength:g}".replace(".", "p")


def initializations(e):
    """Six deterministic numerical starts, never scientific bounds or priors.

    One legacy Tr0 central start; three neutral frozen-susceptible infectious
    blocks with beta_f/beta_m ratios 1/16,1,16; two perturbed initial burdens
    and growth scales. Neutrality only supplies a rate scale, not a validated R0.
    prC seed derives from qC/qI assuming temporary If balance using ONLY 2022;
    this is a starting heuristic, never an observation or enforced equation.
    """
    starts = [("Tr0_central_initialization_only", e.reference.copy())]
    y = e.observations["normalized"]
    p = e.parameters
    pc = (p.gamma_f+p.dF)*y[1]/(y[0]-y[1])

    def seed(label, theta, ratio, growth):
        theta = theta.copy()
        sf, sm = 1-theta[0]-theta[2], 1-theta[1]
        product = (theta[5]+p.gamma_f+p.dF)*(p.gamma_m+p.dM)/(sf*sm)
        theta[3:5] = growth*np.sqrt([product*ratio, product/ratio])
        e.model(theta)
        starts.append((label, theta))

    base = e.reference.copy()
    base[5] = pc
    for ratio in (1/16, 1., 16.):
        seed(f"neutral_ratio_{ratio:g}", base, ratio, 1.)
    for label, f, im, cf_factor, pc_factor, ratio, growth in (
        ("lower_initial_burden", .25, .15, .25, .25, 4., 1.3),
        ("higher_initial_burden", 5., .0125, 4., 4., .25, .8)):
        theta = base.copy()
        theta[0] *= f
        if e.aggregate_domain is not None:
            lo, hi = e.aggregate_domain
            theta[0] = lo+(hi-lo)*(.25 if f < 1 else .75)
        theta[1], theta[2], theta[5] = im, theta[2]*cf_factor, pc*pc_factor
        seed(label, theta, ratio, growth)
    return starts


def fit_grid(e, progress=print):
    starts = initializations(e)
    records, attempts = [], []
    for strength in e.config.regularizations:
        seeds = [(label, e.encode(theta)) for label, theta in starts]
        if records:
            seeds.append(("previous_mode_best", records[-1]["z"]))
        candidates = [e.fit(strength, progress, z_initial=z, start_label=label) for label, z in seeds]
        # The other years never enter selection. Success/termination is exported
        # for every candidate; no acceptance threshold is silently imposed.
        chosen = min(candidates, key=lambda row: row["total_objective"])
        records.append(chosen)
        attempts.extend(candidates)
        progress(f"{e.experiment_id}: lambda={strength:g}, best={chosen['start_label']}, J={chosen['total_objective']:.8g}", flush=True)
    return records, attempts


def temporal_metrics(rows):
    result = {}
    for flow in FLOWS:
        values = [float(r["relative_residual"]) for r in rows if r["flow"] == flow
                  and str(r["year"]) != "2022" and str(r["observed"]) == "True"]
        result[f"nonfit_relative_rmse_{flow}"] = float(np.sqrt(np.mean(np.square(values))))
        result[f"nonfit_count_{flow}"] = len(values)
    return result


def annual_rows(e, predicted):
    annual = e.annual_observations
    rows = []
    for i, year in enumerate(ea.YEARS):
        for j, flow in enumerate(FLOWS):
            observed = bool(annual["observed"][i, j])
            value = float(annual["normalized"][i, j]) if observed else None
            prediction = float(predicted[i, j])
            rows.append(dict(year=int(year), interval_start_elapsed_year=float(i), interval_end_elapsed_year=float(i+1),
                interval_start_date=ea.calendar_date(i).isoformat(), interval_end_date=ea.calendar_date(i+1).isoformat(),
                observable="HPV_f+LSIL+HSIL" if j == 0 else "CC", flow=flow,
                observed=observed, used_in_objective=bool(annual["used_in_objective"][i, j]),
                annual_records=float(annual["counts"][i, j]) if observed else None,
                denominator=float(annual["denominators"][i]), observed_normalized=value, prediction_normalized=prediction,
                residual_normalized=prediction-value if observed else None,
                observed_per_100000=value*1e5 if observed else None, prediction_per_100000=prediction*1e5,
                relative_residual=(prediction-value)/value if observed else None))
    return rows


def export_mode(e, selected, output, *, at_run_root=False):
    if not at_run_root:
        output.mkdir()
    theta = selected["theta"]
    initial, parameters = e.model(theta)
    t, states = e.ensemble(theta)
    mean = states.mean(axis=0)
    per_path = annual_incidence(t, states, parameters)
    predicted = per_path.mean(axis=0)
    rows = annual_rows(e, predicted)
    header = tuple(rows[0])
    ea.write_csv(output/"annual_observations_predictions.csv", header, [[r[n] for n in header] for r in rows])
    ea.write_csv(output/"observations_predictions.csv", header, [[r[n] for n in header] for r in rows if r["used_in_objective"]])
    if at_run_root:
        ea.write_csv(output/"residuals.csv", ("year", "flow", "observed_per_100000", "prediction_per_100000", "residual_per_100000", "relative_residual"),
            [(r["year"], r["flow"], r["observed_per_100000"], r["prediction_per_100000"],
              r["prediction_per_100000"]-r["observed_per_100000"], r["relative_residual"])
             for r in rows if r["used_in_objective"]])
    ea.write_csv(output/"parameters.csv", ("parameter", "unit", "default_initialization_only", "selected_start_initial", "adjusted"),
        [(n, "dimensionless" if i < 3 else "year^-1", e.reference[i], selected["initial_theta"][i], theta[i]) for i, n in enumerate(ea.NAMES)])
    ea.write_json(output/"initial_conditions.json", dict(default_initialization=asdict(e.model(e.reference)[0]),
        selected_start=asdict(e.model(selected["initial_theta"])[0]), adjusted=asdict(initial)))
    metrics = {k: v for k, v in selected.items() if k not in ("z", "data_jacobian")}
    metrics.update(experiment=e.experiment_id, mode=mode_name(selected["strength"]), methodology_version=VERSION,
                   **temporal_metrics(rows))
    ea.write_json(output/"fit_metrics.json", metrics)
    jac = selected["data_jacobian"]
    _, singular, vt = np.linalg.svd(jac, full_matrices=True)
    rank = int(np.linalg.matrix_rank(jac))
    ea.write_json(output/"identifiability.json", dict(data_jacobian=jac, singular_values=singular, numerical_rank=rank,
        local_nullity=6-rank, nullspace_latent_coordinates=vt[rank:], unique_data_estimate=False,
        interpretation="Only two data rows. Initialization, G bounds and optional burden penalty are not additional observations. No clinical or unique identification claim."))
    populations = ea.population_diagnostics(states, e.brownian, .0003)
    ea.write_json(output/"population_diagnostics.json", populations)
    refined_t, refined = e.ensemble(theta, refined=True)
    refined_incidence = annual_incidence(refined_t, refined, parameters)
    refined_pred = refined_incidence[:, 6].mean(axis=0)
    ea.write_json(output/"numerical_checks.json", dict(coarse_step=e.config.step, refined_step=e.config.step/2,
        coupled_brownian=True, prediction=selected["prediction"], refined_prediction=refined_pred,
        relative_refinement_change=(refined_pred-selected["prediction"])/e.observations["normalized"],
        refined_population=ea.population_diagnostics(refined, e.fine_brownian, .0003),
        rate_fraction_of_computational_ceiling=theta[3:]/e.rate_ceilings, scientific_acceptance_threshold=None))
    ea.write_csv(output/"trajectory_mean.csv", ("elapsed_year", "date", "Sf", "Vf", "If", "Rf", "Cf", "Sm", "Vm", "Im", "Rm", "Nf", "Nm"),
        [(time, ea.calendar_date(time).isoformat(), *x, sum(x[:5]), sum(x[5:])) for time, x in zip(t, mean)])
    with (output/"ensemble.npz").open("xb") as stream:
        np.savez_compressed(stream, t=t, states=states, brownian_increments=e.brownian,
            annual_incidence_per_path=per_path, annual_incidence_mean=predicted, refined_t=refined_t,
            refined_states=refined, refined_annual_incidence_per_path=refined_incidence,
            fine_brownian_increments=e.fine_brownian)
    figure = comparison_figure(predicted, e.annual_observations, e.config)
    policy = "sin regularización" if selected["strength"] == 0 else f"carga inicial, λ={selected['strength']:g}"
    constraints = "Tr0" if not hasattr(e, "transfer") else e.transfer["candidate"]
    formulation = e.config.vaccination_formulation
    figure._suptitle.set_text(f"{e.experiment_id} · restricciones {constraints} · {policy}"+
                             (" · cobertura ponderada" if formulation == "weighted_coverage" else ""))
    figure._suptitle.set_fontsize(14)
    figures = output/"figuras" if at_run_root else output
    if at_run_root:
        figures.mkdir()
    figure.savefig(figures/f"{e.experiment_id}_vs_SICAM_2016_2023.png", dpi=240, facecolor="white")
    figure.clear()
    return metrics


def execute(e, output_root, progress=print, *, flat_results=False):
    if flat_results and (e.config.regularizations != (0.,) or e.config.selected_regularization != 0):
        raise ValueError("The run-root layout requires exclusively lambda=0.")
    progress(f"{e.experiment_id}: six free Tr0 coordinates, two 2022 observations; maximum data rank 2.", flush=True)
    output = ea.reserve_run(output_root)
    transfer = getattr(e, "transfer", None)
    scientific = dict(common="Vf0=Vm0=Rf0=Rm0=0; If0+Cf0<0.5; Im0<0.5; susceptibles by balance; nonnegative states and rates",
                      aggregate_If0_domain=e.aggregate_domain, transferred_policy=transfer)
    ea.write_json(output/"experiment.json", dict(experiment=e.experiment_id, methodology_version=VERSION,
        result_layout="run_root" if flat_results else "legacy_modes",
        vaccination_formulation=e.config.vaccination_formulation,
        observation_operator=OPERATOR, model_flows=FLOWS, config=asdict(e.config),
        start=ea.START.isoformat(), end=ea.END.isoformat(), comparison_interval=[6., 7.],
        observations=e.observations, annual_observations=e.annual_observations,
        demography_mode=ea.MODE, sigma=.0003, temporal_convention=ea.TIME_NOTE,
        vaccine=e.vaccination, scientific_restrictions=scientific,
        fixed_parameters={n: getattr(e.parameters, n) for n in ("bF", "bM", "dF", "dM", "dc", "gamma_f", "gamma_m", "eV", "sigma", "kM")},
        initialization_only=dict(zip(ea.NAMES, e.reference)), initialization_design=initializations.__doc__,
        data_objective="sum(((mean_pathwise_annual_incidence_2022-y)/y)**2)",
        data_weights=1/e.observations["normalized"]**2,
        optional_regularization=None if flat_results else REGULARIZATION,
        regularization_justification="Exclusively lambda=0; only the two 2022 data residuals enter the objective." if flat_results else
            "Numerical minimum-initial-burden tie-break sensitivity, scaled by the .5 majority bound. Lambda=.01 exploratory, not a measured uncertainty or epidemiological prior; primary result lambda=0. No penalty on beta_f, beta_m or direct HPV-to-CC prC.",
        primary_mode=mode_name(e.config.selected_regularization),
        computational_rate_ceilings=dict(zip(ea.NAMES[3:], e.rate_ceilings)),
        computational_ceiling_origin="Euler positivity: beta_f<1/h-max(kF)-dF; beta_m<1/h-kM-dM; prC<1/h-gamma_f-dF. Not epidemiological intervals. No clinical upper bound imported from Tr4.",
        numerical_transform_guard="8 machine eps guard only at floating point endpoints, before integration; no trajectory correction",
        direct_prC_interpretation="Effective direct HPV-to-CC progression in Tr0, independently fitted; never HSIL-to-CC rate from Tr4",
        selection="Minimize each mode objective among starts using only 2022; outside years never influence selection",
        unique_data_estimate=False))
    if transfer is not None:
        ea.write_json(output/"constraint_transfer.json", transfer)
    starts = initializations(e)
    ea.write_csv(output/"initializations.csv", ("start_label", *ea.NAMES), [(label, *theta) for label, theta in starts])
    ea.write_csv(output/"seeds.csv", ("path", "seed", "generator"), [(i, seed, "PCG64") for i, seed in enumerate(e.config.seeds)])
    ea.write_csv(output/"vaccination_history.csv", ("year", "coverage_f", "population_weight", "original_kF", "effective_coverage_f", "kF", "kM"),
        [(int(y), *[e.vaccination[n][i] for n in ("coverage_f", "population_weight", "original_kF", "effective_coverage_f", "kF", "kM")]) for i, y in enumerate(ea.YEARS)])
    records, attempts = fit_grid(e, progress)
    ea.write_csv(output/"optimization_starts.csv", ("lambda", "start_label", "selected", "success", "nfev", "data_objective", "regularization_objective", "total_objective", *ea.NAMES, *("initial_"+n for n in ea.NAMES)),
        [(r["strength"], r["start_label"], any(r is chosen for chosen in records), r["success"], r["nfev"], r["data_objective"], r["regularization_objective"], r["total_objective"], *r["theta"], *r["initial_theta"]) for r in attempts])
    summaries = []
    for r in records:
        mode = mode_name(r["strength"])
        metrics = export_mode(e, r, output if flat_results else output/mode, at_run_root=flat_results)
        summaries.append((mode, r["strength"], *r["theta"], *r["prediction"]*1e5, *r["residual"], r["data_objective"], r["regularization_objective"], r["total_objective"], r["success"]))
        progress(f"{e.experiment_id}/{mode}: prediction={metrics['prediction']}, J={r['total_objective']:.8g}", flush=True)
    if flat_results:
        ea.write_csv(output/"metrics.csv", ("lambda", "success", "termination", "nfev", "optimality", "data_objective", "regularization_objective", "total_objective", "data_jacobian_rank"),
            [(r["strength"], r["success"], r["message"], r["nfev"], r["optimality"], r["data_objective"],
              r["regularization_objective"], r["total_objective"], int(np.linalg.matrix_rank(r["data_jacobian"]))) for r in records])
    else:
        ea.write_csv(output/"regularization_sensitivity.csv", ("mode", "lambda", *ea.NAMES, "q_I_2022_per_100000", "q_C_2022_per_100000", "relative_error_q_I", "relative_error_q_C", "data_objective", "regularization_objective", "total_objective", "success"), summaries)
    progress(f"Results: {output}", flush=True)
    return output


def compare_runs(a_run, b_run, c_run, output):
    rows = []
    for name, folder in (("Tr0_eA", Path(a_run)), ("Tr0_eB", Path(b_run)), ("Tr0_eC", Path(c_run))):
        configuration = json.loads((folder/"experiment.json").read_text(encoding="utf-8"))
        if configuration.get("observation_operator") != OPERATOR:
            raise ValueError("No se pueden comparar existencias con incidencias anuales.")
        if configuration.get("methodology_version") != VERSION:
            raise ValueError("All compared runs must use constraints-only independent calibration.")
        for strength in configuration["config"]["regularizations"]:
            mode = mode_name(strength)
            selected_folder = folder if configuration.get("result_layout") == "run_root" else folder/mode
            m = json.loads((selected_folder/"fit_metrics.json").read_text(encoding="utf-8"))
            pop = json.loads((selected_folder/"population_diagnostics.json").read_text(encoding="utf-8"))
            rows.append(dict(experiment=name, mode=mode, source=str(selected_folder),
                vaccination_formulation=configuration.get("vaccination_formulation", "weighted_rate"),
                converged=m["success"], termination=m["message"], nfev=m["nfev"],
                **dict(zip(ea.NAMES, m["theta"])),
                q_I_2022_per_100000=m["prediction"][0]*1e5, q_C_2022_per_100000=m["prediction"][1]*1e5,
                relative_error_q_I=m["residual"][0], relative_error_q_C=m["residual"][1],
                data_objective=m["data_objective"], regularization_objective=m["regularization_objective"], total_objective=m["total_objective"],
                nonfit_relative_rmse_q_I=m["nonfit_relative_rmse_q_I"], nonfit_relative_rmse_q_C=m["nonfit_relative_rmse_q_C"],
                max_abs_Nf_minus_1=pop["max_abs_Nf_minus_1"], max_abs_Nm_minus_1=pop["max_abs_Nm_minus_1"]))
    ea.write_csv(Path(output)/"comparison_Tr0_eA_eB_eC.csv", tuple(rows[0]), [tuple(r.values()) for r in rows])
    return rows
