
"""
    SBS - 22/10/2026

    INICIALIZACIÓN DEL MÓDULO DE UTILIDADES

    Reúne y expone las funciones auxiliares compartidas del proyecto,
    facilitando su importación desde otros módulos.

    Funciones disponibles:
        coverage_to_rate(): convierte cobertura a tasa de vacunación.
        select_coverages(): selecciona coberturas predefinidas o personalizadas.
        build_annual_coverages(): construye el calendario de coberturas HPV.
        vaccination_schedule(): devuelve coberturas y tasas anuales HPV.
        matlab_round(): aplica redondeo compatible con MATLAB.
        hex_to_rgb(): convierte colores hexadecimales a RGB.
        color_index(): calcula índices cíclicos para colores.
        select_color(): selecciona colores de una paleta.

    Consideraciones:
        Las importaciones numéricas no cargan Matplotlib ni
        seleccionan un backend gráfico.

    Integración:
        Centraliza el acceso a funciones comunes mediante hpv.utils.
"""

from .vaccination import (coverage_to_rate, COVERAGES, select_coverages,
                          build_annual_coverages, vaccination_schedule, VaccinationSchedule)                   # Conversión de cobertura a tasa.
from .numerics import matlab_round                          # Redondeo compatible con MATLAB.
from .colors import hex_to_rgb, color_index, select_color   # Operaciones con colores.

# Define las funciones públicas disponibles al importar desde hpv.utils.
__all__ = [
    "coverage_to_rate",
    "COVERAGES",
    "select_coverages",
    "build_annual_coverages",
    "vaccination_schedule",
    "VaccinationSchedule",
    "matlab_round",
    "hex_to_rgb",
    "color_index",
    "select_color"
]

# # END # #