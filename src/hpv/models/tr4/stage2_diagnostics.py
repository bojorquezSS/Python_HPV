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



# BEGIN HISTORICAL ORCHESTRATION COMPATIBILITY
from hpv.calibrations.tr4.shared._compat import bind_legacy as _bind_historical_legacy
_bind_historical_legacy(__name__, {'run': ('hpv.experiments.tr4.historical.stage2_diagnostics', 'run')})
# END HISTORICAL ORCHESTRATION COMPATIBILITY

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", required=True)
    run(parser.parse_args().output)
