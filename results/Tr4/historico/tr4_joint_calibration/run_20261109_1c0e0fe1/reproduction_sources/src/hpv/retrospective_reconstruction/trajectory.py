"""LSODA compartido con siete estados y cinco acumuladores acoplados."""
from dataclasses import dataclass
import numpy as np
from hpv.utils.integration import integrate_ode, rk4_step
from .dynamics import reduced_derivatives, incidence_flows

class InvalidTrajectoryError(ValueError):
    """Candidato numerico inadmisible sin recortar estados de HPV y CC."""


@dataclass(frozen=True)
class Trajectory:
    years: np.ndarray
    states: np.ndarray
    cumulative: np.ndarray
    index_2016: int
    scales: np.ndarray

    @property
    # Devuelve los eventos anuales de 2016 en las escalas fijas documentadas.
    def cases(self):
        return (self.cumulative[-1]-self.cumulative[self.index_2016])*self.scales

    @property
    # Recupera una copia del estado al inicio de 2016.
    def state_2016(self):
        return self.states[self.index_2016].copy()

# Integra hacia adelante y rechaza estados negativos sin recorte ni renormalización.
def integrate(configuration, parameters, observations):
    annual = int(round(1/configuration.step))
    n = (configuration.horizon+1)*annual
    years = 2016-configuration.horizon+np.arange(n+1)/annual
    result = np.empty((n+1, 12))
    result[0] = np.r_[configuration.initial, np.zeros(5)]
    # Valida cada evaluacion del solver además de los estados almacenados.
    def augmented_rhs(t, z):
        if not np.all(np.isfinite(z)) or np.any(z[:7] < 0):
            raise InvalidTrajectoryError("Invalid integration state; refine integration or reject candidate")
        derivative = np.r_[reduced_derivatives(z[:7], parameters), incidence_flows(z[:7], parameters)]
        if not np.all(np.isfinite(derivative)):
            raise InvalidTrajectoryError("Nonfinite retrospective derivatives")
        return derivative
    if configuration.method == "rk4":
        # Conserva el paso exacto y la secuencia del integrador de referencia.
        for i in range(n):
            result[i+1] = rk4_step(augmented_rhs, years[i], result[i], 1/annual)
            if np.any(result[i+1, :7] < 0):
                raise InvalidTrajectoryError("Negative RK4 state; reduce step or reject candidate")
    else:
        # Las tasas constantes de 2016 no tienen discontinuidades anuales.
        result = integrate_ode(augmented_rhs, result[0], years, method=configuration.method,
                               rtol=configuration.rtol, atol=configuration.atol)
        if not np.all(np.isfinite(result)) or np.any(result[:, :7] < 0):
            raise InvalidTrajectoryError("Invalid LSODA trajectory; refine tolerances or reject candidate")
    return Trajectory(years, result[:, :7], result[:, 7:], configuration.horizon*annual, observations.scales.copy())
