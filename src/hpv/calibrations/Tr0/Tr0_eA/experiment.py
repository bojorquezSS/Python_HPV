"""Calibración independiente de seis parámetros de Tr0 con ruido común.

Se integra 2016–2023 sin reinicialización; solo los registros de 2022 se ajustan
contra las integrales anuales de qI y qC en [6,7], durante 2022.
HPV+LSIL+HSIL como incidencia de infección es una hipótesis operativa.
Dos datos no identifican seis parámetros; las referencias solo inicializan.
"""
from dataclasses import asdict, dataclass, replace
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo
import argparse
import csv
import json

import numpy as np
from scipy.optimize import least_squares
from scipy.special import expit, logit, softmax

from hpv.data import original_dataset, recalculate
from hpv.data.schema import Metadata
from hpv.parameters.transmission import original_observations as transmission_observations
from hpv.parameters.progression import original_observations as progression_observations
from hpv.models.tr0.initial_conditions import initial_conditions
from hpv.models.tr0.parameters import parameters_2022, annual_vaccination_parameters
from hpv.models.tr0.vaccination import with_vaccination_formulation, VACCINATION_FORMULATIONS
from hpv.models.tr0.simulation import simulate
from hpv.utils.vaccination import vaccination_schedule
from ..annual_incidence import annual_incidence, OPERATOR, FLOWS

NAMES = ("If0", "Im0", "Cf0", "beta_f", "beta_m", "prC")
MODE = "constant_population_differentiated"
START = datetime(2016, 1, 1)
END = datetime(2024, 1, 1)
YEARS = np.arange(2016, 2024)
DURATION = 8.
COMPARISON_TIME = 7.
TIME_NOTE = "Se integra qI y qC por trayectoria durante cada año y después se promedia. Solo 2022, intervalo [6,7] (01/01/2022–01/01/2023), entra al objetivo. HPV+LSIL+HSIL como incidencia de infección de Tr0 es una hipótesis operativa, no equivalencia epidemiológica demostrada."


def calendar_date(time):
    """Años calendario exactos, incluidos 2016/2020 bisiestos, con pasos en años."""
    year_index = int(np.floor(time))
    left = datetime(2016+year_index, 1, 1)
    right = datetime(2017+year_index, 1, 1)
    return left+(right-left)*(float(time)-year_index)


def annual_indices(t):
    indices = []
    for elapsed in range(1, 9):
        matches = np.flatnonzero(np.isclose(t, elapsed, rtol=0, atol=1e-12))
        if len(matches) != 1:
            raise ValueError("La malla debe incluir un único cierre de cada año 2016–2023.")
        indices.append(int(matches[0]))
    return np.asarray(indices)


def observations_annual():
    """Datos para visualización: no reconstruye CC 2016 ni amplía el objetivo."""
    trans, prog = transmission_observations(), progression_observations()
    counts = np.full((8, 2), np.nan)
    denominators = np.empty(8)
    components = []
    for row, year in enumerate(YEARS):
        def index(axis, optional=False):
            matches = np.flatnonzero(axis == year)
            if optional and len(matches) == 0:
                return None
            if len(matches) != 1:
                raise ValueError(f"Se requiere una única observación de {year}.")
            return int(matches[0])
        i, j, k = index(trans.years), index(prog.years), index(prog.cc_years, optional=True)
        denominator = float(trans.Pob_F[i])
        if denominator <= 0 or denominator != prog.Pob_F[j]:
            raise ValueError("Denominadores SICAM incompatibles.")
        record = dict(HPV_f=int(trans.casos_HPV_f[i]), LSIL=int(prog.casos_LSIL[j]),
                      HSIL=int(prog.casos_HSIL[j]), CC=None if k is None else int(prog.casos_CC[k]))
        counts[row, 0] = record["HPV_f"]+record["LSIL"]+record["HSIL"]
        if k is not None:
            counts[row, 1] = record["CC"]
        components.append(record)
        denominators[row] = denominator
    mask = np.isfinite(counts)
    used = mask & (YEARS[:, None] == 2022)
    return dict(years=YEARS.copy(), counts=counts, denominators=denominators,
                normalized=counts/denominators[:, None], observed=mask, used_in_objective=used,
                components=components, interpretation=TIME_NOTE,
                source="SICAM providers; R344/R341 (2016), R442 (2017–2023); CC 2016 absent")


@dataclass(frozen=True)
class Config:
    step: float = .01
    seeds: tuple[int, ...] = tuple(range(202200, 202216))
    regularizations: tuple[float, ...] = (0., .01)
    selected_regularization: float = 0.
    max_nfev: int = 150
    vaccination_formulation: str = "weighted_coverage"

    def validate(self):
        if not np.isfinite(self.step) or self.step <= 0 or not np.isclose(round(1/self.step)*self.step, 1, rtol=0, atol=1e-14):
            raise ValueError("El paso debe dividir un año exactamente.")
        if len(self.seeds) < 2 or len(set(self.seeds)) != len(self.seeds):
            raise ValueError("Se requieren semillas distintas para al menos dos trayectorias.")
        if self.selected_regularization not in self.regularizations or any(not np.isfinite(v) or v < 0 for v in self.regularizations):
            raise ValueError("La regularización seleccionada debe pertenecer a los pesos no negativos explorados.")
        if self.max_nfev < 1:
            raise ValueError("max_nfev debe ser positivo.")
        if self.vaccination_formulation not in VACCINATION_FORMULATIONS:
            raise ValueError("Invalid vaccination_formulation.")


def observations_2022():
    """Solo conteos observados; CC se indexa en su eje propio 2017–2023."""
    trans, prog = transmission_observations(), progression_observations()
    def index(axis):
        matches = np.flatnonzero(axis == 2022)
        if len(matches) != 1:
            raise ValueError("Se requiere una única observación de 2022.")
        return int(matches[0])
    i, j, k = index(trans.years), index(prog.years), index(prog.cc_years)
    denominator = float(trans.Pob_F[i])
    if denominator <= 0 or denominator != prog.Pob_F[j]:
        raise ValueError("Denominadores SICAM incompatibles.")
    components = dict(HPV_f=int(trans.casos_HPV_f[i]), LSIL=int(prog.casos_LSIL[j]),
                      HSIL=int(prog.casos_HSIL[j]), CC=int(prog.casos_CC[k]))
    counts = np.array([components["HPV_f"]+components["LSIL"]+components["HSIL"], components["CC"]], dtype=float)
    if not np.all(np.isfinite(counts)) or np.any(counts <= 0):
        raise ValueError("Se requieren dos conteos positivos finitos.")
    return dict(year=2022, components=components, denominator=denominator,
                counts=counts, normalized=counts/denominator,
                source="hpv.parameters.transmission.original_observations; hpv.parameters.progression.original_observations; R442",
                units="registros durante 2022; normalizados por población femenina SICAM de referencia, no prevalencias puntuales",
                interpretation=TIME_NOTE)


def coupled_brownian(config):
    """Banco fijo PCG64: incrementos finos y gruesos acoplados, sin resembrar el objetivo."""
    config.validate()
    n = round(DURATION/config.step)
    fine = np.array([np.random.default_rng(seed).standard_normal(2*n)*np.sqrt(config.step/2)
                     for seed in config.seeds])
    coarse = fine.reshape(len(config.seeds), n, 2).sum(axis=2)
    fine.setflags(write=False)
    coarse.setflags(write=False)
    return coarse, fine


class Experiment:
    def __init__(self, config=Config()):
        config.validate()
        self.config = config
        self.observations = observations_2022()
        self.annual_observations = observations_annual()
        general = recalculate(original_dataset())
        self.initial = initial_conditions(general)
        self.parameters = parameters_2022(general, self.initial, case=1, sigma=.0003,
                                          coverage_source="historical_2022",
                                          vaccination_population="quinquenio_15_19",
                                          vaccination_formulation=config.vaccination_formulation)
        schedule = vaccination_schedule(scenario="historical_then_fixed", case=1,
                                         years=tuple(map(int, YEARS)))
        nodes = annual_vaccination_parameters(general, YEARS, schedule=schedule,
            vaccination_formulation=config.vaccination_formulation)
        self.vaccination = dict(years=YEARS.copy(), coverage_f=nodes["coverage_f"],
            population_weight=nodes["weights"], original_kF=nodes["k_f_unweighted"],
            kF=nodes["k_f"], kM=nodes["k_m"], effective_coverage_f=nodes["effective_coverage_f"],
            vaccination_formulation=config.vaccination_formulation, source=schedule.metadata)
        self.reference = np.array([self.initial.I0F, self.initial.I0M, self.initial.C0F,
                                   self.parameters.beta_f, self.parameters.beta_m, self.parameters.prC])
        # Compatibilidad del atributo: reference es SOLO un punto inicial, nunca un prior.
        self.experiment_id = "Tr0_eA"
        self.aggregate_domain = None
        p = self.parameters
        # Cotas computacionales de positividad de Euler, no intervalos clínicos.
        self.rate_ceilings = np.array([1/config.step-max(self.vaccination["kF"])-p.dF,
                                       1/config.step-p.kM-p.dM,
                                       1/config.step-p.gamma_f-p.dF])
        if np.any(self.rate_ceilings <= self.reference[3:]) or config.step*(p.gamma_m+p.dM) >= 1:
            raise ValueError("El paso no admite las tasas de referencia con coeficientes Euler positivos.")
        self.brownian, self.fine_brownian = coupled_brownian(config)
        if np.min(1-config.step*p.dc+p.sigma*self.brownian) <= 0:
            raise ValueError("El banco fijo no conserva positividad de Cf con este paso; no se recorta ruido.")
        self.z_reference = self.encode(self.reference)
        self.evaluations = 0
        self._last_z = None
        self._last_prediction = None

    def encode(self, theta):
        theta = np.asarray(theta, dtype=float)
        i, m, c = theta[:3]
        if np.any(theta <= 0) or i+c >= .5 or m >= .5 or np.any(theta[3:] >= self.rate_ceilings):
            raise ValueError("Referencia fuera de la región de mayoría susceptible y positividad.")
        return np.array([np.log(i/(.5-i-c)), logit(m/.5), np.log(c/(.5-i-c)),
                         *logit(theta[3:]/self.rate_ceilings)])

    def decode(self, z):
        z = np.asarray(z, dtype=float)
        guard = 8*np.finfo(float).eps
        weights = np.maximum(softmax([z[0], z[2], 0.]), guard)
        allocations = .5*weights/weights.sum()
        unit = np.clip(expit(z), guard, 1-guard)
        return np.array([allocations[0], .5*unit[1], allocations[1],
                         *(self.rate_ceilings*unit[3:])])

    def model(self, theta):
        theta = np.asarray(theta, dtype=float)
        if theta.shape != (6,) or not np.all(np.isfinite(theta)) or np.any(theta[3:] <= 0) or np.any(theta[3:] >= self.rate_ceilings):
            raise ValueError("Se requieren seis candidatos finitos y tasas dentro de las cotas computacionales.")
        i, m, c, bf, bm, pc = map(float, theta)
        if not (i >= 0 and c >= 0 and m >= 0 and i+c < .5 and m < .5):
            raise ValueError("Las CI deben ser no negativas y de mayoría susceptible.")
        initial = replace(self.initial, S0F=1-i-c, I0F=i, C0F=c, V0F=0., R0F=0.,
                          S0M=1-m, I0M=m, V0M=0., R0M=0.)
        metadata = dict(self.parameters.metadata)
        for name in ("beta_f", "beta_m", "prC"):
            metadata[name] = Metadata(name, "Tr0_eA: candidato experimental independiente", "year^-1", (2022,),
                                      "model_specific", "Local candidate; central parameters untouched. beta_mode records initialization policy only.")
        parameters = replace(self.parameters, beta_f=bf, beta_m=bm, prC=pc, metadata=metadata)
        return initial, parameters

    def ensemble(self, theta, *, refined=False):
        initial, parameters = self.model(theta)
        bank = self.fine_brownian if refined else self.brownian
        step = self.config.step/2 if refined else self.config.step
        per_year = round(1/step)
        paths = []
        state_names = ("S0F", "V0F", "I0F", "R0F", "C0F", "S0M", "V0M", "I0M", "R0M")
        for increments in bank:
            # Integración por tramos: conserva los nueve estados en cada frontera.
            # initial.N0F/N0M conservan su referencia normalizada; no hay reinicio epidemiológico.
            current = initial
            segments = []
            for year_index, year in enumerate(YEARS):
                kf = float(self.vaccination["kF"][year_index])
                scenario = replace(parameters.scenario, reference_year=int(year), kF=kf,
                    coverage_f=float(self.vaccination["coverage_f"][year_index]),
                    population_weight=float(self.vaccination["population_weight"][year_index]),
                    original_kF=float(self.vaccination["original_kF"][year_index]),
                    effective_coverage_f=float(self.vaccination["effective_coverage_f"][year_index]),
                    coverage_source="historical_2016_2023")
                annual_parameters = replace(parameters, kF=kf, kM=0., scenario=scenario)
                segment = simulate(annual_parameters, current, step=step, duration=1.,
                    brownian_increments=increments[year_index*per_year:(year_index+1)*per_year],
                    demography_mode=MODE)
                segments.append(segment.states if year_index == 0 else segment.states[1:])
                current = replace(initial, **dict(zip(state_names, segment.states[-1])))
            paths.append(np.concatenate(segments, axis=0))
        states = np.stack(paths)
        if not np.all(np.isfinite(states)) or np.min(states) < 0:
            raise ValueError("Trayectoria no finita o negativa: no se renormaliza ni recorta.")
        return np.arange(round(DURATION/step)+1)*step, states

    def prediction(self, z):
        if self._last_z is not None and np.array_equal(z, self._last_z):
            return self._last_prediction.copy()
        t, states = self.ensemble(self.decode(z))
        _, parameters = self.model(self.decode(z))
        pred = annual_incidence(t, states, parameters)[:, 6].mean(axis=0)
        self._last_z, self._last_prediction = np.array(z, copy=True), pred.copy()
        self.evaluations += 1
        return pred

    def residual(self, z, strength):
        # Dos residuos relativos; no se presuponen errores Poisson ni prevalencias.
        data = (self.prediction(z)-self.observations["normalized"])/self.observations["normalized"]
        if strength < 0 or not np.isfinite(strength):
            raise ValueError("El peso debe ser finito y no negativo.")
        if strength == 0:
            return data
        # Sensibilidad numérica opcional: mínima carga inicial en la escala .5
        # definida por mayoría susceptible. No usa centros Tr0/F1/G ni tasas.
        return np.r_[data, np.sqrt(strength)*self.decode(z)[:3]/.5]

    def fit(self, strength, progress=print, *, z_initial=None, start_label="reference"):
        initial_evaluations = self.evaluations
        start = self.z_reference.copy() if z_initial is None else np.array(z_initial, copy=True)
        progress(f"Ajuste lambda={strength}, inicio={start_label}: seis candidatos, dos observaciones, ruido fijo.", flush=True)
        result = least_squares(lambda z: self.residual(z, strength), start,
                               method="trf", max_nfev=self.config.max_nfev,
                               ftol=1e-9, xtol=1e-9, gtol=1e-9)
        residual = self.residual(result.x, strength)
        record = dict(strength=strength, start_label=start_label, initial_theta=self.decode(start),
                      theta=self.decode(result.x), z=result.x,
                      prediction=self.prediction(result.x), residual=residual[:2],
                      data_objective=float(residual[:2]@residual[:2]),
                      regularization_objective=float(residual[2:]@residual[2:]),
                      total_objective=float(residual@residual), success=bool(result.success),
                      message=result.message, nfev=result.nfev,
                      simulations_evaluations=self.evaluations-initial_evaluations,
                      data_jacobian=result.jac[:2], optimality=result.optimality)
        progress(f"lambda={strength}: Jdatos={record['data_objective']:.8g}, Jtotal={record['total_objective']:.8g}, success={result.success}", flush=True)
        return record


def population_diagnostics(states, increments, sigma):
    nf, nm = states[:, :, :5].sum(axis=2), states[:, :, 5:].sum(axis=2)
    expected = sigma*states[:, :-1, 4]*increments
    return dict(Nf_min=float(nf.min()), Nf_max=float(nf.max()),
                max_abs_Nf_minus_1=float(abs(nf-1).max()),
                Nf_ensemble_mean_final=float(nf[:, -1].mean()),
                max_abs_Nm_minus_1=float(abs(nm-1).max()),
                max_female_stochastic_balance_roundoff=float(abs(np.diff(nf, axis=1)-expected).max()),
                min_state=float(states.min()), all_finite=bool(np.isfinite(states).all()),
                trajectory_count=len(states),
                interpretation="Nf closeness is reported descriptively; no scientific acceptance threshold imposed. dNf=sigma*Cf*dW; dNm=0. No clipping or renormalization.")


def reserve_run(root, now=None):
    root = Path(root)
    root.mkdir(parents=True, exist_ok=True)
    moment = now or datetime.now(ZoneInfo("America/Hermosillo"))
    name = moment.strftime("run_%Y%m%d_%H%M%S")
    suffix = 0
    while True:
        path = root/(name if suffix == 0 else f"{name}_{suffix:02d}")
        try:
            path.mkdir()
            return path
        except FileExistsError:
            suffix += 1


def _plain(value):
    if isinstance(value, np.ndarray):
        return _plain(value.tolist())
    if isinstance(value, np.generic):
        return value.item()
    if isinstance(value, dict):
        return {k: _plain(v) for k, v in value.items()}
    if isinstance(value, (tuple, list)):
        return [_plain(v) for v in value]
    if isinstance(value, float) and not np.isfinite(value):
        return None
    return value


def write_json(path, value):
    with Path(path).open("x", encoding="utf-8") as stream:
        json.dump(_plain(value), stream, ensure_ascii=False, allow_nan=False, indent=2)
        stream.write("\n")


def write_csv(path, header, rows):
    with Path(path).open("x", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(header)
        writer.writerows(rows)


def execute(config=Config(), output_root="results/Tr0/calibracion/Tr0_eA", progress=print, *, flat_results=False):
    from ..independent_fit import execute as execute_shared
    return execute_shared(Experiment(config), output_root, progress, flat_results=flat_results)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-root", type=Path, default=Path("results/Tr0/calibracion/Tr0_eA"))
    parser.add_argument("--max-nfev", type=int, default=150)
    parser.add_argument("--vaccination-formulation", choices=VACCINATION_FORMULATIONS, default="weighted_coverage")
    parser.add_argument("--temporal-blocks", action="store_true", help="Ajustar las 15 incidencias disponibles con 12 parámetros por bloques.")
    args = parser.parse_args(argv)
    if args.temporal_blocks:
        from ..temporal_blocks import execute as execute_blocks
        return execute_blocks("Tr0_eA", Config(max_nfev=args.max_nfev, regularizations=(0.,),
            vaccination_formulation=args.vaccination_formulation), args.output_root)
    execute(Config(max_nfev=args.max_nfev, regularizations=(0.,), selected_regularization=0.,
                   vaccination_formulation=args.vaccination_formulation), args.output_root, flat_results=True)
