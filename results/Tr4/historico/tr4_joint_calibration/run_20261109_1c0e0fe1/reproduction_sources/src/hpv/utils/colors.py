"""
    SBS - 22/10/2026
    
    CONVERSIÓN Y SELECCIÓN DE COLORES
    
    Proporciona funciones auxiliares para convertir, indexar y seleccionar colores, 
    manteniendo la compatibilidad con MATLAB.

    Funciones:
        hex_to_rgb(): convierte colores hexadecimales a RGB normalizado.
        color_index(): calcula índices cíclicos compatibles con MATLAB y Python.
        select_color(): selecciona colores de una paleta mediante su índice.

    Integración:
        Facilita el uso consistente de colores en las visualizaciones.

"""
from numbers import Integral  # Reconoce enteros de Python y otros tipos enteros compatibles.

# Convierte un color hexadecimal #RRGGBB a tres componentes RGB entre 0 y 1.
def hex_to_rgb(value: str) -> tuple[float, float, float]:
    # Rechaza cadenas que no tengan el formato hexadecimal de seis dígitos.
    if (not isinstance(value, str) or len(value) != 7 or not value.startswith("#")
            or any(char not in "0123456789abcdefABCDEF" for char in value[1:])):
        raise ValueError("Se requiere una cadena con formato #RRGGBB.")
    try:
        return tuple(int(value[start:start+2], 16) / 255 for start in (1, 3, 5))  # Lee cada par RGB en base 16 y lo normaliza.
    # Conserva el error de conversión como causa del mensaje de formato.
    except ValueError as exc:
        raise ValueError("Se requiere una cadena con formato #RRGGBB.") from exc

# Selecciona un índice cíclico de paleta con numeración desde 0 o desde 1.
def color_index(index: int, palette_size: int, *, index_base: int = 0) -> int:
    # Excluye booleanos, aunque Python los considera un tipo de entero.
    if isinstance(index, bool) or not isinstance(index, Integral):
        raise ValueError("index must be an integer.")
    # Exige una paleta no vacía cuyo tamaño sea un entero.
    if isinstance(palette_size, bool) or not isinstance(palette_size, Integral) or palette_size <= 0:
        raise ValueError("palette_size must be a positive integer.")
    # Admite únicamente las bases de indexación de Python (0) y MATLAB (1).
    if isinstance(index_base, bool) or not isinstance(index_base, Integral) or index_base not in (0, 1):
        raise ValueError("index_base must be 0 or 1.")
    return int((index-index_base) % palette_size + index_base)  # El módulo repite los colores al superar la paleta.

# Recupera el color correspondiente sin cambiar su formato original.
def select_color(palette, index: int, *, index_base: int = 0):
    """Return a palette entry without imposing/converting its color representation."""
    selected = color_index(index, len(palette), index_base=index_base)
    return palette[selected-index_base]  # El acceso a la secuencia siempre utiliza índices desde 0.

# # END # #