"""
    SBS - 22/10/2026 - 28/10/2026

    ESCENARIOS DE VACUNACIÓN DEL MODELO Tr0

    Define los siete escenarios de vacunación del modelo Tr0,
    conservando las coberturas y procedimientos originales de MATLAB.

    Componentes:
        VaccinationScenario: organiza las coberturas y tasas.
        vaccination_scenario(): selecciona el escenario y calcula
        las tasas de vacunación correspondientes.

    Consideraciones:
        Distingue entre cobertura y tasa de vacunación.
        Convierte las coberturas en tasas anuales mediante
        hpv.utils.vaccination.coverage_to_rate(), considerando
        el periodo objetivo de vacunación.

    Origen:
        MATLAB: F_Set_EsqVac.m.

    Integración:
        Proporciona los escenarios de vacunación utilizados
        en las simulaciones del modelo Tr0.
"""
from dataclasses import dataclass                   # Agrupa las opciones del escenario seleccionado.
import numpy as np                                  # Reconoce tipos enteros y booleanos de NumPy al validar el caso.
from hpv.utils.vaccination import coverage_to_rate  # Reutiliza la conversión común y conserva la reexportación compatible.

# Coberturas femeninas y masculinas adimensionales de los siete casos originales de F_Set_EsqVac.m.
_COVERAGES = ((0, 0), (0.48, 0), (0.70, 0), (0.90, 0),
              (0.48, 0.20), (0.70, 0.40), (0.90, 0.90))

# Impide reasignar los atributos del escenario después de construirlo.
@dataclass(frozen=True)
# Conserva el caso, las coberturas, las tasas y el periodo objetivo específicos de Tr0.
class VaccinationScenario:
    case: int
    coverage_f: float   # Proporción objetivo de vacunación femenina, no porcentaje ni tasa.
    coverage_m: float   # Proporción objetivo de vacunación masculina.
    kF: float           # Tasa constante de vacunación femenina, en años^-1.
    kM: float           # Tasa constante de vacunación masculina, en años^-1.
    target_years: float # Periodo en años utilizado para convertir cobertura a tasa; no define un calendario de activación.

# Selecciona un caso original de Tr0 y convierte sus coberturas en tasas mediante la utilidad compartida.
def vaccination_scenario(case: int = 0, target_years: float = 1.0) -> VaccinationScenario:
    # Exige un caso entero de 0 a 6 y excluye booleanos.
    if isinstance(case, (bool, np.bool_)) or not isinstance(case, (int, np.integer)) or not 0 <= case <= 6:
        raise ValueError("case must be an integer from 0 to 6.")
    cf, cm = _COVERAGES[case]                          # Las coberturas pertenecen a los escenarios de Tr0; no se estiman desde la base centralizada.
    kf, km = coverage_to_rate([cf, cm], target_years)  # Aplica -ln(1-c)/T y delega la validación del periodo en la función común.
    return VaccinationScenario(int(case), cf, cm, float(kf), float(km), float(target_years))

# # END # #