"""
    SBS - 22/10/2026 - 28/10/2026

    CONDICIONES INICIALES DEL MODELO Tr0

    Construye las CIs de los nueve compartimentos epidemiológicos de Tr0 a partir de la 
    parametrización centralizada, conservando los procedimientos originales de MATLAB.

    Componentes:
        Tr0InitialConditions: almacena las CIs.
        initial_conditions(): calcula y organiza los valores iniciales.
        state: devuelve el vector de estado en el orden del modelo.

    Consideraciones:
        Conserva la normalización poblacional y supone vacunación y recuperación iniciales 
        nulas. No incorpora las CIs de progresión del modelo de nueve estados.

    Origen:
        MATLAB: main_A2.m.

    Integración:
        Proporciona el estado inicial utilizado para ejecutar
        las simulaciones del modelo Tr0.
"""

from dataclasses import dataclass       # Agrupa las CIs propias de Tr0.
import numpy as np                      # Construye el vector numérico de estados.
from hpv.data import CalculatedDataset  # Recibe los resultados de la parametrización centralizada.

COMPARTMENTS = ("Sf", "Vf", "If", "Rf", "Cf", "Sm", "Vm", "Im", "Rm")      # Orden de los nueve estados de Tr0: femeninos y masculinos.
SOURCE = "Matlab/2 - A2_267-Mex/B2 - Parametrización revisada/main_A2.m"   # Procedencia del procedimiento original; no carga este archivo.

# Impide reasignar los atributos de la instancia después de construirla.
@dataclass(frozen=True)
# Almacena poblaciones totales y compartimentos iniciales en escala normalizada.
class Tr0InitialConditions:
    N0F: float
    N0M: float
    S0F: float
    V0F: float
    I0F: float
    R0F: float
    C0F: float
    S0M: float
    V0M: float
    I0M: float
    R0M: float

    # Permite consultar el vector inicial como un atributo calculado.
    @property
    # Construye una copia nueva del vector en el orden requerido por las ecuaciones.
    def state(self) -> np.ndarray:
        """Vector nuevo de cantidades normalizadas, sin compartir un arreglo modificable."""
        return np.array([self.S0F, self.V0F, self.I0F, self.R0F, self.C0F,
                         self.S0M, self.V0M, self.I0M, self.R0M], dtype=float)

# Adapta las entradas centrales a los compartimentos y supuestos iniciales originales de Tr0.
def initial_conditions(general: CalculatedDataset) -> Tr0InitialConditions:
    """
    Reutiliza las prevalencias centrales; fija V/R en cero y omite L/H para Tr0.

    C0F=(0.530*60)/100000 e I0F/I0M ya están calculados o establecidos
    en la base centralizada (R521, R520, R523). No duplica datos originales.
    main_A2 utiliza N0F=N0M=1 y vacunación inicial nula en todos los escenarios.
    """
    year = general.at_year(2022)                            # Selecciona los parámetros anuales de referencia, sin recalcularlos.
    N0F, N0M = float(year.pf["N0F"]), float(year.pm["N0M"]) # Cada población se normaliza por separado a uno.
    I0F = float(general.initial_conditions.pf["CI_If"])     # Proporción femenina inicial con HPV suministrada por la base central.
    I0M = float(general.initial_conditions.pm["CI_Im"])     # Proporción masculina inicial con HPV suministrada por la base central.
    C0F = float(general.initial_conditions.pf["CI_C"])      # Proporción inicial de CC calculada en la parametrización central.
    V0F = V0M = R0F = R0M = 0.0                             # Supuesto original: sin vacunados ni recuperados al inicio.
    S0F = N0F - V0F - I0F - R0F - C0F                       # Susceptibles femeninos como remanente del total normalizado.
    S0M = N0M - V0M - I0M - R0M                             # Susceptibles masculinos como remanente del total normalizado.
    return Tr0InitialConditions(N0F, N0M, S0F, V0F, I0F, R0F, C0F,
                                S0M, V0M, I0M, R0M)

# # END # #