"""Optimizador independiente del backend epidemiológico."""
import numpy as np
from hpv.utils.integration import IntegrationError
from .trajectory import InvalidTrajectoryError

# Ajusta parámetros positivos con una función de predicción inyectada.
def solve(predict, observations, configuration):
    from scipy.optimize import least_squares
    from .objective import residuals
    invalid = []
    # Convierte simulaciones rechazadas en penalizaciones finitas registradas.
    def objective(betas):
        try:
            cases = np.asarray(predict(betas), float)
        except (IntegrationError, InvalidTrajectoryError, FloatingPointError, OverflowError) as error:
            invalid.append({"betas": list(map(float, betas)), "reason": str(error)})
            return np.full(5, 1e6)
        if cases.shape != (5,):
            raise ValueError("Predicted cases must have shape (5,)")
        if not np.all(np.isfinite(cases)) or np.any(cases < 0):
            invalid.append({"betas": list(map(float, betas)), "reason": "Invalid predicted cases"})
            return np.full(5, 1e6)
        return residuals(cases, observations, configuration.weights)
    # Un inicio inválido no debe producir una falsa convergencia sobre una penalización plana.
    predict(configuration.beta_initial)
    result = least_squares(objective, configuration.beta_initial,
        bounds=(configuration.beta_lower, configuration.beta_upper),
        max_nfev=configuration.max_nfev, ftol=configuration.ftol,
        xtol=configuration.xtol, gtol=configuration.gtol, x_scale="jac")
    predict(result.x)
    return result, invalid
