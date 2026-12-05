"""Contrafactual F1 de Tr6 con parámetros propios y pérdida de protección fija."""
import argparse
from dataclasses import asdict, replace
from datetime import datetime
from pathlib import Path

import numpy as np

from hpv.calibrations.comparison_tr4_tr6_tr8 import load_predictions
from hpv.calibrations.tr6 import selected_waning as transfer
from hpv.calibrations.tr6.calibrate_selected_waning import validate_strict
from .comparison import compare_scenarios, write_csv, zero_vaccination, INDICATORS
from .figures import write_figures

SOURCE = Path("results/Tr6/calibracion/F1_G_calibration_HPV16/run_20261114_121125")


# Recupera exclusivamente la solución F1 elegida y sus entradas científicas originales.
def load_f1(group, source=SOURCE):
    selected = transfer.selected
    source = selected.ROOT / Path(source)
    source = source.resolve()
    # Impide sustituir la calibración por archivos de otro modelo o por una simulación transferida.
    if not source.is_relative_to((selected.ROOT / "results/Tr6/calibracion").resolve()):
        raise ValueError("La fuente debe pertenecer a results/Tr6/calibracion/.")
    # Exige una elección explícita de la variante que tiene parámetros F1 propios.
    if group not in ("A16", "B16"):
        raise ValueError("Selecciona A16 o B16.")
    saved = selected.read_json(source / "optimization_results.json")
    method = saved["methodology"]
    key = "F1_" + group
    spec = selected.read_json(source / (key + "_parameters.json"))
    formulation = method.get("vaccination_formulation", "weighted_rate")
    template = selected.load_candidate("F1", vaccination_formulation=formulation)
    module = template["module"]
    # Verifica el contrato numérico, calendario y recurso común usados al calibrar Tr6.
    if ((selected.ROOT / method["inputs"]).resolve() != selected.SCIENTIFIC_CONFIGURATION.resolve()
            or method["calendar"] != template["scientific_configuration"]["calendar"]
            or method["strict_tolerances"] != template["tolerances"]
            or method["max_step"] != 0.2 or method["arm"] != "B_temporal"
            or method["omega_fixed"] is not True):
        raise ValueError("La configuración original no coincide con el integrador disponible.")
    # Exige los parámetros de Tr6 y la misma formulación que registra su calibración.
    if (spec["model"] != "Tr6" or spec["candidate"] != "F1" or spec["group"] != group
            or spec.get("vaccination_formulation", "weighted_rate") != formulation
            or spec["parameter_names"] != list(module.NAMES)
            or set(spec["parameters"]) != set(module.NAMES)
            or spec["alpha"] != method["alpha"] or spec["omega_variant"] != method["variant"]
            or spec["conditioning"] != method["fixed_conditioning"]):
        raise ValueError("Los parámetros y la configuración F1 de Tr6 son inconsistentes.")
    theta = np.array([spec["parameters"][name] for name in module.NAMES], dtype=float)
    theta.setflags(write=False)  # Sustituye todos los parámetros estimados del contenedor común por los de Tr6.
    conditioning = type(template["inputs"].conditioning)(**spec["conditioning"])
    inputs = replace(template["inputs"], conditioning=conditioning)
    omega = float(spec["omega_fixed"])  # Lee la tasa guardada; no recalcula la pérdida de protección.
    details = saved["calibrations"][key]
    # Conserva el valor fijo de omega y la solución seleccionada en la ejecución original.
    if (not np.isfinite(omega) or omega < 0 or details["omega"] != omega
            or details["selected_start"] != spec["selected_start"]):
        raise ValueError("Omega o la selección original de F1 difieren entre archivos.")
    module.validate_theta(theta, conditioning)
    module.check_scenario(theta, "F1")
    np.testing.assert_array_equal(module.initial_state(theta, conditioning), spec["initial_state"])
    observations = inputs.observations
    observation_arrays = dict(years=observations.years, counts=observations.counts,
                              mask=observations.mask, denominators=observations.denominators)
    counts = load_predictions(source / (key + "_predictions.csv"), observation_arrays)
    return dict(template, theta=theta, inputs=inputs, tolerances=dict(method["strict_tolerances"]),
                omega=omega, group=group, source=source, source_parameters=spec,
                source_details=details, source_counts=counts)


# Adapta el proveedor original de Tr6 y verifica que solo cambie la tasa de vacunación.
def parameter_provider(candidate, without_vaccination):
    historical = transfer.parameter_provider(candidate, candidate["omega"])

    # Comprueba omega y los demás parámetros en cada evaluación del integrador y la cuadratura.
    def provide(t, theta, phase_inputs, conditioning=None, year_index=None):
        original = historical(t, theta, phase_inputs, conditioning, year_index)
        # Detecta cualquier cambio en la tasa fija de pérdida de protección.
        if original.omega != candidate["omega"]:
            raise ValueError("Omega cambió durante la simulación.")
        # Anula únicamente la vacunación femenina; Tr6 no contempla vacunación masculina.
        if without_vaccination:
            changed = zero_vaccination(original)
            expected = asdict(original)
            expected["k_f"] = 0.0
            # Comprueba también que omega permanece idéntico tras anular la vacunación.
            if asdict(changed) != expected or changed.omega != original.omega:
                raise ValueError("Se modificó un parámetro ajeno a la vacunación.")
            return changed
        return original

    return provide


# Integra las ecuaciones propias de Tr6 con la misma configuración en ambos escenarios.
def simulate(candidate, *, without_vaccination=False):
    result = transfer.engine.simulate(
        candidate["theta"], candidate["inputs"], **candidate["tolerances"],
        dense=True, check_quadrature=True,
        parameter_provider=parameter_provider(candidate, without_vaccination),
        derivative_function=transfer.tr6_derivatives,
    )
    validate_strict(candidate, candidate["theta"], result)
    np.testing.assert_array_equal(result["states"][0], candidate["source_parameters"]["initial_state"])
    # Conserva la continuidad entre los dos proveedores temporales originales.
    if result["checks"]["state_continuity_2022_error"] != 0:
        raise ValueError("Los estados de Tr6 no son continuos en 2022.")
    return result


# Compara los 32 casos anuales y los objetivos con la calibración guardada de Tr6.
def verify_reference(candidate, result):
    selected = transfer.selected
    expected = candidate["source_counts"]
    error = float(np.max(np.abs(result["counts"] - expected)))
    np.testing.assert_allclose(result["counts"], expected, rtol=0, atol=selected.COMPARISON_LIMITS["counts"])
    objectives = candidate["module"].objectives(result["counts"], candidate["inputs"].observations, "B_temporal")
    # Verifica el objetivo de selección sin ejecutar ninguna operación de ajuste.
    for name in ("J_bal", "J_raw", "J_uniform"):
        np.testing.assert_allclose(objectives[name], candidate["source_details"][name],
                                   rtol=0, atol=selected.COMPARISON_LIMITS["objective"])
    return dict(passed=True, annual_predictions=32, max_annual_prediction_difference=error,
                counts_tolerance=selected.COMPARISON_LIMITS["counts"], objectives=objectives)


# Guarda exclusivamente las seis figuras y el CSV dentro de una ejecución nueva.
def run(group, source=SOURCE):
    candidate = load_f1(group, source)
    parent = transfer.selected.ROOT / "results/Tr6/contrafactual/F1"
    # Requiere la estructura base solicitada antes de iniciar las simulaciones.
    if not parent.is_dir():
        raise FileNotFoundError("Falta la carpeta base: " + str(parent))
    print("Calibración original:", candidate["source"], flush=True)
    print("Grupo:", group, "omega:", candidate["omega"], "año^-1", flush=True)
    print("Vacunación:", candidate["vaccination_formulation"],
          "Vf0:", candidate["source_parameters"]["initial_state"][1], flush=True)
    comparison = compare_scenarios(candidate, simulate, verify_reference)
    destination = parent / datetime.now().strftime("run_%Y%m%d_%H%M%S")  # Utiliza la hora local del sistema.
    destination.mkdir(exist_ok=False)
    write_csv(destination / "HPV_LSIL_HSIL_CC_resultados.csv", comparison)
    paths = write_figures(destination, comparison)
    print("Reproducción de F1:", comparison["verification"])
    # Muestra las comprobaciones sin crear archivos de diagnóstico.
    for name in ("reference", "counterfactual"):
        print(name, comparison[name]["checks"])
    print("Periodo; indicador; referencia; contrafactual; diferencia absoluta; diferencia porcentual")
    # Expone los resultados del último año y los acumulados con sus diferencias.
    for indicator, name in enumerate(INDICATORS):
        print(2023, name, comparison["reference"]["counts"][-1, indicator],
              comparison["counterfactual"]["counts"][-1, indicator],
              comparison["absolute"][-1, indicator], comparison["percent"][-1, indicator], sep="; ")
        print("2016–2023", name, comparison["totals_reference"][indicator],
              comparison["totals_counterfactual"][indicator], comparison["totals_absolute"][indicator],
              comparison["totals_percent"][indicator], sep="; ")
    print("Resultados:", destination)
    # Expone las rutas absolutas de las seis figuras solicitadas.
    for path in paths:
        print(path)
    return destination


# Ofrece una selección explícita de grupo y una ruta reproducible de la calibración original.
def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--group", required=True, choices=("A16", "B16"))
    parser.add_argument("--source", type=Path, default=SOURCE)
    args = parser.parse_args(argv)
    run(args.group, args.source)


# Permite ejecutar el adaptador desde la terminal de VS Code.
if __name__ == "__main__":
    main()
