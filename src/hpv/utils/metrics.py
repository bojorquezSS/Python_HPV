"""
    SBS - 22/10/2026

    CÁLCULO DE MÉTRICAS DE SERIES TEMPORALES

    Calcula cambios absolutos y relativos, cocientes y valores extremos
    de series temporales, siguiendo los procedimientos originales de MATLAB.

    Componentes:
        SeriesMetrics: organiza los resultados y sus unidades.
        series_metrics(): calcula las métricas de una serie temporal.
        independent(): función auxiliar para preparar valores independientes.

    Integración:
        Proporciona métricas para analizar y comparar resultados
        de las simulaciones.

    Original: Matlab/2 - A2_267-Mex/B2 - Parametrización revisada.

"""

from dataclasses import dataclass  # Define el contenedor de resultados de las métricas.
import numpy as np                 # Calcula diferencias, cocientes y extremos de las series.

# Clase destinada para almacenar datos
# Agrupa las métricas calculadas de una serie temporal y su unidad de medida.
# frozen=True evita reasignar sus atributos después de crear el objeto.
@dataclass(frozen=True)
class SeriesMetrics:
    abs_change: object
    rel_change: object
    fold: object
    x0: object
    xfin: object
    minimum: object
    maximum: object
    value_unit: str

    @property
    # Asigna unidades adimensionales a los cocientes y conserva las unidades de los demás resultados.
    def units(self):
        return {name: ("1" if name in ("rel_change", "fold") else self.value_unit)
                for name in ("abs_change", "rel_change", "fold", "x0", "xfin", "minimum", "maximum")}

# Calcula cambios entre extremos y mínimos/máximos, conservando las fórmulas MATLAB.
def series_metrics(values, *, epsilon: float = np.finfo(float).eps,
                   value_unit: str = "input units") -> SeriesMetrics:
    """
    Se mantiene la expresión max(x0,eps) de MATLAB, incluyendo valores de x0 negativos o 
    cero. No se aplican funciones como abs(x0), ni se introducen porcentajes, 
    recortes (clipping), filtrado u omisión de valores NaN. Los datos vacíos o no finitos,
    así como un valor de épsilon no positivo o no finito, se rechazan explícitamente.
    """
    x = np.asarray(values, dtype=float)  # El eje 0 corresponde al tiempo.
    # Admite una serie o varias columnas de series, sin datos vacíos ni valores no finitos.
    if x.ndim not in (1, 2) or not x.size or not np.all(np.isfinite(x)):
        raise ValueError("Expected a nonempty finite time vector or time-by-series matrix.")
    # Exige un límite inferior positivo y finito para el denominador.
    if not np.isfinite(epsilon) or epsilon <= 0:
        raise ValueError("epsilon must be positive and finite.")
    # Devuelve escalares o copias de arreglos para no compartir resultados con las entradas.
    def independent(value):
        array = np.asarray(value)
        return float(array) if array.ndim == 0 else array.copy()
    x0, xfin = x[0], x[-1]  # Selecciona el primer y último instante de cada serie.
    denominator = np.maximum(x0, epsilon)  # Conserva max(x0, epsilon), incluso si x0 es negativo.
    # El cambio absoluto conserva el signo; el cambio relativo no se multiplica por 100.
    return SeriesMetrics(
        independent(xfin-x0), independent((xfin-x0)/denominator),
        independent(xfin/denominator), independent(x0), independent(xfin),
        independent(np.min(x, axis=0)), independent(np.max(x, axis=0)), value_unit,
    )

# # END # #