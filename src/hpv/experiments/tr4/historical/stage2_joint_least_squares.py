"""Etapa 2B.2: seis parámetros, 31 registros femeninos, presupuesto finito."""
from hpv.utils.result_paths import resolve_result_path
from pathlib import Path
from hpv.utils.result_paths import resolve_result_reference
import hashlib
import json
import platform
import time
import numpy as np
import scipy
from scipy.optimize import least_squares
from hpv.models.tr4.parameters import Tr4Parameters
from hpv.models.tr4 import stage2_diagnostics as base
from hpv.models.tr4 import stage2_discrepancy_diagnostics as observation
from hpv.models.tr4 import stage2_pl_calibration as scalar

NAMES = ("If0", "L0", "H0", "beta_f", "beta_m", "a_L")
RATE_SCALES = np.array([.1, .1, .05])
RATE_CAPS = np.array([1000., 1000., 10000.])
COORDINATE_SCALES = np.array([.01, .005, .001, 1., 1., 1.])
PHYSICAL_SCALES = np.array([.001, .001, .0001, .1, 1., .1])
LOWER = np.zeros(6)
UPPER = np.r_[np.ones(3), np.log1p(RATE_CAPS/RATE_SCALES)]
BUDGET = {"starts": 5, "max_nfev_per_start": 80, "max_simulations_per_start": 600,
          "max_seconds_per_start": 180., "max_main_seconds": 900.,
          "tight_max_nfev": 30, "tight_max_simulations": 225, "tight_max_seconds": 120.}


# Selecciona solo registros femeninos; excluye CC reconstruido y toda incidencia masculina derivada.
def observation_mask():
    mask = np.ones((8, 5), bool)
    mask[:, 1] = False
    mask[0, 4] = False
    return mask


# Decodifica proporciones sucesivas y tasas log1p garantizando un simplex femenino admisible.
def decode(coordinates, reference):
    z = np.asarray(coordinates, float)
    if z.shape != (6,) or not np.all(np.isfinite(z)) or np.any(z < LOWER) or np.any(z > UPPER):
        raise ValueError("Coordinates outside the declared numerical domain")
    remaining = 1-reference[0]-reference[4]
    infected = remaining*z[0]
    low = remaining*(1-z[0])*z[1]
    high = remaining*(1-z[0])*(1-z[1])*z[2]
    return np.r_[infected, low, high, RATE_SCALES*np.expm1(z[3:])]


# Codifica parámetros físicos sin imponer intervalos bibliográficos como cotas duras.
def encode(theta, reference):
    theta = np.asarray(theta, float)
    remaining = 1-reference[0]-reference[4]
    if theta.shape != (6,) or not np.all(np.isfinite(theta)) or np.any(theta < 0) or sum(theta[:3]) > remaining or np.any(theta[3:] > RATE_CAPS):
        raise ValueError("Inadmissible six-parameter vector")
    u0 = theta[0]/remaining
    left = remaining-theta[0]
    u1 = theta[1]/left if left > 0 else 0.
    left -= theta[1]
    u2 = theta[2]/left if left > 0 else 0.
    return np.r_[u0, u1, u2, np.log1p(theta[3:]/RATE_SCALES)]


# Sustituye únicamente If0/L0/H0 en las seis CI independientes de referencia.
def initial_vector(theta, reference):
    x = np.array(reference, copy=True)
    x[1:4] = np.asarray(theta)[:3]
    base.balanced_state(x)
    return x


class HistoricalProvider:
    # Prepara los mismos nodos históricos para evaluar interpolaciones sin búsquedas repetidas.
    def __init__(self, series, factor):
        self.values = {**series.values, "PL": np.asarray(series.values["PL"])*factor}
        self.names = tuple(Tr4Parameters.__dataclass_fields__)
        self.nodes = np.column_stack([np.broadcast_to(self.values[k], (8,)) for k in self.names])
        self.k_index = self.names.index("k_f")

    # Interpola las tasas existentes y mantiene localmente el cierre no vacunal de 2023.
    def at_time(self, t):
        t = min(float(t), 7.)
        if not np.isfinite(t) or t < 0:
            raise ValueError("Historical provider requires nonnegative finite time")
        index = min(int(t), 6)
        values = self.nodes[index]+(t-index)*(self.nodes[index+1]-self.nodes[index])
        values[self.k_index] = self.values["k_f"][min(int(t), 7)]
        return Tr4Parameters(*values)


class BudgetExhausted(RuntimeError):
    pass


class Evaluator:
    # Congela datos, objetivo y presupuesto de una ejecución independiente.
    def __init__(self, config, reference, series, counts, denominators, max_simulations=10000, deadline=float("inf")):
        self.config, self.reference, self.series = config, np.array(reference, copy=True), series
        self.counts, self.denominators = counts, denominators
        self.mask = observation_mask()
        self.cache, self.log = {}, []
        self.max_simulations, self.deadline = max_simulations, deadline
        self.best = None

    # Integra el modelo validado y guarda el residuo de cada candidato físico admisible.
    def physical(self, theta):
        theta = np.asarray(theta, float)
        encode(theta, self.reference)
        key = tuple(theta)
        if key not in self.cache:
            if len(self.log) >= self.max_simulations or time.perf_counter() >= self.deadline:
                raise BudgetExhausted("Predeclared simulation or wall-clock budget exhausted")
            x = initial_vector(theta, self.reference)
            prediction, checks = base.simulate(x, HistoricalProvider(self.series, theta[5]), theta[3:5],
                                                rtol=self.config["rtol"], atol=self.config["atol"])
            residual = ((prediction*self.denominators-self.counts)/self.counts)[self.mask]
            item = {"theta": theta.copy(), "prediction": prediction, "residual": residual,
                    "J": float(residual@residual), "checks": checks}
            self.cache[key] = item
            self.log.append([len(self.log)+1, *theta, item["J"], checks["max_balance_error"], checks["min_state"], checks["min_accumulator"]])
            if self.best is None or item["J"] < self.best["J"]:
                self.best = item
        return self.cache[key]

    # Expone exactamente los 31 residuos al algoritmo de mínimos cuadrados.
    def residual(self, coordinates):
        return self.physical(decode(coordinates, self.reference))["residual"]

    # Calcula un Jacobiano con pasos explícitos para evitar diferencias dominadas por tolerancias ODE.
    def jacobian(self, coordinates):
        z = np.asarray(coordinates, float)
        original = self.residual(z)
        matrix = np.empty((31, 6))
        for j in range(6):
            h = max(abs(z[j]), COORDINATE_SCALES[j])*2e-5
            sign = 1. if z[j]+h <= UPPER[j] else -1.
            shifted = z.copy()
            shifted[j] += sign*h
            matrix[:, j] = (self.residual(shifted)-original)/(sign*h)
        return matrix


# Define cinco referencias admisibles antes de observar cualquier resultado del ajuste.
def initializations(reference, config, prior_factor):
    central = np.r_[reference[1:4], config["betas"]["anchor2016"]]
    return [("central_a1", np.r_[central, 1.]), ("central_prior_PL", np.r_[central, prior_factor]),
            ("small_reservoir", np.array([.0024, .00062832, .00007176, .1, 1., .3])),
            ("small_CI_high_male_transmission", np.array([.001, .0005, .0001, .1, 50., 1.])),
            ("moderate_reservoir", np.array([.005, .001, .0003, .2, 5., .1]))]


# Ejecuta un inicio con límites declarados y conserva también finales no convergidos.
def optimize_start(label, theta, evaluator, max_nfev):
    started = time.perf_counter()
    z0 = encode(theta, evaluator.reference)
    result = None
    try:
        result = least_squares(evaluator.residual, z0, jac=evaluator.jacobian, bounds=(LOWER, UPPER),
                               method="trf", x_scale=COORDINATE_SCALES, loss="linear",
                               ftol=1e-7, xtol=1e-7, gtol=1e-6, max_nfev=max_nfev)
        final = evaluator.physical(decode(result.x, evaluator.reference))
        record = {"label": label, "theta_initial": theta.tolist(), "theta": final["theta"].tolist(),
                  "J": final["J"], "success": bool(result.success), "status": int(result.status),
                  "message": str(result.message), "nfev": int(result.nfev), "njev": int(result.njev),
                  "optimality_coordinate_units": float(result.optimality), "active_coordinate_mask": result.active_mask.tolist(),
                  "coordinates": result.x.tolist(), "budget_exhausted": result.status == 0}
    except BudgetExhausted as error:
        if evaluator.best is None:
            return {"label": label, "theta_initial": theta.tolist(), "success": False, "budget_exhausted": True,
                    "message": str(error), "J": None, "elapsed_seconds": time.perf_counter()-started}, None
        final = evaluator.best
        record = {"label": label, "theta_initial": theta.tolist(), "theta": final["theta"].tolist(),
                  "J": final["J"], "success": False, "status": 0, "message": str(error),
                  "nfev": None, "njev": None, "optimality_coordinate_units": None, "active_coordinate_mask": None,
                  "coordinates": encode(final["theta"], evaluator.reference).tolist(), "budget_exhausted": True}
    record.update(elapsed_seconds=time.perf_counter()-started, actual_simulations=len(evaluator.log),
                  final_is_budget_checkpoint=record["budget_exhausted"] and result is None)
    return record, final


# Construye derivadas físicas independientes y reporta estabilidad de pasos sin ocultar fronteras.
def physical_sensitivity(evaluator, theta):
    reference = evaluator.physical(theta)["residual"]
    matrices, schemes = [], []
    remaining = 1-evaluator.reference[0]-evaluator.reference[4]
    for multiplier in (.5, 1., 2.):
        matrix = np.empty((31, 6))
        current_schemes = []
        for j in range(6):
            h = max(abs(theta[j]), PHYSICAL_SCALES[j])*.001*multiplier
            plus, minus = theta.copy(), theta.copy()
            plus[j] += h
            minus[j] -= h
            plus_ok = (j >= 3 and plus[j] <= RATE_CAPS[j-3]) or (j < 3 and sum(plus[:3]) <= remaining)
            if theta[j] >= h and plus_ok:
                matrix[:, j] = (evaluator.physical(plus)["residual"]-evaluator.physical(minus)["residual"])/(2*h)
                current_schemes.append("central")
            elif plus_ok:
                matrix[:, j] = (evaluator.physical(plus)["residual"]-reference)/h
                current_schemes.append("forward_at_boundary")
            else:
                matrix[:, j] = (reference-evaluator.physical(minus)["residual"])/h
                current_schemes.append("backward_at_boundary")
        matrices.append(matrix)
        schemes.append(current_schemes)
    scales = np.maximum(abs(theta), PHYSICAL_SCALES*1e-3)
    diagnostics = base.matrix_diagnostics(matrices[1]*scales)
    diagnostics.update(parameter_scales=scales.tolist(), finite_difference_schemes=schemes[1],
                       half_step_column_relative_changes=(np.linalg.norm(matrices[0]-matrices[1], axis=0)/np.linalg.norm(matrices[1],axis=0)).tolist(),
                       double_step_column_relative_changes=(np.linalg.norm(matrices[2]-matrices[1], axis=0)/np.linalg.norm(matrices[1],axis=0)).tolist())
    return matrices[1], diagnostics


# Preserva todos los antecedentes y excluye únicamente los tres archivos nuevos de esta etapa.
def protected_manifest(root, source):
    root = Path(root)
    result = scalar.protected_manifest(root, source)
    for path in (resolve_result_path(root/"results/tr4_stage2_pl_calibration", prefer_existing=True)).rglob("*"):
        if path.is_file():
            result[str(path.resolve())] = hashlib.sha256(path.read_bytes()).hexdigest()
    old_report = root/"docs/tr4_stage2_pl_calibration.md"
    result[str(old_report.resolve())] = hashlib.sha256(old_report.read_bytes()).hexdigest()
    for path in (root/"src/hpv/models/tr4/stage2_joint_least_squares.py", root/"tests/test_tr4_stage2_joint.py", root/"examples/tr4_stage2_joint_report.py"):
        result.pop(str(path.resolve()), None)
    return result


# Ejecuta únicamente los seis parámetros autorizados y documenta la comparación A/B/C.
def run(source, prior, output, root):
    source, prior, output, root = map(Path, (source, prior, output, root))
    source = resolve_result_reference(source)
    prior = resolve_result_reference(prior)
    if output.exists():
        raise FileExistsError(output)
    config, reference, series, counts, den = observation.load_frozen(source)
    before = protected_manifest(root, source)
    expected_A, archived, checks_A = observation.reproduce(source, config, reference, series)
    previous = json.loads((prior/"optimum.json").read_text(encoding="utf-8"))
    prior_factor = previous["a_L"]
    theta_A = np.r_[reference[1:4], config["betas"]["anchor2016"], 1.]
    theta_B = theta_A.copy()
    theta_B[5] = prior_factor
    validation = Evaluator(config, reference, series, counts, den)
    A, B = validation.physical(theta_A), validation.physical(theta_B)
    previous_B = np.array([float(r["normalized_simulated"]) for r in observation.read_csv(prior/"annual_incidence.csv") if r["scenario"] == "calibrated"]).reshape(5,8).T
    if not np.allclose(A["prediction"], expected_A, rtol=1e-8, atol=1e-13) or not np.allclose(B["prediction"], previous_B, rtol=1e-8, atol=1e-13):
        raise RuntimeError("A or B reference not reproduced; stop before optimization")
    output.mkdir(parents=True)
    seeds = initializations(reference, config, prior_factor)
    records, finals, evaluators = [], [], []
    main_start = time.perf_counter()
    for label, seed in seeds:
        deadline = min(main_start+BUDGET["max_main_seconds"], time.perf_counter()+BUDGET["max_seconds_per_start"])
        evaluator = Evaluator(config, reference, series, counts, den, BUDGET["max_simulations_per_start"], deadline)
        print("Inicio: "+label, flush=True)
        record, final = optimize_start(label, seed, evaluator, BUDGET["max_nfev_per_start"])
        records.append(record)
        finals.append(final)
        evaluators.append(evaluator)
        observation.write_json(output/f"start_{label}.json", record)
        base.write_csv(output/f"evaluations_{label}.csv", ["simulation", *NAMES, "J", "max_balance_error", "min_state", "min_accumulator"], evaluator.log)
        print(json.dumps(record), flush=True)
    feasible = [(i, final) for i,final in enumerate(finals) if final is not None]
    if not feasible:
        raise RuntimeError("No admissible candidate obtained within the declared budget")
    selected_index, C = min(feasible, key=lambda pair:pair[1]["J"])
    main_elapsed = time.perf_counter()-main_start
    theta = C["theta"]
    analysis = Evaluator(config, reference, series, counts, den)
    repeated = analysis.physical(theta)
    physical_jac, sensitivity = physical_sensitivity(analysis, theta)
    coordinate_jac = analysis.jacobian(encode(theta, reference))
    coordinate_diagnostics = base.matrix_diagnostics(coordinate_jac*COORDINATE_SCALES)
    tight_config = dict(config, rtol=1e-11, atol=1e-14)
    tight = Evaluator(tight_config, reference, series, counts, den, BUDGET["tight_max_simulations"], time.perf_counter()+BUDGET["tight_max_seconds"])
    tight_fixed = tight.physical(theta)
    tight_record, tight_final = optimize_start("tight_selected_refinement", theta, tight, BUDGET["tight_max_nfev"])
    records.append(tight_record)
    base.write_csv(output/"evaluations_tight.csv", ["simulation", *NAMES, "J", "max_balance_error", "min_state", "min_accumulator"], tight.log)
    scenarios = {"A_historical": A, "B_PL_only": B, "C_joint": C}
    metrics, annual_rows, trend_rows, trajectory_rows, parameter_rows, detail = {}, [], [], [], [], []
    mask = observation_mask()
    for label, item in scenarios.items():
        current = item["theta"]
        metrics[label] = {"J": item["J"], "indicators": {}}
        for j, indicator in enumerate(base.INDICATORS):
            if j == 1:
                continue
            observed_mask = mask[:,j]
            simulated = item["prediction"][:,j]*den[:,j]
            metrics[label]["indicators"][indicator] = scalar.error_metrics(simulated[observed_mask], counts[observed_mask,j])
            for year in range(8):
                difference = simulated[year]-counts[year,j]
                annual_rows.append([label, 2016+year, indicator, "registered" if observed_mask[year] else "CC2016_reconstructed_excluded", counts[year,j], simulated[year],
                                    difference, abs(difference), 100*difference/counts[year,j], item["prediction"][year,j], den[year,j]])
            year_indices = np.flatnonzero(observed_mask)
            for first, second in zip(year_indices[:-1], year_indices[1:]):
                obs_change = counts[second,j]-counts[first,j]
                sim_change = simulated[second]-simulated[first]
                trend_rows.append([label, indicator, 2016+first, 2016+second, obs_change, sim_change,
                                   100*obs_change/counts[first,j], 100*sim_change/simulated[first],
                                   bool(np.sign(obs_change)==np.sign(sim_change)), sim_change-obs_change])
        x = initial_vector(current, reference)
        spec = {"name": label, "CI": x.tolist(), "betas": current[3:5].tolist(), "no_new_vaccination": False,
                "rate_changes": [{"parameter":"PL", "factor":current[5], "start":0, "end":8}]}
        integrated, moments, sols, checks = observation.integrate_experiment(x, series, spec, config)
        if not np.allclose(integrated, item["prediction"], rtol=2e-7, atol=1e-12):
            raise RuntimeError("Selected candidate does not reproduce the original instrumented integrator")
        detail.append({"scenario":label, "checks":checks, "instrumented_prediction_max_abs_difference":float(abs(integrated-item["prediction"]).max())})
        for year, sol in enumerate(sols):
            for t in np.linspace(year,year+1,101):
                state = sol.sol(t)[:8]
                trajectory_rows.append([label,2016+year,t,*state,sum(state[2:5])])
        parameter_rows.append([label,*current,*x,base.balanced_state(x)[0]])
    if before != protected_manifest(root, source):
        raise RuntimeError("A protected previous parameter, equation, test, report or result changed")
    labels = [(2016+y, indicator) for y in range(8) for j,indicator in enumerate(base.INDICATORS) if mask[y,j]]
    base.write_csv(output/"annual_incidence.csv",["scenario","year","indicator","status","observed_or_reference_cases","simulated_cases","signed_error_cases","absolute_error_cases","relative_error_percent","normalized_simulated","denominator"],annual_rows)
    base.write_csv(output/"temporal_changes.csv",["scenario","indicator","from_year","to_year","observed_case_change","simulated_case_change","observed_change_percent","simulated_change_percent","same_direction","case_change_difference"],trend_rows)
    base.write_csv(output/"trajectories.csv",["scenario","segment_year","elapsed_t",*observation.STATES,"Bf"],trajectory_rows)
    base.write_csv(output/"parameters.csv",["scenario",*NAMES,*[f"CI_{name}" for name in base.NAMES],"Sf0"],parameter_rows)
    base.write_csv(output/"physical_jacobian.csv",["year","indicator",*NAMES],[[*label,*row] for label,row in zip(labels,physical_jac)])
    base.write_csv(output/"coordinate_jacobian.csv",["year","indicator",*[f"z{i}" for i in range(6)]],[[*label,*row] for label,row in zip(labels,coordinate_jac)])
    selected = {"selected_start":records[selected_index]["label"], "selected_converged":records[selected_index]["success"],
                "theta":dict(zip(NAMES,theta.tolist())), "J":C["J"], "optimizer_record":records[selected_index],
                "not_a_global_minimum_claim":True, "tight_refinement":tight_record}
    checks = {"A_max_archived_difference":float(abs(A["prediction"]-expected_A).max()),
              "B_max_archived_difference":float(abs(B["prediction"]-previous_B).max()),
              "repeat_C_max_prediction_difference":float(abs(C["prediction"]-repeated["prediction"]).max()),
              "tight_fixed_J":tight_fixed["J"], "tight_fixed_J_difference":tight_fixed["J"]-C["J"],
              "tight_fixed_max_relative_prediction_change":float(np.max(abs(tight_fixed["prediction"]-C["prediction"])/np.maximum(C["prediction"],1e-15))),
              "tight_refinement_relative_theta_change":((tight_final["theta"]-theta)/np.maximum(abs(theta),PHYSICAL_SCALES*1e-3)).tolist() if tight_final else None,
              "details":detail,"preserved_files":len(before),"preservation_match":True,
              "main_elapsed_seconds":main_elapsed,"total_elapsed_after_main_start":time.perf_counter()-main_start}
    settings = {"stage":"2B.2","source":str(source),"prior_PL_source":str(prior),"frozen_stage2_configuration":config,
                "estimated_parameter_names":NAMES,"fixed_initials":{base.NAMES[i]:float(reference[i]) for i in (0,4,5)},
                "prior_factor_full_precision":prior_factor,"prior_factor_requested_rounded":.046451243,
                "objective":"sum of 31 squared relative residuals: female HPV/LSIL/HSIL 2016-2023 and CC 2017-2023; no penalties; fixed weights; loss=linear",
                "parameterization":"I=R*u0, L=R*(1-u0)*u1, H=R*(1-u0)*(1-u1)*u2; rates=s*expm1(w); R=1-Vf0-Cf0",
                "coordinate_lower":LOWER.tolist(),"coordinate_upper":UPPER.tolist(),"coordinate_scales":COORDINATE_SCALES.tolist(),
                "rate_scales":RATE_SCALES.tolist(),"numerical_rate_caps":RATE_CAPS.tolist(),
                "bounds_status":"Nonnegativity and female simplex: model constraints; rate caps 1000/1000/10000: exploratory numerical, not epidemiological intervals",
                "budget":BUDGET,"initializations":[{"label":k,"theta":v.tolist()} for k,v in seeds],
                "least_squares":{"method":"trf","ftol":1e-7,"xtol":1e-7,"gtol":1e-6,"loss":"linear","Jacobian":"forward finite differences, h=2e-5*max(abs(z),coordinate_scale)"},
                "versions":{"python":platform.python_version(),"numpy":np.__version__,"scipy":scipy.__version__}}
    for name,obj in (("configuration",settings),("selected_solution",selected),("multistart",records),("metrics",metrics),
                     ("identifiability",sensitivity),("coordinate_identifiability",coordinate_diagnostics),("numerical_checks",checks),("preservation_manifest",before)):
        observation.write_json(output/f"{name}.json",obj)
    print(json.dumps({"selected":selected,"metrics":metrics,"sensitivity":sensitivity},indent=2),flush=True)
    return output



# Preserve original qualified names for public APIs and historical pickle lookup.
observation_mask.__module__ = 'hpv.models.tr4.stage2_joint_least_squares'
decode.__module__ = 'hpv.models.tr4.stage2_joint_least_squares'
encode.__module__ = 'hpv.models.tr4.stage2_joint_least_squares'
initial_vector.__module__ = 'hpv.models.tr4.stage2_joint_least_squares'
HistoricalProvider.__module__ = 'hpv.models.tr4.stage2_joint_least_squares'
BudgetExhausted.__module__ = 'hpv.models.tr4.stage2_joint_least_squares'
Evaluator.__module__ = 'hpv.models.tr4.stage2_joint_least_squares'
initializations.__module__ = 'hpv.models.tr4.stage2_joint_least_squares'
optimize_start.__module__ = 'hpv.models.tr4.stage2_joint_least_squares'
physical_sensitivity.__module__ = 'hpv.models.tr4.stage2_joint_least_squares'
protected_manifest.__module__ = 'hpv.models.tr4.stage2_joint_least_squares'
run.__module__ = 'hpv.models.tr4.stage2_joint_least_squares'

from hpv.utils.result_paths import PROJECT_ROOT

def _legacy_main():
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', required=True)
    parser.add_argument('--prior', required=True)
    parser.add_argument('--output', required=True)
    args = parser.parse_args()
    run(args.source, args.prior, args.output, PROJECT_ROOT)

if __name__ == "__main__":
    _legacy_main()
