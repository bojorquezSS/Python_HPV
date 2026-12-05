"""
    SBS - 21/10/2026-27/10/2026

    ORGANIZACIÓN Y SELECCIÓN ANUAL DE PARÁMETROS HPV (pon otro titulo)

    Define un contenedor para identificar un modelo y agrupar 
    sus parámetros junto con sus metadatos. 
    No calcula esos parámetros ni realiza calibraciones.

    Contenedor reservado. No se implementa calibración de modelos ni estimación de beta.
"""

from dataclasses import dataclass, field  # Herramientas para definir la clase y sus diccionarios predeterminados.
from .schema import Metadata              # Estructura para describir la procedencia y unidades de cada parámetro.

# Contenedor editable; no selecciona, calcula ni valida parámetros automáticamente.
@dataclass
class ModelParameters:
    model_name: str                                             # Identifica el modelo; la clase no comprueba su correspondencia con los valores.
    values: dict[str, float] = field(default_factory=dict)      # Parámetros escalares por nombre; crea un diccionario nuevo si se omite el argumento.
    metadata: dict[str, Metadata] = field(default_factory=dict) # Descripciones por nombre; no comprueba que sus claves coincidan con values.

# # END # #