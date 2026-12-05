
"""
    SBS - 22/10/2026 - 29/10/2026

    CONDICIONES INICIALES DEL MODELO Tr8

    Construye las CIs de los nueve
    compartimentos epidemiológicos de Tr8 a partir
    de la base centralizada revisada de 2016.

    Componentes:
        Tr8InitialConditions: almacena las CIs.
        initial_conditions(): calcula y organiza los valores iniciales.
        MaleInitialPolicy: define la variante de población masculina.

    Consideraciones:
        Conserva la normalización y el orden de los estados:
        Sf, Vf, If, L, H, Cf, Sm, Vm, Im.

        Permite dos variantes para los susceptibles masculinos:
        matlab_original: Sm = N0M - Im.
        population_consistent: Sm = N0M - Vm - Im.

        Mantiene explícita la selección de la variante,
        sin modificar los balances originales de MATLAB.

    Integración:
        Proporciona el estado inicial utilizado para
        las simulaciones del modelo Tr8.
"""
from dataclasses import dataclass       # Agrupa las CIs específicas de Tr8.
from enum import Enum                   # Define las dos políticas de construcción del estado masculino.
import numpy as np                      # Construye el vector numérico y comprueba su finitud.
from hpv.data import CalculatedDataset  # Recibe los resultados de la parametrización centralizada.

COMPARTMENTS = ("Sf", "Vf", "If", "L", "H", "Cf", "Sm", "Vm", "Im")  # Orden: susceptibles, vacunadas, HPV femenino, lesiones L/H, CC, susceptibles, vacunados y HPV masculinos.
SOURCE = "Matlab/10 - Trs/Set_CI.m"                                  # Referencia del procedimiento original; no carga este archivo.

# Define la reproducción original y la alternativa explícita para el balance masculino.
class MaleInitialPolicy(str, Enum):
    """La variante original es la referencia; la alternativa nunca se aplica de forma implícita."""
    MATLAB_ORIGINAL = "matlab_original"
    POPULATION_CONSISTENT = "population_consistent"

# Impide reasignar los atributos después de construir la instancia.
@dataclass(frozen=True)
# Almacena los nueve estados normalizados, la política masculina y sus notas de procedencia.
class Tr8InitialConditions:
    year: int                  # Año de las condiciones centrales; esta construcción exige 2016.
    N0F: float                 # Total femenino normalizado a uno en la referencia original.
    N0M: float                 # Total masculino declarado, normalizado por separado a uno en la referencia.
    values: tuple[float, ...]  # Cantidades adimensionales en el orden de COMPARTMENTS.
    male_policy: MaleInitialPolicy
    notes: str
    units: str = "normalized persons"
    source: str = "central revised 2016 CI; Tr8 order from Set_Compartimentos0Mod.m"

    # Expone un resultado calculado como atributo de consulta.
    @property
    # Construye un arreglo nuevo con los nueve compartimentos en el orden de Tr8.
    def state(self) -> np.ndarray:
        return np.array(self.values, dtype=float)

    # Expone un resultado calculado como atributo de consulta.
    @property
    # Suma los estados masculinos realmente incluidos en el vector inicial.
    def male_population(self) -> float:
        return sum(self.values[6:])  # Suma Sm+Vm+Im sin renormalizar.

    # Expone un resultado calculado como atributo de consulta.
    @property
    # Cuantifica la diferencia entre la suma masculina real y el total declarado.
    def male_balance_error(self) -> float:
        """Suma masculina inicial real menos N0M declarado; no se normaliza silenciosamente."""
        return self.male_population - self.N0M

    # Expone un resultado calculado como atributo de consulta.
    @property
    # Calcula susceptibles masculinos con la expresión original, sin descontar Vm.
    def original_Sm(self) -> float:
        return self.N0M - self.values[8]

    # Expone un resultado calculado como atributo de consulta.
    @property
    # Calcula susceptibles masculinos descontando vacunados e infectados.
    def consistent_Sm(self) -> float:
        return self.N0M - (self.values[7] + self.values[8])

# Construye las condiciones centrales de 2016 con la política masculina seleccionada explícitamente.
def initial_conditions(general: CalculatedDataset, *,
                       male_policy: MaleInitialPolicy | str = MaleInitialPolicy.MATLAB_ORIGINAL
                       ) -> Tr8InitialConditions:
    """
    Utiliza solo entradas centrales de 2016 y registra explícitamente la construcción masculina.

    Set_CI original evalúa n==7 dentro de la rama Tr4/Tr6/Tr8; por ello Tr8 utiliza
    Sm=N0M-Im aunque incluye Vm en el vector. En las entradas revisadas originales,
    CI_Vm=0 oculta el desbalance. MATLAB_ORIGINAL no corrige esa expresión.
    POPULATION_CONSISTENT es una alternativa voluntaria explícita: Sm=N0M-(Vm+Im).
    Las entradas faltantes generan un error, sin reproducir la sustitución silenciosa por cero de Set_X0.
    """
    policy = MaleInitialPolicy(male_policy)  # Valida la opción; por defecto conserva matlab_original.
    ci = general.initial_conditions  # Reutiliza las condiciones centrales ya calculadas, sin importar prevalencias antiguas.
    # Exige el año de referencia para el que se verificó la construcción revisada.
    if ci.year != 2016:
        raise ValueError("Tr8 revised initial conditions are only validated for 2016.")
    year = general.at_year(ci.year)  # Selecciona los totales correspondientes al año de referencia.
    nf, nm = float(year.pf["N0F"]), float(year.pm["N0M"])
    # Recupera de la base central los estados femeninos, incluida la vacunación inicial.
    vf, infected, low, high, cancer = (float(ci.pf[n]) for n in ("CI_Vf", "CI_If", "CI_L", "CI_H", "CI_C"))
    vm, im = float(ci.pm["CI_Vm"]), float(ci.pm["CI_Im"])                       # Recupera vacunados e infectados masculinos; no impone Vm=0.
    sf = nf - (vf + infected + low + high + cancer)                             # Descuenta vacunadas, HPV, lesiones y CC del total femenino.
    sm = nm-im if policy is MaleInitialPolicy.MATLAB_ORIGINAL else nm-(vm+im)   # Con Vm distinto de cero, solo la alternativa explícita conserva Sm+Vm+Im=N0M.
    state = (sf, vf, infected, low, high, cancer, sm, vm, im)                   # Incluye ambos sexos vacunados, sin añadir compartimentos de otros modelos.
    # Rechaza estados no finitos y balances con susceptibles negativos.
    if not np.all(np.isfinite(state)) or sf < 0 or sm < 0:
        raise ValueError("Invalid central initial conditions for Tr8.")
    notes = (f"{SOURCE}: original Sm=N0M-Im; consistent Sm=N0M-(Vm+Im). "
             f"Selected {policy.value}; initial Vm={vm}. "
             + ("Original male total is N0M+Vm; no renormalization."
                if policy is MaleInitialPolicy.MATLAB_ORIGINAL
                else "Explicit alternative construction preserving the male population sum."))
    return Tr8InitialConditions(ci.year, nf, nm, state, policy, notes)

# # END # #