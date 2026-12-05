
"""
    SBS - 22/10/2026 - 29/10/2026

    CONDICIONES INICIALES DEL MODELO Tr6

    Construye las CIs de los ocho compartimentos epidemiológicos de Tr6
    a partir de la base centralizada revisada.

    Componentes:
        Tr6InitialConditions: almacena las CIs.
        initial_conditions(): calcula y organiza los valores iniciales.
        state: devuelve el vector de estado en el orden del modelo.

    Consideraciones:
        Conserva el año de referencia, originalmente 2016, y la normalización poblacional.

        Mantiene las vacunadas iniciales y calcula los susceptibles mediante los balances propios de Tr6, 
        sin incorporar Vm ni utilizar las prevalencias históricas anteriores a la revisión.

    Integración:
        Proporciona el estado inicial utilizado para las simulaciones del modelo Tr6.
"""
from dataclasses import dataclass       # Agrupa las CIs específicas de Tr6.
import numpy as np                      # Construye el vector numérico y comprueba su finitud.
from hpv.data import CalculatedDataset  # Recibe las CIs de la parametrización centralizada.

COMPARTMENTS = ("Sf", "Vf", "If", "L", "H", "Cf", "Sm", "Im")  # Orden: susceptibles y vacunadas, HPV femenino, lesiones L/H, CC, susceptibles y HPV masculinos.

# Impide reasignar los atributos después de construir la instancia.
@dataclass(frozen=True)
# Conserva el año, las poblaciones normalizadas y los ocho estados iniciales de Tr6.
class Tr6InitialConditions:
    year: int                  # Año de las condiciones centrales; 2016 en las entradas originales revisadas.
    N0F: float                 # Total femenino normalizado a uno en la referencia original.
    N0M: float                 # Total masculino normalizado por separado a uno.
    values: tuple[float, ...]  # Cantidades adimensionales en el orden de COMPARTMENTS.
    units: str = "normalized persons"
    source: str = "central progression initial conditions; Tr6 Set_CI.m ordering"

    # Permite consultar el vector inicial como un atributo calculado.
    @property
    # Devuelve un arreglo nuevo sin compartir un estado modificable entre llamadas.
    def state(self) -> np.ndarray:
        return np.array(self.values, dtype=float)

# Construye los estados de Tr6 desde las condiciones centrales y sus balances poblacionales.
def initial_conditions(general: CalculatedDataset) -> Tr6InitialConditions:
    """
    Conserva el año y la escala centrales y los balances originales de susceptibles de Tr6.

    No hay compartimento masculino vacunado: Sm=N0M-Im (Set_CI.m), no CI_Sm central
    si un escenario introduce CI_Vm. Conserva la vacunación femenina, a diferencia de Tr0.
    Las entradas faltantes generan un error; no reproduce la sustitución silenciosa por cero de Set_X0 de MATLAB.
    """
    ci = general.initial_conditions  # Reutiliza resultados centrales calculados, sin importar las prevalencias históricas de MATLAB.
    year = general.at_year(ci.year)  # Selecciona los totales del año de referencia sin recalcularlos.
    nf, nm = float(year.pf["N0F"]), float(year.pm["N0M"])
    # Recupera vacunadas, HPV, lesiones L/H y CC femeninos; no impone vacunación inicial nula.
    vf, infected, low, high, cancer = (float(ci.pf[n]) for n in ("CI_Vf", "CI_If", "CI_L", "CI_H", "CI_C"))
    im = float(ci.pm["CI_Im"])                              # Cantidad masculina inicial con HPV suministrada por la base central.
    sf = nf - (vf + infected + low + high + cancer)         # Calcula susceptibles femeninos por diferencia respecto al total normalizado.
    sm = nm - im                                            # Balance masculino (Sin Vm).
    state = (sf, vf, infected, low, high, cancer, sm, im)   # No añade estados por omega: la pérdida de protección actúa en las ecuaciones.
    # Rechaza estados no finitos y balances que produzcan susceptibles negativos.
    if not np.all(np.isfinite(state)) or sf < 0 or sm < 0:
        raise ValueError("Invalid central initial conditions for Tr6.")
    return Tr6InitialConditions(ci.year, nf, nm, state)

# # END # #