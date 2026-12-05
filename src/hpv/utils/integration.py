"""Integracion determinista compartida para sistemas de ecuaciones de HPV y CC."""
import numpy as np


class IntegrationError(RuntimeError):
    """Fallo numerico declarado por el solver; no incluye errores de la RHS."""


# Ejecuta un paso RK4 clasico sin recortes ni renormalizacion del estado.
def rk4_step(function, t, state, step):
    x=np.asarray(state,dtype=float)
    if not np.isfinite(step) or step<=0:
        raise ValueError("RK4 step must be finite and positive.")
    k1=np.asarray(function(t,x),dtype=float)
    k2=np.asarray(function(t+step/2,x+step*k1/2),dtype=float)
    k3=np.asarray(function(t+step/2,x+step*k2/2),dtype=float)
    k4=np.asarray(function(t+step,x+step*k3),dtype=float)
    if any(k.shape!=x.shape or not np.all(np.isfinite(k)) for k in (k1,k2,k3,k4)):
        raise ValueError("RK4 derivatives must be finite and match the state shape.")
    result=x+step*(k1+2*k2+2*k3+k4)/6
    if not np.all(np.isfinite(result)):
        raise ValueError("RK4 produced nonfinite states.")
    return result


# Integra sin alterar ecuaciones y reinicia LSODA en cada discontinuidad indicada.
def integrate_ode(function, initial, times, *, method="lsoda", rtol=1e-8,
                  atol=1e-10, breakpoints=()):
    from scipy.integrate import solve_ivp

    t = np.asarray(times, dtype=float)
    x = np.asarray(initial, dtype=float).copy()
    if t.ndim != 1 or len(t) < 2 or not np.all(np.isfinite(t)) or np.any(np.diff(t) <= 0):
        raise ValueError("Evaluation times must be finite and strictly increasing.")
    if x.ndim != 1 or not np.all(np.isfinite(x)):
        raise ValueError("Initial state must be a finite vector.")
    if method not in ("lsoda", "rk4"):
        raise ValueError("method must be 'lsoda' or 'rk4'.")
    if not np.isscalar(rtol) or not np.isfinite(rtol) or rtol <= 0:
        raise ValueError("rtol must be finite and positive.")
    a = np.asarray(atol, dtype=float)
    if a.shape not in ((), x.shape) or not np.all(np.isfinite(a)) or np.any(a <= 0):
        raise ValueError("atol must be positive, finite and scalar or match the state.")
    breaks = np.asarray(breakpoints, dtype=float)
    if breaks.ndim != 1 or not np.all(np.isfinite(breaks)):
        raise ValueError("breakpoints must be a finite vector.")
    breaks = np.unique(breaks[(breaks > t[0]) & (breaks <= t[-1])])
    boundaries = np.unique(np.r_[t[0], breaks, t[-1]])
    states = np.empty((len(t), len(x)))
    states[0] = x
    for start, end in zip(boundaries[:-1], boundaries[1:]):
        indices = np.flatnonzero((t > start) & (t <= end))
        grid = np.unique(np.r_[start, t[indices], end])

        # Usa el limite izquierdo al cerrar el intervalo anual, incluso si LSODA lo sobrepasa.
        def interval_rhs(time, state):
            if end in breaks and time >= end:
                time = float(np.nextafter(2016. + end, -np.inf) - 2016.)
            return function(time, state)

        if method == "rk4":
            values = [x.copy()]
            for left, right in zip(grid[:-1], grid[1:]):
                x = rk4_step(interval_rhs, left, x, right-left)
                values.append(x.copy())
            values = np.asarray(values)
        else:
            sol = solve_ivp(interval_rhs, (start, end), x, method="LSODA",
                            t_eval=grid, rtol=rtol, atol=atol)
            if not sol.success:
                raise IntegrationError(f"LSODA failed on [{start}, {end}]: {sol.message}")
            values = np.asarray(sol.y).T
            if (values.shape != (len(grid), len(x)) or
                    not np.array_equal(sol.t, grid) or not np.all(np.isfinite(values))):
                raise IntegrationError(f"LSODA failed on [{start}, {end}]: incomplete or nonfinite solution.")
            x = values[-1].copy()
        states[indices] = values[np.searchsorted(grid, t[indices])]
    return states
