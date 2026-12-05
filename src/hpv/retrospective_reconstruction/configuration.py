"""Supuestos explícitos del ejercicio computacional de HPV y CC."""
from dataclasses import dataclass
import numpy as np

COMPARTMENTS = ("Sf", "If", "L", "H", "Cf", "Sm", "Im")

@dataclass(frozen=True)
class Configuration:
    horizon: int = 10
    step: float = .05
    # Semilla sintética en el inicio: infección 0.1% por sexo, lesiones y CC cero.
    # No representa prevalencias históricas conocidas ni las CI centrales de 2016.
    initial: tuple = (.999, .001, 0., 0., 0., .999, .001)
    beta_initial: tuple = (1., 1.)
    beta_lower: tuple = (1e-6, 1e-6)
    beta_upper: tuple = (10., 10.)
    weights: tuple = (1., .25, 1., 1., .5)
    historical_policy: str = "constant_2016"
    observation_vaccination: str = "zero_demonstration_pending_approval"
    observation_policy: str = "constant_2016"
    adjustable: tuple = ("beta_f", "beta_m")
    max_nfev: int = 150
    ftol: float = 1e-9
    xtol: float = 1e-9
    gtol: float = 1e-9
    method: str = "lsoda"
    rtol: float = 1e-8
    atol: float | tuple = 1e-10

    # Rechaza políticas no implementadas y entradas físicamente inadmisibles.
    def __post_init__(self):
        if self.method not in ("lsoda", "rk4"):
            raise ValueError("method must be lsoda or rk4")
        if not np.isscalar(self.rtol) or not np.isfinite(self.rtol) or self.rtol <= 0:
            raise ValueError("rtol must be finite and positive")
        atol = np.asarray(self.atol, dtype=float)
        if atol.shape not in ((), (12,)) or not np.all(np.isfinite(atol)) or np.any(atol <= 0):
            raise ValueError("atol must be positive and finite, scalar or length 12")
        if not isinstance(self.horizon, int) or self.horizon <= 0:
            raise ValueError("horizon must be a positive integer")
        if not np.isfinite(self.step) or self.step <= 0 or self.step > 1:
            raise ValueError("step must be in (0,1]")
        if not np.isclose(round(1/self.step)*self.step, 1, atol=1e-12, rtol=0):
            raise ValueError("step must divide one year exactly")
        x = np.asarray(self.initial, float)
        if x.shape != (7,) or not np.all(np.isfinite(x)) or np.any(x < 0):
            raise ValueError("initial requires seven finite nonnegative states")
        if not np.allclose([sum(x[:5]), sum(x[5:])], 1, rtol=0, atol=1e-12):
            raise ValueError("demonstration initial totals must both equal one")
        if self.historical_policy != "constant_2016" or self.observation_policy != "constant_2016":
            raise NotImplementedError("Only explicit constant-2016 policies are implemented")
        if self.observation_vaccination != "zero_demonstration_pending_approval":
            raise NotImplementedError("Observed vaccination needs a vaccinated-state backend")
        if tuple(self.adjustable) != ("beta_f", "beta_m"):
            raise NotImplementedError("This restricted demonstration fits only beta_f and beta_m")
        lo, hi, b = map(lambda a: np.asarray(a, float), (self.beta_lower, self.beta_upper, self.beta_initial))
        if any(a.shape != (2,) or not np.all(np.isfinite(a)) for a in (lo, hi, b)) or np.any(lo <= 0) or np.any(hi <= lo) or np.any(b < lo) or np.any(b > hi):
            raise ValueError("Invalid positive beta bounds or initial point")
        w = np.asarray(self.weights, float)
        if w.shape != (5,) or not np.all(np.isfinite(w)) or np.any(w < 0) or not np.any(w > 0):
            raise ValueError("Five finite nonnegative weights required")
        if self.max_nfev <= 0 or any(not np.isfinite(v) or v <= 0 for v in (self.ftol, self.xtol, self.gtol)):
            raise ValueError("Invalid optimizer stopping criteria")
