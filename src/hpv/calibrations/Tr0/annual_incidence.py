"""Operador único de incidencia anual para los tres experimentos de Tr0.

No altera estados ni ecuaciones. Integra los flujos dt por trayectoria antes
de promediar, respetando cada intervalo calendario [año, año+1].
"""
import numpy as np
from hpv.models.tr0.diagnostics import trapezoid

OPERATOR = "annual_incidence"
FLOWS = ("q_I", "q_C")


def infection_and_cancer_flows(states, parameters):
    x = np.asarray(states, dtype=float)
    if x.shape[-1] != 9 or not np.isfinite(x).all():
        raise ValueError("Se requieren nueve estados finitos de Tr0.")
    nm = x[..., 5:].sum(axis=-1)
    if np.any(nm <= 0):
        raise ValueError("La población masculina debe ser positiva.")
    qi = parameters.beta_f*(x[..., 7]/nm)*(x[..., 0]+(1-parameters.eV)*x[..., 1])
    qc = parameters.prC*x[..., 2]
    return np.stack((qi, qc), axis=-1)


def annual_incidence(t, states, parameters):
    """Devuelve (trayectorias,8,2), cantidades normalizadas de casos nuevos.

    Trapecios sobre los estados Euler–Maruyama existentes, con fronteras
    anuales explícitas. qI y qC no incluyen el ruido de Cf como casos nuevos.
    parameters puede ser constante o una secuencia de ocho parámetros anuales.
    Cada tasa anual se mantiene hasta el extremo derecho de su intervalo;
    la vacunación anual ya actúa en los estados.
    """
    t = np.asarray(t, dtype=float)
    x = np.asarray(states, dtype=float)
    if x.ndim != 3 or x.shape[1:] != (len(t), 9):
        raise ValueError("Se espera (trayectorias, tiempos, nueve estados).")
    if t.ndim != 1 or not np.isfinite(t).all() or np.any(np.diff(t) <= 0):
        raise ValueError("Tiempos finitos estrictamente crecientes requeridos.")
    boundaries = []
    for year in range(9):
        matches = np.flatnonzero(np.isclose(t, year, rtol=0, atol=1e-12))
        if len(matches) != 1:
            raise ValueError("Se requieren fronteras únicas de t=0 a t=8.")
        boundaries.append(int(matches[0]))
    # Una secuencia anual mantiene la tasa del año hasta su extremo derecho.
    # Evita mezclar tasas de dos bloques en el trapecio de una frontera.
    annual = parameters if isinstance(parameters, (list, tuple)) else [parameters]*8
    if len(annual) != 8:
        raise ValueError("Se requieren ocho parámetros anuales.")
    values = []
    for p, left, right in zip(annual, boundaries[:-1], boundaries[1:]):
        flows = infection_and_cancer_flows(x[:, left:right+1], p)
        if np.any(flows < 0):
            raise ValueError("No se admiten flujos de incidencia negativos.")
        values.append(trapezoid(flows, t[left:right+1], axis=1))
    return np.stack(values, axis=1)
