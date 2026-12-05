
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

# Shared model vaccination policy. Raw vaccination_schedule remains unweighted.
VACCINATION_FORMULATIONS = ("weighted_rate", "weighted_coverage")
VACCINATION_POPULATIONS = ("quinquenio_15_19", "poblacion_total")

def female_coverage_and_rate(coverage, weight, target_years=1., *, formulation="weighted_coverage"):
    """Match the validated Tr0 convention without importing or modifying Tr0.

    weighted_rate: k=w*coverage_to_rate(c,T).
    weighted_coverage: c_eff=w*c; k=coverage_to_rate(c_eff,T).
    k is used directly in q_V=k*Sf; there is no subsequent population weight.
    """
    if formulation not in VACCINATION_FORMULATIONS:
        raise ValueError("Invalid vaccination_formulation")
    c, w = np.broadcast_arrays(np.asarray(coverage, float), np.asarray(weight, float))
    if not np.isfinite(c).all() or np.any((c < 0) | (c >= 1)):
        raise ValueError("Coverage must satisfy 0 <= c < 1")
    if not np.isfinite(w).all() or np.any((w < 0) | (w > 1)):
        raise ValueError("Population weights must satisfy 0 <= w <= 1")
    if formulation == "weighted_coverage":
        effective = w * c
        rate = coverage_to_rate(effective, target_years)
    else:
        rate = coverage_to_rate(c, target_years) * w
        effective = np.where(w == 1, c, -np.expm1(-rate * target_years))
    return effective, rate


def vaccination_population_weights(general, population="quinquenio_15_19"):
    if not isinstance(population,str) or population not in VACCINATION_POPULATIONS:
        raise ValueError("vaccination_population must be quinquenio_15_19 or poblacion_total.")
    years=np.asarray(general.projections.years)
    if not np.array_equal(years,np.arange(2016,2041)):
        raise ValueError("Vaccination population requires the 2016-2040 calendar.")
    if population=="poblacion_total":
        return np.ones(25)
    inputs=getattr(general,"inputs",None)
    if inputs is None:
        raise ValueError("Quinquennial vaccination requires the central demographic inputs.")
    if not np.array_equal(inputs.configurations["demography_years"],years):
        raise ValueError("Vaccination demographic years must align with the parameter calendar.")
    populations=inputs.original_data["demography"]
    young,total=(np.array(populations[key],dtype=float,copy=True) for key in ("P15_19_f","Nf_datos"))
    if any(x.shape!=(25,) or not np.all(np.isfinite(x)) or np.any(x<=0) for x in (young,total)) or np.any(young>total):
        raise ValueError("Positive finite aligned populations with P15_19_f <= Nf_datos required.")
    return young/total

def annual_vaccination_nodes(years, *, vaccination_formulation="weighted_coverage",
                             vaccination_population="quinquenio_15_19",
                             schedule=None, demographic_inputs=None, quinquennia=("15_19",),
                             coverage_by_group=None):
    """Canonical annual Tr4 vaccination parameters; no epidemiological fitting.

    Match coverage and CONAPO populations by calendar year, then convert once.
    Historical replay must request weighted_rate explicitly. Returned k_f is
    ready for the unchanged model flow k_f*Sf.
    """
    from hpv.parameters.demography import original_inputs
    from hpv.utils.vaccination import vaccination_schedule
    years = np.asarray(years)
    if (years.ndim != 1 or not len(years) or not np.issubdtype(years.dtype, np.integer)
            or np.any(np.diff(years) <= 0) or np.any((years < 2016) | (years > 2040))):
        raise ValueError("Expected increasing integer vaccination years within 2016-2040")
    if vaccination_population not in VACCINATION_POPULATIONS:
        raise ValueError("Invalid vaccination_population")
    demo = original_inputs() if demographic_inputs is None else demographic_inputs
    indices = np.searchsorted(demo.years, years)
    if np.any(indices >= len(demo.years)) or not np.array_equal(demo.years[indices], years):
        raise ValueError("CONAPO population calendar differs")
    young, total = (np.asarray(demo.pob[key], float)[indices] for key in ("P15_19_f", "Nf_datos"))
    if (not np.isfinite(young).all() or not np.isfinite(total).all()
            or np.any(young <= 0) or np.any(total <= 0) or np.any(young > total)):
        raise ValueError("Invalid annual CONAPO female populations")
    weights = young / total if vaccination_population == "quinquenio_15_19" else np.ones(len(years))
    if schedule is None:
        schedule = vaccination_schedule(scenario="historical_then_fixed", case=0, years=years, target_years=1.)
    if not np.array_equal(schedule.years, years) or schedule.target_years != 1.:
        raise ValueError("Tr4 vaccination requires aligned annual coverage and T=1 year")
    coverage = np.asarray(schedule.coverage_f, float)
    if coverage.shape != years.shape:
        raise ValueError("Coverage must align with vaccination years")
    groups = tuple(quinquennia)
    if not groups or len(set(groups)) != len(groups):
        raise ValueError("Quinquennia must be nonempty and unique")
    if groups == ("15_19",) and coverage_by_group is None:
        effective, rates = female_coverage_and_rate(coverage, weights, 1., formulation=vaccination_formulation)
        legacy_effective, legacy_rates = female_coverage_and_rate(coverage, weights, 1., formulation="weighted_rate")
    else:
        if vaccination_population != "quinquenio_15_19":
            raise ValueError("Multiple age groups require population weighting")
        if coverage_by_group is None or set(coverage_by_group) != set(groups):
            raise ValueError("Explicit annual coverage is required for every selected quinquennium")
        contributions, legacy, group_weights = [], [], []
        for group in groups:
            if group not in ("15_19", "20_24", "25_29", "30_34", "35_39", "40_44", "45_49"):
                raise ValueError("Invalid female quinquennium")
            key = "P" + group + "_f"
            if key not in demo.pob:
                raise ValueError("Missing annual CONAPO population: " + key)
            population = np.asarray(demo.pob[key], float)[indices]
            if not np.isfinite(population).all() or np.any(population < 0) or np.any(population > total):
                raise ValueError("Invalid age-group population")
            group_coverage = np.asarray(coverage_by_group[group], float)
            if group_coverage.shape != years.shape:
                raise ValueError("Each age-group coverage must have one value per year")
            group_weight = population / total
            c_eff, _ = female_coverage_and_rate(group_coverage, group_weight, formulation="weighted_coverage")
            _, old_rate = female_coverage_and_rate(group_coverage, group_weight, formulation="weighted_rate")
            contributions.append(c_eff); legacy.append(old_rate); group_weights.append(group_weight)
        if np.any(np.sum(group_weights, axis=0) > 1):
            raise ValueError("Selected population shares exceed one")
        combined = np.sum(contributions, axis=0)
        combined_rate = coverage_to_rate(combined, 1.)
        legacy_rates = np.sum(legacy, axis=0)
        legacy_effective = -np.expm1(-legacy_rates)
        if vaccination_formulation == "weighted_coverage":
            effective, rates = combined, combined_rate
        elif vaccination_formulation == "weighted_rate":
            effective, rates = legacy_effective, legacy_rates
        else:
            raise ValueError("Invalid vaccination_formulation")
    return dict(years=years.copy(), P15_19_f=young.copy(), P15_49_f=total.copy(), weights=weights,
                coverage_f=coverage.copy(), effective_coverage_f=effective, k_f=rates,
                k_f_unweighted=np.asarray(schedule.k_f).copy(), k_f_weighted_rate=legacy_rates,
                effective_coverage_weighted_rate=legacy_effective, k_m=np.asarray(schedule.k_m).copy(),
                target_years=1., vaccination_formulation=vaccination_formulation, quinquennia=groups)




def demographic_inputs_from_general(general):
    """Use the caller's demographic data, including explicit custom datasets."""
    from types import SimpleNamespace
    inputs = getattr(general, "inputs", None)
    if inputs is None:
        return None
    return SimpleNamespace(years=inputs.configurations["demography_years"],
                           pob=inputs.original_data["demography"])
