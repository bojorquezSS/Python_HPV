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


def _default(function, name):
    return inspect.signature(function).parameters[name].default


def prepare_inputs(raw=None):
    """Split raw observations before any transformation; no central recalculation."""
    dataset = original_dataset() if raw is None else raw
    original, constants = dataset.original_data, dataset.constants
    demo, obs, lesions = original["demography"], original["sicam"], original["lesions"]
    train = np.column_stack([np.asarray(obs["casos_HPV_f"])[:6],
                            np.asarray(lesions["casos_LSIL"])[:6],
                            np.asarray(lesions["casos_HSIL"])[:6],
                            np.r_[np.nan, np.asarray(lesions["casos_CC"])[:5]]]).astype(float)
    held = np.column_stack([np.asarray(obs["casos_HPV_f"])[6:8],
                           np.asarray(lesions["casos_LSIL"])[6:8],
                           np.asarray(lesions["casos_HSIL"])[6:8],
                           np.asarray(lesions["casos_CC"])[5:7]]).astype(float)
    mask = np.isfinite(train)
    if train.shape != (6, 4) or held.shape != (2, 4) or mask.sum() != 23:
        raise ValueError("Exactly 23 training and eight held-out female observations required")
    if np.any(train[mask] <= 0):
        raise ValueError("Positive finite training counts required; only CC 2016 is missing")
    scales = np.nanmean(train, axis=0)
    sample_counts = mask.sum(axis=0)
    train_obs = ObservationSet(_readonly(range(2016, 2022), int), _readonly(train),
                               _readonly(obs["Pob_F"][:6]), _readonly(mask, bool),
                               _readonly(scales), _readonly(sample_counts, int))
    val_obs = ObservationSet(_readonly(range(2022, 2024), int), _readonly(held),
                             _readonly(obs["Pob_F"][6:8]), _readonly(np.ones((2, 4)), bool),
                             _readonly(scales), _readonly(sample_counts, int))
    width = float(constants["demography_assumptions"]["cohort_width"])
    m_c = float(np.sum(demo["Def_CC_15_49"][:5]) / np.sum(demo["Nf_datos"][1:6]))
    m_c_as = float(np.sum(demo["Def_CC_15mas"][:5]) / np.sum(demo["Nf_15mas"][1:6]))
    mu_c = float(constants["demography"]["muertes_CC_GLOBOCAN"] /
                 constants["demography"]["prevalencia5_CC"])
    nf, nm = np.asarray(demo["Nf_datos"], float)[:8], np.asarray(demo["Nm_datos"], float)[:8]
    df = (np.asarray(demo["P45_49_f"], float)[:8] / width +
          np.asarray(demo["Def_f_15_49"], float)[:8]) / nf - m_c
    dm = (np.asarray(demo["P45_49_m"], float)[:8] / width +
          np.asarray(demo["Def_m_15_49"], float)[:8]) / nm
    d = (np.asarray(demo["Def_f_15mas"], float)[:8] /
         np.asarray(demo["Nf_15mas"], float)[:8]) - m_c_as + mu_c
    demographic = np.column_stack([df, dm, d])
    schedule = vaccination_schedule(scenario="historical_then_fixed", case=0,
                                    years=range(2016, 2024))
    weights = np.asarray(demo["P15_19_f"], float)[:8] / nf
    if not np.all(np.isfinite(demographic)) or np.any(demographic < 0):
        raise ValueError("Invalid experimental demographic hazards")
    if np.any(weights <= 0) or np.any(weights > 1):
        raise ValueError("Invalid susceptible age-composition weights")
    k_eff = schedule.k_f * weights
    ci_defaults = constants["initial_conditions"]
    vf0 = float(demo["P15_19_f"][0] / width / demo["Nf_datos"][0] * ci_defaults["coverage"])
    cf0 = float(ci_defaults["hpv16_C"] * ci_defaults["prevalence_C_100k"] / 1e5)
    c = Conditioning(vf0=vf0, cf0=cf0, im0=float(ci_defaults["CI_Im"]),
                     gamma_f=float(constants["transmission"]["gammaf"]),
                     gamma_m=float(constants["transmission"]["gammam"]),
                     r_I=float(constants["progression"]["rL"]),
                     r_L=float(constants["progression"]["rH"]),
                     eV=float(constants["transmission"]["eV"]))
    provenance = {"mC_train": m_c, "mCAs_train": m_c_as, "muC_external": mu_c,
                  "mortality_window": [2017, 2021], "vaccination_population": "quinquenio_15_19",
                  "no_SICAM_derived_rates": True, "no_previous_fit_initializations": True,
                  "training_years": [2016, 2021], "validation_years": [2022, 2023],
                  "external_information_status": "Retrospective conditional evaluation; external references may postdate 2021",
                  "initial_reference": {"If0": float(ci_defaults["CI_If"]),
                                        "L0": float(ci_defaults["hpv16_L"] * ci_defaults["prevalence_L"]),
                                        "H0": float(ci_defaults["hpv16_H"] * ci_defaults["prevalence_H"])}}
    def phase(observations, start, end):
        return PhaseInputs(observations, _readonly(demographic[start:end]), _readonly(k_eff[start:end]),
                           {"phase": "training" if start == 0 else "validation",
                            "closure_year": int(observations.years[-1]),
                            "mC_train": m_c, "mCAs_train": m_c_as, "muC_external": mu_c,
                            "vaccination_population": "quinquenio_15_19",
                            "coverage": list(map(float, schedule.coverage_f[start:end])),
                            "vaccination_original_rates": list(map(float, schedule.k_f[start:end])),
                            "vaccination_weights": list(map(float, weights[start:end]))})
    return PreparedInputs(phase(train_obs, 0, 6), phase(val_obs, 6, 8), c, provenance)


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


def run(output, *, prepared=None):
    """One bounded experiment; holdout is read by evaluation only after freezing selection."""
    output = Path(output)
    # A preparation-only directory is allowed; any actual experiment artifact blocks reuse.
    if output.exists():
        if any(p.name not in {"preservation_before.json", "focused_tests.txt", "report_before.md"}
               for p in output.iterdir()):
            raise FileExistsError("Output must be new or contain only the preservation baseline")
    else:
        create_output(output)
    prepared = prepare_inputs() if prepared is None else prepared
    train, c = prepared.training, prepared.conditioning
    seeds = initializations(c)
    root = Path(__file__).resolve().parents[4]
    protocol = root/"docs/tr4_joint_calibration_protocol.md"
    with (output/"protocol_frozen.md").open("x", encoding="utf-8") as handle:
        handle.write(protocol.read_text(encoding="utf-8"))
    write_json(output/"source_hashes.json", {
        str(path.relative_to(root)): hashlib.sha256(path.read_bytes()).hexdigest()
        for path in (Path(__file__), root/"src/hpv/models/tr4/equations.py",
                     root/"src/hpv/models/tr4/joint_temporal_report.py",
                     root/"tests/test_tr4_joint_temporal_calibration.py", protocol)})
    configuration = {"names": list(NAMES), "conditioning": asdict(c), "budget": BUDGET,
                     "seeds": [{"label": label, "theta": theta.tolist()} for label, theta in seeds],
                     "rng_seed": SEED, "method": "least_squares/trf; LSODA",
                     "training_years": [2016, 2021], "validation_years": [2022, 2023],
                     "training_observations": 23, "validation_observations": 8,
                     "selection_rule": SELECTION_RULE, "loss": "linear", "weights_per_indicator": [1]*4,
                     "metric_units": {"MAPE": "fraction", "relative_error": "fraction", "NRMSE": "RMSE / training mean", "NMAE": "MAE / training mean"},
                     "objective": "sum_j mean_y(((prediction-observed)/training_mean_j)^2), 23 training cells",
                     "rate_upper_bounds": "none; nonnegative mathematical domain",
                     "coordinate_scales": COORDINATE_SCALES.tolist(), "rate_encoding_scales": RATE_SCALES.tolist(),
                     "versions": {"python": platform.python_version(), "numpy": np.__version__, "scipy": scipy.__version__},
                     "rtol": 1e-9, "atol": 1e-12,
                     "vaccination_population": "quinquenio_15_19", "demography_mode": MODE,
                     "created_utc": datetime.now(timezone.utc).isoformat()}
    write_json(output/"configuration.json", configuration)
    write_json(output/"input_provenance.json", prepared.provenance)
    _observations_csv(output/"observations_training.csv", train.observations)
    write_csv(output/"training_scales.csv", ["indicator", "n", "scale_cases"],
              [[name, int(train.observations.sample_counts[j]), float(train.observations.scales[j])]
               for j, name in enumerate(INDICATORS)])
    write_csv(output/"training_external_inputs.csv", ["year", "df", "dm", "d", "k_effective"],
              [[int(year), *map(float, train.demographic[i]), float(train.k_f[i])]
               for i, year in enumerate(train.observations.years)])
    budget = Budget()
    evaluator = Evaluator(train, c, budget)
    records, candidates = [], []
    for order, (label, theta) in enumerate(seeds):
        print(json.dumps({"event": "start", "label": label, "simulation_count": budget.simulations}), flush=True)
        before, started = budget.simulations, time.perf_counter()
        evaluator.start_limit = min(budget.max_simulations, before+BUDGET["simulations_per_start"])
        blocks, current, final = [], theta.copy(), None
        for block_name, indices, nfev in zip(("A_CI", "B_rates", "C_joint"),
                                            (range(3), range(3, 8), range(8)), BUDGET["block_nfev"]):
            record, item = optimize_block(evaluator, current, indices, block_name, nfev)
            blocks.append(record)
            if item is not None:
                current, final = item["theta"], item
            if record["budget_exhausted"] and budget.simulations >= evaluator.start_limit:
                break
            if record["numerical_failure"]:
                break
        joint = blocks[-1] if blocks and blocks[-1]["label"] == "C_joint" else None
        record = {"label": label, "order": order, "theta_initial": theta.tolist(),
                  "theta": final["theta"].tolist() if final else None,
                  "J": final["J"] if final else None,
                  "success": bool(joint is not None and joint["success"]),
                  "status": joint["status"] if joint is not None else blocks[-1]["status"],
                  "message": joint["message"] if joint is not None else blocks[-1]["message"],
                  "nfev": sum(b["nfev"] or 0 for b in blocks), "njev": sum(b["njev"] or 0 for b in blocks),
                  "actual_simulations": budget.simulations-before,
                  "elapsed_seconds": time.perf_counter()-started,
                  "budget_exhausted": any(b["budget_exhausted"] for b in blocks),
                  "blocks": blocks, "active_mask": joint["active_mask"] if joint is not None else None}
        records.append(record)
        if final is not None:
            candidates.append((record, final["theta"].copy()))
        write_json(output/f"start_{label}.json", record)
        print(json.dumps({"event": "end", "label": label, "J": record["J"],
                          "converged": record["success"], "simulations": record["actual_simulations"]}), flush=True)
        if time.perf_counter()-budget.started >= budget.seconds or budget.simulations >= budget.max_simulations:
            break
    write_json(output/"multistart.json", records)
    write_json(output/"evaluation_log.json", evaluator.log)
    write_json(output/"computational_budget.json", {"actual_simulations": budget.simulations,
               "elapsed_seconds": time.perf_counter()-budget.started, "declared": BUDGET})
    if not candidates:
        raise RuntimeError("No admissible training candidate; all records were preserved")
    # Strict reevaluation uses training only and cannot change weights or seed definitions.
    strict_started = time.perf_counter()
    diagnostic_budget = Budget(max_simulations=BUDGET["diagnostic_max_simulations"],
                               seconds=BUDGET["strict_seconds"])
    strict, precision_records = [], []
    for record, theta in sorted(candidates, key=lambda pair: (not pair[0]["success"], pair[0]["J"], pair[0]["order"])):
        if time.perf_counter()-strict_started >= BUDGET["strict_seconds"]:
            break
        try:
            diagnostic_budget.reserve()
            outcome = simulate(theta, train, c, rtol=1e-11, atol=1e-14, dense=True,
                               check_quadrature=True, budget=diagnostic_budget)
            residual = residual_from_counts(outcome["counts"], train.observations)
            strict_j = float(residual@residual)
            original = evaluator.cache[tuple(theta)]["prediction"]
            delta = float(np.max(np.abs(outcome["counts"]-original)/train.observations.scales))
            precise = delta <= 1e-5 and outcome["checks"]["max_quadrature_error_normalized"] <= 1e-8
            precision_records.append({"label": record["label"], "passed": precise, "J_strict": strict_j,
                                      "max_difference_training_scale": delta, "checks": outcome["checks"]})
            if precise:
                strict.append((record, theta, outcome, strict_j))
        except (RuntimeError, ValueError, FloatingPointError) as exc:
            precision_records.append({"label": record["label"], "passed": False, "message": str(exc)})
    write_json(output/"candidate_precision_checks.json", precision_records)
    if not strict:
        raise RuntimeError("No training candidate passed strict numerical verification; no holdout evaluated")
    strict.sort(key=lambda item: (not item[0]["success"], item[3], item[0]["order"]))
    selected_record, theta, training_result, selected_j = strict[0]
    scientific = scientific_diagnostics(theta, train, c)
    write_json(output/"scientific_diagnostics.json", scientific)
    try:
        identifiability = focused_identifiability(theta, train, c, budget=diagnostic_budget)
    except (RuntimeError, ValueError, FloatingPointError) as exc:
        identifiability = {"status": "optional focal diagnostic incomplete", "message": str(exc),
                           "parameter_names": list(NAMES)}
    write_json(output/"identifiability.json", identifiability)
    try:
        dependence = im0_dependence(theta, train, c, budget=diagnostic_budget)
    except (RuntimeError, ValueError, FloatingPointError) as exc:
        dependence = {"status": "optional Im0 probe incomplete", "message": str(exc)}
    write_json(output/"Im0_dependence.json", dependence)
    write_json(output/"diagnostic_budget.json", {"actual_simulations": diagnostic_budget.simulations,
               "elapsed_seconds": time.perf_counter()-diagnostic_budget.started,
               "max_simulations": diagnostic_budget.max_simulations, "max_seconds": diagnostic_budget.seconds,
               "scope": "strict training reevaluation and optional focal diagnostics; no optimization"})
    parameter_rows = []
    for record, candidate, _, objective in strict:
        parameter_rows.append([record["label"], record["success"], objective, *candidate])
    write_csv(output/"candidate_parameters.csv", ["label", "converged", "J_strict", *NAMES], parameter_rows)
    selected = {"label": selected_record["label"], "theta": dict(zip(NAMES, map(float, theta))),
                "converged": selected_record["success"], "J": selected_j,
                "selection_rule": SELECTION_RULE, "conditioning": asdict(c),
                "numerical_checks_passed": True, "clinical_validation_claim": False,
                "best_nonconverged": min((r for r in records if not r["success"] and r["J"] is not None),
                                         key=lambda r: r["J"], default=None),
                "frozen_utc": datetime.now(timezone.utc).isoformat()}
    write_json(output/"selected_solution.json", selected)
    freeze_files = ("selected_solution.json", "configuration.json", "scientific_diagnostics.json",
                    "protocol_frozen.md", "source_hashes.json", "input_provenance.json",
                    "training_scales.csv", "observations_training.csv", "training_external_inputs.csv")
    freeze = {name: hashlib.sha256((output/name).read_bytes()).hexdigest() for name in freeze_files}
    write_json(output/"selection_freeze_manifest.json", freeze)
    print(json.dumps({"event": "selection_frozen", "label": selected["label"], "J_train": selected_j}), flush=True)
    # Only now is the validation observation object accessed for prediction and metrics.
    validation = prepared.validation
    validation_result = simulate(theta, validation, c, initial=training_result["final_state"],
                                 rtol=1e-11, atol=1e-14, dense=True, check_quadrature=True)
    _observations_csv(output/"observations_validation.csv", validation.observations)
    write_json(output/"metrics_training.json", metrics(training_result["counts"], train.observations))
    write_json(output/"metrics_validation.json", metrics(validation_result["counts"], validation.observations))
    rows = []
    for phase, data, result in (("training", train, training_result), ("validation", validation, validation_result)):
        for i, year in enumerate(data.observations.years):
            for j, indicator in enumerate(INDICATORS):
                pred = float(result["counts"][i, j])
                observed = float(data.observations.counts[i, j]) if data.observations.mask[i, j] else None
                error = pred-observed if observed is not None else None
                rows.append([int(year), phase, indicator, observed, pred, error,
                             abs(error) if error is not None else None,
                             error/observed if observed is not None else None])
    write_csv(output/"annual_predictions_2016_2023.csv",
              ["year", "phase", "indicator", "observed", "predicted", "signed_error", "absolute_error", "relative_error"], rows)
    times = np.r_[training_result["times"], validation_result["times"][1:]]
    states = np.vstack([training_result["states"], validation_result["states"][1:]])
    write_csv(output/"trajectories.csv", ["t", "year", *COMPARTMENTS],
              [[float(t), float(t+2016), *map(float, state)] for t, state in zip(times, states)])
    write_csv(output/"estimated_parameters.csv", ["parameter", "estimate", "units"],
              [[name, float(theta[j]), "normalized persons" if j < 3 else "year^-1"] for j, name in enumerate(NAMES)])
    write_csv(output/"initial_conditions.csv", ["compartment", "initial", "status"],
              [[name, float(initial_state(theta, c)[j]), "estimated" if j in (2, 3, 4) else
                "balance" if j in (0, 6) else "conditioned"] for j, name in enumerate(COMPARTMENTS)])
    validation_coarse = simulate(theta, validation, c, initial=training_result["final_state"])
    precision_delta = float(np.max(np.abs(validation_coarse["counts"]-validation_result["counts"])/train.observations.scales))
    validation_precision_passed = (precision_delta <= 1e-5 and
                                   validation_result["checks"]["max_quadrature_error_normalized"] <= 1e-8)
    write_json(output/"numerical_checks.json", {"training": training_result["checks"],
               "validation": validation_result["checks"], "precision": {
                   "max_relative_case_difference": precision_delta,
                   "validation_precision_passed": validation_precision_passed,
                   "training_precision_passed": True,
                   "difference_units": "absolute case difference / training indicator mean",
                   "boundary_state_continuity_error": float(np.max(np.abs(validation_result["boundary_states"][0]-training_result["final_state"])))}})
    matches = all(hashlib.sha256((output/name).read_bytes()).hexdigest() == value for name, value in freeze.items())
    write_json(output/"validation_freeze_check.json", {"matches": matches, "frozen_files": freeze,
               "same_parameters": True, "same_initial_conditions": True, "no_refitting": True,
               "validation_opened_after_selection": True})
    if not matches:
        raise RuntimeError("Frozen training selection changed during validation")
    from .joint_temporal_report import write_report
    write_report(output, Path(__file__).resolve().parents[4]/"docs/tr4_joint_calibration_results.md")
    return {"output": str(output), "selected": selected["label"], "J_training": selected_j,
            "converged": selected["converged"], "main_simulations": budget.simulations,
            "training_metrics": metrics(training_result["counts"], train.observations),
            "validation_metrics": metrics(validation_result["counts"], validation.observations)}


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    print(json.dumps(run(args.output), ensure_ascii=False, indent=2))
