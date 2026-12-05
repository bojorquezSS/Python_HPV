
"""
    SBS - 22/10/2026 - 29/10/2026

    PAQUETE DEL MODELO EPIDEMIOLÓGICO Tr6

    Agrupa los módulos del modelo Tr6 para representar la transmisión de HPV, 
    la progresión hacia CC y la pérdida de protección de la vacuna.

    Componentes:
        parameters: adapta la parametrización centralizada y selecciona la tasa omega.
        initial_conditions: construye los ocho estados iniciales.
        equations: calcula las ecuaciones diferenciales del modelo.

    Consideraciones:
        Conserva el orden de los compartimentos:
        Sf, Vf, If, L, H, Cf, Sm, Im.

        Incorpora el retorno de vacunadas a susceptibles
        mediante una tasa anual de pérdida de protección.
        No incluye vacunación masculina.

    Origen:
        MATLAB: 10 - Trs/main1_modelos_Tr.m y mod_Tr6HPV.m.

    Integración:
        Organiza los componentes necesarios para implementar
        y simular el modelo Tr6.
"""
from .parameters import (Tr6Parameters, Tr6ParameterSeries, Tr6BetaSeries, calculate_beta_for_tr6, OmegaSelection, adapt_parameters, select_omega) # Clases y funciones para la parametrización y selección de omega.
from .initial_conditions import COMPARTMENTS, Tr6InitialConditions, initial_conditions                      # CIs y orden de los compartimentos del modelo.
from .equations import derivatives, rhs                                                                     # Funciones que calculan las ecuaciones diferenciales.

# Elementos públicos disponibles al importar el paquete Tr6.
__all__ = ["Tr6Parameters", "Tr6ParameterSeries", "Tr6BetaSeries", "calculate_beta_for_tr6", "OmegaSelection", "adapt_parameters",
           "select_omega", "COMPARTMENTS", "Tr6InitialConditions",
           "initial_conditions", "derivatives", "rhs"]

# # END # #