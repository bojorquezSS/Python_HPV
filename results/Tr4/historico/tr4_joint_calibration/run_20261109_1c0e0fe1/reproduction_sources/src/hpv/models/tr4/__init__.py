
"""
    SBS - 22/10/2026 - 29/10/2026

    PAQUETE DEL MODELO EPIDEMIOLÓGICO Tr4

    Agrupa los componentes del modelo Tr4 para representar
    la transmisión de HPV y la progresión hacia CC.

    Componentes:
        parameters: parametrización epidemiológica.
        initial_conditions: condiciones iniciales.
        equations: ecuaciones diferenciales del modelo.

    Consideraciones:
        Utiliza ocho compartimentos epidemiológicos y
        adapta las ecuaciones de MATLAB con tasas centrales
        y betas calculadas de forma optativa para HPV.

    Integración:
        Expone las clases y funciones principales del modelo
        para facilitar su utilización desde otros módulos.
"""

from .parameters import Tr4Parameters, Tr4ParameterSeries, Tr4BetaSeries, calculate_beta_for_tr4, adapt_parameters             # Clases y funciones para la parametrización epidemiológica.
from .initial_conditions import COMPARTMENTS, Tr4InitialConditions, initial_conditions  # CIs y orden de los compartimentos del modelo.
from .equations import derivatives, rhs                                                 # Funciones que calculan las ecuaciones diferenciales.
from .parameters import VACCINATION_POPULATIONS, vaccination_population_weights

# Elementos públicos disponibles al importar el paquete Tr4.
__all__ = ["Tr4Parameters", "Tr4ParameterSeries", "Tr4BetaSeries", "calculate_beta_for_tr4", "adapt_parameters",
           "COMPARTMENTS", "Tr4InitialConditions", "initial_conditions",
           "derivatives", "rhs", "VACCINATION_POPULATIONS", "vaccination_population_weights"]

# # END # #
