"""Balances, refinamiento y sensibilidad local condicional."""
from dataclasses import replace
import numpy as np
from .dynamics import reduced_derivatives
from .historical_parameters import with_betas
from .trajectory import integrate

# Evalua balances, refinamiento de malla y tolerancias sin cambiar el escenario.
def diagnose(trajectory, config, parameters, observations, optimizer):
    balances = []
    for x in trajectory.states:
        dx = reduced_derivatives(x, parameters)
        balances.append([sum(dx[:5])-(parameters.A_f-parameters.J_df*sum(x[:4])-parameters.J_d*x[4]),
                         sum(dx[5:])-(parameters.A_m-parameters.J_dm*sum(x[5:]))])
    fine = integrate(replace(config, step=config.step/2), parameters, observations)
    sensitivity = np.empty((5, 2))
    # Aproxima derivadas de casos relativos respecto de log(beta).
    for j in range(2):
        plus, minus = optimizer.x.copy(), optimizer.x.copy()
        plus[j] *= np.exp(1e-4)
        minus[j] *= np.exp(-1e-4)
        sensitivity[:, j] = (integrate(config, with_betas(parameters, plus), observations).cases-
                              integrate(config, with_betas(parameters, minus), observations).cases)/(2e-4*observations.targets)
    sv = np.linalg.svd(optimizer.jac*optimizer.x[None, :], compute_uv=False)
    tolerance_report = {}
    if config.method == "lsoda":
        strict = integrate(replace(config, rtol=config.rtol/10,
                                   atol=np.asarray(config.atol)/10), parameters, observations)
        tolerance_report = {
            "tolerance_refinement_max_state_difference": float(np.max(np.abs(trajectory.states-strict.states))),
            "tolerance_refinement_max_cumulative_difference": float(np.max(np.abs(trajectory.cumulative-strict.cumulative))),
            "tolerance_refinement_case_relative_difference": ((strict.cases-trajectory.cases)/observations.targets).tolist()}
    return {**tolerance_report, "integration_method": config.method,
        "refinement_interpretation": "output-grid comparison" if config.method == "lsoda" else "RK4 step refinement",
        "minimum_state": float(trajectory.states.min()),
        "max_balance_residual": np.max(np.abs(balances), axis=0).tolist(),
        "refinement_max_state_difference": float(np.max(np.abs(trajectory.states-fine.states[::2]))),
        "refinement_case_relative_difference": ((fine.cases-trajectory.cases)/observations.targets).tolist(),
        "relative_case_sensitivity_log_beta": sensitivity.tolist(),
        "weighted_residual_jacobian_log_beta_singular_values": sv.tolist(),
        "conditional_jacobian_rank": int(np.linalg.matrix_rank(optimizer.jac)),
        "conditional_condition_number": float(sv[0]/sv[-1]) if sv[-1] > 0 else None,
        "interpretation": "Sensibilidad local con CI, horizonte y tasas fijos; no prueba identificabilidad histórica."}
