"""Tr0 con coberturas constantes por escenario desde 2016 y tasas ponderadas anuales.

Mantiene las tres tasas del último bloque eA durante todo 2016–2040; no
reproduce la calibración histórica por bloques ni aplica vacunación histórica.
"""

import argparse
from copy import deepcopy
from dataclasses import asdict, replace
import hashlib
import json
from pathlib import Path

import numpy as np

from hpv.experiments.tr0 import vaccination_2016_2040 as shared
from hpv.experiments.tr0.vaccination_figures import write_all_compartments
from hpv.models.tr0.equations import drift, diffusion

REFERENCE = shared.OUTPUT
OUTPUT = shared.ROOT / "results/Tr0/proyecciones/vacunacion_constante"


# Conserva los parámetros y reutiliza exactamente el banco archivado del experimento A.
def prepare(reference=REFERENCE):
    reference = Path(reference).resolve()
    config = json.loads((reference / "configuration.json").read_text(encoding="utf-8"))
    required = dict(model="Tr0", parameter_policy=shared.POLICY, step_years=.1,
                    trajectories=16, seed=123, demography_mode=shared.MODE,
                    start="2016-01-01", end_exclusive="2041-01-01")
    if any(config.get(name) != value for name, value in required.items()):
        raise ValueError("El experimento A no coincide con la referencia autorizada.")
    protected_reference = shared.source_hashes(reference)
    setup = shared.prepare(vaccination_policy="fixed")
    if (asdict(setup.initial) != config["initial_conditions"]
            or any(getattr(setup.parameters, name) != value
                   for name, value in config["fixed_parameters"].items())):
        raise ValueError("Los parámetros o condiciones iniciales difieren del experimento A.")
    with np.load(reference / "brownian_increments.npz", allow_pickle=False) as archive:
        bank = archive["increments"].copy()
        if float(archive["step"]) != shared.STEP or int(archive["seed"]) != 123:
            raise ValueError("La procedencia del banco browniano no coincide.")
    expected = np.random.default_rng(123).standard_normal((16, 250)) * np.sqrt(.1)
    if (not np.array_equal(bank, expected)
            or hashlib.sha256(bank.tobytes()).hexdigest() != config["bank_sha256"]):
        raise ValueError("El banco archivado no corresponde al generado con la semilla 123.")
    bank.setflags(write=False)
    protected = dict(setup.protected, **{str(reference): protected_reference})
    return replace(setup, protected=protected), bank, config


# Verifica políticas, estados iniciales y el uso del mismo ruido en el primer paso de cada rama.
def verify_result(setup, result, bank):
    initial = np.repeat(setup.initial.state[None], 16, axis=0)
    if not np.array_equal(result["bank"], bank):
        raise ValueError("No se conservó el banco browniano compartido con A.")
    if not np.array_equal(result["times"], np.arange(251) * .1):
        raise ValueError("La malla no incluye el cierre completo de 2040.")
    # Contrasta los siete calendarios y la fórmula de conversión sin aplicar ponderaciones adicionales.
    for case, (scenario, rows) in enumerate(setup.schedules.items()):
        if any((row["coverage_f"], row["coverage_m"]) != shared.COVERAGES[case] for row in rows):
            raise ValueError("Las coberturas deben ser constantes desde 2016.")
        # La cobertura es constante; sus pesos poblacionales y tasas efectivas son anuales.
        for row in rows:
            for sex in ("f", "m"):
                effective = row[f"weight_{sex}"] * row[f"coverage_{sex}"]
                np.testing.assert_allclose(row[f"k{sex.upper()}"], -np.log1p(-effective),
                                           rtol=2e-13, atol=1e-16)
        if not np.array_equal(result["states"][scenario][:, 0], initial):
            raise ValueError("Las ramas no conservan las mismas condiciones iniciales.")
        first = rows[0]
        p = replace(setup.parameters, kF=first["kF"], kM=first["kM"])
        expected = (initial + .1 * drift(setup.initial.state, p, setup.initial,
                    demography_mode=shared.MODE) + diffusion(setup.initial.state, p) * bank[:, 0, None])
        np.testing.assert_allclose(result["states"][scenario][:, 1], expected, rtol=0, atol=2e-16)
    if any(row["kF"] != 0 or row["kM"] != 0 for row in setup.schedules["E1"]):
        raise ValueError("E1 debe conservar vacunación nula durante todo el periodo.")
    return dict(constant_coverages=True, annual_weighted_rates_verified=True,
                e1_zero_vaccination=True, identical_initial_states=True,
                shared_noise_between_scenarios_and_experiments=True,
                original_first_em_step_verified=True, end_exclusive="2041-01-01")


# Compara seis indicadores con las trayectorias archivadas de A, sin volver a simularlas.
def comparison_rows(reference, result):
    reference = Path(reference)
    rows = []
    # Distingue ocupación al cierre de 2040 de entradas durante el año 2040.
    for scenario, states in result["states"].items():
        with np.load(reference / scenario / f"{scenario}_trajectories.npz", allow_pickle=False) as archive:
            if not np.array_equal(archive["times"], result["times"]):
                raise ValueError("Las mallas temporales de A y B difieren.")
            old_states = archive["states"][:, -1].copy()
            old_entries = archive["annual_incidence"][:, -1].copy()
        # Conserva unidades por población fija de referencia, separadas por sexo.
        for column, (variable, index) in enumerate(shared.VARIABLES.items()):
            pairs = (("end_2040", old_states[:, index], states[:, -1, index]),
                     ("annual_entries_2040", old_entries[:, column], result["incidence"][scenario][:, -1, column]))
            # Usa A como denominador relativo y deja el porcentaje vacío si A es cero.
            for kind, old, new in pairs:
                a, b = float((old * 1e5).mean()), float((new * 1e5).mean())
                rows.append(dict(scenario=scenario, variable=variable, indicator=kind,
                    reference_population="men" if variable == "Im" else "women",
                    unit="per 100000 reference persons" if kind == "end_2040" else "entries per 100000 reference persons during 2040",
                    A_value=a, B_value=b, difference_B_minus_A=b-a, absolute_difference=abs(b-a),
                    relative_difference_percent=None if a == 0 else 100*(b-a)/a,
                    relative_difference_defined=a != 0))
    return rows


# Exporta ocupaciones de los nueve compartimentos al cierre de cada año calendario.
def annual_compartments(result, scenario):
    rows = []
    # El nodo de enero del año siguiente cierra cada año, incluido 2040.
    for i, year in enumerate(shared.YEARS):
        values = result["states"][scenario][:, (i+1)*10]
        for index, name in enumerate(shared.COMPARTMENTS):
            rows.append(dict(year=year, instant="end_of_year", calendar_year=year+1,
                compartment=name, reference_population="women" if index < 5 else "men",
                **shared.statistics(values[:, index])))
    return rows


# Ejecuta B en carpeta independiente y mantiene íntegros los resultados previos.
def execute(destination=OUTPUT, *, reference=REFERENCE):
    destination, reference = Path(destination).resolve(), Path(reference).resolve()
    if destination.exists():
        raise FileExistsError(f"No se sobrescriben resultados existentes: {destination}")
    if destination.is_relative_to(reference):
        raise ValueError("El experimento B debe quedar fuera de la carpeta del experimento A.")
    setup, bank, previous = prepare(reference)
    if any(destination.is_relative_to(Path(folder)) for folder in setup.protected):
        raise ValueError("El destino no puede quedar dentro de resultados originales protegidos.")
    result = shared.simulate(setup, increments=bank, common_history_years=0)
    checks = verify_result(setup, result, bank)
    repeated = shared.simulate(setup, common_history_years=0)
    if not all(np.array_equal(result["states"][key], repeated["states"][key])
               and np.array_equal(result["incidence"][key], repeated["incidence"][key])
               for key in setup.schedules):
        raise ValueError("La semilla 123 no reproduce exactamente el experimento.")
    del repeated
    comparison = comparison_rows(reference, result)
    config = deepcopy(previous)
    config.update(experiment="B: constant scenario coverage over 2016–2040",
        reference_experiment=str(reference), coverage_policy="fixed_from_2016",
        historical_vaccination="Not used in any year or scenario",
        prospective_coverages_start=2016, divergence_start="2016; only initial states are shared",
        generator="Exact archived NumPy PCG64 bank from experiment A; seed 123",
        brownian_bank_source=str(reference / "brownian_increments.npz"),
        main_figure="E#_Tr0_all_compartments_2016_2040.png/pdf",
        secondary_figure="E#_Tr0_prevalence_incidence_2016_2040.png/pdf",
        annual_compartments_sampling="End of each calendar year: January 1 of the next year; initial states stored separately",
        comparison_definition="Signed B-A, absolute |B-A|, relative 100*(B-A)/A; empty relative value when A=0",
        protected_original_hashes=setup.protected)
    _, summary = shared.export_results(destination, setup, result, config, coverage_start=2016)
    # La figura de compartimentos es principal; los seis paneles se conservan como salida secundaria.
    for scenario in setup.schedules:
        folder = destination / scenario
        shared.write_csv(folder / f"{scenario}_annual_compartments.csv", annual_compartments(result, scenario))
        write_all_compartments(folder, scenario, asdict(setup.initial))
    shared.write_csv(destination / "comparison_A_B_2040.csv", comparison)
    # Repite la comprobación de integridad después de escribir todas las figuras y tablas adicionales.
    for folder, expected in setup.protected.items():
        if shared.source_hashes(Path(folder)) != expected:
            raise ValueError(f"Se alteraron resultados anteriores: {folder}")
    verification_path = destination / "verification.json"
    verification = json.loads(verification_path.read_text(encoding="utf-8"))
    verification.update(checks, originals_unchanged=True, original_A_files_unchanged=True,
                        reproducible_exactly=True, common_history_years=0)
    with verification_path.open("w", encoding="utf-8") as stream:
        json.dump(verification, stream, indent=2, ensure_ascii=False)
        stream.write("\n")
    return destination, summary, comparison


# Expone una ejecución nueva sin opciones que alteren el protocolo científico autorizado.
def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=OUTPUT)
    parser.add_argument("--reference", type=Path, default=REFERENCE)
    args = parser.parse_args(argv)
    destination, summary, _ = execute(args.output, reference=args.reference)
    print(destination)
    # Informa las medias al cierre y las nuevas entradas durante 2040.
    for row in summary:
        print(row)


# Ejecuta únicamente el nuevo experimento de coberturas constantes.
if __name__ == "__main__":
    main()
