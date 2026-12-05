
"""
    SBS - 22/10/2026 - 29/10/2026

    PAQUETE DEL MODELO EPIDEMIOLÓGICO Tr8

    Agrupa los componentes del modelo Tr8 para representar
    la transmisión de HPV, la progresión hacia CC,
    la vacunación de ambos sexos y la pérdida de protección.

    Componentes:
        parameters: parametrización epidemiológica y selección de omega.
        initial_conditions: CIs y variantes de población masculina.
        equations: ecuaciones diferenciales del modelo.

    Consideraciones:
        Utiliza nueve compartimentos epidemiológicos.

        Comparte la tasa anual omega y la eficacia eV entre ambos sexos. 

        No incorpora simulaciones, diagnósticos, calibración ni visualizaciones.

    Integración:
        Expone las clases y funciones principales del modelo 
        para facilitar su utilización desde otros módulos.
"""

from .parameters import (Tr8Parameters, Tr8ParameterSeries, Tr8BetaSeries, calculate_beta_for_tr8, OmegaSelection, adapt_parameters, select_omega) # Clases y funciones para la parametrización y selección de omega.
from .initial_conditions import (COMPARTMENTS, MaleInitialPolicy, Tr8InitialConditions, initial_conditions) # CIs, compartimentos y variantes de población masculina.
from .equations import derivatives, rhs                                                                     # Funciones que calculan las ecuaciones diferenciales.

# Elementos públicos disponibles al importar el paquete Tr8.
__all__ = ["Tr8Parameters", "Tr8ParameterSeries", "Tr8BetaSeries", "calculate_beta_for_tr8", "OmegaSelection", "adapt_parameters",
           "select_omega", "COMPARTMENTS", "MaleInitialPolicy", "Tr8InitialConditions",
           "initial_conditions", "derivatives", "rhs"]

# # END # #