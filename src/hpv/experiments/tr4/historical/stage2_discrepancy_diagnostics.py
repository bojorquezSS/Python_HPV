"""Etapa 2A.1: mecanismos de discrepancia con configuración congelada de 2A."""
from dataclasses import replace
from pathlib import Path
from hpv.utils.result_paths import resolve_result_reference
import csv
import hashlib
import json
import platform
import numpy as np
import scipy
from scipy.integrate import solve_ivp, quad
from hpv.models.tr4.parameters import Tr4ParameterSeries
from hpv.models.tr4.equations import derivatives
from hpv.models.tr4 import stage2_diagnostics as stage2

STATES = ("Sf", "Vf", "If", "L", "H", "Cf", "Sm", "Im")
MOMENTS = (*stage2.INDICATORS, "q_Sf", "q_Vf", *STATES, "male_fraction", "effective_susceptibility",
           "male_times_effective", "PL", "PH", "PrC", "Af_effective", "Am_effective",
           "recovery_f", "recovery_m", "regression_L", "regression_H", "vaccination",
           "exit_Sf", "exit_Vf", "exit_If", "exit_L", "exit_H", "exit_Cf", "exit_Sm", "exit_Im")


# Lee registros numéricos existentes sin ejecutar constructores epidemiológicos.
def read_csv(path):
    with resolve_result_reference(path).open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


# Recupera literalmente las tasas y observaciones guardadas en la Etapa 2A.
def load_frozen(source):
    source = resolve_result_reference(source)
    config = json.loads((source/"configuration.json").read_text(encoding="utf-8"))
    if (config["method"] != "LSODA" or config["demography_mode"] != stage2.MODE
            or config["parameter_years"] != list(range(2016, 2024)) or config["parameters"]["eV"] != .93):
        raise ValueError("The frozen configuration does not match the authorized Stage 2A policy")
    obs = read_csv(source/"observations.csv")
    if [(int(r["year"]), r["indicator"]) for r in obs] != [(y, k) for y in range(2016, 2024) for k in stage2.INDICATORS]:
        raise ValueError("Unexpected observation order or incomplete years")
    counts = np.array([float(r["count"]) for r in obs]).reshape(8, 5)
    den = np.array([float(r["denominator"]) for r in obs]).reshape(8, 5)
    values = {k: np.array(v, float) if isinstance(v, list) else float(v) for k,v in config["parameters"].items()}
    if any(np.ndim(v) and np.shape(v) != (8,) for v in values.values()):
        raise ValueError("Only eight historical parameter nodes are allowed")
    series = Tr4ParameterSeries(np.array(config["parameter_years"]), values, counts[:, 0]/den[:, 0],
                                counts[:, 1]/den[:, 1], {"source": str(source/"configuration.json")})
    x = np.array([config["initial_reference"][name] for name in stage2.NAMES])
    stage2.balanced_state(x)
    return config, x, series, counts, den


# Compara las cuarenta predicciones antes de autorizar cualquier interpretación.
def reproduce(source, config, x, series):
    result, check = stage2.simulate(x, series, config["betas"]["anchor2016"],
                                    rtol=config["rtol"], atol=config["atol"])
    archived = [r for r in read_csv(Path(source)/"predictions.csv")
                if r["beta"] == "anchor2016" and r["scenario"] == "central"]
    if len(archived) != 40:
        raise ValueError("Missing archived central predictions")
    expected = np.array([float(r["normalized"]) for r in archived]).reshape(8, 5)
    if not np.allclose(result, expected, rtol=1e-10, atol=1e-15):
        raise RuntimeError("Original predictions not reproduced; stop before interpretation")
    return result, expected, check


# Define perturbaciones preespecificadas sin selección por calidad de ajuste.
def experiments(x, config):
    central = {"name": "central", "family": "reference", "contrast_to": "central", "CI": x.tolist(),
               "betas": config["betas"]["anchor2016"], "no_new_vaccination": False, "rate_changes": []}
    specs = [central]
    for name in ("half_anchor", "double_anchor", "unit_exploratory"):
        specs.append(dict(central, name=name, family="betas", betas=config["betas"][name]))
    for index, name in ((1, "If0"), (2, "L0"), (3, "H0")):
        for factor in (.5, 2.):
            candidate = x.copy()
            candidate[index] *= factor
            specs.append(dict(central, name=f"{name}_x{factor:g}", family="CI_individual", CI=candidate.tolist()))
    for value, label in ((.021, "reference_low"), (.028, "reference_high"), (.001, "extreme_0p001"), (0., "zero_limit")):
        candidate = x.copy()
        candidate[1] = value
        specs.append(dict(central, name=f"If0_{label}", family="CI_individual", CI=candidate.tolist()))
    candidate = x.copy()
    candidate[1:4] = 0.
    specs.append(dict(central, name="If_L_H_zero_limit", family="CI_joint_mathematical_limit", CI=candidate.tolist()))
    for value in (.04, .07):
        candidate = x.copy()
        candidate[5] = value
        specs.append(dict(central, name=f"Im0_{value:g}", family="external_CI_scenario", CI=candidate.tolist()))
    specs.append(dict(central, name="no_new_vaccination", family="vaccination", no_new_vaccination=True))
    # Este par contrasta vacunación dentro de la referencia beta unitaria.
    specs.append(dict(central, name="unit_no_new_vaccination", family="vaccination", contrast_to="unit_exploratory",
                      betas=config["betas"]["unit_exploratory"], no_new_vaccination=True))
    for rate in ("PL", "PH", "PrC"):
        for factor in (.8, 1.2):
            for window, start, end in (("all", 0, 8), ("2016", 0, 1), ("2023", 7, 8)):
                specs.append(dict(central, name=f"{rate}_x{factor:g}_{window}", family="progression",
                                  rate_changes=[{"parameter": rate, "factor": factor, "start": start, "end": end}]))
    for spec in specs:
        stage2.balanced_state(spec["CI"])
    return specs


# Aplica modificaciones locales solo dentro del experimento y segmento seleccionados.
def experiment_parameters(series, t, year, spec):
    p = stage2.parameters_at(series, t, year, spec["betas"])
    changes = {"k_f": 0.} if spec["no_new_vaccination"] else {}
    for change in spec["rate_changes"]:
        if change["start"] <= year < change["end"]:
            changes[change["parameter"]] = getattr(p, change["parameter"])*change["factor"]
    return replace(p, **changes) if changes else p


# Expone flujos brutos y momentos necesarios para cerrar balances e interacciones.
def moment_values(state, p):
    sf, vf, infected, low, high, cancer, sm, im = state
    nf, nm = sum(state[:6]), sum(state[6:])
    male = im/nm
    effective = sf+(1-p.eV)*vf
    q = stage2.incidence_flows(state, p)
    return np.r_[q, p.beta_f*male*sf, p.beta_f*male*(1-p.eV)*vf, state,
                 male, effective, male*effective, p.PL, p.PH, p.PrC,
                 p.J_df*(nf-cancer)+p.J_d*cancer, p.J_dm*nm,
                 p.gamma_f*infected, p.gamma_m*im, p.r_I*low, p.r_L*high, p.k_f*sf,
                 p.J_df*state[:5], p.J_d*cancer, p.J_dm*state[6:]]


# Integra por cuadratura de Gauss cada paso interno de la trayectoria densa LSODA.
def integrate_moments(sol, series, year, spec, order=8):
    nodes, weights = np.polynomial.legendre.leggauss(order)
    mid = (sol.t[1:]+sol.t[:-1])/2
    half = np.diff(sol.t)/2
    times = (mid[:, None]+half[:, None]*nodes).ravel()
    quadrature_weights = (half[:, None]*weights).ravel()
    states = sol.sol(times)[:8].T
    values = np.array([moment_values(s, experiment_parameters(series, t, year, spec)) for t,s in zip(times, states)])
    return quadrature_weights@values


# Reconstruye cambios netos de los ocho estados a partir de flujos brutos integrados.
def budget_changes(moments):
    m = dict(zip(MOMENTS, moments))
    return np.array([m["Af_effective"]+m["recovery_f"]-m["q_Sf"]-m["vaccination"]-m["exit_Sf"],
                     m["vaccination"]-m["q_Vf"]-m["exit_Vf"],
                     m["HPV_f"]+m["regression_L"]-m["LSIL"]-m["recovery_f"]-m["exit_If"],
                     m["LSIL"]+m["regression_H"]-m["regression_L"]-m["HSIL"]-m["exit_L"],
                     m["HSIL"]-m["regression_H"]-m["CC"]-m["exit_H"],
                     m["CC"]-m["exit_Cf"],
                     m["Am_effective"]+m["recovery_m"]-m["HPV_m"]-m["exit_Sm"],
                     m["HPV_m"]-m["recovery_m"]-m["exit_Im"]])


# Reutiliza los trece estados numéricos de 2A y conserva trayectorias densas para diagnóstico.
def integrate_experiment(x, series, spec, config):
    state = stage2.balanced_state(x)
    annual, moments, solutions, checks = [], [], [], []
    for year in range(8):
        # Evalúa exactamente las ecuaciones originales con la política explícita seleccionada.
        def augmented(t, z):
            p = experiment_parameters(series, t, year, spec)
            return np.r_[derivatives(z[:8], p, demography_mode=stage2.MODE), stage2.incidence_flows(z[:8], p)]
        sol = solve_ivp(augmented, (year, year+1), np.r_[state, np.zeros(5)], method="LSODA",
                        rtol=config["rtol"], atol=config["atol"], max_step=config["max_step"], dense_output=True)
        if not sol.success or sol.t[-1] != year+1:
            raise RuntimeError("Numerical integration failure: " + sol.message)
        samples = np.column_stack([sol.y, sol.sol(np.linspace(year, year+1, 1001))]).T
        if not np.all(np.isfinite(samples)) or samples.min() < -20*config["atol"]:
            raise RuntimeError("Nonfinite or materially negative states or accumulators")
        balance = max(abs(samples[:, :6].sum(1)-1).max(), abs(samples[:, 6:8].sum(1)-1).max())
        integral = integrate_moments(sol, series, year, spec)
        quadrature_error = max(abs(integral[:5]-sol.y[8:, -1]))
        budget_error = max(abs(sol.y[:8, -1]-state-budget_changes(integral)))
        if balance > 1e-9 or quadrature_error > 1e-10 or budget_error > 1e-9:
            raise RuntimeError("Population, quadrature or gross-flow budget verification failed")
        checks.append({"year": 2016+year, "min_state": float(samples[:, :8].min()),
                       "min_accumulator": float(samples[:, 8:].min()), "max_balance_error": float(balance),
                       "max_quadrature_accumulator_error": float(quadrature_error), "max_flow_budget_error": float(budget_error),
                       "end_t": float(sol.t[-1])})
        annual.append(sol.y[8:, -1])
        moments.append(integral)
        solutions.append(sol)
        state = sol.y[:8, -1]
    return np.array(annual), np.array(moments), solutions, checks


# Etiqueta las fuentes de If/L/H de 2016 mediante un sistema lineal pasivo condicionado a la trayectoria.
def attribute_lsil(sol, series, spec):
    x = spec["CI"]
    seed = np.zeros((3, 4))
    seed[:, :3] = np.diag(x[1:4])
    # Propaga orígenes iniciales y nuevas infecciones sin retroalimentar el sistema epidemiológico.
    def tagged(t, z):
        p = experiment_parameters(series, t, 0, spec)
        stocks = z[:12].reshape(3, 4)
        matrix = np.array([[-(p.PL+p.gamma_f+p.J_df), p.r_I, 0.],
                           [p.PL, -(p.r_I+p.PH+p.J_df), p.r_L],
                           [0., p.PH, -(p.r_L+p.PrC+p.J_df)]])
        changes = matrix@stocks
        changes[0, 3] += stage2.incidence_flows(sol.sol(t)[:8], p)[0]
        return np.r_[changes.ravel(), p.PL*stocks[0]]
    result = solve_ivp(tagged, (0, 1), np.r_[seed.ravel(), np.zeros(4)], method="LSODA",
                       rtol=1e-11, atol=1e-14, max_step=.01, dense_output=True)
    if not result.success:
        raise RuntimeError("Passive attribution failure: " + result.message)
    times = np.linspace(0, 1, 1001)
    values = result.sol(times)
    stock_error = float(abs(values[:12].reshape(3, 4, -1).sum(1)-sol.sol(times)[2:5]).max())
    events_error = float(abs(sum(values[12:, -1])-sol.y[10, -1]))
    if values.min() < -2e-12 or stock_error > 1e-9 or events_error > 1e-10:
        raise RuntimeError("Passive source attribution did not reproduce the parent trajectory")
    return values[12:, -1], {"stock_reconstruction_max_error": stock_error, "LSIL_reconstruction_abs_error": events_error}


# Obtiene una cota necesaria de If0 usando solo supervivencia sin entradas ni regresiones.
def lsil_initial_bound(series, observed_normalized):
    p0 = series.at_time(0.)
    p1 = series.at_time(1.)
    a0 = p0.PL+p0.gamma_f+p0.J_df
    slope = p1.PL-p0.PL+p1.J_df-p0.J_df
    # Integra la cohorte inicial que aún permanece en If sin ningún reingreso.
    def integrand(t):
        return (p0.PL+(p1.PL-p0.PL)*t)*np.exp(-a0*t-.5*slope*t*t)
    coefficient, error = quad(integrand, 0, 1, epsabs=1e-13, epsrel=1e-12)
    return {"coefficient": coefficient, "quadrature_error_estimate": error,
            "If0_max_necessary_for_LSIL2016": observed_normalized/coefficient,
            "formula": "qL_integral >= If0 * integral PL(t)*exp(-integral_0^t (PL+gamma_f+df)) dt",
            "assumptions": "fixed historical progression/recovery/demography; all states and infection/regression inputs nonnegative"}


# Calcula una huella de archivos protegidos sin modificar sus contenidos.
def preservation_manifest(root, source):
    root = Path(root)
    files = []
    for folder in (root/"src", root/"tests", Path(source)):
        files.extend(p for p in folder.rglob("*") if p.is_file() and "__pycache__" not in p.parts and p.suffix != ".pyc")
    for folder in (root/"Matlab", root/"MATLAB"):
        if folder.exists():
            files.extend(folder.rglob("*.m"))
    for name in ("tr4_stage2_initial_conditions_identifiability.md", "tr4_least_squares_stage2_methodological_audit.md"):
        files.append(root/"docs"/name)
    return {str(p.resolve()): hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(set(files))}


# Guarda JSON legible y rechaza sobrescrituras de artefactos.
def write_json(path, obj):
    with Path(path).open("x", encoding="utf-8") as stream:
        json.dump(obj, stream, indent=2, ensure_ascii=False, allow_nan=False)


# Ejecuta el diagnóstico reproducido, contrafactuales y descomposiciones sin optimizadores.
def run(source, output, root):
    source, output, root = Path(source), Path(output), Path(root)
    if output.exists():
        raise FileExistsError(output)
    config, x, series, counts, den = load_frozen(source)
    before = preservation_manifest(root, source)
    prediction, expected, reproduction_check = reproduce(source, config, x, series)
    # La salida se crea solo después de superar la barrera de reproducción.
    output.mkdir(parents=True)
    specs = experiments(x, config)
    annual_rows, state_rows, moment_rows, all_checks, comparison_rows = [], [], [], [], []
    central_solutions, central_moments = None, None
    full_predictions = {}
    for spec in specs:
        annual, integrated, sols, checks = integrate_experiment(np.array(spec["CI"]), series, spec, config)
        full_predictions[spec["name"]] = annual
        all_checks.append({"experiment": spec["name"], "annual_checks": checks})
        if spec["name"] == "central":
            if not np.allclose(annual, prediction, rtol=1e-12, atol=1e-15):
                raise RuntimeError("Instrumented central trajectory differs from reproduced Stage 2A")
            central_solutions, central_moments = sols, integrated
        for year, (sol, moment) in enumerate(zip(sols, integrated)):
            start, end = sol.y[:8, 0], sol.y[:8, -1]
            p = experiment_parameters(series, year, year, spec)
            state_rows.append([spec["name"], 2016+year, *start, *end,
                               start[0]+(1-p.eV)*start[1], end[0]+(1-p.eV)*end[1], p.k_f, p.beta_f, p.beta_m])
            moment_rows.append([spec["name"], 2016+year, *moment])
            m = dict(zip(MOMENTS, moment))
            for k, indicator in enumerate(stage2.INDICATORS):
                annual_rows.append([spec["name"], spec["family"], 2016+year, indicator, annual[year, k],
                                    annual[year, k]*den[year, k], counts[year, k], annual[year, k]*den[year, k]/counts[year, k]])
            comparison_rows.append([spec["name"], 2016+year, m["q_Sf"], m["q_Vf"], annual[year, 0],
                                    m["q_Sf"]*den[year, 0], m["q_Vf"]*den[year, 0],
                                    m["male_fraction"], m["effective_susceptibility"],
                                    m["male_times_effective"]/(m["male_fraction"]*m["effective_susceptibility"]),
                                    counts[year, 0]/den[year, 0]/m["male_times_effective"]])
    central = specs[0]
    contributions, attribution_check = attribute_lsil(central_solutions[0], series, central)
    bound = lsil_initial_bound(series, counts[0, 2]/den[0, 2])
    moments = dict(zip(MOMENTS, central_moments[0]))
    p0, pmid, p1 = [experiment_parameters(series, t, 0, central) for t in (0, .5, 1)]
    sampled_times = np.linspace(0, 1, 1001)
    infected = central_solutions[0].sol(sampled_times)[2]
    lsil = {"If_start_mid_end": central_solutions[0].sol([0, .5, 1])[2].tolist(),
            "If_min_grid": float(infected.min()), "If_max_grid": float(infected.max()), "If_mean": moments["If"],
            "PL_start_mid_end": [p0.PL, pmid.PL, p1.PL], "PL_mean": moments["PL"],
            "LSIL_integral": float(prediction[0, 2]), "cases_simulated": float(prediction[0, 2]*den[0, 2]),
            "cases_registered": float(counts[0, 2]),
            "covariance_PL_If": moments["LSIL"]-moments["PL"]*moments["If"],
            "accounting_terms": {"initial_PL_times_initial_If": p0.PL*x[1],
                                 "PL_change_at_fixed_initial_If": (moments["PL"]-p0.PL)*x[1],
                                 "If_change_at_mean_PL": moments["PL"]*(moments["If"]-x[1]),
                                 "PL_If_covariance": moments["LSIL"]-moments["PL"]*moments["If"]},
            "passive_origin_contributions": dict(zip(("initial_If", "initial_L", "initial_H", "new_infections_2016"), contributions.tolist())),
            "necessary_bound": bound, "attribution_checks": attribution_check}
    first, last = [dict(zip(MOMENTS, central_moments[i])) for i in (0, 7)]
    interaction0 = first["male_times_effective"]/(first["male_fraction"]*first["effective_susceptibility"])
    interaction7 = last["male_times_effective"]/(last["male_fraction"]*last["effective_susceptibility"])
    factors = {"beta_f_ratio": 1., "mean_male_fraction_ratio": last["male_fraction"]/first["male_fraction"],
               "mean_effective_susceptibility_ratio": last["effective_susceptibility"]/first["effective_susceptibility"],
               "temporal_interaction_factor_ratio": interaction7/interaction0,
               "normalized_incidence_ratio_2023_2016": float(prediction[7, 0]/prediction[0, 0]),
               "denominator_ratio_2023_2016": float(den[7, 0]/den[0, 0]),
               "case_ratio_2023_2016": float(prediction[7, 0]*den[7, 0]/(prediction[0, 0]*den[0, 0]))}
    repeat, _ = stage2.simulate(x, series, central["betas"], rtol=config["rtol"], atol=config["atol"])
    tight_config = dict(config, rtol=1e-11, atol=1e-14)
    tighter, tight_moments, tight_sols, tight_checks = integrate_experiment(x, series, central, tight_config)
    quadrature12 = integrate_moments(central_solutions[0], series, 0, central, order=12)
    after = preservation_manifest(root, source)
    if before != after:
        raise RuntimeError("A protected source, test, MATLAB or previous Stage 2A result changed")
    verification = {"reproduction": reproduction_check, "max_archived_abs_difference": float(abs(prediction-expected).max()),
                    "repeat_max_abs_difference": float(abs(repeat-prediction).max()),
                    "tighter_max_relative_prediction_change": float(np.max(abs(tighter-prediction)/prediction)),
                    "Gauss8_vs_Gauss12_2016_max_abs_difference": float(abs(quadrature12-central_moments[0]).max()),
                    "preserved_files": len(before), "preservation_match": True, "tighter_checks": tight_checks,
                    "experiments": all_checks}
    configs = {"stage": "2A.1", "source": str(source), "frozen_stage2_config": config,
               "experiments": specs, "no_vaccination_meaning": "k_f=0 throughout 2016-2023; existing Vf0 retained; eV unchanged",
               "progression_perturbations": "temporary local multipliers applied inside labeled annual solves; archived rates never recalculated",
               "extreme_CI_status": "0 and 0.001 are mathematical diagnostic limits, not epidemiological confidence bounds",
               "external_Im0_status": "0.04 and 0.07 are declared source reference bounds, not validated Mexican 2016 bounds",
               "quadrature": "8-point Gauss-Legendre on every internal LSODA step; dense trajectory, not a new epidemiological ODE",
               "versions": {"python": platform.python_version(), "numpy": np.__version__, "scipy": scipy.__version__}}
    stage2.write_csv(output/"reproduction.csv", ["year", "indicator", "archived_normalized", "reproduced_normalized", "equivalent_cases", "denominator", "abs_difference"],
                     [[2016+y, k, expected[y,j], prediction[y,j], prediction[y,j]*den[y,j], den[y,j], abs(expected[y,j]-prediction[y,j])]
                      for y in range(8) for j,k in enumerate(stage2.INDICATORS)])
    stage2.write_csv(output/"annual_predictions.csv", ["experiment", "family", "year", "indicator", "normalized", "equivalent_cases", "registered_or_reference_cases", "simulated_to_reference_ratio"], annual_rows)
    stage2.write_csv(output/"annual_states.csv", ["experiment", "year", *[f"{s}_start" for s in STATES], *[f"{s}_end" for s in STATES], "effective_start", "effective_end", "k_f", "beta_f", "beta_m"], state_rows)
    stage2.write_csv(output/"annual_integrated_moments.csv", ["experiment", "year", *MOMENTS], moment_rows)
    stage2.write_csv(output/"annual_hpv_decomposition.csv", ["experiment", "year", "q_Sf_integral", "q_Vf_integral", "q_total_integral", "q_Sf_cases", "q_Vf_cases", "mean_male_fraction", "mean_effective_susceptibility", "temporal_interaction_factor", "beta_f_required_with_frozen_trajectory"], comparison_rows)
    trajectory_rows = []
    for year, sol in enumerate(central_solutions):
        for t in np.linspace(year, year+1, 1001 if year == 0 else 101):
            state = sol.sol(t)[:8]
            p = experiment_parameters(series, t, year, central)
            trajectory_rows.append([2016+year, t, *state, p.PL, p.PH, p.PrC, p.k_f,
                                    *stage2.incidence_flows(state, p), state[0]+(1-p.eV)*state[1]])
    stage2.write_csv(output/"central_trajectory.csv", ["segment_year", "elapsed_t", *STATES, "PL", "PH", "PrC", "k_f", *[f"q_{k}" for k in stage2.INDICATORS], "effective_susceptibility"], trajectory_rows)
    contrast_rows = []
    for spec in specs:
        reference = full_predictions[spec["contrast_to"]]
        result = full_predictions[spec["name"]]
        for year in range(8):
            for j,k in enumerate(stage2.INDICATORS):
                contrast_rows.append([spec["name"], spec["contrast_to"], 2016+year, k,
                                      (result[year,j]-reference[year,j])*den[year,j], result[year,j]/reference[year,j]-1])
    stage2.write_csv(output/"experiment_contrasts.csv", ["experiment", "contrast_to", "year", "indicator", "case_difference", "relative_difference"], contrast_rows)
    for name, obj in (("configuration", configs), ("lsil_2016_decomposition", lsil), ("hpv_factor_decomposition", factors),
                      ("numerical_checks", verification), ("preservation_manifest", before)):
        write_json(output/f"{name}.json", obj)
    print(json.dumps({"output": str(output), "experiments": len(specs), "LSIL2016": lsil,
                      "HPV_factors": factors, "preserved_files": len(before)}, indent=2))
    return output



# Preserve original qualified names for public APIs and historical pickle lookup.
read_csv.__module__ = 'hpv.models.tr4.stage2_discrepancy_diagnostics'
load_frozen.__module__ = 'hpv.models.tr4.stage2_discrepancy_diagnostics'
reproduce.__module__ = 'hpv.models.tr4.stage2_discrepancy_diagnostics'
experiments.__module__ = 'hpv.models.tr4.stage2_discrepancy_diagnostics'
experiment_parameters.__module__ = 'hpv.models.tr4.stage2_discrepancy_diagnostics'
moment_values.__module__ = 'hpv.models.tr4.stage2_discrepancy_diagnostics'
integrate_moments.__module__ = 'hpv.models.tr4.stage2_discrepancy_diagnostics'
budget_changes.__module__ = 'hpv.models.tr4.stage2_discrepancy_diagnostics'
integrate_experiment.__module__ = 'hpv.models.tr4.stage2_discrepancy_diagnostics'
attribute_lsil.__module__ = 'hpv.models.tr4.stage2_discrepancy_diagnostics'
lsil_initial_bound.__module__ = 'hpv.models.tr4.stage2_discrepancy_diagnostics'
preservation_manifest.__module__ = 'hpv.models.tr4.stage2_discrepancy_diagnostics'
write_json.__module__ = 'hpv.models.tr4.stage2_discrepancy_diagnostics'
run.__module__ = 'hpv.models.tr4.stage2_discrepancy_diagnostics'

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
