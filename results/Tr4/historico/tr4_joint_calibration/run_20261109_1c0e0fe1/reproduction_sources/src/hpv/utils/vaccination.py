
"""
    SBS - 22/10/2026

    CONVERSIÓN DE COBERTURA A TASA DE VACUNACIÓN

    Convierte una cobertura acumulada de vacunación en una tasa
    constante de vacunación, expresada en años⁻¹.

    coverage_to_rate(): 
        Calcula la tasa de vacunación a partir de la cobertura y 
        del periodo de aplicación.

    Selector compartido para vacunacion HPV:
        select_coverages(): caso 0..6 o pareja personalizada en [0, 0.99].
        build_annual_coverages(): historia hasta 2023 y cobertura fija posterior,
        o cobertura fija desde 2016. Admite subconjuntos crecientes de 2016-2040.
        vaccination_schedule(): devuelve coberturas y tasas k_f/k_m anuales,
        con periodo de conversion positivo (un año por defecto).
        No integra modelos ni convierte coberturas en flujos poblacionales.

    Procedencia historica:
        La parametrizacion central no contiene la serie anual 2016-2023.
        Se utiliza la serie indicada por la investigadora. Para 2018 se selecciona
        OFFICIAL (0.9884), confirmado por la investigadora, frente a ADMIN (0.98).
        Coincide con Set_EsqVac.m; la seleccion queda registrada en los metadatos.
        Las coberturas historicas no se limitan a 0.99; la conversion acepta c<1.

    Consideraciones:
        Valida los valores de entrada y permite realizar la
        conversión sin depender de un modelo o escenario específico.

    Origen:
        MATLAB: 2 - A2_267-Mex/B2 - Parametrización revisada/F_Cobertura_a_Tasa.m

    Integración:
        Función auxiliar compartida, extraída originalmente de
        hpv.models.tr0.vaccination para su reutilización.
"""

from dataclasses import dataclass   # Define el contenedor de resultados de las métricas.
import numpy as np                  # Aplica la conversión y las validaciones a escalares y arreglos.

# Convierte una cobertura acumulada en una tasa constante para el periodo indicado.
# -log(1-c)/T [años^-1], reproducción literal de F_Cobertura_a_Tasa.m.
def coverage_to_rate(coverage, target_years: float = 1.0):
    values = np.asarray(coverage, dtype=float)  # La cobertura es una proporción adimensional, no un porcentaje.
    # Exige coberturas finitas entre 0 incluido y 1 excluido.
    if not np.all(np.isfinite(values)) or np.any(values < 0) or np.any(values >= 1):
        raise ValueError("Coverage must be finite and satisfy 0 <= c < 1.")
    # El tiempo objetivo debe ser positivo, finito y estar expresado en años.
    if not np.isfinite(target_years) or target_years <= 0:
        raise ValueError("target_years must be finite and positive.")
    rates = -np.log(1 - values) / target_years  # Despeja la tasa de c = 1 - exp(-tasa*T), en años^-1.
    return np.where(rates == 0, 0.0, rates)     # Normaliza los ceros negativos sin alterar las tasas no nulas.

# Casos compartidos de vacunacion para HPV; orden original de F_Set_EsqVac.m.
COVERAGES = (
    (0.00, 0.00), (0.48, 0.00), (0.70, 0.00), (0.90, 0.00),
    (0.48, 0.20), (0.70, 0.40), (0.90, 0.90),
)
HISTORICAL_YEARS = tuple(range(2016, 2024))
HISTORICAL_FEMALE = (0.9836, 0.9921, 0.9884, 0.97, 0.1122, 0.0045, 0.4801, 0.5775)
HISTORICAL_MALE = (0.0,) * 8
VACCINATION_YEARS = tuple(range(2016, 2041))

# La serie no existe en hpv.data; registra la seleccion OFFICIAL de 2018 para HPV.
HISTORICAL_SOURCE = "Serie 2016-2023 indicada por la investigadora para vacunacion HPV; 2018: OFFICIAL confirmado."
HISTORICAL_DISCREPANCY = (
    "2018: seleccionado OFFICIAL=0.9884, confirmado por la investigadora; "
    "ADMIN=0.98 no seleccionado (valor usado anteriormente en esta utilidad). "
    "OFFICIAL coincide con MATLAB/10 - Trs/Set_EsqVac.m, linea 21. "
    "Se conserva la clave historical_discrepancy como trazabilidad de la seleccion."
)

# Coberturas adimensionales y tasas anuales de vacunacion para HPV.
@dataclass(frozen=True)
class VaccinationSchedule:
    years: tuple[int, ...]
    coverage_f: np.ndarray
    coverage_m: np.ndarray
    k_f: np.ndarray
    k_m: np.ndarray
    scenario: str
    selected_coverage: tuple[float, float]
    target_years: float
    metadata: dict


# Selecciona coberturas de HPV predefinidas o una pareja personalizada explicita.
def select_coverages(case=None, *, female=None, male=None) -> tuple[float, float]:
    """Casos 0..6 o coberturas personalizadas en [0, 0.99], sin mezclar opciones."""
    if case is not None:
        if female is not None or male is not None:
            raise ValueError("Choose a case or custom coverages, not both.")
        if isinstance(case, (bool, np.bool_)) or not isinstance(case, (int, np.integer)) or not 0 <= case < len(COVERAGES):
            raise ValueError("case must be an integer from 0 to 6.")
        return COVERAGES[int(case)]
    if female is None or male is None:
        raise ValueError("Supply a case or both female and male custom coverages.")
    for value in (female, male):
        if isinstance(value, (bool, np.bool_, str, bytes)) or not np.isscalar(value):
            raise ValueError("Custom coverages must be finite real scalars in [0, 0.99].")
        if not np.isrealobj(value) or not np.isfinite(value) or not 0 <= value <= .99:
            raise ValueError("Custom coverages must be finite real scalars in [0, 0.99].")
    return float(female), float(male)


# Valida el calendario anual de vacunacion HPV sin extrapolar fuera de 2016-2040.
def _vaccination_years(years) -> tuple[int, ...]:
    try:
        selected = tuple(years)
    except TypeError as exc:
        raise ValueError("years must be a nonempty sequence of integer years.") from exc
    if not selected or any(isinstance(y, (bool, np.bool_)) or not isinstance(y, (int, np.integer))
                           or not 2016 <= y <= 2040 for y in selected):
        raise ValueError("years must contain integers within 2016-2040.")
    if any(b <= a for a, b in zip(selected, selected[1:])):
        raise ValueError("years must be unique and strictly increasing.")
    return tuple(map(int, selected))


# Construye coberturas anuales de HPV separando la historia del escenario fijo.
def build_annual_coverages(coverage, *, scenario: str, years=VACCINATION_YEARS):
    """historical_then_fixed: historia hasta 2023; fixed: cobertura fija desde 2016."""
    selected_years = _vaccination_years(years)
    if scenario not in ("historical_then_fixed", "fixed"):
        raise ValueError("scenario must be historical_then_fixed or fixed.")
    try:
        female, male = coverage
    except (TypeError, ValueError) as exc:
        raise ValueError("coverage must be a female/male pair.") from exc
    female, male = select_coverages(female=female, male=male)
    cf = np.full(len(selected_years), female, dtype=float)
    cm = np.full(len(selected_years), male, dtype=float)
    if scenario == "historical_then_fixed":
        for index, year in enumerate(selected_years):
            if year <= 2023:
                cf[index] = HISTORICAL_FEMALE[year-2016]
                cm[index] = HISTORICAL_MALE[year-2016]
    return cf, cm


# Selecciona el escenario HPV y convierte sus coberturas con la funcion compartida.
def vaccination_schedule(*, scenario: str, case=None, female=None, male=None,
                         years=VACCINATION_YEARS, target_years: float = 1.0) -> VaccinationSchedule:
    """Devuelve coberturas y k_f/k_m anuales; no integra ni importa modelos."""
    selected = select_coverages(case, female=female, male=male)
    selected_years = _vaccination_years(years)
    if isinstance(target_years, (bool, np.bool_, str, bytes)) or not np.isscalar(target_years) or not np.isrealobj(target_years):
        raise ValueError("target_years must be a finite positive real scalar.")
    cf, cm = build_annual_coverages(selected, scenario=scenario, years=selected_years)
    kf = coverage_to_rate(cf, target_years)
    km = coverage_to_rate(cm, target_years)
    metadata = {
        "coverage_units": "dimensionless", "rate_units": "year^-1",
        "formula": "-ln(1-coverage)/target_years",
        "selection_source": "F_Set_EsqVac.m cases 0..6" if case is not None else "custom coverage",
        "historical_source": HISTORICAL_SOURCE if scenario == "historical_then_fixed" else None,
        "historical_discrepancy": HISTORICAL_DISCREPANCY if scenario == "historical_then_fixed" else None,
        "historical_years_used": tuple(y for y in selected_years if y <= 2023) if scenario == "historical_then_fixed" else (),
        "calendar_policy": "unique increasing integer years within 2016-2040; no extrapolation",
    }
    return VaccinationSchedule(selected_years, cf, cm, kf, km, scenario, selected,
                               float(target_years), metadata)

# # END # #