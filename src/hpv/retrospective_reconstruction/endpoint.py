"""Reconstruye estados iniciales de F1/G sin volver a ajustar SICAM."""
from dataclasses import asdict
from datetime import datetime, timedelta, timezone
from pathlib import Path
import argparse
import csv
import json

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy.linalg import expm
from scipy.optimize import least_squares

from hpv.models.tr4.parameters import Tr4Parameters
from hpv.utils.integration import integrate_ode
from .configuration import COMPARTMENTS, Configuration
from .dynamics import reduced_derivatives
from .horizons import CANDIDATE_HORIZONS

ROOT = Path(__file__).resolve().parents[3]
MODE = "constant_population_differentiated"
REFERENCE = "run_20261113_181039"
INFECTED = np.array([1, 2, 3, 4, 6])
FULL_NAMES = ("Sf", "Vf", "If", "L", "H", "Cf", "Sm", "Im")
LABELS = ("Susceptibles mujeres", "HPV mujeres", "LSIL", "HSIL", "CC", "Susceptibles hombres", "HPV hombres")


# Lee las referencias exactas y comprueba si cambió alguna selección posterior.
def load_reference(scenario):
    folder = ROOT / "results/Tr4/calibracion" / scenario
    path = folder / REFERENCE / "configuracion.json"
    config = json.loads(path.read_text(encoding="utf-8"))
    checked = []
    for run in sorted(folder.glob("run_*")):
        if run.name < REFERENCE:
            continue
        other = run / "configuracion.json"
        if not other.exists():
            checked.append(dict(run=run.name, configuration_available=False,
                                figures_only=all(p.parent.name == "figuras" for p in run.rglob("*") if p.is_file())))
            continue
        saved = json.loads(other.read_text(encoding="utf-8"))
        same = all(saved.get(k) == config.get(k) for k in
                   ("parameters", "initial_state", "conditioning", "demography_mode", "vaccination_formulation", "provider_segments"))
        checked.append(dict(run=run.name, configuration_available=True, same_scientific_inputs=same,
                            vaccination_formulation=saved.get("vaccination_formulation")))
        if not same:
            raise ValueError(f"Revisar selección posterior diferente: {other}")
    if config["vaccination_formulation"] != "weighted_coverage" or config["demography_mode"] != MODE:
        raise ValueError("La referencia no corresponde a F1/G weighted_coverage normalizado")
    target = np.array([config["initial_state"][name] for name in COMPARTMENTS])
    assert config["initial_state"]["Vf"] == 0
    np.testing.assert_allclose([target[:5].sum(), target[5:].sum()], 1, atol=2e-15, rtol=0)
    # Conserva la política retrospectiva constante de 2016, ahora con tasas seleccionadas.
    df, dm, death = config["provider_segments"][0]["demographic"][0]
    fixed, rates = config["conditioning"], config["parameters"]
    parameters = Tr4Parameters(A_f=df, A_m=dm, J_df=df, J_dm=dm, J_d=death,
        gamma_f=fixed["gamma_f"], gamma_m=fixed["gamma_m"], r_I=fixed["r_I"],
        r_L=fixed["r_L"], eV=fixed["eV"], beta_f=rates["beta_f1"], beta_m=rates["beta_m1"],
        PL=rates["PL1"], PH=rates["PH1"], PrC=rates["PrC1"], k_f=0.)
    return target, parameters, path, checked


# Reparte un presupuesto inicial pequeño sin recortar estados ni alterar balances.
def initial_state(coordinates, budget):
    remaining = budget
    female = []
    for fraction in coordinates[:4]:
        female.append(remaining * fraction)
        remaining *= 1 - fraction
    im = budget * coordinates[4]
    return np.array([1 - sum(female), *female, 1 - im, im])


# Reutiliza el integrador y las derivadas reducidas existentes, siempre hacia adelante.
def simulate(initial, parameters, horizon, *, dense=False, strict=False):
    times = np.linspace(2016 - horizon, 2016, horizon * 20 + 1) if dense else np.array([2016 - horizon, 2016.])
    def rhs(t, state):
        return reduced_derivatives(state, parameters, demography_mode=MODE)
    states = integrate_ode(rhs, initial, times, method="lsoda",
                           rtol=2e-12 if strict else 1e-10, atol=2e-15 if strict else 1e-13)
    if np.min(states) < 0 or not np.all(np.isfinite(states)):
        raise ValueError("Trayectoria negativa o no finita; no se recorta")
    return times, states


# Acota cada estado mediante un sistema lineal cooperativo que domina al modelo.
def reachability_bounds(parameters, target, horizon, budget):
    p = parameters
    matrix = np.array([
        [-(p.PL + p.gamma_f + p.J_df), p.r_I, 0, 0, p.beta_f],
        [p.PL, -(p.r_I + p.PH + p.J_df), p.r_L, 0, 0],
        [0, p.PH, -(p.r_L + p.PrC + p.J_df), 0, 0],
        [0, 0, p.PrC, -p.J_d, 0],
        [p.beta_m, p.beta_m, p.beta_m, 0, -(p.gamma_m + p.J_dm)]])
    transition = expm(matrix * horizon)
    upper = budget * (transition[:, :4].max(axis=1) + transition[:, 4])
    # L' <= PL+r_L en poblaciones unitarias impide crear LSIL instantáneamente.
    delta = min(horizon, target[2] / (2 * (p.PL + p.r_L)))
    loss = p.PL + p.gamma_f + p.J_df
    if_lower = p.r_I * target[2] / 2 * (-np.expm1(-loss * delta)) / loss
    return upper, if_lower


# Ajusta únicamente cinco coordenadas de estados; las tasas epidemiológicas quedan fijas.
def fit(target, parameters, horizon, budget):
    scale = np.maximum(target, Configuration().initial[1])
    starts = ([.98, .2, .2, .2, .98], [.2, .2, .2, .2, .2],
              [.1, .9, .5, .5, .5], [.1, .1, .9, .8, .9])
    records = []
    def objective(x):
        _, states = simulate(initial_state(x, budget), parameters, horizon)
        return (states[-1] - target) / scale
    for start in starts:
        result = least_squares(objective, start, bounds=(np.zeros(5), np.ones(5)),
                               diff_step=1e-4, ftol=1e-10, xtol=1e-10, gtol=1e-10, max_nfev=180)
        records.append(result)
    best = min(records, key=lambda r: np.dot(r.fun, r.fun))
    initial = initial_state(best.x, budget)
    years, states = simulate(initial, parameters, horizon, dense=True)
    _, refined = simulate(initial, parameters, horizon, dense=True, strict=True)
    upper, if_lower = reachability_bounds(parameters, target, horizon, budget)
    error = states[-1] - target
    derivatives = np.array([reduced_derivatives(x, parameters, demography_mode=MODE) for x in states])
    tolerance = 1e-7 + .01 * np.abs(target)
    # Las tolerancias son criterios numéricos explícitos, no validación epidemiológica.
    summary = dict(horizon=horizon, start_year=2016-horizon, initial_budget=budget,
        objective=float(np.dot(best.fun, best.fun)), optimizer_success=bool(best.success),
        max_absolute_error=float(abs(error).max()), endpoint_within_tolerance=bool(np.all(abs(error) <= tolerance)),
        minimum_state=float(states.min()), max_population_error=float(max(abs(states[:, :5].sum(axis=1)-1).max(), abs(states[:, 5:].sum(axis=1)-1).max())),
        refinement_max_difference=float(abs(refined-states).max()),
        female_initial_burden=float(1-initial[0]), male_initial_burden=float(initial[6]),
        positive_initial_infection=bool(initial[1] > 0 and initial[6] > 0),
        upper_bound_excludes_target=bool(np.any(target[INFECTED] > upper + 1e-12)),
        female_HPV_lower_bound_excludes_target=bool(target[1] < if_lower),
        female_HPV_required_minimum=if_lower)
    for j, name in enumerate(COMPARTMENTS):
        summary[name + "_initial"] = float(initial[j])
        summary[name + "_final"] = float(states[-1, j])
        summary[name + "_error"] = float(error[j])
        summary[name + "_net_change"] = float(states[-1, j] - initial[j])
        summary[name + "_positive_derivative_samples"] = int(np.sum(derivatives[:, j] > 1e-12))
        summary[name + "_negative_derivative_samples"] = int(np.sum(derivatives[:, j] < -1e-12))
    summary["expected_trajectory"] = bool(np.all(derivatives[:, [0, 5]] <= 1e-12) and np.all(derivatives[:, INFECTED] >= -1e-12))
    summary["feasible"] = bool(summary["endpoint_within_tolerance"] and summary["positive_initial_infection"] and summary["max_population_error"] < 1e-10 and not summary["upper_bound_excludes_target"] and not summary["female_HPV_lower_bound_excludes_target"])
    return dict(summary=summary, years=years, states=states, derivatives=derivatives, upper=upper,
                starts=[dict(start=list(start), objective=float(np.dot(r.fun,r.fun)), success=bool(r.success), nfev=r.nfev) for start,r in zip(starts,records)])


# Guarda CSV con precisión suficiente para recuperar los flotantes originales.
def write_csv(path, rows):
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


# Compara horizontes con círculos iniciales, cruces objetivo y una línea en 2016.
def figures(results, target, scenario, folder):
    colors = plt.cm.viridis(np.linspace(.08, .88, len(results)))
    fig, axes = plt.subplots(4, 2, figsize=(13, 15))
    for j, ax in enumerate(axes.flat):
        if j == 7:
            ax.axis("off")
            ax.text(0, .9, "○ Inicio retrospectivo\n× Objetivo 2016\nLínea vertical: 2016\nVacunación nula\nTasas constantes de referencia 2016\nPresupuesto inicial: 0.1% por sexo", va="top", linespacing=1.7)
            continue
        for color, result in zip(colors, results):
            ax.plot(result["years"], result["states"][:, j], color=color, label=f"{result['summary']['horizon']} años")
            ax.scatter(result["years"][0], result["states"][0,j], color=color, s=25, zorder=4)
        ax.scatter(2016, target[j], color="black", marker="x", s=65, linewidths=2, zorder=6, label="Objetivo 2016")
        ax.axvline(2016, color="black", linestyle=":", alpha=.6)
        ax.set_title(f"{LABELS[j]} ({COMPARTMENTS[j]})")
        if j in INFECTED:
            ax.set_yscale("symlog", linthresh=1e-7)
        else:
            ax.ticklabel_format(axis="y", useOffset=False)
        ax.set_xlabel("Año"); ax.set_ylabel("Fracción poblacional")
        ax.set_xlim(1985, 2017); ax.grid(alpha=.25)
        ax.legend(fontsize=8, ncol=2)
    fig.suptitle(f"Tr4 · {scenario} · reconstrucción hacia 2016", fontsize=16)
    fig.tight_layout(rect=(0,0,1,.98)); fig.savefig(folder / "comparacion_horizontes.png", dpi=170); plt.close(fig)
    # Cada horizonte muestra todas las variables pequeñas sin ocultar el objetivo de F1.
    for result in results:
        fig, axes = plt.subplots(2, 2, figsize=(12,8))
        for ax, indices in zip(axes.flat, ([0,5], [1,6], [2,3], [4])):
            for j in indices:
                line, = ax.plot(result["years"], result["states"][:,j], label=LABELS[j])
                ax.scatter(result["years"][0],result["states"][0,j],color=line.get_color(),marker="o")
                ax.scatter(2016,target[j],color=line.get_color(),marker="x",s=60)
            if indices != [0,5]:
                ax.set_yscale("symlog",linthresh=1e-7)
            else:
                ax.ticklabel_format(axis="y",useOffset=False)
            ax.axvline(2016,color="black",linestyle=":")
            ax.set_xlabel("Año"); ax.set_ylabel("Fracción poblacional"); ax.grid(alpha=.25); ax.legend()
        fig.suptitle(f"Tr4 · {scenario} · {result['summary']['horizon']} años · ○ inicio / × objetivo 2016")
        fig.tight_layout(); fig.savefig(folder / f"horizonte_{result['summary']['horizon']:02d}.png",dpi=170); plt.close(fig)


# Ejecuta la adaptación dentro de la estructura retrospectiva existente; no crea informes.
def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--budgets", nargs="+", type=float, default=[.001, .0001, .01])
    args = parser.parse_args()
    if .001 not in args.budgets or any(not 0 < b < 1 for b in args.budgets):
        parser.error("Incluir el presupuesto principal .001; todos deben estar entre cero y uno")
    stamp = datetime.now(timezone(timedelta(hours=-7))).strftime("run_%Y%m%d_%H%M%S")
    for scenario in ("F1", "G"):
        target, parameters, source, checked = load_reference(scenario)
        folder = ROOT / "results/Tr4/retrospectivo" / scenario / stamp
        folder.mkdir(parents=True, exist_ok=False)
        (folder / "figuras").mkdir()
        metadata = dict(model="Tr4", scenario=scenario, source=str(source.relative_to(ROOT)),
            references_checked=checked, target_2016=dict(zip(COMPARTMENTS,map(float,target))),
            parameters=asdict(parameters), historical_policy="constant_2016_selected_rates",
            demography_mode=MODE, vaccination=dict(k_f=0,k_m=0,Vf=0, male_vaccination_state_in_Tr4=False),
            horizons=list(CANDIDATE_HORIZONS), budgets=args.budgets, main_budget=.001,
            budget_origin="Semilla previa: 0.1% por sexo; se permite repartir la carga femenina entre If/L/H/Cf; sensibilidad 0.01% y 1%",
            fitted="Solo estados históricos; sin ajuste de betas, progresiones ni SICAM",
            objective="sum(((state_2016-target)/max(target,.001))**2), siete compartimentos",
            endpoint_tolerance="1e-7 + .01*abs(target), criterio numérico condicionado",
            bounds_method="z'=A*z domina el subsistema infectado porque Sf/Nf y Sm/Nm <=1; exp(A*n); máximo sobre simplex femenino y semilla masculina",
            lower_bound_method="If(T)>=r_I*L(T)/2*(1-exp(-loss*delta))/loss; delta=min(n,L(T)/(2*(PL+r_L))); usa L'<=PL+r_L y estados normalizados",
            method="LSODA",rtol=1e-10,atol=1e-13,refinement_rtol=2e-12,refinement_atol=2e-15,
            note="No hay extrapolación temporal, renormalización posterior, integración hacia atrás ni monotonicidad impuesta")
        (folder/"configuracion.json").write_text(json.dumps(metadata,indent=2,ensure_ascii=False),encoding="utf-8")
        results, errors, trajectories, initial_rows, bounds, starts = [], [], [], [], [], []
        for budget in args.budgets:
            for horizon in CANDIDATE_HORIZONS:
                result = fit(target, parameters, horizon, budget)
                summary = result["summary"]
                results.append(result)
                for j,name in enumerate(COMPARTMENTS):
                    errors.append(dict(horizon=horizon, initial_budget=budget, compartment=name,
                        target_2016=float(target[j]),simulated_2016=float(result["states"][-1,j]),
                        signed_error=summary[name+"_error"],absolute_error=abs(summary[name+"_error"]),
                        relative_error=summary[name+"_error"]/target[j] if target[j] else ""))
                initial_rows.append(dict(horizon=horizon,start_year=2016-horizon,initial_budget=budget,
                    **dict(zip(COMPARTMENTS,map(float,result["states"][0]))),Vf=0.,Nf=float(sum(result["states"][0,:5])),Nm=float(sum(result["states"][0,5:]))))
                for year,state,derivative in zip(result["years"],result["states"],result["derivatives"]):
                    trajectories.append(dict(horizon=horizon,initial_budget=budget,year=float(year),
                        **dict(zip(COMPARTMENTS,map(float,state))),Vf=0.,Nf=float(sum(state[:5])),Nm=float(sum(state[5:])),
                        **dict(zip((name+"_derivative" for name in COMPARTMENTS),map(float,derivative)))))
                for j,upper in zip(INFECTED,result["upper"]):
                    bounds.append(dict(horizon=horizon,initial_budget=budget,compartment=COMPARTMENTS[j],
                        target=float(target[j]),upper_bound=float(upper),target_above_upper_bound=bool(target[j]>upper+1e-12),
                        required_female_budget_if_male_budget_equal=float(target[j]*budget/upper) if upper else ""))
                starts.extend(dict(horizon=horizon,initial_budget=budget,**record) for record in result["starts"])
                print(json.dumps(dict(scenario=scenario,horizon=horizon,budget=budget,J=summary["objective"],
                    feasible=summary["feasible"],upper_excludes=summary["upper_bound_excludes_target"],
                    If_lower_excludes=summary["female_HPV_lower_bound_excludes_target"])),flush=True)
        write_csv(folder/"objetivos_2016.csv",[dict(compartment=name,value=metadata["target_2016"].get(name,0.)) for name in FULL_NAMES])
        write_csv(folder/"condiciones_iniciales.csv",initial_rows)
        write_csv(folder/"errores_2016.csv",errors)
        write_csv(folder/"trayectorias.csv",trajectories)
        write_csv(folder/"comparacion_horizontes.csv",[r["summary"] for r in results])
        write_csv(folder/"cotas_alcanzabilidad.csv",bounds)
        write_csv(folder/"inicios_optimizacion.csv",starts)
        figures([r for r in results if r["summary"]["initial_budget"]==.001],target,scenario,folder/"figuras")
        print("RESULTADOS: " + str(folder),flush=True)


if __name__ == "__main__":
    main()
