"""
    SBS - 22/10/2026 - 28/10/2026

    ESCENARIOS DE VACUNACIÓN DEL MODELO Tr0

    Conserva las coberturas de los siete escenarios de Tr0 y adapta la tasa
    femenina al peso poblacional de Tr4, con referencia fija de 2022.

    Componentes:
        VaccinationScenario: organiza las coberturas y tasas.
        vaccination_scenario(): selecciona el escenario y calcula
        las tasas de vacunación correspondientes.

    Consideraciones:
        Distingue entre cobertura y tasa de vacunación.
        Selecciona ponderación de tasa (histórica) o cobertura (nueva).
        Reutiliza coverage_to_rate() y los pesos CONAPO, sin modificar Tr4.
        Conserva aparte la cobertura original y la cobertura efectiva equivalente.

    Origen:
        MATLAB: F_Set_EsqVac.m.

    Integración:
        Proporciona los escenarios de vacunación utilizados
        en las simulaciones del modelo Tr0.
"""
from dataclasses import dataclass                   # Agrupa las opciones del escenario seleccionado.
import numpy as np                                  # Reconoce tipos enteros y booleanos de NumPy al validar el caso.
from hpv.utils.vaccination import coverage_to_rate, select_coverages, vaccination_schedule
from hpv.utils.vaccination import (vaccination_population_weights, female_coverage_and_rate,
    annual_vaccination_nodes, demographic_inputs_from_general)

# Coberturas femeninas y masculinas adimensionales de los siete casos originales de F_Set_EsqVac.m.
VACCINATION_POPULATIONS = ("quinquenio_15_19", "poblacion_total")
COVERAGE_SOURCES = ("scenario", "historical_2022")
VACCINATION_FORMULATIONS = ("weighted_rate", "weighted_coverage")


def with_vaccination_formulation(schedule, *, formulation, target_years=1.):
    """Adapta un calendario Tr0 existente desde c y w originales, no desde k ponderada.

    Conserva los datos y tasas masculinas; no modifica el calendario de entrada.
    """
    effective, rate = female_coverage_and_rate(schedule["coverage_f"], schedule["population_weight"],
        target_years, formulation=formulation)
    return dict(schedule, kF=rate.copy(), effective_coverage_f=effective.copy(),
                vaccination_formulation=formulation)

# Impide reasignar los atributos del escenario después de construirlo.
@dataclass(frozen=True)
# Conserva el caso, las coberturas, las tasas y el periodo objetivo específicos de Tr0.
class VaccinationScenario:
    case: int
    coverage_f: float   # Cobertura original de niñas, adimensional; no cobertura femenina agregada.
    coverage_m: float   # Proporción objetivo de vacunación masculina.
    kF: float           # Tasa constante de vacunación femenina, en años^-1.
    kM: float           # Tasa constante de vacunación masculina, en años^-1.
    target_years: float # Periodo en años utilizado para convertir cobertura a tasa; no define un calendario de activación.
    vaccination_population: str = "poblacion_total"
    coverage_source: str = "scenario"
    population_weight: float = 1.0
    effective_coverage_f: float = 0.0
    original_kF: float = 0.0
    reference_year: int = 2022
    female_source: str = "F_Set_EsqVac.m; hypothetical scenario"
    vaccination_formulation: str = "weighted_rate"

# Selecciona un caso original de Tr0 y convierte sus coberturas en tasas mediante la utilidad compartida.
def vaccination_scenario(case: int = 0, target_years: float = 1.0, *, general=None,
                         vaccination_population="quinquenio_15_19",
                         coverage_source="scenario", vaccination_formulation="weighted_coverage") -> VaccinationScenario:
    """Referencia fija 2022; ambas conversiones se seleccionan explícitamente.

    Conserva coverage_f como entrada de niñas. La cobertura agregada equivalente
    es 1-(1-coverage_f)**w para weighted_rate y coverage_f*w para weighted_coverage.
    No divide el quinquenio entre cinco.
    historical_2022 selecciona el dato histórico en el caso 1 (referencia 2022).
    Los demás casos conservan su identidad de escenarios, incluido el control.
    No construye una parametrización temporal.
    poblacion_total permite reproducir las tasas anteriores sin general.
    """
    # Exige un caso entero de 0 a 6 y excluye booleanos.
    if isinstance(case, (bool, np.bool_)) or not isinstance(case, (int, np.integer)) or not 0 <= case <= 6:
        raise ValueError("case must be an integer from 0 to 6.")
    if vaccination_population not in VACCINATION_POPULATIONS:
        raise ValueError("Invalid vaccination_population.")
    if coverage_source not in COVERAGE_SOURCES:
        raise ValueError("coverage_source must be scenario or historical_2022.")
    if coverage_source == "historical_2022" and case != 1:
        raise ValueError("historical_2022 requires case=1; other cases are explicit scenarios.")
    cf, cm = select_coverages(case)
    source = "F_Set_EsqVac.m; hypothetical scenario (48% is not the historical 48.01%)"
    if coverage_source == "historical_2022":
        schedule = vaccination_schedule(scenario="historical_then_fixed", case=case,
                                        years=(2022,), target_years=target_years)
        cf = float(schedule.coverage_f[0])
        source = schedule.metadata["historical_source"]
    if general is None and vaccination_population != "poblacion_total":
        raise ValueError("Quinquennial vaccination requires the central demographic inputs.")
    annual = vaccination_schedule(scenario="fixed", female=cf, male=cm, years=(2022,), target_years=target_years)
    nodes = annual_vaccination_nodes(np.array([2022]), schedule=annual,
        demographic_inputs=demographic_inputs_from_general(general),
        vaccination_population=vaccination_population, vaccination_formulation=vaccination_formulation)
    original_kf, km = nodes["k_f_unweighted"][0], nodes["k_m"][0]
    weight = float(nodes["weights"][0])
    effective, kf = nodes["effective_coverage_f"][0], nodes["k_f"][0]
    effective, kf = float(effective), float(kf)
    if not 0 <= effective < 1:
        raise ValueError("Effective female coverage must satisfy 0 <= c < 1.")
    return VaccinationScenario(int(case), cf, cm, kf, float(km), float(target_years),
                               vaccination_population, coverage_source, weight, effective,
                               float(original_kf), 2022, source, vaccination_formulation)

# # END # #
