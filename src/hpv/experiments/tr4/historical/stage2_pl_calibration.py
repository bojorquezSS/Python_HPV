"""Etapa 2B.1: calibración escalar condicional de PL, sin ajustar CI ni betas."""
from hpv.utils.result_paths import resolve_result_path
from dataclasses import replace
from pathlib import Path
import hashlib
import json
import platform
import numpy as np
import scipy
from scipy.optimize import minimize_scalar
from hpv.models.tr4 import stage2_diagnostics as stage2
from hpv.models.tr4 import stage2_discrepancy_diagnostics as discrepancy


# Valida el único parámetro autorizado y conserva su dominio no negativo.
def validate_factor(factor):
    if isinstance(factor, (bool, str, bytes)) or not np.isscalar(factor) or not np.isfinite(factor) or factor < 0:
        raise ValueError("a_L must be a finite nonnegative scalar")
    return float(factor)


# Escala una copia local de PL sin modificar otras tasas ni su referencia histórica.
def scaled_series(series, factor):
    factor = validate_factor(factor)
    return replace(series, values={**series.values, "PL": np.array(series.values["PL"], copy=True)*factor})


# Calcula exactamente los ocho residuos relativos de LSIL indicados por la investigadora.
def lsil_residuals(predicted_normalized, counts, denominators):
    observed = np.asarray(counts)[:, 2]
    if observed.shape != (8,) or np.any(observed <= 0) or not np.all(np.isfinite(observed)):
        raise ValueError("Eight positive observed LSIL counts are required")
    predicted = np.asarray(predicted_normalized)[:, 2]*np.asarray(denominators)[:, 2]
    return (predicted-observed)/observed


# Resume errores en casos y relativos sin añadir términos al objetivo de LSIL.
def error_metrics(prediction, observed):
    residual = np.asarray(prediction)-np.asarray(observed)
    relative = residual/observed
    return {"SSE_relative": float(relative@relative), "SSE_cases": float(residual@residual),
            "RMSE_cases": float(np.sqrt(np.mean(residual**2))), "MAE_cases": float(np.mean(abs(residual))),
            "sum_signed_error_cases": float(sum(residual)), "sum_absolute_error_cases": float(sum(abs(residual))),
            "mean_absolute_relative_error": float(np.mean(abs(relative))),
            "max_absolute_relative_error": float(np.max(abs(relative)))}


class CalibrationEvaluator:
    # Conserva referencias congeladas y memoriza evaluaciones del único factor permitido.
    def __init__(self, config, x, series, counts, denominators):
        self.config, self.x, self.series = config, np.array(x, copy=True), series
        self.counts, self.denominators = np.array(counts, copy=True), np.array(denominators, copy=True)
        self.cache = {}

    # Integra los mismos acumuladores anuales para cada factor y verifica los estados.
    def evaluate(self, factor):
        factor = validate_factor(factor)
        if factor not in self.cache:
            prediction, checks = stage2.simulate(self.x, scaled_series(self.series, factor),
                                                self.config["betas"]["anchor2016"],
                                                rtol=self.config["rtol"], atol=self.config["atol"])
            residual = lsil_residuals(prediction, self.counts, self.denominators)
            self.cache[factor] = {"prediction": prediction, "residual": residual,
                                  "objective": float(residual@residual), "checks": checks}
        return self.cache[factor]

    # Expone la suma de cuadrados preespecificada al minimizador escalar.
    def objective(self, factor):
        return self.evaluate(factor)["objective"]


# Explora cero y una malla amplia y contrasta mínimos escalares en distintos intervalos.
def calibrate(evaluator):
    grid = np.r_[0., np.logspace(-8, 4, 97)]
    objectives = np.array([evaluator.objective(a) for a in grid])
    # Extiende la cola solo si la malla no muestra que el mejor punto quedó en su interior.
    extensions = 0
    while np.argmin(objectives) == len(grid)-1 or (objectives[-1] < objectives[-2] and objectives[-1] <= objectives.min()+1e-6):
        if extensions == 3:
            raise RuntimeError("Decreasing upper tail remains unresolved; do not report an optimum")
        extra = np.logspace(np.log10(grid[-1])+.125, np.log10(grid[-1])+1, 8)
        grid = np.r_[grid, extra]
        objectives = np.r_[objectives, [evaluator.objective(a) for a in extra]]
        extensions += 1
    indices = [i for i in range(1, len(grid)-1) if objectives[i] <= objectives[i-1] and objectives[i] < objectives[i+1]]
    intervals = [(f"grid_basin_{i}", (float(grid[i-1]), float(grid[i+1]))) for i in indices]
    intervals += [("wide_0_0p1", (0., .1)), ("wide_0_1", (0., 1.)),
                  ("wide_0_10", (0., 10.)), ("full_scanned_range", (0., float(grid[-1])))]
    records = []
    candidates = [(float(grid[i]), float(objectives[i]), "grid") for i in range(len(grid))]
    for label, bounds in intervals:
        result = minimize_scalar(evaluator.objective, bounds=bounds, method="bounded",
                                 options={"xatol": 1e-10, "maxiter": 300})
        records.append({"label": label, "bounds": list(bounds), "a_L": float(result.x), "J": float(result.fun),
                        "success": bool(result.success), "nfev": int(result.nfev), "message": str(result.message)})
        if not result.success:
            raise RuntimeError("Bounded minimization failed: " + str(result.message))
        candidates.append((float(result.x), float(result.fun), label))
    factor, cost, origin = min(candidates, key=lambda r: r[1])
    return {"a_L": factor, "J": cost, "selected_from": origin, "grid": grid,
            "grid_objective": objectives, "optimizations": records, "grid_extensions": extensions}


# Acota todos los factores mayores que uno mediante las infecciones iniciales sin entradas.
def upper_tail_certificate(evaluator, threshold=1.):
    threshold = validate_factor(threshold)
    p0, p1 = evaluator.series.at_time(0.), evaluator.series.at_time(1.)
    pl_min, pl_max = min(p0.PL, p1.PL), max(p0.PL, p1.PL)
    other_exit = p0.gamma_f+max(p0.J_df, p1.J_df)
    total_exit = threshold*pl_max+other_exit
    coefficient = threshold*pl_min/total_exit*(-np.expm1(-total_exit))
    cases_lower_bound = evaluator.x[1]*coefficient*evaluator.denominators[0, 2]
    observed = evaluator.counts[0, 2]
    lower_J = max(cases_lower_bound/observed-1., 0.)**2
    return {"threshold": threshold, "PL_min_2016": pl_min, "PL_max_2016": pl_max,
            "other_exit_upper_2016": other_exit, "LSIL2016_cases_lower_bound_for_all_larger_factors": float(cases_lower_bound),
            "J_lower_bound_for_all_larger_factors": float(lower_J),
            "formula": "LSIL2016 >= Pob_F*If0*a*PL_min/(a*PL_max+gamma_f+df_max)*(1-exp(-(a*PL_max+gamma_f+df_max)))",
            "monotonicity": "Both a/(a*PL_max+c) and 1-exp(-(a*PL_max+c)) increase for a>=0, c>0"}


# Evalúa la sensibilidad anual al factor con pasos distintos y ninguna CI libre.
def factor_sensitivity(evaluator, factor):
    factor = validate_factor(factor)
    base_step = max(factor, 1e-6)*.001
    derivatives = []
    for scale in (.5, 1., 2.):
        h = base_step*scale
        if factor >= h:
            jac = (evaluator.evaluate(factor+h)["prediction"]-evaluator.evaluate(factor-h)["prediction"])/(2*h)
            scheme = "central"
        else:
            jac = (evaluator.evaluate(factor+h)["prediction"]-evaluator.evaluate(factor)["prediction"])/h
            scheme = "forward_boundary"
        derivatives.append(jac)
    jac = derivatives[1]
    target_scaled = jac*evaluator.denominators/evaluator.counts
    reference = target_scaled[:, 2]
    return {"absolute_normalized_derivative": jac, "absolute_case_derivative": jac*evaluator.denominators,
            "target_scaled_derivative": target_scaled,
            "step": base_step, "scheme": scheme,
            "half_step_relative_change": float(np.linalg.norm(derivatives[0][:, 2]-jac[:, 2])/np.linalg.norm(jac[:, 2])),
            "double_step_relative_change": float(np.linalg.norm(derivatives[2][:, 2]-jac[:, 2])/np.linalg.norm(jac[:, 2])),
            "LSIL_relative_residual_jacobian_norm": float(np.linalg.norm(reference))}


# Preserva código, datos, MATLAB y todos los artefactos anteriores usados como referencia.
def protected_manifest(root, source):
    root = Path(root)
    manifest = discrepancy.preservation_manifest(root, source)
    for folder in (resolve_result_path(root/"results/tr4_stage2_discrepancy", prefer_existing=True), root/"examples"):
        for path in folder.rglob("*"):
            if path.is_file() and "__pycache__" not in path.parts and path.suffix != ".pyc":
                manifest[str(path.resolve())] = hashlib.sha256(path.read_bytes()).hexdigest()
    path = root/"docs/tr4_stage2_discrepancy_diagnosis.md"
    manifest[str(path.resolve())] = hashlib.sha256(path.read_bytes()).hexdigest()
    return manifest


# Ejecuta únicamente la calibración de PL y guarda resultados nuevos y verificables.
def run(source, output, root):
    source, output, root = Path(source), Path(output), Path(root)
    if output.exists():
        raise FileExistsError(output)
    config, x, series, counts, den = discrepancy.load_frozen(source)
    before = protected_manifest(root, source)
    original, archived, reproduce_check = discrepancy.reproduce(source, config, x, series)
    baseline_cases = original[0, 2]*den[0, 2]
    if not np.isclose(baseline_cases, 260219.94413816603, rtol=1e-10, atol=1e-6):
        raise RuntimeError("LSIL 2016 baseline not reproduced; calibration is forbidden")
    output.mkdir(parents=True)
    evaluator = CalibrationEvaluator(config, x, series, counts, den)
    baseline = evaluator.evaluate(1.)
    fit = calibrate(evaluator)
    a = fit["a_L"]
    calibrated = evaluator.evaluate(a)
    # La segunda integración usa memoria independiente para verificar reproducción del óptimo.
    repeated = CalibrationEvaluator(config, x, series, counts, den).evaluate(a)
    sensitivity = factor_sensitivity(evaluator, a)
    tail_certificate = upper_tail_certificate(evaluator)
    tail_certificate["excludes_all_factors_at_or_above_threshold"] = bool(tail_certificate["J_lower_bound_for_all_larger_factors"] > fit["J"])
    profile_factors = np.unique(np.r_[0., a*np.array([.25, .5, .75, .9, .95, .99, 1., 1.01, 1.05, 1.1, 1.25, 1.5, 2., 4.]), 1.])
    profile_rows = [[v, evaluator.objective(v), evaluator.objective(v)-fit["J"]] for v in profile_factors]
    h = max(a, 1e-6)*.01
    if a > h:
        curvature = (evaluator.objective(a+h)-2*fit["J"]+evaluator.objective(a-h))/(h*h)
        slope = (evaluator.objective(a+h)-evaluator.objective(a-h))/(2*h)
    else:
        curvature, slope = None, None
    # Reoptimiza el mismo objetivo con tolerancias más estrictas y dos intervalos distintos.
    tighter_config = dict(config, rtol=1e-11, atol=1e-14)
    tighter = CalibrationEvaluator(tighter_config, x, series, counts, den)
    best_grid_index = int(np.argmin(fit["grid_objective"]))
    local_bounds = (float(fit["grid"][max(best_grid_index-1, 0)]),
                    float(fit["grid"][min(best_grid_index+1, len(fit["grid"])-1)]))
    tight_records = []
    for label, bounds in (("tight_grid_basin", local_bounds), ("tight_0_1", (0., 1.))):
        result = minimize_scalar(tighter.objective, bounds=bounds, method="bounded", options={"xatol": 1e-11, "maxiter": 300})
        if not result.success:
            raise RuntimeError("Tighter-tolerance calibration failed")
        # Se compara también el límite, porque bounded no evalúa los extremos.
        selected_a = 0. if tighter.objective(0.) < result.fun else float(result.x)
        tight_records.append({"label": label, "bounds": list(bounds), "a_L": selected_a, "J": tighter.objective(selected_a),
                              "success": True, "nfev": int(result.nfev)})
    detailed_checks, trajectory_rows, state_rows, pl_rows = [], [], [], []
    for label, factor in (("historical", 1.), ("calibrated", a)):
        spec = {"name": label, "CI": x.tolist(), "betas": config["betas"]["anchor2016"],
                "no_new_vaccination": False, "rate_changes": [{"parameter": "PL", "factor": factor, "start": 0, "end": 8}]}
        annual, integrated, sols, checks = discrepancy.integrate_experiment(x, series, spec, config)
        cached = evaluator.evaluate(factor)["prediction"]
        if not np.allclose(annual, cached, rtol=1e-9, atol=1e-13):
            raise RuntimeError("Independent instrumented trajectory does not match calibration")
        detailed_checks.append({"scenario": label, "max_prediction_difference": float(abs(annual-cached).max()), "annual": checks})
        for year, sol in enumerate(sols):
            for suffix, t in (("start", year), ("mid", year+.5), ("end", year+1)):
                state = sol.sol(t)[:8]
                state_rows.append([label, 2016+year, suffix, *state, sum(state[2:5])])
                p = discrepancy.experiment_parameters(series, t, year, spec)
                pl_rows.append([label, 2016+year, suffix, t, p.PL, stage2.parameters_at(series, t, year, spec["betas"]).PL,
                                p.PH, p.PrC, p.k_f, p.beta_f, p.beta_m, p.eV])
            for t in np.linspace(year, year+1, 101):
                state = sol.sol(t)[:8]
                trajectory_rows.append([label, 2016+year, t, *state, sum(state[2:5])])
    annual_rows, errors, residual_rows = [], {}, []
    for label, factor in (("historical", 1.), ("calibrated", a)):
        prediction = evaluator.evaluate(factor)["prediction"]
        errors[label] = {}
        for j, indicator in enumerate(stage2.INDICATORS):
            simulated = prediction[:, j]*den[:, j]
            errors[label][indicator] = error_metrics(simulated, counts[:, j])
            for year in range(8):
                difference = simulated[year]-counts[year, j]
                status = "derived_1.35" if j == 1 else "reconstructed_CC2016" if year == 0 and j == 4 else "registered_female"
                annual_rows.append([label, factor, 2016+year, indicator, status, den[year,j], counts[year,j], simulated[year],
                                    prediction[year,j], difference, abs(difference), difference/counts[year,j], abs(difference/counts[year,j])])
                if j == 2:
                    residual_rows.append([label, 2016+year, difference, difference/counts[year,j], (difference/counts[year,j])**2])
    grid_rows = [[v, cost] for v,cost in zip(fit["grid"],fit["grid_objective"])]
    sensitivity_rows = [[2016+y, indicator, sensitivity["absolute_normalized_derivative"][y,j],
                         sensitivity["absolute_case_derivative"][y,j], sensitivity["target_scaled_derivative"][y,j],
                         sensitivity["target_scaled_derivative"][y,j]*a]
                        for y in range(8) for j,indicator in enumerate(stage2.INDICATORS)]
    evaluation_rows = []
    for label, current in (("reference_tolerances", evaluator), ("tight_tolerances", tighter)):
        for factor, item in current.cache.items():
            evaluation_rows.append([label, factor, item["objective"], *item["prediction"][:, 2]*den[:, 2]])
    after = protected_manifest(root, source)
    if before != after:
        raise RuntimeError("A protected earlier source, parameter, report or result changed")
    selected_tight = min(tight_records, key=lambda r:r["J"])
    validation = {"baseline_LSIL2016_cases": float(baseline_cases), "baseline_max_archived_abs_difference": float(abs(original-archived).max()),
                  "reproduction_check": reproduce_check, "zero_J": evaluator.objective(0.),
                  "repeat_optimum_max_abs_difference": float(abs(repeated["prediction"]-calibrated["prediction"]).max()),
                  "tighter_optimum_absolute_factor_change": abs(selected_tight["a_L"]-a),
                  "tighter_optimum_relative_factor_change": abs(selected_tight["a_L"]-a)/a if a else None,
                  "tighter_J_absolute_change": abs(selected_tight["J"]-fit["J"]),
                  "tighter_at_fixed_factor_max_relative_prediction_change": float(np.max(abs(tighter.evaluate(a)["prediction"]-calibrated["prediction"])/np.maximum(abs(calibrated["prediction"]), 1e-15))),
                  "sensitivity": {k:v for k,v in sensitivity.items() if not isinstance(v,np.ndarray)},
                  "objective_local_curvature_h_1percent": curvature, "objective_local_secant_slope_h_1percent": slope,
                  "upper_tail_certificate": tail_certificate,
                  "detailed_checks": detailed_checks, "all_evaluation_checks": [item["checks"] for item in evaluator.cache.values()],
                  "protected_files": len(before), "preservation_match": True,
                  "interpretation": "Conditional one-parameter minimum; neither confidence interval nor joint identifiability proof"}
    settings = {"stage": "2B.1", "source": str(source), "frozen_stage2_configuration": config,
                "a_L": a, "calibration_only": "PL_cal(t)=a_L*PL_hist(t), local copied series; other parameters fixed",
                "domain": "finite a_L >= 0; zero explicit; positive grid extended if upper tail is competitive; analytical certificate checks a_L>=1",
                "objective": "sum_y ((Pob_F_SICAM_y*integral(a_L*PL_hist(t)*If(t;a_L))-LSIL_SICAM_y)/LSIL_SICAM_y)^2",
                "objective_units": "dimensionless; prescribed equal relative residual terms, not estimated observation precision",
                "grid": fit["grid"].tolist(), "grid_extensions": fit["grid_extensions"],
                "minimizer": "scipy.optimize.minimize_scalar(method='bounded')", "xatol": 1e-10,
                "CI_or_beta_estimation": False, "parameter_recalculation": False,
                "versions": {"python": platform.python_version(), "numpy": np.__version__, "scipy": scipy.__version__}}
    optimum = {"a_L": a, "J": fit["J"], "selected_from": fit["selected_from"], "optimizations": fit["optimizations"],
               "tighter_optimizations": tight_records, "historical_J": baseline["objective"], "zero_J": evaluator.objective(0.),
               "LSIL_J_reduction_fraction": 1-fit["J"]/baseline["objective"]}
    stage2.write_csv(output/"objective_grid.csv", ["a_L", "J"], grid_rows)
    stage2.write_csv(output/"objective_local_profile.csv", ["a_L", "J", "J_minus_minimum"], profile_rows)
    stage2.write_csv(output/"annual_incidence.csv", ["scenario", "a_L", "year", "indicator", "status", "denominator", "observed_or_reference_cases", "simulated_cases", "normalized_simulated", "signed_error_cases", "absolute_error_cases", "relative_error", "absolute_relative_error"], annual_rows)
    stage2.write_csv(output/"lsil_objective_terms.csv", ["scenario", "year", "signed_error_cases", "relative_error", "objective_term"], residual_rows)
    stage2.write_csv(output/"trajectories.csv", ["scenario", "segment_year", "elapsed_t", *discrepancy.STATES, "Bf"], trajectory_rows)
    stage2.write_csv(output/"annual_states.csv", ["scenario", "year", "position", *discrepancy.STATES, "Bf"], state_rows)
    stage2.write_csv(output/"effective_parameters.csv", ["scenario", "segment_year", "position", "elapsed_t", "PL_effective", "PL_historical", "PH", "PrC", "k_f", "beta_f", "beta_m", "eV"], pl_rows)
    stage2.write_csv(output/"factor_sensitivity.csv", ["year", "indicator", "d_normalized_da_L", "d_cases_da_L", "d_relative_residual_da_L", "relative_parameter_scaled_sensitivity"], sensitivity_rows)
    stage2.write_csv(output/"evaluation_log.csv", ["tolerances", "a_L", "J", *[f"LSIL_{y}" for y in range(2016,2024)]], evaluation_rows)
    for name, obj in (("configuration", settings), ("optimum", optimum), ("error_comparison", errors),
                      ("numerical_checks", validation), ("preservation_manifest", before)):
        discrepancy.write_json(output/f"{name}.json", obj)
    print(json.dumps({"a_L": a, "J_historical": baseline["objective"], "J_calibrated": fit["J"],
                      "zero_J": evaluator.objective(0.), "errors": errors, "tight_optimizations": tight_records,
                      "unique_reference_evaluations": len(evaluator.cache)}, indent=2))
    return output



# Preserve original qualified names for public APIs and historical pickle lookup.
validate_factor.__module__ = 'hpv.models.tr4.stage2_pl_calibration'
scaled_series.__module__ = 'hpv.models.tr4.stage2_pl_calibration'
lsil_residuals.__module__ = 'hpv.models.tr4.stage2_pl_calibration'
error_metrics.__module__ = 'hpv.models.tr4.stage2_pl_calibration'
CalibrationEvaluator.__module__ = 'hpv.models.tr4.stage2_pl_calibration'
calibrate.__module__ = 'hpv.models.tr4.stage2_pl_calibration'
upper_tail_certificate.__module__ = 'hpv.models.tr4.stage2_pl_calibration'
factor_sensitivity.__module__ = 'hpv.models.tr4.stage2_pl_calibration'
protected_manifest.__module__ = 'hpv.models.tr4.stage2_pl_calibration'
run.__module__ = 'hpv.models.tr4.stage2_pl_calibration'

from hpv.utils.result_paths import PROJECT_ROOT

def _legacy_main():
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', required=True)
    parser.add_argument('--output', required=True)
    args = parser.parse_args()
    run(args.source, args.output, PROJECT_ROOT)

if __name__ == "__main__":
    _legacy_main()
