"""Contrafactual histórico pareado de Tr0: vacunación frente a ausencia de vacunación.

Lee exclusivamente la calibración eA seleccionada para las tasas, CI, constantes
y ruido. Comprueba primero weighted_coverage con las funciones existentes.
No ajusta parámetros ni integra años posteriores a 2023.
"""

import argparse
import csv
from dataclasses import asdict, dataclass, fields, replace
import hashlib
import json
from pathlib import Path
from uuid import uuid4

import numpy as np
from matplotlib import rc_context
from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.figure import Figure
from matplotlib.ticker import MaxNLocator, StrMethodFormatter

from hpv.calibrations.Tr0.Tr0_eA import experiment as ea
from hpv.data import original_dataset, recalculate
from hpv.model_analysis.r0.adapters import ea_experiment_snapshot
from hpv.models.tr0.initial_conditions import COMPARTMENTS
from hpv.models.tr0.parameter_sources import EA_RUN_DIRECTORY, load_ea_source
from hpv.models.tr0.parameters import annual_vaccination_parameters, parameters_2022
from hpv.models.tr0.simulation import simulate_ensemble
from hpv.utils.vaccination import vaccination_population_weights, vaccination_schedule

ROOT = Path(__file__).resolve().parents[4]
YEARS = tuple(range(2016, 2024))
VARIABLES = {"If": 2, "Im": 7, "Cf": 4}
FIGURE_NAME = "Tr0_If_Im_Cf_historical_vs_no_vaccination_2016_2023"


# Calcula huellas de lectura para verificar la conservación de los originales.
def source_hashes(directory):
    return {str(path.relative_to(directory)): hashlib.sha256(path.read_bytes()).hexdigest()
            for path in directory.rglob("*") if path.is_file()}


# Comprueba las funciones existentes contra los ocho años guardados; falla antes de integrar.
def verify_vaccination(source, general):
    schedule = vaccination_schedule(scenario="historical_then_fixed", case=1, years=YEARS)
    nodes = annual_vaccination_parameters(general, np.array(YEARS), schedule=schedule,
                                          vaccination_formulation="weighted_coverage")
    weights = vaccination_population_weights(general, "quinquenio_15_19")[:len(YEARS)]
    rows = []
    # Contrasta coberturas, pesos y tasas; no sustituye las tasas archivadas por cálculos nuevos.
    for index, year in enumerate(YEARS):
        saved = source.vaccination[year]
        checks = (nodes["coverage_f"][index] == saved.coverage_f,
                  nodes["weights"][index] == weights[index] == saved.population_weight,
                  nodes["effective_coverage_f"][index] == saved.effective_coverage_f,
                  nodes["k_f"][index] == saved.kF,
                  nodes["k_m"][index] == saved.kM == 0.0)
        # Detiene el experimento ante cualquier discrepancia con la calibración seleccionada.
        if nodes["vaccination_formulation"] != "weighted_coverage" or not all(checks):
            raise ValueError(f"La vacunación no coincide exactamente con eA en {year}; no se permite simular.")
        rows.append(dict(P15_19_f=float(nodes["P15_19_f"][index]),
            P15_49_f=float(nodes["P15_49_f"][index]), **asdict(saved)))
    return rows


@dataclass(frozen=True)
class HistoricalSetup:
    source: object
    config: ea.Config
    parameters: tuple
    vaccination_check: list
    brownian: np.ndarray
    archived_states: np.ndarray
    archived_times: np.ndarray
    regenerated_brownian_identical: bool
    original_hashes: dict


# Recupera la configuración y el banco original sin instanciar ningún optimizador.
def prepare_experiment(source_directory=EA_RUN_DIRECTORY):
    source = load_ea_source(source_directory)
    original_hashes = source_hashes(source.run_directory)
    saved = json.loads((source.run_directory / "experiment.json").read_text(encoding="utf-8"))
    config_data = dict(saved["config"])
    config_data["seeds"] = tuple(config_data["seeds"])
    config_data["regularizations"] = tuple(config_data["regularizations"])
    config = ea.Config(**config_data)
    config.validate()
    # Exige la configuración solicitada, sin reinterpretar otra ejecución de eA.
    if config.step != 0.01 or config.seeds != tuple(range(202200, 202216)) or source.fixed_parameters["sigma"] != 0.0003:
        raise ValueError("Paso, semillas o sigma no corresponden al experimento histórico solicitado.")
    with (source.run_directory / "seeds.csv").open(encoding="utf-8", newline="") as stream:
        seeds = list(csv.DictReader(stream))
    if tuple(int(row["seed"]) for row in seeds) != config.seeds or any(row["generator"] != "PCG64" for row in seeds):
        raise ValueError("seeds.csv no coincide con la configuración archivada.")
    general = recalculate(original_dataset())
    vaccination_check = verify_vaccination(source, general)
    base = parameters_2022(general, source.initial_conditions, case=1)
    parameters = tuple(ea_experiment_snapshot(year, base, source=source).parameters for year in YEARS)
    # Recupera los incrementos que efectivamente se usaron, no solo sus semillas.
    with np.load(source.run_directory / "ensemble.npz", allow_pickle=False) as archive:
        brownian = np.array(archive["brownian_increments"], copy=True)
        archived_states = np.array(archive["states"], copy=True)
        archived_times = np.array(archive["t"], copy=True)
    expected_shape = (len(config.seeds), round(len(YEARS) / config.step))
    if brownian.shape != expected_shape or not np.isfinite(brownian).all():
        raise ValueError("El banco browniano archivado es incompatible con el calendario.")
    if archived_states.shape != (len(config.seeds), expected_shape[1] + 1, 9):
        raise ValueError("Las trayectorias archivadas no tienen la forma esperada.")
    regenerated, _ = ea.coupled_brownian(config)
    identical = np.array_equal(regenerated, brownian)
    brownian.setflags(write=False)
    return HistoricalSetup(source, config, parameters, vaccination_check, brownian,
                           archived_states, archived_times, identical, original_hashes)


# Integra ambas ramas conjuntamente con incrementos idénticos en cada pareja.
def simulate_pair(setup):
    paths = len(setup.config.seeds)
    per_year = round(1 / setup.config.step)
    current = np.repeat(setup.source.initial_conditions.state[None, :], 2 * paths, axis=0)
    initial = current.copy()
    segments = []
    continuity = []
    annual_parameters = []
    before_noise = hashlib.sha256(setup.brownian.tobytes()).hexdigest()
    # Selecciona tasas y vacunación al comienzo de cada año, sin reinicializar estados.
    for index, (year, historical) in enumerate(zip(YEARS, setup.parameters)):
        without = replace(historical, kF=0.0, kM=0.0)
        # Verifica que el contrafactual solo cambie las dos tasas de vacunación.
        for field in fields(historical):
            if field.name not in ("kF", "kM") and getattr(historical, field.name) != getattr(without, field.name):
                raise ValueError(f"Se alteró un parámetro ajeno a la vacunación: {field.name}.")
        parameters = replace(historical, kF=np.r_[np.full(paths, historical.kF), np.zeros(paths)],
                             kM=np.zeros(2 * paths))
        increments = setup.brownian[:, index * per_year:(index + 1) * per_year]
        paired = np.concatenate((increments, increments), axis=0)
        paired.setflags(write=False)
        # Comprueba el ruido y las tasas que realmente recibirá el integrador.
        if not np.array_equal(paired[:paths], paired[paths:]) or np.any(parameters.kF[paths:] != 0) or np.any(parameters.kM != 0):
            raise ValueError("La pareja no comparte ruido o el contrafactual conserva vacunación.")
        incoming = current.copy()
        segment = simulate_ensemble(parameters, setup.source.initial_conditions, current,
            step=setup.config.step, brownian_increments=paired,
            demography_mode=setup.source.demography_mode)
        # Exige continuidad exacta, también en las fronteras que cambian de bloque.
        if not np.array_equal(segment[:, 0], incoming):
            raise ValueError(f"Los estados se reiniciaron en la frontera de {year}.")
        continuity.append(dict(year=year, maximum_initial_state_difference=float(np.max(abs(segment[:, 0] - incoming))),
            paired_increments_identical=True, increments_sha256=hashlib.sha256(increments.tobytes()).hexdigest()))
        segments.append(segment if index == 0 else segment[:, 1:])
        current = segment[:, -1].copy()
        annual_parameters.append(dict(year=year, block=setup.source.block_at_year(year).block,
            **{name: float(getattr(historical, name)) for name in
               ("beta_f", "beta_m", "prC", "gamma_f", "gamma_m", "dF", "dM", "dc", "eV", "sigma")},
            historical_kF=historical.kF, historical_kM=historical.kM,
            no_vaccination_kF=without.kF, no_vaccination_kM=without.kM))
    states = np.concatenate(segments, axis=1)
    times = np.arange(states.shape[1]) * setup.config.step
    # Rechaza estados inadmisibles sin recortes, renormalización o compensación del ruido.
    if not np.isfinite(states).all() or np.min(states) < 0 or not np.array_equal(states[:, 0], initial):
        raise ValueError("El resultado contiene estados no admisibles o CI distintas.")
    if hashlib.sha256(setup.brownian.tobytes()).hexdigest() != before_noise:
        raise ValueError("El integrador modificó el banco browniano original.")
    historical, without = states[:paths], states[paths:]
    numerical = {}
    # Comprueba los balances originales de la demografía diferenciada en ambas ramas.
    for name, branch in (("historical", historical), ("no_vaccination", without)):
        nf, nm = branch[:, :, :5].sum(axis=2), branch[:, :, 5:].sum(axis=2)
        residual = np.diff(nf, axis=1) - setup.parameters[0].sigma * branch[:, :-1, 4] * setup.brownian
        numerical[name] = dict(all_finite=True, minimum_state=float(branch.min()),
            maximum_male_population_error=float(np.max(abs(nm - setup.source.initial_conditions.N0M))),
            maximum_female_population_deviation=float(np.max(abs(nf - setup.source.initial_conditions.N0F))),
            maximum_stochastic_balance_residual=float(np.max(abs(residual))))
        if numerical[name]["maximum_male_population_error"] > 1e-11 or numerical[name]["maximum_stochastic_balance_residual"] > 1e-12:
            raise ValueError("El balance demográfico no coincide con las ecuaciones originales.")
    # Contrasta la rama histórica con el archivo usando la misma malla y el mismo ruido.
    if not np.array_equal(times, setup.archived_times):
        raise ValueError("La malla histórica difiere de la archivada.")
    archive_difference = {name: float(np.max(abs(historical[:, :, index] - setup.archived_states[:, :, index])))
                          for name, index in VARIABLES.items()}
    return dict(times=times, historical=historical, no_vaccination=without,
        continuity=continuity, annual_parameters=annual_parameters, numerical=numerical,
        archive_maximum_absolute_difference=archive_difference,
        historical_matches_archive=np.allclose(historical, setup.archived_states, rtol=1e-9, atol=1e-12))


# Resume estados finales pareados; no interpreta los stocks como casos incidentes acumulados.
def summarize(result):
    rows = []
    # Utiliza medias finales como denominadores explícitos de las diferencias relativas.
    for name, index in VARIABLES.items():
        historical = result["historical"][:, -1, index]
        without = result["no_vaccination"][:, -1, index]
        h, n = float(historical.mean()), float(without.mean())
        rows.append(dict(variable=name, endpoint="2024-01-01", historical_mean_normalized=h,
            no_vaccination_mean_normalized=n, absolute_no_minus_historical_normalized=n-h,
            historical_per100000=h*1e5, no_vaccination_per100000=n*1e5,
            absolute_no_minus_historical_per100000=(n-h)*1e5,
            percent_reduction_vs_no_vaccination=100*(n-h)/n if n > 0 else None,
            percent_excess_vs_historical=100*(n-h)/h if h > 0 else None,
            paired_difference_min_normalized=float((without-historical).min()),
            paired_difference_max_normalized=float((without-historical).max()),
            reference_population="initial men" if name == "Im" else "initial women"))
    return rows


# Dibuja las tres variables en una única figura con dispersión empírica mínima–máxima.
def write_figure(destination, result):
    with rc_context({"font.family": "DejaVu Sans", "pdf.fonttype": 42, "axes.labelsize": 10}):
        figure = Figure(figsize=(14.0, 4.6), facecolor="white")
        FigureCanvasAgg(figure)
        axes = figure.subplots(1, 3)
        figure.subplots_adjust(left=0.07, right=0.985, bottom=0.24, top=0.90, wspace=0.32)
        years = 2016 + result["times"]
        # Conserva la misma escala por 100,000 personas iniciales en los tres paneles.
        for axis, (name, index), title in zip(axes, VARIABLES.items(), ("A) Female HPV infection", "B) Male HPV infection", "C) CC")):
            # Presenta las dos medias y sus bandas descriptivas sin añadir entradas a la leyenda.
            for key, label, color, style in (("historical", "Historical vaccination", "#0072B2", "-"),
                                             ("no_vaccination", "No vaccination", "#D62728", "--")):
                values = result[key][:, :, index] * 1e5
                axis.fill_between(years, values.min(axis=0), values.max(axis=0), color=color, alpha=0.18, linewidth=0)
                axis.plot(years, values.mean(axis=0), color=color, linestyle=style, linewidth=2, label=label)
            axis.set_title(title, fontsize=12)
            axis.set_xlabel("Year")
            axis.set_ylabel("Per 100,000 initial men" if name == "Im" else "Per 100,000 initial women")
            axis.set_xlim(2016, 2024)
            axis.set_xticks((2016, 2018, 2020, 2022, 2024))
            axis.yaxis.set_major_locator(MaxNLocator(nbins=5))
            axis.yaxis.set_major_formatter(StrMethodFormatter("{x:,.0f}"))
            axis.grid(axis="y", color="#E2E8F0", linewidth=0.7)
            axis.spines["top"].set_visible(False)
            axis.spines["right"].set_visible(False)
        figure.legend(*axes[0].get_legend_handles_labels(), loc="center", bbox_to_anchor=(0.52, 0.065),
                      ncol=2, frameon=False, fontsize=11)
        destination.mkdir(parents=True, exist_ok=True)
        png, pdf = destination / f"{FIGURE_NAME}.png", destination / f"{FIGURE_NAME}.pdf"
        figure.savefig(png, dpi=300)
        figure.savefig(pdf, metadata={"CreationDate": None, "ModDate": None})
    return png, pdf


# Escribe tablas nuevas conservando las cifras de punto flotante calculadas.
def write_csv(path, rows):
    with path.open("x", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


# Ejecuta y verifica el experimento antes de reservar una carpeta nueva de resultados.
def execute(source_directory=EA_RUN_DIRECTORY, output_root=None):
    setup = prepare_experiment(source_directory)
    result = simulate_pair(setup)
    repeated = simulate_pair(setup)
    reproducible = (np.array_equal(result["historical"], repeated["historical"])
                    and np.array_equal(result["no_vaccination"], repeated["no_vaccination"]))
    if not reproducible:
        raise ValueError("El banco archivado no reproduce exactamente las trayectorias calculadas.")
    if source_hashes(setup.source.run_directory) != setup.original_hashes:
        raise ValueError("Los archivos de eA cambiaron durante la ejecución.")
    parent = Path(output_root) if output_root is not None else ROOT / "results/Tr0/contrafactual/historico"
    destination = parent / f"run_{uuid4().hex[:12]}"
    destination.mkdir(parents=True, exist_ok=False)
    summary = summarize(result)
    # Conserva estados, malla y el único banco reutilizado en ambas ramas.
    with (destination / "paired_trajectories.npz").open("xb") as stream:
        np.savez_compressed(stream, times=result["times"], historical=result["historical"],
            no_vaccination=result["no_vaccination"], brownian_increments=setup.brownian,
            seeds=np.array(setup.config.seeds), compartments=np.array(COMPARTMENTS))
    write_csv(destination / "endpoint_comparison.csv", summary)
    write_csv(destination / "annual_parameters.csv", result["annual_parameters"])
    write_csv(destination / "vaccination_verification.csv", setup.vaccination_check)
    rows = []
    # Exporta solo las tres comparaciones solicitadas, en la misma escala que la figura.
    for time_index, time in enumerate(result["times"]):
        # Mantiene explícita la población de referencia de cada variable.
        for name, index in VARIABLES.items():
            h = result["historical"][:, time_index, index] * 1e5
            n = result["no_vaccination"][:, time_index, index] * 1e5
            rows.append(dict(elapsed_year=float(time), calendar_year=float(2016+time), variable=name,
                unit="per 100000 initial men" if name == "Im" else "per 100000 initial women",
                historical_mean=float(h.mean()), historical_min=float(h.min()), historical_max=float(h.max()),
                no_vaccination_mean=float(n.mean()), no_vaccination_min=float(n.min()), no_vaccination_max=float(n.max())))
    write_csv(destination / "trajectory_comparison.csv", rows)
    verification = dict(vaccination_exactly_matches_ea=True, same_initial_conditions=True,
        only_kF_kM_differ=True, counterfactual_kF_kM_zero=True, paired_noise_identical=True,
        regenerated_seed_bank_matches_archive=setup.regenerated_brownian_identical,
        deterministic_replay_identical=reproducible, continuity=result["continuity"],
        numerical=result["numerical"], historical_matches_archive=bool(result["historical_matches_archive"]),
        archive_maximum_absolute_difference=result["archive_maximum_absolute_difference"])
    configuration = dict(model="Tr0", source=str(setup.source.run_directory), source_hashes=setup.original_hashes,
        source_methodology=setup.source.methodology_version, start="2016-01-01", end="2024-01-01",
        years=YEARS, integrator="Euler-Maruyama via hpv.models.tr0.simulation.simulate_ensemble",
        step=setup.config.step, sigma=setup.source.fixed_parameters["sigma"], seeds=setup.config.seeds,
        generator="PCG64; archived coarse increments generated by coupled_brownian",
        brownian_sha256=hashlib.sha256(setup.brownian.tobytes()).hexdigest(),
        demography_mode=setup.source.demography_mode, initial_conditions=asdict(setup.source.initial_conditions),
        fixed_parameters=dict(setup.source.fixed_parameters), vaccination_formulation="weighted_coverage",
        counterfactual="Only kF=kM=0; same initial conditions, rates, step and paired Brownian increments",
        band="Pointwise min-max of 16 trajectories; descriptive dispersion, not confidence intervals",
        stored_state_units="normalized by initial sex-specific population, both equal to 1",
        figure_units="per 100000 initial women or men; means of stocks, not incident cases",
        relative_reduction_denominator="mean final no-vaccination stock",
        relative_excess_denominator="mean final historical-vaccination stock")
    # Guarda la configuración y las verificaciones sin escribir en la calibración original.
    for name, data in (("configuration.json", configuration), ("verification.json", verification)):
        with (destination / name).open("x", encoding="utf-8") as stream:
            json.dump(data, stream, indent=2, ensure_ascii=False)
            stream.write("\n")
    figures = write_figure(destination / "figures", result)
    if source_hashes(setup.source.run_directory) != setup.original_hashes:
        raise ValueError("Se alteró algún archivo original de eA.")
    return destination, summary, verification, figures


# Expone una ejecución reproducible con la fuente eA y sin opciones de recalibración.
def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=EA_RUN_DIRECTORY)
    parser.add_argument("--output-root", type=Path)
    args = parser.parse_args(argv)
    destination, summary, verification, figures = execute(args.source, args.output_root)
    print(destination)
    print(json.dumps(summary, indent=2))
    print(json.dumps(verification, indent=2))
    # Informa los dos formatos de la única figura solicitada.
    for figure in figures:
        print(figure)
    return destination


# Permite ejecutar el experimento como módulo desde la terminal.
if __name__ == "__main__":
    main()
