"""

    SBS - 21/10/2026-26/10/2026

    Define las estructuras con las que organizamos las entradas y parte de la información del proyecto. 
    No contiene los datos numéricos originales ni las ecuaciones de HPV.

    Define la clase Metadata: qué campos puede contener una descripción.

"""
from dataclasses import dataclass # Permite crear clases destinadas principalmente a almacenar información organizada.
from typing import Any            # Indica que una variable o campo puede contener valores de diferentes tipos.

# Define cómo describimos una entrada o un parámetro
# Genera el constructor y evita reasignaciones ordinarias de los campos.
# No valida automáticamente tipos, unidades ni procedencia científica.
@dataclass(frozen=True)
class Metadata:
    matlab_name: str  # Nombre o expresión correspondiente en MATLAB.  
    source: str       # Archivo o fuente de procedencia.
    units: str        # Unidad del dato o parámetro descrito, como year^-1.

    years: tuple[int, ...] = () # Años asociados; vacío si no se especifican.
    classification: str = ""    # Clasificación del dato, por ejemplo, observado o supuesto.
    notes: str = ""             # Aclaraciones, supuestos o limitaciones.

    times: tuple[float, ...] = ()  # Tiempos de medición o ajuste.
    time_unit: str = ""            # Unidad de esos tiempos, como meses.

    # Identificadores o referencias documentadas.
    references: str = "Identifiers/comments preserved in source module and MATLAB snapshot."

# Contenedor editable de las entradas que construye original_dataset().
# Reúne datos originales, constantes, configuraciones y metadatos.
# No calcula parámetros, realiza copias ni valida automáticamente su contenido.
@dataclass
class InputDataset:
    original_data: dict[str, Any]  # Series y datos originales organizados por tema.
    constants: dict[str, Any]      # Valores fijos del procedimiento, incluidos supuestos y parámetros de referencia.
    configurations: dict[str, Any] # Ejes temporales, opciones de cálculo y supuestos de proyección o protección.
    metadata: dict[str, Metadata]  # Descripciones de las entradas, identificadas por sus rutas de texto.

# Contenedor editable de los parámetros generales correspondientes a un año.
# at_year() se encarga de seleccionar los valores, copiarlos y validar el año.
@dataclass
class YearParameters:
    year: int      # Año seleccionado; modificarlo no actualiza los parámetros.
    pf: dict       # Parámetros femeninos y alternativas disponibles (omega).
    pm: dict       # Parámetros masculinos
    pV: dict       # Parámetros generales de vacuna; no define un escenario.
    metadata: dict # Descripciones de los parámetros seleccionados.

    # CIs centrales de 2016, cuando están disponibles.
    # None indica ausencia de CIs, no valores iguales a cero.
    initial_conditions: Any = None

# # END # #