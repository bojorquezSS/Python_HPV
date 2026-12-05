"""Independent Tr4 experiment: eight candidates, six training years, frozen holdout.

No annual incidence-derived rates or historical calibration results are imported.
The original eight derivatives are reused without changing their scientific terms.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass, replace
from datetime import datetime, timezone
from pathlib import Path
import csv
import hashlib
import inspect
import json
import math
import platform
import time

import numpy as np
import scipy
from scipy.integrate import quad, solve_ivp
from scipy.optimize import least_squares

from hpv.data import original_dataset
from hpv.parameters import initial_conditions as central_ci
from hpv.parameters import progression as central_progression
from hpv.parameters import transmission as central_transmission
from hpv.utils.vaccination import vaccination_schedule
from .equations import derivatives
from .initial_conditions import COMPARTMENTS
from .parameters import Tr4Parameters


NAMES = ("If0", "L0", "H0", "beta_f", "beta_m", "PL", "PH", "PrC")
INDICATORS = ("HPV_f", "LSIL", "HSIL", "CC")
MODE = "constant_population_differentiated"
SEED = 20261109
RATE_SCALES = np.array([.1, 1., .1, .1, .05])
COORDINATE_SCALES = np.array([.01, .005, .001, 1., 1., 1., 1., 1.])
PHYSICAL_SCALES = np.array([.01, .005, .001, .1, 1., .1, .1, .05])
BUDGET = {"starts": 6, "max_simulations": 3000, "max_seconds": 600.,
          "simulations_per_start": 450, "block_nfev": [10, 15, 35],
          "strict_seconds": 60., "diagnostic_max_simulations": 120}
SELECTION_RULE = ("Admissible, numerically verified joint-block converged candidates first; "
                  "lowest training objective within that category; otherwise lowest admissible "
                  "training objective explicitly provisional; deterministic seed-order tie break. "
                  "Clinical problems are reported, not converted to new post-hoc thresholds.")


from hpv.calibrations.tr4.shared._contracts_m0 import Conditioning as Conditioning


from hpv.calibrations.tr4.shared._contracts_m0 import _readonly as _readonly


from hpv.calibrations.tr4.shared._contracts_m0 import ObservationSet as ObservationSet


from hpv.calibrations.tr4.shared._contracts_m0 import PhaseInputs as PhaseInputs


from hpv.calibrations.tr4.shared._contracts_m0 import PreparedInputs as PreparedInputs


def _default(function, name):
    return inspect.signature(function).parameters[name].default


from hpv.calibrations.tr4.shared._inputs_m0 import prepare_inputs as prepare_inputs


def validate_theta(theta, conditioning=None):
    c = conditioning or Conditioning()
    theta = np.asarray(theta, float)
    remaining = 1 - c.vf0 - c.cf0
    if (theta.shape != (8,) or not np.all(np.isfinite(theta)) or np.any(theta < 0)
            or sum(theta[:3]) > remaining or not 0 <= c.im0 <= 1
            or c.vf0 < 0 or c.cf0 < 0 or remaining < 0):
        raise ValueError("Eight nonnegative finite parameters and admissible initial balances required")
    return theta


def initial_state(theta, conditioning=None):
    c = conditioning or Conditioning()
    theta = validate_theta(theta, c)
    infected, low, high = theta[:3]
    return np.array([1-c.vf0-c.cf0-infected-low-high, c.vf0, infected, low, high,
                     c.cf0, 1-c.im0, c.im0])


def encode(theta, conditioning=None):
    c = conditioning or Conditioning()
    theta = validate_theta(theta, c)
    z = theta.copy()
    remaining = 1-c.vf0-c.cf0
    for j in range(3):
        z[j] = theta[j]/remaining if remaining > 0 else 0.
        remaining -= theta[j]
    z[3:] = np.log1p(theta[3:] / RATE_SCALES)
    return z


def decode(z, conditioning=None):
    c = conditioning or Conditioning()
    z = np.asarray(z, float)
    if z.shape != (8,) or not np.all(np.isfinite(z)) or np.any(z < 0) or np.any(z[:3] > 1):
        raise ValueError("Coordinates outside the nonnegative simplex/rate domain")
    theta = z.copy()
    remaining = 1-c.vf0-c.cf0
    for j in range(3):
        theta[j] = z[j]*remaining
        remaining -= theta[j]
    with np.errstate(over="raise", invalid="raise"):
        theta[3:] = RATE_SCALES*np.expm1(z[3:])
    return validate_theta(theta, c)


def parameter_at(t, theta, phase_inputs, conditioning=None, year_index=None):
    c = conditioning or Conditioning()
    start = int(phase_inputs.observations.years[0])-2016
    position = float(np.clip(t-start, 0., len(phase_inputs.k_f)-1.))
    i = min(int(position), len(phase_inputs.k_f)-1)
    j = min(i+1, len(phase_inputs.k_f)-1)
    demographic = phase_inputs.demographic[i] + (position-i)*(phase_inputs.demographic[j]-phase_inputs.demographic[i])
    k_index = i if year_index is None else int(year_index)
    df, dm, d = map(float, demographic)
    return Tr4Parameters(A_f=0., A_m=0., J_d=d, J_df=df, J_dm=dm,
                         PL=float(theta[5]), PH=float(theta[6]), PrC=float(theta[7]),
                         gamma_f=c.gamma_f, gamma_m=c.gamma_m, r_I=c.r_I, r_L=c.r_L,
                         eV=c.eV, beta_f=float(theta[3]), beta_m=float(theta[4]),
                         k_f=float(phase_inputs.k_f[k_index]))


def incidence_flows(state, p):
    sf, vf, infected, low, high, cancer, sm, im = state
    return np.array([p.beta_f*im/(sm+im)*(sf+(1-p.eV)*vf),
                     p.PL*infected, p.PH*low, p.PrC*high])


class BudgetExhausted(RuntimeError):
    pass


@dataclass
class Budget:
    max_simulations: int = BUDGET["max_simulations"]
    seconds: float = BUDGET["max_seconds"]
    simulations: int = 0
    started: float = 0.

    def __post_init__(self):
        if not self.started:
            self.started = time.perf_counter()

    def check(self):
        if time.perf_counter()-self.started >= self.seconds:
            raise BudgetExhausted("Predeclared global wall-clock budget exhausted")

    def reserve(self):
        self.check()
        if self.simulations >= self.max_simulations:
            raise BudgetExhausted("Predeclared global simulation budget exhausted")
        self.simulations += 1


def simulate(theta, phase_inputs, conditioning=None, initial=None, *, rtol=1e-9, atol=1e-12,
             dense=False, budget=None, check_quadrature=False):
    c = conditioning or Conditioning()
    theta = validate_theta(theta, c)
    years = phase_inputs.observations.years
    if initial is None:
        if int(years[0]) != 2016:
            raise ValueError("Validation requires the frozen final training state")
        state = initial_state(theta, c)
    else:
        state = np.asarray(initial, float).copy()
    if state.shape != (8,) or not np.all(np.isfinite(state)) or np.any(state < -20*atol):
        raise ValueError("Finite admissible eight-state initial condition required")
    if not np.allclose([sum(state[:6]), sum(state[6:])], 1., rtol=0, atol=1e-9):
        raise ValueError("Initial population balances must equal one")
    annual, boundaries, output_times, output_states = [], [state.copy()], [], []
    minimum_state, minimum_accumulator, balance_error, max_quadrature_error = float(state.min()), 0., 0., 0.
    rhs_calls = 0
    for index, year in enumerate(years):
        start, end = float(year-2016), float(year-2015)
        def augmented(t, z):
            nonlocal rhs_calls
            rhs_calls += 1
            if budget is not None and rhs_calls % 64 == 0:
                budget.check()
            p = parameter_at(t, theta, phase_inputs, c, year_index=index)
            return np.r_[derivatives(z[:8], p, demography_mode=MODE), incidence_flows(z[:8], p)]
        sol = solve_ivp(augmented, (start, end), np.r_[state, np.zeros(4)],
                        method="LSODA", rtol=rtol, atol=atol, max_step=.2,
                        dense_output=bool(dense or check_quadrature))
        if not sol.success or sol.t[-1] != end:
            raise RuntimeError("LSODA failed or returned an incomplete annual interval: "+sol.message)
        sampled = sol.y.T
        if not np.all(np.isfinite(sampled)):
            raise RuntimeError("Nonfinite LSODA states/accumulators")
        minimum_state = min(minimum_state, float(sampled[:, :8].min()))
        minimum_accumulator = min(minimum_accumulator, float(sampled[:, 8:].min()))
        totals = np.column_stack([sampled[:, :6].sum(axis=1), sampled[:, 6:8].sum(axis=1)])
        balance_error = max(balance_error, float(np.max(np.abs(totals-1))))
        if minimum_state < -20*atol or minimum_accumulator < -20*atol or balance_error > 1e-9:
            raise RuntimeError("Population conservation or nonnegativity verification failed")
        annual.append(sol.y[8:, -1].copy())
        state = sol.y[:8, -1].copy()
        boundaries.append(state.copy())
        if dense:
            times = np.linspace(start, end, 101)
            points = sol.sol(times)[:8].T
            if not np.all(np.isfinite(points)) or points.min() < -20*atol:
                raise RuntimeError("Dense trajectory verification failed")
            offset = 0 if not output_times else 1
            output_times.extend(times[offset:])
            output_states.extend(points[offset:])
        if check_quadrature:
            for indicator in range(4):
                def flow(t):
                    if budget is not None:
                        budget.check()
                    return incidence_flows(sol.sol(t)[:8], parameter_at(t, theta, phase_inputs, c, index))[indicator]
                integral, _ = quad(flow, start, end, epsabs=1e-12, epsrel=1e-8, limit=100)
                max_quadrature_error = max(max_quadrature_error, abs(integral-annual[-1][indicator]))
        if budget is not None:
            budget.check()
    annual = np.asarray(annual)
    return {"annual_normalized": annual,
            "counts": annual*phase_inputs.observations.denominators[:, None],
            "final_state": state, "boundary_states": np.asarray(boundaries),
            "times": np.asarray(output_times), "states": np.asarray(output_states),
            "checks": {"finite": True, "nonnegative_within_tolerance": True,
                       "min_state": minimum_state, "min_accumulator": minimum_accumulator,
                       "max_balance_error": balance_error, "negative_tolerance": 20*atol,
                       "max_quadrature_error_normalized": max_quadrature_error,
                       "rtol": rtol, "atol": atol, "rhs_calls": rhs_calls,
                       "method": "LSODA", "demography_mode": MODE,
                       "start_year": int(years[0]), "end_year_exclusive": int(years[-1])+1}}


def residual_from_counts(counts, observations):
    predictions = np.asarray(counts, float)
    if predictions.shape != observations.counts.shape:
        raise ValueError("Prediction and observation shapes differ")
    return ((predictions-observations.counts) /
            (observations.scales*np.sqrt(observations.sample_counts)))[observations.mask]


class Evaluator:
    def __init__(self, phase_inputs, conditioning=None, budget=None):
        if phase_inputs.metadata["phase"] != "training":
            raise ValueError("Only training inputs may be passed to the optimizer")
        self.inputs = phase_inputs
        self.conditioning = conditioning or Conditioning()
        self.budget = budget or Budget()
        self.cache, self.log, self.best = {}, [], None
        self.start_limit = float("inf")

    def physical(self, theta):
        theta = validate_theta(theta, self.conditioning)
        key = tuple(theta)
        if key not in self.cache:
            if self.budget.simulations >= self.start_limit:
                raise BudgetExhausted("Predeclared per-start simulation budget exhausted")
            self.budget.reserve()
            result = simulate(theta, self.inputs, self.conditioning, budget=self.budget)
            residual = residual_from_counts(result["counts"], self.inputs.observations)
            item = {"theta": theta.copy(), "prediction": result["counts"], "residual": residual,
                    "J": float(residual@residual), "checks": result["checks"],
                    "final_state": result["final_state"], "result": result}
            self.cache[key] = item
            self.log.append({"evaluation": self.budget.simulations, "theta": theta.tolist(),
                             "J": item["J"], "max_balance_error": result["checks"]["max_balance_error"]})
            if self.best is None or item["J"] < self.best["J"]:
                self.best = item
        return self.cache[key]

    def residual(self, z):
        return self.physical(decode(z, self.conditioning))["residual"]

    def jacobian(self, z):
        z = np.asarray(z, float)
        center = self.residual(z)
        matrix = np.empty((len(center), 8))
        for j in range(8):
            h = 2e-5*max(abs(z[j]), COORDINATE_SCALES[j])
            direction = -1. if j < 3 and z[j]+h > 1 else 1.
            shifted = z.copy()
            shifted[j] += direction*h
            matrix[:, j] = (self.residual(shifted)-center)/(direction*h)
        return matrix


def initializations(conditioning=None):
    c = conditioning or Conditioning()
    # Bibliographic CI are seeds; rate boxes are numerical seed choices only.
    reference = np.array([_default(central_ci.calculate_initial_conditions, "CI_If"),
                          _default(central_ci.calculate_initial_conditions, "hpv16_L") *
                          _default(central_ci.calculate_initial_conditions, "prevalence_L"),
                          _default(central_ci.calculate_initial_conditions, "hpv16_H") *
                          _default(central_ci.calculate_initial_conditions, "prevalence_H")])
    seeds = [("bibliographic_CI_numeric_rates", np.r_[reference, .1, 1., .1, .1, .1])]
    rng = np.random.default_rng(SEED)
    boxes = np.array([[.03, 1.], [.1, 30.], [.01, .5], [.03, .5], [.01, .4]])
    for i in range(1, 6):
        ci = reference*np.exp(rng.uniform(np.log(.1), np.log(1.5), 3))
        rates = np.exp(rng.uniform(np.log(boxes[:, 0]), np.log(boxes[:, 1])))
        seeds.append((f"numeric_seed_{i}", np.r_[ci, rates]))
    for _, theta in seeds:
        validate_theta(theta, c)
    return seeds


def optimize_block(evaluator, theta, indices, label, max_nfev):
    indices = np.asarray(indices, int)
    full_z = encode(theta, evaluator.conditioning)
    started, before = time.perf_counter(), evaluator.budget.simulations
    best = None
    def assemble(part):
        z = full_z.copy()
        z[indices] = part
        return z
    def residual(part):
        nonlocal best
        item = evaluator.physical(decode(assemble(part), evaluator.conditioning))
        if best is None or item["J"] < best["J"]:
            best = item
        return item["residual"]
    def jacobian(part):
        center = residual(part)
        matrix = np.empty((23, len(indices)))
        for col, j in enumerate(indices):
            h = 2e-5*max(abs(part[col]), COORDINATE_SCALES[j])
            direction = -1. if j < 3 and part[col]+h > 1 else 1.
            shifted = part.copy()
            shifted[col] += direction*h
            matrix[:, col] = (residual(shifted)-center)/(direction*h)
        return matrix
    lower = np.zeros(len(indices))
    upper = np.array([1. if j < 3 else np.inf for j in indices])
    result = None
    error = None
    try:
        result = least_squares(residual, full_z[indices], jac=jacobian, bounds=(lower, upper),
                               method="trf", x_scale=COORDINATE_SCALES[indices], loss="linear",
                               ftol=1e-7, xtol=1e-7, gtol=1e-6, max_nfev=max_nfev)
        item = evaluator.physical(decode(assemble(result.x), evaluator.conditioning))
    except (RuntimeError, ValueError, FloatingPointError, OverflowError) as exc:
        error = exc
        item = best
    record = {"label": label, "indices": indices.tolist(), "theta_initial": list(map(float, theta)),
              "theta": item["theta"].tolist() if item else None, "J": item["J"] if item else None,
              "success": bool(result.success and error is None) if result is not None else False,
              "status": int(result.status) if result is not None else 0 if isinstance(error, BudgetExhausted) else -2,
              "message": str(result.message) if result is not None else str(error),
              "nfev": int(result.nfev) if result is not None else None,
              "njev": int(result.njev) if result is not None else None,
              "optimality": float(result.optimality) if result is not None else None,
              "active_mask": result.active_mask.tolist() if result is not None else None,
              "actual_simulations": evaluator.budget.simulations-before,
              "elapsed_seconds": time.perf_counter()-started,
              "budget_exhausted": isinstance(error, BudgetExhausted) or bool(result is not None and result.status == 0),
              "numerical_failure": error is not None and not isinstance(error, BudgetExhausted)}
    return record, item


def scientific_diagnostics(theta, inputs, conditioning):
    c = conditioning
    x = initial_state(theta, c)
    p = parameter_at(0., theta, inputs, c, 0)
    totals = np.array([p.PL+c.gamma_f+p.J_df, c.r_I+p.PH+p.J_df, c.r_L+p.PrC+p.J_df])
    rates = theta[5:8]
    probabilities = rates/totals*(-np.expm1(-totals))
    return {"initial_state": dict(zip(COMPARTMENTS, map(float, x))),
            "Bf0": float(sum(x[2:5])), "lambda_f0": float(p.beta_f*x[7]),
            "lambda_m0": float(p.beta_m*sum(x[2:5])),
            "sojourn_times_years": dict(zip(("If", "L", "H"), map(float, 1/totals))),
            "first_exit_progression_1y": dict(zip(("If", "L", "H"), map(float, probabilities))),
            "bibliographic_initial_reference": {"If0": .024, "L0": .0062832, "H0": .0007176},
            "interpretation": "Numerical candidate conditional on Im0 and external recovery/regression. "
                              "No hard clinical cutoff was invented; first-exit times are not lifetime cancer risks.",
            "clinical_success_not_implied": True}


def focused_identifiability(theta, inputs, conditioning, *, seconds=45., budget=None):
    started = time.perf_counter()
    if budget is not None:
        budget.reserve()
    center = simulate(theta, inputs, conditioning, budget=budget)
    residual = residual_from_counts(center["counts"], inputs.observations)
    matrix, schemes = np.empty((23, 8)), []
    for j in range(8):
        if time.perf_counter()-started > seconds:
            return {"status": "focal diagnostic time budget exhausted", "parameter_names": NAMES}
        h = max(abs(theta[j]), PHYSICAL_SCALES[j])*1e-3
        shifted = theta.copy()
        if j < 3:
            up = max(0., 1-conditioning.vf0-conditioning.cf0-sum(theta[:3]))
            down = theta[j]
            if up < h:
                if down >= h:
                    h = -h
                elif max(up, down) > 1e-12:
                    h = .5*up if up >= down else -.5*down
                else:
                    return {"status": "single-axis probe unresolved at simplex boundary", "parameter_names": list(NAMES)}
        shifted[j] += h
        if budget is not None:
            budget.reserve()
        other = simulate(shifted, inputs, conditioning, budget=budget)
        matrix[:, j] = (residual_from_counts(other["counts"], inputs.observations)-residual)/h
        schemes.append("forward" if h > 0 else "backward")
    scales = np.maximum(np.abs(theta), PHYSICAL_SCALES)
    scaled = matrix*scales
    _, singular, vh = np.linalg.svd(scaled, full_matrices=False)
    norms = np.linalg.norm(scaled, axis=0)
    cosine = np.divide(scaled.T@scaled, np.outer(norms, norms),
                       out=np.zeros((8, 8)), where=np.outer(norms, norms) > 0)
    return {"status": "completed", "parameter_names": list(NAMES),
            "singular_values": singular.tolist(), "condition": float(singular[0]/singular[-1]) if singular[-1] > 0 else None,
            "rank_machine": int(np.sum(singular > singular[0]*max(scaled.shape)*np.finfo(float).eps)),
            "column_cosines": cosine.tolist(), "parameter_scales": scales.tolist(),
            "weakest_direction": vh[-1].tolist(), "schemes": schemes,
            "jacobian_physical": matrix.tolist(),
            "interpretation": "Training-only local scaled finite differences, not structural identification or uncertainty intervals."}


def im0_dependence(theta, inputs, conditioning, *, budget=None):
    if budget is not None:
        budget.reserve()
    base = simulate(theta, inputs, conditioning, budget=budget)["counts"]
    changes = []
    for im0 in (conditioning.im0*.9, conditioning.im0*1.1):
        if budget is not None:
            budget.reserve()
        predicted = simulate(theta, inputs, replace(conditioning, im0=im0), budget=budget)["counts"]
        changes.append({"Im0": im0, "max_absolute_change_cases": float(np.max(np.abs(predicted-base))),
                        "max_change_training_scale": float(np.max(np.abs(predicted-base)/inputs.observations.scales))})
    return {"status": "parameters frozen; no refitting", "reference_Im0": conditioning.im0,
            "changes": changes, "factors_status": "0.9/1.1 numerical perturbations, not bibliographic intervals",
            "limitation": "This diagnostic shows dependence only; it does not measure profile uncertainty or infer Im0."}


def metrics(predicted, observations):
    result = {}
    for j, name in enumerate(INDICATORS):
        mask = observations.mask[:, j]
        error = np.asarray(predicted)[mask, j]-observations.counts[mask, j]
        relative = error/observations.counts[mask, j]
        rmse = float(np.sqrt(np.mean(error**2)))
        mae = float(np.mean(np.abs(error)))
        result[name] = {"n": int(mask.sum()), "RMSE": rmse, "MAE": mae,
                        "NRMSE": rmse/float(observations.scales[j]), "NMAE": mae/float(observations.scales[j]),
                        "MAPE": float(np.mean(np.abs(relative))),
                        "max_absolute_relative_error": float(np.max(np.abs(relative))),
                        "sum_signed_error": float(np.sum(error))}
    return result


def create_output(path):
    path = Path(path)
    path.mkdir(parents=True, exist_ok=False)
    return path


from hpv.calibrations.tr4.shared.io import write_json as write_json


from hpv.calibrations.tr4.shared.io import write_csv as write_csv


def _observations_csv(path, observations):
    rows = []
    for i, year in enumerate(observations.years):
        for j, name in enumerate(INDICATORS):
            rows.append([int(year), name, float(observations.counts[i, j]) if observations.mask[i, j] else "",
                         bool(observations.mask[i, j]), float(observations.denominators[i])])
    write_csv(path, ["year", "indicator", "observed", "included", "denominator"], rows)








# BEGIN SHARED COMPATIBILITY
from hpv.calibrations.tr4.shared._compat import bind_legacy as _bind_shared_legacy
_bind_shared_legacy(__name__, {'Conditioning': ['hpv.calibrations.tr4.shared._contracts_m0', 'Conditioning'], '_readonly': ['hpv.calibrations.tr4.shared._contracts_m0', '_readonly'], 'ObservationSet': ['hpv.calibrations.tr4.shared._contracts_m0', 'ObservationSet'], 'PhaseInputs': ['hpv.calibrations.tr4.shared._contracts_m0', 'PhaseInputs'], 'PreparedInputs': ['hpv.calibrations.tr4.shared._contracts_m0', 'PreparedInputs'], 'prepare_inputs': ['hpv.calibrations.tr4.shared._inputs_m0', 'prepare_inputs'], 'original_dataset': ['hpv.calibrations.tr4.shared._inputs_m0', 'original_dataset'], 'vaccination_schedule': ['hpv.calibrations.tr4.shared._inputs_m0', 'vaccination_schedule'], 'write_json': ['hpv.calibrations.tr4.shared.io', 'write_json'], 'write_csv': ['hpv.calibrations.tr4.shared.io', 'write_csv']})
# END SHARED COMPATIBILITY


# BEGIN HISTORICAL ORCHESTRATION COMPATIBILITY
from hpv.calibrations.tr4.shared._compat import bind_legacy as _bind_historical_legacy
_bind_historical_legacy(__name__, {'run': ('hpv.experiments.tr4.historical.joint_temporal_calibration', 'run')})
# END HISTORICAL ORCHESTRATION COMPATIBILITY

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    print(json.dumps(run(args.output), ensure_ascii=False, indent=2))
