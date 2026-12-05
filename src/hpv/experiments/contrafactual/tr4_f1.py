"""Ejecuta F1 de Tr4 con vacunación histórica y con sus tasas anuladas."""
from dataclasses import asdict
from datetime import datetime, timedelta, timezone

import numpy as np

from hpv.calibrations.tr4.selected import selected_simulation as selected
from .comparison import compare_scenarios, write_csv, zero_vaccination, INDICATORS
from .figures import write_figures


# Recupera F1 conservando su formulación histórica, parámetros y condiciones iniciales.
def load_f1():
    candidate = selected.load_candidate("F1", vaccination_formulation="weighted_rate")
    module = candidate["module"]
    archived = selected.read_json(candidate["folder"] / "selected_solution.json")
    np.testing.assert_array_equal(candidate["theta"], [archived["theta"][name] for name in module.NAMES])
    initial = module.initial_state(candidate["theta"], candidate["inputs"].conditioning)
    rows = selected.read_csv(candidate["folder"] / "initial_conditions.csv")
    np.testing.assert_array_equal(initial, [float(row["initial"]) for row in rows])
    # Verifica la anulación y la identidad de los demás parámetros en toda la malla de F1.
    for segment in candidate["inputs"].segments:
        # Incluye ambos extremos de cada año para respetar los cierres del proveedor original.
        for index, year in enumerate(segment.observations.years):
            # Comprueba también los puntos interiores usados para las trayectorias densas.
            for time in np.linspace(year - 2016, year - 2015, 101):
                original = module.segment_parameter_at(time, candidate["theta"], segment,
                                                       candidate["inputs"].conditioning, index)
                changed = asdict(zero_vaccination(original))
                expected = asdict(original)
                expected["k_f"] = 0.0  # Tr4 carece de tasa y compartimento de vacunación masculina.
                # Rechaza cualquier cambio ajeno a la tasa femenina.
                if changed != expected:
                    raise ValueError("Se modificaron parámetros distintos de la vacunación.")
    print("F1: vacunación histórica weighted_rate; vacunación inicial femenina =", initial[1], flush=True)
    print("Tr4 no incluye vacunación masculina; su tasa es implícitamente cero.", flush=True)
    return candidate


# Conserva el proveedor completo de F1 y anula únicamente las tasas de vacunación.
def without_vaccination_provider(t, theta, phase_inputs, conditioning=None, year_index=None):
    parameters = selected.f.segment_parameter_at(t, theta, phase_inputs, conditioning, year_index)
    return zero_vaccination(parameters)


# Usa el mismo integrador, estado inicial y cálculo de casos para ambos escenarios.
def simulate(candidate, *, without_vaccination=False):
    options = {}
    # Inyecta el cambio de tasas mediante la interfaz existente del integrador.
    if without_vaccination:
        options["parameter_provider"] = without_vaccination_provider
    result = candidate["module"].simulate(candidate["theta"], candidate["inputs"],
                                          **candidate["tolerances"], dense=True,
                                          check_quadrature=True, **options)
    # Mantiene la validación del cierre específico de Tr4 fuera de la lógica general.
    if result["checks"]["state_continuity_2022_error"] != 0:
        raise ValueError("Los estados de Tr4 no son continuos en el cierre de 2022.")
    return result


# Ejecuta la comparación y escribe únicamente el CSV y las seis figuras solicitadas.
def main():
    candidate = load_f1()
    comparison = compare_scenarios(candidate, simulate, selected.compare_candidate)
    local_time = datetime.now(timezone(timedelta(hours=-7)))  # America/Hermosillo, UTC−07 todo el año.
    parent = selected.ROOT / "results/Tr4/contrafactual/F1"
    destination = parent / local_time.strftime("run_%Y%m%d_%H%M%S")
    destination.mkdir(exist_ok=False)  # Exige la carpeta padre existente y evita sobrescrituras.
    write_csv(destination / "HPV_LSIL_HSIL_CC_resultados.csv", comparison)
    paths = write_figures(destination, comparison)
    print("Referencia original:", candidate["folder"])
    print("Reproducción de F1:", comparison["verification"])
    # Resume las comprobaciones numéricas sin crear archivos de diagnóstico.
    for key in ("reference", "counterfactual"):
        print(key, comparison[key]["checks"])
    print("Indicador; F1 acumulado; contrafactual acumulado; diferencia; porcentaje")
    # Muestra los totales con toda la precisión disponible en los arreglos.
    for indicator, name in enumerate(INDICATORS):
        print(name, comparison["totals_reference"][indicator], comparison["totals_counterfactual"][indicator],
              comparison["totals_absolute"][indicator], comparison["totals_percent"][indicator], sep="; ")
    print("Resultados:", destination)
    # Expone las rutas de todas las figuras para abrirlas desde VS Code.
    for path in paths:
        print(path)
    return destination


# Permite repetir el análisis mediante python -B -m hpv.experiments.contrafactual.tr4_f1.
if __name__ == "__main__":
    main()
