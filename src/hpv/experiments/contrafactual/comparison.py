"""Comparación de casos anuales reutilizable mediante funciones de cada modelo."""
import csv
from dataclasses import fields, replace

import numpy as np

INDICATORS = ("HPV", "LSIL", "HSIL", "CC")
REFERENCE_LABEL = "F1 (vacunación histórica)"
COUNTERFACTUAL_LABEL = "F1 contrafactual (sin vacunación)"


# Anula únicamente las tasas de vacunación presentes en el contrato del modelo.
def zero_vaccination(parameters):
    names = {field.name for field in fields(parameters)}
    rates = names.intersection(("k_f", "k_m"))
    # Rechaza contratos que no representan la vacunación mediante tasas conocidas.
    if not rates:
        raise ValueError("No se encontraron tasas de vacunación compatibles.")
    changes = dict.fromkeys(rates, 0.0)
    return replace(parameters, **changes)  # Conserva los demás parámetros instantáneos.


# Calcula diferencias sin asignar un porcentaje cuando la referencia es cero.
def differences(reference, counterfactual):
    absolute = counterfactual - reference
    percent = np.full_like(absolute, np.nan, dtype=float)
    np.divide(100.0 * absolute, reference, out=percent, where=reference != 0)
    return absolute, percent


# Comprueba los resultados que deben entregar los adaptadores de casos anuales.
def validate_result(result, years):
    counts = np.asarray(result["counts"])
    # Exige cuatro indicadores finitos y no negativos para todos los años.
    if counts.shape != (len(years), 4) or not np.isfinite(counts).all() or np.any(counts < 0):
        raise ValueError("Los casos anuales no son válidos.")
    checks = result["checks"]
    # Aplica las verificaciones de población y cuadratura del integrador existente.
    if (not checks["finite"] or not checks["nonnegative_within_tolerance"]
            or checks["max_balance_error"] > 1e-9
            or checks["max_quadrature_error_normalized"] > 1e-8):
        raise ValueError("Fallaron las comprobaciones numéricas del simulador.")
    curves = np.asarray(result["annual_curves"])
    # Verifica que cada acumulador anual comienza en cero y termina en sus casos anuales.
    for index, year in enumerate(years):
        annual = curves[curves[:, 0] == year, 2:]
        np.testing.assert_array_equal(annual[0], np.zeros(4))
        np.testing.assert_allclose(annual[-1], counts[index], rtol=0, atol=1e-8)
        # Detecta acumuladores decrecientes fuera de la tolerancia numérica original.
        if np.any(np.diff(annual, axis=0) < -1e-7):
            raise ValueError("Un acumulador anual decrece fuera de tolerancia.")


# Compara adaptadores de Tr0, Tr4, Tr6 o Tr8 que entreguen casos incidentes anuales.
def compare_scenarios(candidate, simulate, verify_reference):
    years = candidate["inputs"].observations.years
    reference = simulate(candidate, without_vaccination=False)
    verification = verify_reference(candidate, reference)
    # Impide interpretar el contrafactual si la referencia no reproduce su calibración.
    if not verification["passed"]:
        raise ValueError("La referencia no reproduce F1 dentro de sus tolerancias.")
    counterfactual = simulate(candidate, without_vaccination=True)
    # Valida ambos escenarios mediante los mismos criterios numéricos.
    for result in (reference, counterfactual):
        validate_result(result, years)
    np.testing.assert_array_equal(reference["times"], counterfactual["times"])
    np.testing.assert_array_equal(reference["boundary_states"][0], counterfactual["boundary_states"][0])
    absolute, percent = differences(reference["counts"], counterfactual["counts"])
    totals_reference = reference["counts"].sum(axis=0)
    totals_counterfactual = counterfactual["counts"].sum(axis=0)
    totals_absolute, totals_percent = differences(totals_reference, totals_counterfactual)
    return dict(years=years, reference=reference, counterfactual=counterfactual,
                absolute=absolute, percent=percent, totals_reference=totals_reference,
                totals_counterfactual=totals_counterfactual, totals_absolute=totals_absolute,
                totals_percent=totals_percent, verification=verification)


# Guarda los casos de cada año y la suma del periodo en un único CSV.
def write_csv(path, comparison):
    columns = ("periodo", "tipo", "indicador", "F1_vacunacion_historica",
               "F1_contrafactual_sin_vacunacion", "diferencia_absoluta_casos",
               "diferencia_porcentual", "unidad")
    rows = []
    # Ordena las cuatro medidas dentro de cada año calendario.
    for index, year in enumerate(comparison["years"]):
        # Mantiene los nombres públicos aunque el modelo utilice nombres técnicos internos.
        for indicator, name in enumerate(INDICATORS):
            percent = comparison["percent"][index, indicator]
            rows.append((int(year), "anual", name,
                         comparison["reference"]["counts"][index, indicator],
                         comparison["counterfactual"]["counts"][index, indicator],
                         comparison["absolute"][index, indicator],
                         float(percent) if np.isfinite(percent) else "", "casos incidentes"))
    # Suma casos incidentes anuales sin acumular estados ni prevalencias.
    for indicator, name in enumerate(INDICATORS):
        percent = comparison["totals_percent"][indicator]
        rows.append((f"{comparison['years'][0]}–{comparison['years'][-1]}", "acumulado", name,
                     comparison["totals_reference"][indicator], comparison["totals_counterfactual"][indicator],
                     comparison["totals_absolute"][indicator],
                     float(percent) if np.isfinite(percent) else "", "casos incidentes"))
    # Usa BOM para conservar caracteres y facilitar la apertura del CSV en Windows.
    with path.open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(columns)
        writer.writerows(rows)
