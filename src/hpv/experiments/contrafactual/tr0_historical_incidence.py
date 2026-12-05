"""Prevalencia e incidencia de Tr0 a partir del contrafactual histórico archivado.

Solo posprocesa estados existentes: trapecios por trayectoria y año, sin integrar
de nuevo las ecuaciones ni atribuir el ruido de CC a entradas incidentes.
"""

import argparse
import csv
from dataclasses import dataclass
import hashlib
import json
from pathlib import Path
from types import SimpleNamespace

import numpy as np
from matplotlib import rc_context
from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.figure import Figure
from matplotlib.ticker import MaxNLocator, StrMethodFormatter

from hpv.calibrations.Tr0.annual_incidence import annual_incidence, infection_and_cancer_flows
from hpv.models.tr0.diagnostics import trapezoid
from hpv.models.tr0.initial_conditions import COMPARTMENTS
from .tr0_historical import ROOT, VARIABLES, YEARS, source_hashes, write_csv

RUN_DIRECTORY = ROOT / "results/Tr0/contrafactual/historico/run_21ad81882e8b"
FIGURE_NAME = "Tr0_prevalence_incidence_historical_vs_no_vaccination_2016_2023"
CSV_NAME = "annual_incidence_2016_2023.csv"
SCENARIOS = (("historical", "Historical vaccination", "#0072B2", "-"),
             ("no_vaccination", "No vaccination", "#D62728", "--"))
ENTRY_NAMES = ("female_HPV", "male_HPV", "CC")


@dataclass(frozen=True)
class SavedRun:
    directory: Path
    times: np.ndarray
    states: dict
    parameters: tuple
    annual_rows: tuple
    hashes: dict


# Lee un CSV archivado sin alterar su contenido ni reducir la precisión decimal.
def _read_rows(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return tuple(csv.DictReader(stream))


# Verifica los archivos de entrada originales, incluso las figuras de tres paneles.
def assert_originals_unchanged(saved):
    # Contrasta únicamente los archivos previos; los productos nuevos tienen otra carpeta.
    for relative, expected in saved.hashes.items():
        actual = hashlib.sha256((saved.directory / relative).read_bytes()).hexdigest()
        if actual != expected:
            raise ValueError(f"Se modificó un archivo original: {relative}.")


# Recupera exclusivamente estados, parámetros y calendarios de la ejecución seleccionada.
def load_saved_run(directory=RUN_DIRECTORY):
    directory = Path(directory).resolve()
    hashes = source_hashes(directory)
    config = json.loads((directory / "configuration.json").read_text(encoding="utf-8"))
    if (config["model"] != "Tr0" or config["years"] != list(YEARS)
            or Path(config["source"]).name != "run_20261113_163241"
            or config["source_methodology"] != "Tr0_four_temporal_blocks_12_coordinates_v1"
            or config["vaccination_formulation"] != "weighted_coverage"
            or config["step"] != 0.01
            or config["initial_conditions"]["N0F"] != 1.0
            or config["initial_conditions"]["N0M"] != 1.0):
        raise ValueError("La configuración no corresponde al contrafactual eA seleccionado.")
    annual_rows = _read_rows(directory / "annual_parameters.csv")
    vaccination = _read_rows(directory / "vaccination_verification.csv")
    if (tuple(int(row["year"]) for row in annual_rows) != YEARS
            or tuple(int(row["year"]) for row in vaccination) != YEARS
            or tuple(int(row["block"]) for row in annual_rows) != (1, 1, 1, 2, 3, 3, 4, 4)):
        raise ValueError("Faltan años o los cuatro bloques no coinciden con eA.")
    parameters, blocks = [], {}
    # Recupera las tasas archivadas sin aplicar nuevamente weighted_coverage.
    for row, vaccination_row in zip(annual_rows, vaccination):
        rates = tuple(float(row[name]) for name in ("beta_f", "beta_m", "prC"))
        block = int(row["block"])
        if (not np.isfinite(rates).all() or min(rates) < 0
                or blocks.setdefault(block, rates) != rates):
            raise ValueError("Las tasas no son constantes dentro de su bloque eA.")
        fixed_names = ("gamma_f", "gamma_m", "dF", "dM", "dc", "eV", "sigma")
        if any(float(row[name]) != config["fixed_parameters"][name] for name in fixed_names):
            raise ValueError("Las constantes anuales difieren de la configuración archivada.")
        if (float(row["historical_kF"]) != float(vaccination_row["kF"])
                or float(row["historical_kM"]) != float(vaccination_row["kM"])
                or float(row["no_vaccination_kF"]) != 0
                or float(row["no_vaccination_kM"]) != 0):
            raise ValueError("El calendario de vacunación no coincide con el archivado.")
        parameters.append(SimpleNamespace(**{name: float(row[name]) for name in
                          ("beta_f", "beta_m", "prC", *fixed_names)}))
    with np.load(directory / "paired_trajectories.npz", allow_pickle=False) as archive:
        times = archive["times"]
        states = {key: archive[key] for key, *_ in SCENARIOS}
        noise = archive["brownian_increments"]
        if (tuple(archive["compartments"]) != tuple(COMPARTMENTS)
                or not np.array_equal(archive["seeds"], config["seeds"])
                or hashlib.sha256(noise.tobytes()).hexdigest() != config["brownian_sha256"]
                or noise.shape != (len(config["seeds"]), 800)):
            raise ValueError("Los compartimentos, semillas o ruido difieren del archivo original.")
    if not np.array_equal(times, np.arange(801) * config["step"]):
        raise ValueError("La malla no conserva los 800 pasos originales de 0.01 años.")
    # Conserva los arreglos recuperados como entradas de solo lectura.
    for values in (times, *states.values()):
        values.setflags(write=False)
    if any(x.shape != (len(config["seeds"]), 801, 9) or not np.isfinite(x).all()
           or np.any(x < 0) for x in states.values()):
        raise ValueError("Las trayectorias tienen dimensiones o estados no admisibles.")
    saved = SavedRun(directory, times, states, tuple(parameters), annual_rows, hashes)
    verify_prevalence(saved)
    assert_originals_unchanged(saved)
    return saved


# Contrasta exactamente medias y bandas con el CSV validado de los tres paneles.
def verify_prevalence(saved):
    rows = _read_rows(saved.directory / "trajectory_comparison.csv")
    if len(rows) != len(saved.times) * len(VARIABLES):
        raise ValueError("La tabla de prevalencias no cubre toda la malla original.")
    # Respeta el orden tiempo-variable empleado al exportar el contrafactual original.
    for row_index, row in enumerate(rows):
        time_index, variable_index = divmod(row_index, len(VARIABLES))
        name = tuple(VARIABLES)[variable_index]
        if (row["variable"] != name or float(row["elapsed_year"]) != saved.times[time_index]
                or float(row["calendar_year"]) != 2016 + saved.times[time_index]):
            raise ValueError("La tabla de prevalencias tiene tiempos o variables distintos.")
        # Comprueba cada escenario sin renormalizar por la población instantánea.
        for key, *_ in SCENARIOS:
            values = saved.states[key][:, time_index, VARIABLES[name]] * 1e5
            expected = (float(values.mean()), float(values.min()), float(values.max()))
            actual = tuple(float(row[f"{key}_{stat}"]) for stat in ("mean", "min", "max"))
            if actual != expected:
                raise ValueError("Las prevalencias no reproducen exactamente los resultados validados.")


# Añade el flujo masculino y reutiliza las entradas femeninas y de CC existentes.
def entry_flows(states, parameters):
    x = np.asarray(states, dtype=float)
    if x.ndim == 0 or x.shape[-1] != 9 or not np.isfinite(x).all() or np.any(x < 0):
        raise ValueError("Se requieren nueve estados finitos no negativos.")
    female_cc = infection_and_cancer_flows(x, parameters)
    nf = x[..., :5].sum(axis=-1)
    if np.any(nf <= 0) or not 0 <= parameters.eV <= 1:
        raise ValueError("La población femenina o la eficacia vacunal no son admisibles.")
    male = parameters.beta_m * (x[..., 2] / nf) * (x[..., 5] + (1-parameters.eV)*x[..., 6])
    flows = np.stack((female_cc[..., 0], male, female_cc[..., 1]), axis=-1)
    if not np.isfinite(flows).all() or np.any(flows < 0):
        raise ValueError("Los flujos deben ser finitos y no negativos.")
    return flows


# Integra por trayectoria antes de promediar, conservando tasas unilaterales en fronteras.
def annual_entry_integrals(times, states, parameters):
    if len(parameters) != len(YEARS):
        raise ValueError("Se requieren los ocho parámetros anuales de eA.")
    t, x = np.asarray(times, dtype=float), np.asarray(states, dtype=float)
    female_cc = annual_incidence(t, x, parameters)  # Reutiliza el operador de trapecios femenino y CC.
    boundaries = np.searchsorted(t, np.arange(9))
    values = np.empty((x.shape[0], len(YEARS), 3))
    values[..., 0], values[..., 2] = female_cc[..., 0], female_cc[..., 1]
    used_intervals = np.zeros(len(t)-1, dtype=int)
    # Cada par de nodos consecutivos pertenece a un solo año, sin cruzar bloques.
    for index, (p, left, right) in enumerate(zip(parameters, boundaries[:-1], boundaries[1:])):
        flows = entry_flows(x[:, left:right+1], p)
        values[:, index, 1] = trapezoid(flows[..., 1], t[left:right+1], axis=1)
        used_intervals[left:right] += 1
    if (not np.all(used_intervals == 1) or not np.isfinite(values).all()
            or np.any(values < 0)):
        raise ValueError("Hay intervalos omitidos, duplicados o incidencias no admisibles.")
    return values


# Resume nuevas entradas anuales por población inicial, conservando parámetros y unidades.
def incidence_rows(saved, incidence):
    rows = []
    # Exporta los ocho años y ambos escenarios con una fila por flujo.
    for index, year in enumerate(YEARS):
        # Identifica explícitamente los denominadores de referencia de cada sexo.
        for flow_index, flow_name in enumerate(ENTRY_NAMES):
            # Mantiene medias y dispersión descriptiva de las 16 trayectorias individuales.
            for key, label, *_ in SCENARIOS:
                values = incidence[key][:, index, flow_index]
                source = saved.annual_rows[index]
                rows.append(dict(year=year, block=int(source["block"]), scenario=label,
                    entry_flow=flow_name, reference_population="initial men" if flow_index == 1 else "initial women",
                    unit="new entries during year per 100000 initial persons",
                    mean_normalized=float(values.mean()), mean_per100000=float((values*1e5).mean()),
                    min_per100000=float(values.min()*1e5), max_per100000=float(values.max()*1e5),
                    beta_f=float(source["beta_f"]), beta_m=float(source["beta_m"]), prC=float(source["prC"]),
                    eV=float(source["eV"]), kF=float(source[f"{key}_kF"]), kM=float(source[f"{key}_kM"]),
                    trajectories=values.size, quadrature="annual composite trapezoid; original step 0.01 years"))
    return rows


# Construye seis paneles sin modificar las curvas de prevalencia ni la figura anterior.
def write_figure(destination, saved, incidence, *, incidence_summary=None):
    titles = ("Female HPV infection", "Male HPV infection", "CC")
    with rc_context({"font.family": "DejaVu Sans", "pdf.fonttype": 42, "axes.labelsize": 10}):
        figure = Figure(figsize=(15, 9), facecolor="white")
        FigureCanvasAgg(figure)
        axes = figure.subplots(2, 3)
        figure.subplots_adjust(left=0.10, right=0.985, bottom=0.13, top=0.94, wspace=0.37, hspace=0.46)
        # Distingue stocks instantáneos de nuevas entradas anuales con rótulos de fila.
        for row_index, row_name in enumerate(("Prevalence", "Incidence")):
            figure.text(0.015, 0.765 if row_index == 0 else 0.315, row_name,
                        rotation=90, va="center", ha="center", fontsize=13, fontweight="bold")
            # Conserva el orden If, Im y Cf en ambas filas.
            for column, ((name, state_index), title) in enumerate(zip(VARIABLES.items(), titles)):
                axis = axes[row_index, column]
                # Usa las mismas medias y bandas mínimas–máximas en ambos escenarios.
                for key, label, color, style in SCENARIOS:
                    # Permite redibujar la incidencia desde el CSV sin recalcular los flujos.
                    if row_index == 1 and incidence_summary is not None:
                        mean, lower, upper = (incidence_summary[key][stat][:, column]
                                              for stat in ("mean", "min", "max"))
                    else:
                        values = (saved.states[key][:, :, state_index] if row_index == 0
                                  else incidence[key][:, :, column]) * 1e5
                        mean, lower, upper = values.mean(axis=0), values.min(axis=0), values.max(axis=0)
                    years = 2016 + saved.times if row_index == 0 else np.array(YEARS)
                    axis.fill_between(years, lower, upper,
                                      color=color, alpha=0.18, linewidth=0)
                    axis.plot(years, mean, color=color, linestyle=style, linewidth=2,
                              marker=None if row_index == 0 else "o", markersize=4, label=label)
                axis.set_title(f"{'ABCDEF'[row_index*3+column]}) {title}", fontsize=12)
                axis.set_xlabel("Year")
                population = "men" if name == "Im" else "women"
                entry = "CC entries" if name == "Cf" else "HPV infections"
                ylabel = (f"{population.capitalize()} per 100,000" if row_index == 0
                          else f"New {entry} per 100,000 {population} per year")
                axis.set_ylabel(ylabel, fontsize=10 if row_index == 0 else 9)
                axis.set_xlim((2016, 2024) if row_index == 0 else (2015.7, 2023.3))
                axis.set_xticks((2016, 2018, 2020, 2022, 2024) if row_index == 0 else YEARS)
                axis.tick_params(axis="x", labelsize=9)
                axis.yaxis.set_major_locator(MaxNLocator(nbins=5))
                axis.yaxis.set_major_formatter(StrMethodFormatter("{x:,.0f}"))
                axis.grid(axis="y", color="#E2E8F0", linewidth=0.7)
                axis.spines["top"].set_visible(False)
                axis.spines["right"].set_visible(False)
        figure.legend(*axes[0, 0].get_legend_handles_labels(), loc="center", bbox_to_anchor=(0.54, 0.035),
                      ncol=2, frameon=False, fontsize=11)
        png, pdf = destination / f"{FIGURE_NAME}.png", destination / f"{FIGURE_NAME}.pdf"
        figure.savefig(png, dpi=300)
        figure.savefig(pdf, metadata={"CreationDate": None, "ModDate": None})
    return png, pdf


# Exporta solo productos nuevos y verifica que los originales siguen intactos.
def execute(directory=RUN_DIRECTORY, output_name="prevalence_incidence"):
    saved = load_saved_run(directory)
    if not output_name or Path(output_name).name != output_name or output_name in (".", ".."):
        raise ValueError("La salida debe ser una subcarpeta nueva dentro de la ejecución.")
    # Integra las dos ramas guardadas sin llamar a ningún simulador.
    incidence = {key: annual_entry_integrals(saved.times, x, saved.parameters)
                 for key, x in saved.states.items()}
    rows = incidence_rows(saved, incidence)
    destination = saved.directory / output_name
    destination.mkdir(exist_ok=False)  # Impide sobrescribir resultados o figuras anteriores.
    csv_path = destination / CSV_NAME
    write_csv(csv_path, rows)
    figures = write_figure(destination, saved, incidence)
    assert_originals_unchanged(saved)
    return csv_path, figures, rows


# Permite repetir únicamente el posprocesado, eligiendo siempre una carpeta sin resultados previos.
def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-name", default="prevalence_incidence")
    args = parser.parse_args(argv)
    csv_path, figures, rows = execute(output_name=args.output_name)
    # Informa rutas y medias anuales sin ejecutar el experimento de simulación.
    for path in (csv_path, *figures):
        print(path)
    print("Year | Female HPV H/N | Male HPV H/N | CC H/N; per 100000 initial persons")
    # Resume las medias anuales; H identifica vacunación histórica y N ausencia de vacunación.
    for year in YEARS:
        values = [row["mean_per100000"] for row in rows if row["year"] == year]
        pairs = " | ".join(f"{values[i]:.6f} / {values[i+1]:.6f}" for i in (0, 2, 4))
        print(f"{year} | {pairs}")
    print("VERIFIED: original files, trajectories, noise and three-panel figures unchanged.")


# Ejecuta exclusivamente el análisis de los resultados archivados.
if __name__ == "__main__":
    main()
