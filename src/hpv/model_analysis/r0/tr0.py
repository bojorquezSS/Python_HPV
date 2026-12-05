"""R0 y Rv deterministas de Tr0 con parámetros y vacunación constantes.

Incluye la recuperación masculina gamma_m. La política beta se confirma
explícitamente y nunca se transforma ni se sustituye por una incidencia aquí.
El dominio regular requiere dF y dM positivos. Los ingresos y los totales
poblacionales se cancelan en estas expresiones para los dos modos de Tr0.
No calcula DFE completos, umbrales estocásticos ni indicadores temporales.
El cálculo histórico MATLAB permanece en hpv.models.tr0.diagnostics.
"""

from copy import deepcopy
from math import isfinite, sqrt
from numbers import Real

from hpv.models.tr0.parameters import BetaPolicy, Tr0Parameters, resolve_beta_mode

from .types import ReproductionNumberResult

_BASIC_PARAMETERS = ("beta_f", "beta_m", "prC", "gamma_f", "gamma_m", "dF", "dM")
_VACCINATION_PARAMETERS = ("eV", "kF", "kM")


# Valida la política elegida y las entradas escalares utilizadas por cada cálculo.
def _parameter_values(parameters, beta_mode, names):
    # Exige el contenedor existente para conservar sus nombres y su política beta.
    if not isinstance(parameters, Tr0Parameters):
        raise TypeError("parameters debe ser Tr0Parameters.")
    selected_mode = resolve_beta_mode(beta_mode)
    # Rechaza cambios implícitos de política; los coeficientes llegan ya seleccionados.
    if selected_mode != resolve_beta_mode(parameters.beta_mode):
        raise ValueError("beta_mode debe coincidir con la política de parameters.")
    values = {}
    # Comprueba solo los parámetros que participan en la expresión solicitada.
    for name in names:
        value = getattr(parameters, name)
        # Rechaza series, booleanos, complejos y datos no finitos antes de operar.
        if isinstance(value, bool) or not isinstance(value, Real) or not isfinite(value):
            raise ValueError(f"{name} debe ser un escalar real finito.")
        # Las tasas son no negativas y la eficacia es una proporción.
        if value < 0 or (name == "eV" and value > 1):
            raise ValueError(f"{name} está fuera del dominio epidemiológico.")
        # Mantiene el dominio regular del DFE, sin regularizar tasas nulas.
        if name in ("dF", "dM") and value <= 0:
            raise ValueError(f"{name} debe ser positivo para el DFE regular.")
        values[name] = float(value)
    return values


# Conserva una copia de las entradas utilizadas y su referencia temporal disponible.
def _result(value, quantity, parameters, values):
    # Rechaza resultados fuera del rango numérico sin truncarlos ni regularizarlos.
    if not isfinite(value):
        raise ValueError("El resultado no es finito con los parámetros suministrados.")
    # Copia la procedencia disponible sin inventar metadatos ausentes.
    metadata = {name: deepcopy(parameters.metadata[name])
                for name in values if name in parameters.metadata}
    # Interseca los calendarios fuente: algunas tasas conservan series completas y beta identifica la selección.
    year_sets = [set(meta.years) for meta in metadata.values() if meta.years]
    years = set.intersection(*year_sets) if year_sets else set()
    reference_year = next(iter(years)) if len(years) == 1 else None
    return ReproductionNumberResult(
        value=float(value), quantity=quantity, beta_mode=resolve_beta_mode(parameters.beta_mode).value,
        reference_year=reference_year, parameters=dict(values), metadata=metadata,
    )


# Calcula R0 sin vacunación usando los coeficientes beta ya seleccionados de Tr0.
def basic_reproduction_number(parameters: Tr0Parameters, *,
                              beta_mode: BetaPolicy | str) -> ReproductionNumberResult:
    """Devuelve R0 y su procedencia; no utiliza eV, kF, kM, dc ni sigma.

    beta_mode debe coincidir con parameters.beta_mode. Se admiten las políticas
    existentes y la calibración eA, sin recalcular coeficientes.
    El resultado no depende de la vacunación del objeto recibido.
    """
    values = _parameter_values(parameters, beta_mode, _BASIC_PARAMETERS)
    salida_f = values["prC"] + values["gamma_f"] + values["dF"]  # Salida infecciosa femenina.
    salida_m = values["gamma_m"] + values["dM"]  # Salida infecciosa masculina, incluida la recuperación.
    # Comprueba los denominadores completos, incluida su posible suma fuera de rango.
    if not isfinite(salida_f) or not isfinite(salida_m) or salida_f <= 0 or salida_m <= 0:
        raise ValueError("Las tasas de salida infecciosa deben ser finitas y positivas.")
    r0 = sqrt(values["beta_f"] / salida_f) * sqrt(values["beta_m"] / salida_m)  # R0 = sqrt(beta_f*beta_m/(salida_f*salida_m)).
    return _result(r0, "R0", parameters, values)


# Calcula Rv con las tasas efectivas de vacunación femenina y masculina recibidas.
def vaccinated_reproduction_number(parameters: Tr0Parameters, *,
                                   beta_mode: BetaPolicy | str) -> ReproductionNumberResult:
    """Devuelve Rv y su procedencia para vacunación constante en el DFE.

    kF y kM ya deben incluir la selección de vacunación del modelo. No se vuelven
    a ponderar tasas ni coberturas. La eficacia solo reduce la susceptibilidad.
    """
    r0 = basic_reproduction_number(parameters, beta_mode=beta_mode)
    vaccination = _parameter_values(parameters, beta_mode, _VACCINATION_PARAMETERS)
    values = {**r0.parameters, **vaccination}
    denominator_f = values["dF"] + values["kF"]
    denominator_m = values["dM"] + values["kM"]
    # Evita divisiones con denominadores no positivos o sumas fuera del rango numérico.
    if not isfinite(denominator_f) or not isfinite(denominator_m) or denominator_f <= 0 or denominator_m <= 0:
        raise ValueError("Los denominadores de qf y qm deben ser finitos y positivos.")
    qf = (values["dF"] + (1 - values["eV"]) * values["kF"]) / denominator_f  # qf: susceptibilidad femenina en el DFE.
    qm = (values["dM"] + (1 - values["eV"]) * values["kM"]) / denominator_m  # qm: susceptibilidad masculina en el DFE.
    rv = r0.value * sqrt(qf * qm)  # Rv = R0*sqrt(qf*qm).
    return _result(rv, "Rv", parameters, values)
