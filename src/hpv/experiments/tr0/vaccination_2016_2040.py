"""Tr0 2016–2040: último bloque eA constante, CI centrales y vacunación por sexo.

No reproduce la calibración histórica por bloques. Mantiene sus tres últimas
tasas desde 2016 y utiliza las demás constantes centrales de referencia 2022.
"""

import argparse
import csv
from dataclasses import asdict, dataclass, replace
import hashlib
import json
from pathlib import Path

import numpy as np
from matplotlib import rc_context
from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.figure import Figure
from matplotlib.ticker import MaxNLocator, StrMethodFormatter

from hpv.data import original_dataset, recalculate
from hpv.data.schema import Metadata
from hpv.experiments.contrafactual.tr0_historical import source_hashes, write_csv
from hpv.experiments.contrafactual.tr0_historical_incidence import entry_flows
from hpv.models.tr0.diagnostics import trapezoid
from hpv.models.tr0.initial_conditions import COMPARTMENTS, Tr0InitialConditions, initial_conditions
from hpv.models.tr0.parameter_sources import EA_RUN_DIRECTORY, load_ea_source
from hpv.models.tr0.parameters import CalibratedBetaMode, Tr0Parameters, annual_vaccination_parameters
from hpv.models.tr0.simulation import simulate_ensemble
from hpv.models.tr0.vaccination import vaccination_scenario
from hpv.utils.vaccination import COVERAGES, female_coverage_and_rate, vaccination_schedule

ROOT = Path(__file__).resolve().parents[4]
OUTPUT = ROOT / "results/Tr0/proyecciones/vacunacion_historical"
YEARS = tuple(range(2016, 2041))
STEP = 0.1
MODE = "constant_population_differentiated"
POLICY = "ea_2022_2023_rates_constant_over_2016_2040"
VARIABLES = {"If": 2, "Im": 7, "Cf": 4}
EXPECTED_RATES = dict(beta_f=0.12368387736771283, beta_m=31.908541382633743,
                      prC=0.06892497055705349)
INITIAL_STATE = (.975682, 0., .024, 0., .000318, .95, 0., .05, 0.)


@dataclass(frozen=True)
class Setup:
    parameters: Tr0Parameters
    initial: Tr0InitialConditions
    schedules: dict
    protected: dict


# Pondera coberturas de ambos sexos una sola vez usando las poblaciones del mismo año.
def vaccination_nodes(general, *, policy="historical_then_fixed"):
    population = general.inputs.original_data["demography"]
    wm = np.asarray(population["P15_19_m"], float) / np.asarray(population["Nm_datos"], float)
    schedules = {}
    # Selecciona explícitamente coberturas históricas o constantes desde 2016.
    for case in range(7):
        schedule = vaccination_schedule(scenario=policy, case=case, years=YEARS)
        female = annual_vaccination_parameters(general, np.array(YEARS), schedule=schedule,
                                                vaccination_formulation="weighted_coverage")
        cm_eff, km = female_coverage_and_rate(schedule.coverage_m, wm, 1., formulation="weighted_coverage")
        rows = []
        # Registra coberturas nominales, efectivas, pesos y tasas para evitar ambigüedades.
        for i, year in enumerate(YEARS):
            rows.append(dict(year=year, coverage_f=float(schedule.coverage_f[i]),
                coverage_m=float(schedule.coverage_m[i]), weight_f=float(female["weights"][i]),
                weight_m=float(wm[i]), effective_coverage_f=float(female["effective_coverage_f"][i]),
                effective_coverage_m=float(cm_eff[i]), kF=float(female["k_f"][i]), kM=float(km[i])))
        schedules[f"E{case+1}"] = tuple(rows)
    return schedules


# Recupera exclusivamente las tres últimas tasas eA y las demás constantes centrales de 2022.
def prepare(*, vaccination_policy="historical_then_fixed"):
    source = load_ea_source()
    folders = (source.run_directory, ROOT / "results/Tr0/contrafactual/historico/run_21ad81882e8b")
    protected = {str(folder): source_hashes(folder) for folder in folders}
    rates = source.rates_at_year(2023)
    if rates != EXPECTED_RATES:
        raise ValueError("El último bloque eA difiere de los tres valores autorizados.")
    general = recalculate(original_dataset())
    year = general.at_year(2022)
    initial = Tr0InitialConditions(1., 1., *INITIAL_STATE)
    if not np.allclose(initial.state, initial_conditions(general).state, rtol=0, atol=2e-16):
        raise ValueError("Las CI centrales difieren del vector de 2016 autorizado.")
    schedules = vaccination_nodes(general, policy=vaccination_policy)
    # Contrasta las tasas históricas femeninas contra el archivo eA sin usar sus parámetros por año.
    if vaccination_policy == "historical_then_fixed":
        # Esta comprobación no aplica registros históricos al experimento de cobertura constante.
        for i in range(8):
            if schedules["E1"][i]["kF"] != source.vaccination[2016+i].kF:
                raise ValueError("La vacunación femenina histórica no coincide con la referencia.")
    metadata = {}
    # Identifica explícitamente la aplicación constante del bloque 4 durante todo el horizonte.
    for name in rates:
        metadata[name] = Metadata(name, str(source.run_directory / "block_parameters.csv"),
            "year^-1", (2022, 2023), "constant_last_ea_block",
            "Bloque 4 conservado como constante en 2016–2040 por decisión expresa; no reproduce eA histórico.",
            references=f"sha256={source.file_hashes['block_parameters.csv']}")
    # Construye el contenedor sin invocar ninguna de las dos políticas beta excluidas.
    p = Tr0Parameters(**rates, eV=float(year.pV["eV"]), gamma_f=float(year.pf["gammaf"]),
        gamma_m=float(year.pm["gammam"]), bF=float(year.pf["Af"]), bM=float(year.pm["Am"]),
        dF=float(year.pf["df"]), dM=float(year.pm["dm"]), dc=float(year.pf["d"]), sigma=.0003,
        incidence_f=float(year.pf["incidence_f"]), incidence_m=float(year.pm["incidence_m"]),
        kF=schedules["E1"][0]["kF"], kM=0., beta_mode=CalibratedBetaMode.EA,
        scenario=vaccination_scenario(0, general=general, vaccination_formulation="weighted_coverage"),
        metadata=metadata)
    return Setup(p, initial, schedules, protected)


# Integra las entradas originales por trayectoria y año, sin usar diferencias entre estados.
def annual_entries(times, states, parameters):
    times = np.asarray(times, float)
    states = np.asarray(states, float)
    if (times.ndim != 1 or len(times) < 26 or times[0] != 0 or times[-1] != 25
            or not np.isfinite(times).all() or np.any(np.diff(times) <= 0)
            or states.ndim != 3 or states.shape[1:] != (len(times), 9)):
        raise ValueError("Se requiere una malla completa de 25 años y estados compatibles.")
    boundaries = []
    # Exige cada frontera anual; ningún intervalo se omite o contabiliza dos veces.
    for year in range(26):
        matches = np.flatnonzero(np.isclose(times, year, rtol=0, atol=1e-12))
        if len(matches) != 1:
            raise ValueError("Falta una frontera anual única.")
        boundaries.append(int(matches[0]))
    flows = entry_flows(states, parameters)
    values = [trapezoid(flows[:, left:right+1], times[left:right+1], axis=1)
              for left, right in zip(boundaries[:-1], boundaries[1:])]
    return np.stack(values, axis=1)


# Comparte solo el tramo autorizado y continúa las ramas con el mismo banco browniano.
def simulate(setup, *, trajectories=16, seed=123, increments=None, common_history_years=8):
    if isinstance(trajectories, bool) or not isinstance(trajectories, int) or trajectories < 1:
        raise ValueError("Se requiere un número entero positivo de trayectorias.")
    if (isinstance(common_history_years, bool) or not isinstance(common_history_years, int)
            or not 0 <= common_history_years <= len(YEARS)):
        raise ValueError("El tramo común debe ser un número entero de años entre 0 y 25.")
    # Impide imponer una historia común cuando las políticas ya difieren en ese tramo.
    for rows in setup.schedules.values():
        if rows[:common_history_years] != setup.schedules["E1"][:common_history_years]:
            raise ValueError("Las políticas difieren dentro del tramo común solicitado.")
    per_year = round(1/STEP)
    shape = (trajectories, len(YEARS)*per_year)
    bank = (np.random.default_rng(seed).standard_normal(shape)*np.sqrt(STEP)
            if increments is None else np.array(increments, dtype=float, copy=True))
    if bank.shape != shape or not np.isfinite(bank).all():
        raise ValueError("El banco browniano no coincide con la malla y las trayectorias.")
    bank.setflags(write=False)
    bank_hash = hashlib.sha256(bank.tobytes()).hexdigest()

    # Continúa bloques anuales conservando estados, parámetros fijos y ruido sin recortes.
    def advance(current, rows, offset):
        segments = [current[:, None, :].copy()]
        # Entrega al integrador las tasas efectivas sin aplicar otra ponderación.
        for index, row in enumerate(rows, start=offset):
            p = replace(setup.parameters, kF=row["kF"], kM=row["kM"])
            segment = simulate_ensemble(p, setup.initial, current, step=STEP,
                brownian_increments=bank[:, index*per_year:(index+1)*per_year], demography_mode=MODE)
            if not np.array_equal(segment[:, 0], current):
                raise ValueError("Se interrumpió la continuidad en una frontera anual.")
            segments.append(segment[:, 1:])
            current = segment[:, -1].copy()
        return np.concatenate(segments, axis=1)

    initial = np.repeat(setup.initial.state[None, :], trajectories, axis=0)
    common = advance(initial, setup.schedules["E1"][:common_history_years], 0)
    states, incidence = {}, {}
    times = np.arange(shape[1]+1)*STEP
    checks = {}
    # Bifurca al terminar el tramo común, sin reiniciar ni promediar estados individuales.
    for scenario, rows in setup.schedules.items():
        future = advance(common[:, -1].copy(), rows[common_history_years:], common_history_years)
        x = np.concatenate((common, future[:, 1:]), axis=1)
        if not np.isfinite(x).all() or np.any(x < 0):
            raise ValueError(f"Estados no finitos o negativos en {scenario}; no se corrigen.")
        nf, nm = x[..., :5].sum(axis=2), x[..., 5:].sum(axis=2)
        residual = np.diff(nf, axis=1)-setup.parameters.sigma*x[:, :-1, 4]*bank
        checks[scenario] = dict(minimum_state=float(x.min()), all_finite=True,
            shared_history_exact=bool(np.array_equal(x[:, :common.shape[1]], common)),
            max_male_population_error=float(abs(nm-setup.initial.N0M).max()),
            max_female_population_deviation=float(abs(nf-setup.initial.N0F).max()),
            max_female_stochastic_balance_residual=float(abs(residual).max()))
        if checks[scenario]["max_male_population_error"] > 1e-11 or abs(residual).max() > 1e-12:
            raise ValueError("Los balances poblacionales no corresponden a las ecuaciones originales.")
        states[scenario] = x
        incidence[scenario] = annual_entries(times, x, setup.parameters)
        if not np.isfinite(incidence[scenario]).all() or np.any(incidence[scenario] < 0):
            raise ValueError("Las entradas anuales deben ser finitas y no negativas.")
    if hashlib.sha256(bank.tobytes()).hexdigest() != bank_hash:
        raise ValueError("El integrador modificó los incrementos brownianos.")
    return dict(times=times, states=states, incidence=incidence, bank=bank,
                bank_sha256=bank_hash, checks=checks, seed=seed, trajectories=trajectories)


# Resume medias y dispersión descriptiva preservando las unidades normalizadas y por 100,000.
def statistics(values):
    return dict(mean_normalized=float(values.mean()), min_normalized=float(values.min()),
                max_normalized=float(values.max()), mean_per100000=float((values*1e5).mean()),
                min_per100000=float((values*1e5).min()), max_per100000=float((values*1e5).max()))


# Dibuja seis paneles por escenario, con E1 como referencia prospectiva cuando corresponde.
def write_figure(destination, scenario, result, *, coverage_start=2024):
    titles = ("Female HPV infection", "Male HPV infection", "CC")
    case = int(scenario[1:])-1
    cf, cm = COVERAGES[case]
    own_label = f"{scenario}: female coverage {cf:.0%}, male coverage {cm:.0%} from {coverage_start}"
    branches = [(scenario, own_label, "#0072B2", "-")]
    if scenario == "E1":
        branches = [("E1", f"E1: no vaccination from {coverage_start}", "#D62728", "--")]
    else:
        branches.append(("E1", f"E1: no vaccination from {coverage_start}", "#D62728", "--"))
    with rc_context({"font.family": "DejaVu Sans", "pdf.fonttype": 42}):
        figure = Figure(figsize=(15, 9), facecolor="white")
        FigureCanvasAgg(figure)
        axes = figure.subplots(2, 3)
        figure.subplots_adjust(left=.10, right=.985, bottom=.14, top=.94, wspace=.37, hspace=.46)
        # Diferencia ocupación instantánea de nuevas entradas durante cada año.
        for row, row_name in enumerate(("Prevalence", "Incidence")):
            figure.text(.015, .765 if row == 0 else .315, row_name, rotation=90,
                        ha="center", va="center", fontsize=13, fontweight="bold")
            # Conserva la escala por sexo y los títulos A–F en el orden If, Im y Cf.
            for column, ((name, index), title) in enumerate(zip(VARIABLES.items(), titles)):
                axis = axes[row, column]
                # Compara cada rama con la misma realización de E1, sin bandas de confianza inferenciales.
                for key, label, color, style in branches:
                    values = (result["states"][key][..., index] if row == 0
                              else result["incidence"][key][..., column])*1e5
                    years = 2016+result["times"] if row == 0 else np.array(YEARS)
                    axis.fill_between(years, values.min(axis=0), values.max(axis=0),
                                      color=color, alpha=.18, linewidth=0)
                    axis.plot(years, values.mean(axis=0), color=color, linestyle=style, linewidth=2,
                              marker=None if row == 0 else "o", markersize=3, label=label)
                population = "men" if name == "Im" else "women"
                entry = "CC entries" if name == "Cf" else "HPV infections"
                axis.set_title(f"{'ABCDEF'[row*3+column]}) {title}", fontsize=12)
                axis.set_xlabel("Year")
                axis.set_ylabel(f"{population.capitalize()} per 100,000" if row == 0
                                else f"New {entry} per 100,000 {population} per year",
                                fontsize=10 if row == 0 else 9)
                axis.set_xlim((2016, 2041) if row == 0 else (2015.5, 2040.5))
                axis.set_xticks((2016, 2020, 2024, 2028, 2032, 2036, 2040))
                axis.tick_params(labelsize=9)
                if coverage_start > 2016:
                    axis.axvline(coverage_start, color="#94A3B8", linestyle=":", linewidth=1)
                axis.yaxis.set_major_locator(MaxNLocator(nbins=5))
                axis.yaxis.set_major_formatter(StrMethodFormatter("{x:,.0f}"))
                axis.grid(axis="y", color="#E2E8F0", linewidth=.7)
                axis.spines["top"].set_visible(False)
                axis.spines["right"].set_visible(False)
        figure.legend(*axes[0, 0].get_legend_handles_labels(), loc="center",
                      bbox_to_anchor=(.54, .035), ncol=len(branches), frameon=False, fontsize=10)
        name = f"{scenario}_Tr0_prevalence_incidence_2016_2040"
        paths = destination / f"{name}.png", destination / f"{name}.pdf"
        figure.savefig(paths[0], dpi=300)
        figure.savefig(paths[1], metadata={"CreationDate": None, "ModDate": None})
    return paths


# Escribe metadatos nuevos sin sobrescribir archivos existentes.
def write_json(path, value):
    with path.open("x", encoding="utf-8") as stream:
        json.dump(value, stream, indent=2, ensure_ascii=False)
        stream.write("\n")


# Exporta cada escenario dentro de E1–E7 y conserva una única configuración y banco común.
def execute(destination=OUTPUT, *, trajectories=16, seed=123):
    destination = Path(destination).resolve()
    if destination.exists():
        raise FileExistsError(f"La carpeta ya existe; no se sobrescriben resultados: {destination}")
    setup = prepare()
    result = simulate(setup, trajectories=trajectories, seed=seed)
    repeated = simulate(setup, trajectories=trajectories, seed=seed)
    reproducible = all(np.array_equal(result["states"][key], repeated["states"][key])
                       and np.array_equal(result["incidence"][key], repeated["incidence"][key])
                       for key in setup.schedules)
    if not reproducible or not np.array_equal(result["bank"], repeated["bank"]):
        raise ValueError("La semilla no reproduce exactamente las trayectorias e incidencias.")
    del repeated
    fixed = {name: float(getattr(setup.parameters, name)) for name in
             ("beta_f", "beta_m", "prC", "gamma_f", "gamma_m", "bF", "bM", "dF", "dM", "dc", "eV", "sigma")}
    config = dict(model="Tr0", parameter_policy=POLICY,
        methodology_note="Las tres tasas del último bloque eA (2022–2023) se mantienen constantes en TODO 2016–2040. "
                         "No es una reproducción de la calibración histórica por bloques.",
        source=str(EA_RUN_DIRECTORY), source_block=4, other_parameters_reference_year=2022,
        initial_reference_year=2016, initial_conditions=asdict(setup.initial), fixed_parameters=fixed,
        demography_mode=MODE, start="2016-01-01", end_exclusive="2041-01-01", years=YEARS,
        step_years=STEP, integrator="Euler-Maruyama; original Tr0 drift and sigma*Cf*dW",
        trajectories=trajectories, seed=seed, generator="NumPy PCG64; new shared bank",
        bank_sha256=result["bank_sha256"], vaccination_formulation="weighted_coverage, both sexes",
        vaccination_formula="k_s(y)=-log(1-c_s(y)*P15_19_s(y)/P15_49_s(y)); T=1 year; no second weight",
        coverage_interpretation="Nominal coverage applies to the sex-specific 15–19 cohort proxy, not the entire population.",
        historical_vaccination="2016–2023 historical female coverage; male coverage zero",
        prospective_coverages={f"E{i+1}": list(pair) for i, pair in enumerate(COVERAGES)},
        divergence_start="2024-01-01; identical states at this boundary; common subsequent increments",
        units="States and annual entries normalized by fixed sex-specific reference populations; presentation x100000.",
        quadrature="Composite trapezoid on original step 0.1 years; each path before averaging; annual boundaries unique",
        cc_interpretation="Entries prC*If, not observed clinical diagnoses or Brownian fluctuations",
        bands="Pointwise min-max of 16 paths (or selected trajectory count); descriptive, not confidence intervals",
        protected_original_hashes=setup.protected)
    return export_results(destination, setup, result, config)


# Reutiliza las exportaciones sin cambiar la configuración ni los resultados del experimento previo.
def export_results(destination, setup, result, config, *, coverage_start=2024):
    destination = Path(destination).resolve()
    destination.mkdir(parents=True, exist_ok=False)
    fixed = config["fixed_parameters"]
    seed, trajectories = result["seed"], result["trajectories"]
    write_json(destination / "configuration.json", config)
    write_json(destination / "initial_conditions.json", asdict(setup.initial))
    write_csv(destination / "parameters.csv", [dict(parameter=name, value=value,
        unit="1" if name == "eV" else "year^-0.5" if name == "sigma" else "year^-1",
        source="eA block 4 constant 2016–2040" if name in EXPECTED_RATES else "central reference 2022")
        for name, value in fixed.items()])
    with (destination / "brownian_increments.npz").open("xb") as stream:
        np.savez_compressed(stream, increments=result["bank"], step=STEP, seed=seed)
    summary = []
    # Guarda datos y figuras exclusivamente en la subcarpeta del escenario correspondiente.
    for scenario, rows in setup.schedules.items():
        folder = destination / scenario
        folder.mkdir()
        write_csv(folder / f"{scenario}_vaccination.csv", list(rows))
        with (folder / f"{scenario}_trajectories.npz").open("xb") as stream:
            np.savez_compressed(stream, times=result["times"], states=result["states"][scenario],
                annual_incidence=result["incidence"][scenario], years=np.array(YEARS), compartments=np.array(COMPARTMENTS))
        prevalence, incidence = [], []
        # Conserva cantidades normalizadas y por 100,000 para las tres variables por sexo.
        for column, (name, index) in enumerate(VARIABLES.items()):
            reference = "men" if name == "Im" else "women"
            # Exporta los nodos temporales completos; el último solo cierra 2040.
            for i, time in enumerate(result["times"]):
                prevalence.append(dict(calendar_year=float(2016+time), variable=name,
                    reference_population=reference, **statistics(result["states"][scenario][:, i, index])))
            # Exporta entradas durante cada año calendario, sin tratar estados como casos nuevos.
            for i, year in enumerate(YEARS):
                incidence.append(dict(year=year, variable=name, reference_population=reference,
                    **statistics(result["incidence"][scenario][:, i, column])))
            summary.append(dict(scenario=scenario, variable=name, reference_population=reference,
                prevalence_end_2040_per100000=float((result["states"][scenario][:, -1, index]*1e5).mean()),
                incidence_during_2040_per100000=float((result["incidence"][scenario][:, -1, column]*1e5).mean())))
        write_csv(folder / f"{scenario}_prevalence.csv", prevalence)
        write_csv(folder / f"{scenario}_annual_incidence.csv", incidence)
        write_figure(folder, scenario, result, coverage_start=coverage_start)
    write_csv(destination / "scenario_summary.csv", summary)
    # Comprueba las huellas de eA y del contrafactual después de terminar las exportaciones.
    for folder, expected in setup.protected.items():
        if source_hashes(Path(folder)) != expected:
            raise ValueError(f"Se alteraron resultados históricos: {folder}")
    write_json(destination / "verification.json", dict(reproducible_exactly=True,
        originals_unchanged=True, fixed_parameter_policy=POLICY,
        bank_sha256=result["bank_sha256"], scenario_checks=result["checks"]))
    return destination, summary


# Expone una ejecución reproducible en carpeta nueva con el protocolo científico autorizado.
def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=OUTPUT)
    parser.add_argument("--trajectories", type=int, default=16)
    parser.add_argument("--seed", type=int, default=123)
    args = parser.parse_args(argv)
    destination, summary = execute(args.output, trajectories=args.trajectories, seed=args.seed)
    print(destination)
    # Informa el cierre de 2040 sin interpretar los indicadores como casos observados.
    for row in summary:
        print(row)


# Ejecuta únicamente el experimento nuevo cuando se invoca expresamente este módulo.
if __name__ == "__main__":
    main()
