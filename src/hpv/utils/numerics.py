
"""
    SBS - 22/10/2026

    COMPATIBILIDAD NUMÉRICA CON MATLAB

    Proporciona una función de redondeo para escalares y arreglos,
    conservando el procedimiento numérico original de MATLAB.

    Funciones:
        matlab_round(): redondea valores con empates alejándose de cero,
        mediante escalamiento decimal y operaciones de signo y piso.

    Consideraciones:
        Conserva el algoritmo migrado de MATLAB sin utilizar np.round(),
        que aplica redondeo al par en los empates, ni introducir
        correcciones adicionales de representación decimal.

    Integración:
        Permite mantener criterios de redondeo consistentes entre
        los cálculos y las visualizaciones de MATLAB y Python.
"""

import numpy as np  # Aplica las operaciones numéricas a escalares y arreglos.

# Redondeo al más próximo, con empates alejándose de cero..
def matlab_round(values, decimals: int = 0):
    scale = 10.0 ** decimals                                            # Desplaza la posición decimal que se desea redondear.
    scaled = np.asarray(values) * scale                                 # Convierte la entrada en un arreglo y aplica la escala.
    result = np.sign(scaled) * np.floor(np.abs(scaled) + 0.5) / scale   # Redondea la magnitud, recupera el signo y deshace la escala.
    return float(result) if result.ndim == 0 else result                # Devuelve un escalar para entradas de dimensión cero; en otro caso, un arreglo.

# # END # #