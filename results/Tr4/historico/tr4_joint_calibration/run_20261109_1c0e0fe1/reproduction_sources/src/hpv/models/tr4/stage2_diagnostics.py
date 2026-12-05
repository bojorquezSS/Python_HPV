"""Diagnóstico condicional de CI; no contiene optimizadores ni cambia defaults."""
from dataclasses import replace
from pathlib import Path
import csv
import json
import platform
import numpy as np
import scipy
from scipy.integrate import solve_ivp
from hpv.parameters import demography, transmission, progression, initial_conditions
from hpv.models.tr4.parameters import Tr4ParameterSeries
from hpv.models.tr4.equations import derivatives
from hpv.utils.vaccination import vaccination_schedule

NAMES = ("Vf0", "If0", "L0", "H0", "Cf0", "Im0")
INDICATORS = ("HPV_f", "HPV_m", "LSIL", "HSIL", "CC")
MODE = "constant_population_differentiated"


# Recupera una sola vez las referencias centrales sin ejecutar ajustes de anticuerpos.
def references():
    d = demography.calculate_demography()
    tr = transmission.calculate_transmission()
    pr = progression.calculate_progression()
    ci = initial_conditions.calculate_initial_conditions(d, demographic_inputs=demography.original_inputs())
    x = np.array([ci.pf[k] for k in ("CI_Vf", "CI_If", "CI_L", "CI_H", "CI_C")] + [ci.pm["CI_Im"]])
    schedule = vaccination_schedule(scenario="historical_then_fixed", female=0., male=0., years=range(2016, 2024))
    values = {"A_f": np.asarray(d.pf["Af"])[:8].copy(), "A_m": np.asarray(d.pm["Am"])[:8].copy(),
              "J_d": np.asarray(d.pf["d"])[:8].copy(), "J_df": np.asarray(d.pf["df"])[:8].copy(),
              "J_dm": np.asarray(d.pm["dm"])[:8].copy(),
              **{k: np.asarray(pr.pf[k]).copy() for k in ("PL", "PH", "PrC")},
              "gamma_f": float(tr.pf["gammaf"]), "gamma_m": float(tr.pm["gammam"]),
              "r_I": float(pr.pf["rL"]), "r_L": float(pr.pf["rH"]), "eV": float(tr.pV["eV"]),
              "beta_f": 1., "beta_m": 1., "k_f": schedule.k_f.copy()}
    series = Tr4ParameterSeries(np.arange(2016, 2024), values, np.asarray(tr.pf["incidence_f"]),
                                np.asarray(tr.pm["incidence_m"]), {})
    obs = progression.original_observations()
    male = transmission.original_observations()
    counts = np.column_stack([obs.casos_HPV_f, tr.estimated.casos_HPV_m, obs.casos_LSIL,
                              obs.casos_HSIL, pr.reconstructed.casos_CC_completo])
    denominators = np.column_stack([obs.Pob_F, male.Pob_M, obs.Pob_F, obs.Pob_F, obs.Pob_F])
    # La pareja de anclaje se calcula una vez desde la referencia, nunca desde candidatas.
    s = balanced_state(x)
    beta = (counts[0, 0]/denominators[0, 0]/((s[0]+(1-values["eV"])*s[1])*s[7]),
            counts[0, 1]/denominators[0, 1]/(s[6]*sum(s[2:5])))
    return x, series, counts, denominators, beta, schedule


# Construye susceptibles por balance y rechaza condiciones iniciales inadmisibles.
def balanced_state(x):
    x = np.asarray(x, float)
    if x.shape != (6,) or not np.all(np.isfinite(x)) or np.any(x < 0):
        raise ValueError("CI must be six finite nonnegative values")
    s = np.array([1-sum(x[:5]), *x[:5], 1-x[5], x[5]])
    if np.any(s < 0) or not np.allclose([sum(s[:6]), sum(s[6:])], 1., atol=1e-14, rtol=0):
        raise ValueError("Invalid initial population balance")
    return s


# Evalúa tasas históricas con cierre de 2023 y vacunación constante en cada tramo.
def parameters_at(series, t, year_index, betas):
    p = series.at_time(min(float(t), 7.))
    return replace(p, beta_f=float(betas[0]), beta_m=float(betas[1]),
                   k_f=float(series.values["k_f"][year_index]))


# Calcula eventos incidentes, incluyendo infecciones residuales desde vacunadas.
def incidence_flows(s, p):
    sf, vf, infected, low, high, cancer, sm, im = s
    return np.array([p.beta_f*im/sum(s[6:])*(sf+(1-p.eV)*vf),
                     p.beta_m*(infected+low+high)/sum(s[:6])*sm,
                     p.PL*infected, p.PH*low, p.PrC*high])


# Integra ocho estados y cinco acumuladores auxiliares con reinicios anuales.
def simulate(x, series, betas, *, rtol=1e-9, atol=1e-12):
    if np.shape(betas) != (2,) or not np.all(np.isfinite(betas)) or np.any(np.asarray(betas) < 0):
        raise ValueError("Invalid conditioning betas")
    state = balanced_state(x)
    annual, trajectories = [], [np.r_[state, np.zeros(5)]]
    for year in range(8):
        # Reutiliza las ecuaciones científicas y acumula eventos sobre la misma trayectoria.
        def augmented(t, z):
            p = parameters_at(series, t, year, betas)
            return np.r_[derivatives(z[:8], p, demography_mode=MODE), incidence_flows(z[:8], p)]
        sol = solve_ivp(augmented, (year, year+1), np.r_[state, np.zeros(5)],
                        method="LSODA", rtol=rtol, atol=atol, max_step=.05, dense_output=True)
        if not sol.success or sol.t[-1] != year+1:
            raise RuntimeError("Numerical integration failure: " + sol.message)
        # Inspecciona pasos internos y una malla densa sin corregir los estados.
        sampled = np.column_stack([sol.y, sol.sol(np.linspace(year, year+1, 101))]).T
        if not np.all(np.isfinite(sampled)) or np.min(sampled) < -20*atol:
            raise RuntimeError("Nonfinite or negative numerical trajectory")
        totals = np.column_stack([sampled[:, :6].sum(1), sampled[:, 6:8].sum(1)])
        if np.max(abs(totals-1)) > 1e-9:
            raise RuntimeError("Population conservation failure")
        annual.append(sol.y[8:, -1])
        state = sol.y[:8, -1]
        trajectories.extend(sampled)
    z = np.asarray(trajectories)
    checks = {"min_state": float(z[:, :8].min()), "min_accumulator": float(z[:, 8:].min()),
              "max_balance_error": float(max(abs(z[:, :6].sum(1)-1).max(), abs(z[:, 6:8].sum(1)-1).max())),
              "end_t": 8., "method": "LSODA", "demography_mode": MODE}
    return np.asarray(annual), checks


# Estima derivadas centrales con pasos relativos y balance poblacional en cada lado.
def sensitivities(x, series, betas, *, step=.001):
    jac = np.empty((8, 5, 6))
    for j in range(6):
        h = step*x[j]
        if h <= 0:
            raise ValueError("Positive reference required for relative finite differences")
        plus, minus = x.copy(), x.copy()
        plus[j] += h
        minus[j] -= h
        jac[:, :, j] = (simulate(plus, series, betas)[0]-simulate(minus, series, betas)[0])/(2*h)
    return jac


# Diagnostica el Jacobiano escalado sin interpretar escalas como pesos estadísticos.
def matrix_diagnostics(matrix):
    u, s, vh = np.linalg.svd(matrix, full_matrices=False)
    norms = np.linalg.norm(matrix, axis=0)
    cosine = matrix.T@matrix/np.outer(norms, norms)
    return {"singular_values": s.tolist(), "rank_machine": int(sum(s > s[0]*max(matrix.shape)*np.finfo(float).eps)),
            "ranks_relative": {str(t): int(sum(s > s[0]*t)) for t in (1e-3, 1e-6, 1e-9)},
            "condition": float(s[0]/s[-1]), "column_norms": norms.tolist(),
            "column_cosines": cosine.tolist(), "weakest_direction": vh[-1].tolist()}


# Escribe tablas nuevas sin sobrescribir archivos existentes.
def write_csv(path, columns, rows):
    with path.open("x", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(columns)
        writer.writerows(rows)


# Ejecuta escenarios, comprobaciones y análisis locales y conserva todos los resultados.
def run(output):
    output = Path(output)
    output.mkdir(parents=True, exist_ok=False)
    x, series, counts, den, beta, schedule = references()
    targets = counts/den
    masks = {"female_registered": np.ones((8, 5), bool)}
    masks["female_registered"][:, 1] = False
    masks["female_registered"][0, 4] = False
    masks["female_plus_CC2016"] = masks["female_registered"].copy()
    masks["female_plus_CC2016"][0, 4] = True
    # La relación masculina es una restricción de escenario, no ocho observaciones nuevas.
    beta_pairs = {"anchor2016": beta, "half_anchor": np.asarray(beta)*.5,
                  "double_anchor": np.asarray(beta)*2, "unit_exploratory": (1., 1.)}
    scenarios = {"central": (1., 1.), "Vf_half": (.5, 1.), "Vf_double": (2., 1.),
                 "Cf_half": (1., .5), "Cf_double": (1., 2.),
                 "both_half": (.5, .5), "both_double": (2., 2.)}
    rows, summary, sensitivity_rows, matrices, checks = [], [], [], {}, []
    for bname, betas in beta_pairs.items():
        for scenario, (vf, cf) in scenarios.items():
            candidate = x.copy()
            candidate[0] *= vf
            candidate[4] *= cf
            prediction, check = simulate(candidate, series, betas)
            checks.append(dict(beta=bname, scenario=scenario, **check))
            jac = sensitivities(candidate, series, betas)
            scaled = jac*candidate/targets[:, :, None]
            relative = jac*candidate/prediction[:, :, None]
            for year in range(8):
                for k, indicator in enumerate(INDICATORS):
                    rows.append([bname, scenario, 2016+year, indicator, prediction[year, k], prediction[year, k]*1e5,
                                 prediction[year, k]*den[year, k], (prediction[year, k]-targets[year, k])/targets[year, k]])
                    for j, name in enumerate(NAMES):
                        sensitivity_rows.append([bname, scenario, 2016+year, indicator, name, jac[year, k, j],
                                                 scaled[year, k, j], relative[year, k, j]])
            for subset, mask in masks.items():
                matrix = scaled[mask]
                diagnostic = matrix_diagnostics(matrix)
                matrices[f"{bname}/{scenario}/{subset}"] = diagnostic
                summary.append([bname, scenario, subset, len(matrix), diagnostic["rank_machine"],
                                diagnostic["condition"], *diagnostic["singular_values"]])
            # Esta matriz representa coherencia de escenarios y no se mezcla con el rango femenino.
            male_constraint = (jac[:, 1, :]*den[:, 1, None]-1.35*jac[:, 0, :]*den[:, 0, None])*candidate/counts[:, 1, None]
            matrices[f"{bname}/{scenario}/male_constraint_only"] = {"column_norms": np.linalg.norm(male_constraint, axis=0).tolist()}
    # Contrasta pasos, tolerancias y reproducción en cada pareja condicionante central.
    stability = []
    for bname, betas in beta_pairs.items():
        baseline, _ = simulate(x, series, betas)
        repeat, _ = simulate(x, series, betas)
        tighter, _ = simulate(x, series, betas, rtol=1e-11, atol=1e-14)
        js = [sensitivities(x, series, betas, step=h)*x/targets[:, :, None] for h in (.0005, .001, .002)]
        for j, name in enumerate(NAMES):
            norm = np.linalg.norm(js[1][:, :, j])
            stability.append([bname, name, np.linalg.norm(js[0][:, :, j]-js[1][:, :, j])/norm,
                              np.linalg.norm(js[2][:, :, j]-js[1][:, :, j])/norm])
        checks.append({"beta": bname, "repeat_max_abs": float(abs(baseline-repeat).max()),
                       "tight_tolerance_max_relative": float(np.max(abs(tighter-baseline)/baseline))})
    observations = []
    for year in range(8):
        for k, name in enumerate(INDICATORS):
            status = "derived_factor_1.35" if k == 1 else "reconstructed" if year == 0 and k == 4 else "registered_female"
            observations.append([2016+year, name, counts[year, k], den[year, k], targets[year, k], targets[year, k]*1e5, status])
    config = {"initial_reference": dict(zip(NAMES, x.tolist())), "betas": {k: list(map(float, v)) for k,v in beta_pairs.items()},
              "beta_provenance": "anchor: incidence 2016 / force denominator at fixed central CI, computed once; half/double and unit: exploratory, not estimates",
              "scenarios": scenarios, "scenario_status": "numerical exploratory factors, not confidence intervals",
              "parameter_years": series.years.tolist(), "parameters": {k: np.asarray(v).tolist() for k,v in series.values.items()},
              "coverage_f": schedule.coverage_f.tolist(), "rtol": 1e-9, "atol": 1e-12, "max_step": .05,
              "finite_difference_relative_steps": [.0005, .001, .002], "method": "LSODA", "demography_mode": MODE,
              "closure": "nonvaccinal at min(t,7); vaccination pinned per annual solve, including right endpoint",
              "scaling": "J_ij * local CI_j / observed normalized incidence_i; descriptive, not statistical weights",
              "versions": {"python": platform.python_version(), "numpy": np.__version__, "scipy": scipy.__version__}}
    write_csv(output/"observations.csv", ["year", "indicator", "count", "denominator", "normalized", "per100k", "status"], observations)
    write_csv(output/"predictions.csv", ["beta", "scenario", "year", "indicator", "normalized", "per100k", "equivalent_cases", "relative_discrepancy"], rows)
    write_csv(output/"sensitivities.csv", ["beta", "scenario", "year", "indicator", "CI", "absolute", "target_scaled", "elasticity"], sensitivity_rows)
    write_csv(output/"svd.csv", ["beta", "scenario", "subset", "rows", "rank_machine", "condition", *[f"s{i}" for i in range(1,7)]], summary)
    write_csv(output/"step_stability.csv", ["beta", "CI", "half_step_relative_change", "double_step_relative_change"], stability)
    for name, obj in (("configuration", config), ("diagnostics", matrices), ("numerical_checks", checks)):
        (output/f"{name}.json").write_text(json.dumps(obj, indent=2, allow_nan=False), encoding="utf-8")
    return output


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", required=True)
    run(parser.parse_args().output)
