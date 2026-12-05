"""
    SBS - 22/10/2026 - 29/10/2026

    CONDICIONES INICIALES DEL MODELO Tr4

    Construye las CIs de los ocho
    compartimentos epidemiológicos de Tr4 a partir de
    la base centralizada revisada.

    Componentes:
        Tr4InitialConditions: almacena las CIs.
        initial_conditions(): calcula y organiza los valores iniciales.
        state: devuelve el vector de estado en el orden del modelo.

    Consideraciones:
        Conserva el año de referencia, originalmente 2016,
        y la normalización poblacional.

        Mantiene la vacunación femenina y calcula los
        susceptibles mediante los balances propios de Tr4,
        sin incorporar vacunación masculina ni importar
        las prevalencias históricas anteriores a la revisión.

    Integración:
        Proporciona el estado inicial utilizado para
        las simulaciones del modelo Tr4.
"""
from dataclasses import dataclass       # Agrupa las CIs específicas de Tr4.
import numpy as np                      # Construye el vector de estados y comprueba su finitud.
from hpv.data import CalculatedDataset  # Recibe las CIs de la base centralizada revisada.

COMPARTMENTS = ("Sf", "Vf", "If", "L", "H", "Cf", "Sm", "Im")  # Orden de los ocho estados: susceptibles, vacunadas, HPV, lesiones L/H, CC y estados masculinos.

# Impide reasignar los atributos después de construir la instancia.
@dataclass(frozen=True)
# Conserva el año, las poblaciones normalizadas y el vector inicial de Tr4.
class Tr4InitialConditions:
    year: int                   # Año de las condiciones centrales; 2016 en las entradas originales revisadas.
    N0F: float                  # Población femenina inicial normalizada a uno en la referencia original.
    N0M: float                  # Población masculina inicial normalizada por separado a uno.
    values: tuple[float, ...]   # Cantidades adimensionales en el orden de COMPARTMENTS.
    units: str = "normalized persons"
    source: str = "central progression initial conditions; Tr4 Set_CI.m ordering"

    # Expone el vector numérico mediante un atributo calculado.
    @property
    # Devuelve un arreglo nuevo para no compartir un estado modificable entre llamadas.
    def state(self) -> np.ndarray:
        return np.array(self.values, dtype=float)

# Construye los ocho estados con las condiciones centrales y los balances propios de Tr4.
def initial_conditions(general: CalculatedDataset) -> Tr4InitialConditions:
    """
    Conserva el año y la escala de las condiciones centrales y los balances originales de susceptibles de Tr4.

    Sin compartimento masculino vacunado: Sm=N0M-Im (Set_CI.m), no CI_Sm central
    si un escenario introduce CI_Vm. Conserva la vacunación femenina, a diferencia de Tr0.
    Las entradas faltantes generan un error; no reproduce la sustitución silenciosa por cero de Set_X0 de MATLAB.
    """
    ci = general.initial_conditions                         # Reutiliza resultados centrales ya calculados.
    year = general.at_year(ci.year)                         # Selecciona los totales del año de las CIs, sin fijarlo de nuevo.
    nf, nm = float(year.pf["N0F"]), float(year.pm["N0M"])
    vf, infected, low, high, cancer = (float(ci.pf[n]) for n in
                                     ("CI_Vf", "CI_If", "CI_L", "CI_H", "CI_C"))
    im = float(ci.pm["CI_Im"])                              # Cantidad masculina inicial con HPV proporcionada por la base central.
    sf = nf - (vf + infected + low + high + cancer)         # Balance femenino: descuenta vacunación, HPV, lesiones y CC.
    sm = nm - im                                            # Balance masculino: descuenta HPV.
    state = (sf, vf, infected, low, high, cancer, sm, im)   # Tr4.
    # Rechaza estados no finitos y balances que produzcan susceptibles negativos.
    if not np.all(np.isfinite(state)) or sf < 0 or sm < 0:
        raise ValueError("Invalid central initial conditions for Tr4.")
    return Tr4InitialConditions(ci.year, nf, nm, state)

# # END # #