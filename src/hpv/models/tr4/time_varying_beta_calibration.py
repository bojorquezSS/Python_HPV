"""M1 Tr4: nine candidates and shared transmission change in 2019.

Adapted from the independent M0 calibrator; historical modules remain unchanged.

No incidence-derived rates are imported. The training-only frozen M0 solution
is one numerical seed; its held-out results never enter optimization or selection.
The original eight derivatives are reused without changing their scientific terms.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass, replace
from datetime import datetime, timezone
from pathlib import Path
from hpv.utils.result_paths import resolve_result_path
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


NAMES = ("If0", "L0", "H0", "beta_f1", "beta_m1", "a2", "PL", "PH", "PrC")
BASELINE = resolve_result_path(Path(__file__).resolve().parents[4]/"results/tr4_joint_calibration/run_20261109_1c0e0fe1", prefer_existing=True)
INDICATORS = ("HPV_f", "LSIL", "HSIL", "CC")
MODE = "constant_population_differentiated"
SEED = 20261109
RATE_SCALES = np.array([.1, 1., 1., .1, .1, .05])
COORDINATE_SCALES = np.array([.01, .005, .001, 1., 1., 1., 1., 1., 1.])
PHYSICAL_SCALES = np.array([.01, .005, .001, .1, 1., 1., .1, .1, .05])
BUDGET = {"starts": 6, "max_simulations": 3000, "max_seconds": 600.,
          "simulations_per_start": 500, "block_nfev": [10, 15, 35],
          "strict_seconds": 60., "diagnostic_max_simulations": 120}
SELECTION_RULE = ("Admissible, numerically verified joint-block converged candidates first; "
                  "lowest training objective within that category; otherwise lowest admissible "
                  "training objective explicitly provisional; deterministic seed-order tie break. "
                  "Clinical problems are reported, not converted to new post-hoc thresholds.")


@dataclass(frozen=True)
class Conditioning:
    vf0: float = .027775595742206824
    cf0: float = .000318
    im0: float = .05
    gamma_f: float = .72
    gamma_m: float = 1.36
    r_I: float = .32
    r_L: float = .22
    eV: float = .93


def _readonly(value, dtype=float):
    result = np.array(value, dtype=dtype, copy=True)
    result.setflags(write=False)
    return result


@dataclass(frozen=True)
class ObservationSet:
    years: np.ndarray
    counts: np.ndarray
    denominators: np.ndarray
    mask: np.ndarray
    scales: np.ndarray
    sample_counts: np.ndarray


@dataclass(frozen=True)
class PhaseInputs:
    observations: ObservationSet
    demographic: np.ndarray  # columns df, dm, d
    k_f: np.ndarray
    metadata: dict


@dataclass(frozen=True)
class PreparedInputs:
    training: PhaseInputs
    validation: PhaseInputs
    conditioning: Conditioning
    provenance: dict


# Reuse exactly the same data split, calendars, scales and external conditioning.
from .joint_temporal_calibration import prepare_inputs


def validate_theta(theta, conditioning=None):
    c = conditioning or Conditioning()
    theta = np.asarray(theta, float)
    remaining = 1 - c.vf0 - c.cf0
    if (theta.shape != (9,) or not np.all(np.isfinite(theta)) or np.any(theta < 0)
            or sum(theta[:3]) > remaining or not 0 <= c.im0 <= 1
            or c.vf0 < 0 or c.cf0 < 0 or remaining < 0):
        raise ValueError("Nine nonnegative finite parameters and admissible initial balances required")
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
    if z.shape != (9,) or not np.all(np.isfinite(z)) or np.any(z < 0) or np.any(z[:3] > 1):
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
    # Delegate unchanged demography/vaccination/progression to the M0 provider.
    # A pinned local annual index gives the left limit at the close of 2018.
    from . import joint_temporal_calibration as m0
    base = np.asarray(theta)[[0, 1, 2, 3, 4, 6, 7, 8]]
    p = m0.parameter_at(t, base, phase_inputs, conditioning, year_index)
    year = (int(phase_inputs.observations.years[year_index]) if year_index is not None
            else 2016 + float(t))
    factor = float(theta[5]) if year >= 2019 else 1.
    return replace(p, beta_f=p.beta_f*factor, beta_m=p.beta_m*factor)


def incidence_flows(state, p):
    sf, vf, infected, low, high, cancer, sm, im = state
    return np.array([p.beta_f*im/(sm+im)*(sf+(1-p.eV)*vf),
                     p.PL*infected, p.PH*low, p.PrC*high])


from hpv.calibrations.tr4.shared.budget import BudgetExhausted as BudgetExhausted


from hpv.calibrations.tr4.shared.budget import Budget as Budget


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
    annual_curves = []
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
            dense_points = sol.sol(times).T
            # The dense interpolant can differ by roundoff at known endpoints.
            # Export the actual augmented initial/final values for accumulators.
            dense_points[0, 8:] = 0.
            dense_points[-1, 8:] = sol.y[8:, -1]
            points = dense_points[:, :8]
            for ti, row in zip(times, dense_points):
                annual_curves.append([int(year), float((ti-start)*12), *map(float, row[8:]*phase_inputs.observations.denominators[index])])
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
            "annual_curves": annual_curves,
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
        matrix = np.empty((len(center), 9))
        for j in range(9):
            h = 2e-5*max(abs(z[j]), COORDINATE_SCALES[j])
            direction = -1. if j < 3 and z[j]+h > 1 else 1.
            shifted = z.copy()
            shifted[j] += direction*h
            matrix[:, j] = (self.residual(shifted)-center)/(direction*h)
        return matrix


def initializations(conditioning=None):
    # The archived M0 seed used training only. No held-out metrics are read here.
    from . import joint_temporal_calibration as m0
    selected = json.loads((BASELINE/"selected_solution.json").read_text(encoding="utf-8"))
    base = np.array([selected["theta"][name] for name in m0.NAMES])
    seeds = [("embedded_M0_a2_1", np.insert(base, 5, 1.))]
    rng = np.random.default_rng(SEED + 1)
    for label, theta in m0.initializations(conditioning)[1:]:
        a2 = float(np.exp(rng.uniform(np.log(.3), np.log(3.))))
        seeds.append((label, np.insert(theta, 5, a2)))
    for _, theta in seeds:
        validate_theta(theta, conditioning)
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
    rates = theta[6:9]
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
    matrix, schemes = np.empty((23, 9)), []
    for j in range(9):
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
                       out=np.zeros((9, 9)), where=np.outer(norms, norms) > 0)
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


def write_json(path, value):
    def cast(obj):
        if isinstance(obj, np.ndarray):
            return obj.tolist()
        if isinstance(obj, np.generic):
            return obj.item()
        if isinstance(obj, Path):
            return str(obj)
        raise TypeError(type(obj).__name__)
    with Path(path).open("x", encoding="utf-8") as handle:
        json.dump(value, handle, indent=2, ensure_ascii=False, default=cast, allow_nan=False)


def write_csv(path, names, rows):
    with Path(path).open("x", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(names)
        writer.writerows(rows)


def _observations_csv(path, observations):
    rows = []
    for i, year in enumerate(observations.years):
        for j, name in enumerate(INDICATORS):
            rows.append([int(year), name, float(observations.counts[i, j]) if observations.mask[i, j] else "",
                         bool(observations.mask[i, j]), float(observations.denominators[i])])
    write_csv(path, ["year", "indicator", "observed", "included", "denominator"], rows)







# BEGIN SHARED COMPATIBILITY
from hpv.calibrations.tr4.shared._compat import bind_legacy as _bind_shared_legacy
_bind_shared_legacy(__name__, {'BudgetExhausted': ['hpv.calibrations.tr4.shared.budget', 'BudgetExhausted'], 'Budget': ['hpv.calibrations.tr4.shared.budget', 'Budget']})
# END SHARED COMPATIBILITY


# BEGIN HISTORICAL ORCHESTRATION COMPATIBILITY
from hpv.calibrations.tr4.shared._compat import bind_legacy as _bind_historical_legacy
_bind_historical_legacy(__name__, {'run': ('hpv.experiments.tr4.historical.time_varying_beta_calibration', 'run')})
# END HISTORICAL ORCHESTRATION COMPATIBILITY

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    print(json.dumps(run(args.output), ensure_ascii=False, indent=2))
