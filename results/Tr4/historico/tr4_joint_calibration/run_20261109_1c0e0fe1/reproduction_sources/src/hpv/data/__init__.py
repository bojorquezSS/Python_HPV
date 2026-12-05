"""
  SBS - 21/10/2026-27/10/2026


  BASE CENTRALIZADA DE DATOS Y PARÁMETROS HPV

  Organiza las entradas, los cálculos y los resultados generales
  de la parametrización del modelo HPV.

    - inputs: Reúne datos originales, constantes y configuraciones.
    - schema: Define las estructuras de datos y metadatos.
    - provenance: Documenta fuentes, unidades y discrepancias.
    - recalculate: Coordina los cálculos y proyecciones hasta 2040.
    - calculated: Almacena resultados y permite consultarlos por año.
    - model_parameters: Organiza parámetros específicos de cada modelo.

  Alcance epidemiológico declarado por la investigadora:
    - Población de referencia del estudio: 15-49 años.
    - Genotipo de interés: HPV16.
    - Las bases de datos originales contienen la documentación de las
      poblaciones y los criterios de selección utilizados. Los datos
      epidemiológicos y las CI se emplean conforme a los supuestos de
      población de referencia definidos para el estudio.
    Este alcance declarado no equivale a verificar directamente cada serie.
    No se afirma que todos los conteos originales estén filtrados a HPV16
    cuando esa selección no está demostrada en los datos o el código disponible.

  Los cálculos se basan en los archivos originales de MATLAB,
  principalmente de las carpetas 4 y 9.

  Este módulo no simula los modelos ni calibra automáticamente
  los coeficientes de transmisión.

  NOTA: Los cálculos proceden de la parametrización original de MATLAB.
        Este módulo organiza entradas y resultados, pero no ejecuta
        simulaciones ni calibra los modelos epidemiológicos.
        
"""

from .inputs import original_dataset
from .recalculate import recalculate
from .schema import InputDataset, Metadata, YearParameters
from .calculated import CalculatedDataset
from .model_parameters import ModelParameters

__all__ = [
    "original_dataset",
    "recalculate",
    "InputDataset",
    "CalculatedDataset",
    "Metadata",
    "YearParameters",
    "ModelParameters",
]


# # END # #