"""Sensibilidad pareada de vacunación con parámetros guardados, sin calibración.

Reutiliza el integrador y el operador anual de Tr0. Solo cambia la conversión
de vacunación; todas las realizaciones brownianas proceden del ensamble guardado.
"""
from dataclasses import replace
from pathlib import Path
import argparse
import json
import numpy as np

from hpv.calibrations.Tr0.Tr0_eA.experiment import (
    Config, Experiment, NAMES, YEARS, MODE, calendar_date, annual_indices,
    population_diagnostics, reserve_run, write_csv,
)
from hpv.calibrations.Tr0.annual_incidence import annual_incidence
from hpv.models.tr0.vaccination import with_vaccination_formulation
from hpv.models.tr0.diagnostics import trapezoid

ROOT = Path(__file__).resolve().parents[4]
FORMULATIONS = ("weighted_rate", "weighted_coverage")
SOURCES = {
    "Tr0_eA": ROOT/"results/Tr0/calibracion/Tr0_eA/run_20261113_092514/unregularized",
    "Tr0_eB": ROOT/"results/Tr0/calibracion/Tr0_eB/run_20261113_092515/unregularized",
    "Tr0_eC": ROOT/"results/Tr0/calibracion/Tr0_eC/run_20261113_092515/unregularized",
}
OUTPUT = ROOT/"results/Tr0/sensibilidad_vacunacion/weighted_rate_vs_weighted_coverage"


class VaccinationSensitivity(Experiment):
    """No cambia el código de eA/eB/eC; el constructor exige selección explícita."""
    def __init__(self, config, *, vaccination_formulation):
        super().__init__(config)
        self.vaccination = with_vaccination_formulation(self.vaccination,
            formulation=vaccination_formulation, target_years=1.)
        i = int(np.flatnonzero(YEARS == 2022)[0])
        scenario = replace(self.parameters.scenario,
            kF=float(self.vaccination["kF"][i]),
            effective_coverage_f=float(self.vaccination["effective_coverage_f"][i]),
            vaccination_formulation=vaccination_formulation)
        metadata = dict(self.parameters.metadata)
        metadata["kF"] = replace(metadata["kF"], years=tuple(map(int, YEARS)),
            notes=f"Fixed-parameter sensitivity; {vaccination_formulation}; original annual child coverage and same-year CONAPO weight; no second weight; homogeneous aggregate hazard, no individual age assignment.")
        self.parameters = replace(self.parameters, kF=scenario.kF, scenario=scenario, metadata=metadata)


def load_source(path):
    path = Path(path)
    configuration = json.loads((path.parent/"experiment.json").read_text(encoding="utf-8"))
    fit = json.loads((path/"fit_metrics.json").read_text(encoding="utf-8"))
    if configuration.get("methodology_version") != "constraints_only_multistart_v2" or fit["strength"] != 0:
        raise ValueError("Require the selected principal unregularized Tr0 solution.")
    if configuration["start"] != "2016-01-01T00:00:00" or configuration["end"] != "2024-01-01T00:00:00":
        raise ValueError("Source must include 2016 through the close of 2023.")
    if configuration["demography_mode"] != MODE or configuration["sigma"] != .0003:
        raise ValueError("Source demographic mode or sigma differs from the agreed setup.")
    settings = dict(configuration["config"])
    for name in ("seeds", "regularizations"):
        settings[name] = tuple(settings[name])
    with np.load(path/"ensemble.npz", allow_pickle=False) as saved:
        arrays = {name: saved[name].copy() for name in
                  ("t", "states", "brownian_increments", "fine_brownian_increments")}
    domain = configuration["scientific_restrictions"]["aggregate_If0_domain"]
    theta = np.asarray(fit["theta"], dtype=float)
    if domain is not None and not domain[0] <= theta[0] <= domain[1]:
        raise ValueError("Saved If0 violates its source scientific domain.")
    return dict(path=path, configuration=configuration, theta=theta, config=Config(**settings), **arrays)


def simulate_pair(source):
    """Dos simulaciones con los mismos nueve estados iniciales y dW, sin ajuste."""
    output = {}
    for formulation in FORMULATIONS:
        e = VaccinationSensitivity(source["config"], vaccination_formulation=formulation)
        cfg = source["configuration"]
        for name, expected in cfg["fixed_parameters"].items():
            if getattr(e.parameters, name) != expected:
                raise ValueError(f"Fixed parameter differs from saved source: {name}")
        for name in ("coverage_f", "population_weight", "original_kF", "kM"):
            np.testing.assert_array_equal(e.vaccination[name], cfg["vaccine"][name])
        initial, parameters = e.model(source["theta"])
        np.testing.assert_array_equal(np.array([getattr(initial, n) for n in ("I0F", "I0M", "C0F")]), source["theta"][:3])
        np.testing.assert_array_equal([parameters.beta_f, parameters.beta_m, parameters.prC], source["theta"][3:])
        np.testing.assert_array_equal(source["states"][:, 0],
            np.broadcast_to(initial.state, source["states"][:, 0].shape))
        if initial.V0F != 0 or initial.V0M != 0 or initial.R0F != 0 or initial.R0M != 0:
            raise ValueError("Initial vaccinated/recovered states must remain zero.")
        # Usa los incrementos archivados, no un banco aleatorio nuevo.
        e.brownian = source["brownian_increments"].copy()
        e.fine_brownian = source["fine_brownian_increments"].copy()
        e.brownian.setflags(write=False)
        e.fine_brownian.setflags(write=False)
        t, states = e.ensemble(source["theta"])
        np.testing.assert_array_equal(t, source["t"])
        replay = None
        if formulation == "weighted_rate":
            np.testing.assert_array_equal(e.vaccination["kF"], cfg["vaccine"]["kF"])
            replay = bool(np.array_equal(states, source["states"]))
            if not replay:
                raise ValueError("Legacy formulation did not reproduce the saved trajectories exactly.")
        incidence = annual_incidence(t, states, parameters)
        h = e.config.step
        ksteps = np.repeat(e.vaccination["kF"], round(1/h))
        transfers = h*states[:, :-1, 0]*ksteps[None, :]
        cumulative = np.concatenate([np.zeros((len(states), 1)), np.cumsum(transfers, axis=1)], axis=1)
        yearly = transfers.reshape(len(states), 8, round(1/h)).sum(axis=2)
        output[formulation] = dict(t=t, states=states, parameters=parameters, vaccination=e.vaccination,
            incidence=incidence, vaccination_per_path=yearly, cumulative=cumulative,
            population=population_diagnostics(states, e.brownian, .0003), legacy_replay=replay)
    return output


def yearly_rows(name, variants):
    rows = []
    for formulation, r in variants.items():
        t, x = r["t"], r["states"]
        nf, nm = x[:, :, :5].sum(-1), x[:, :, 5:].sum(-1)
        ef = x[:, :, 0]+(1-r["parameters"].eV)*x[:, :, 1]
        ends = annual_indices(t)
        for i, year in enumerate(YEARS):
            a, b = (0 if i == 0 else ends[i-1]), ends[i]
            row = dict(experiment=name, formulation=formulation, year=int(year),
                interval_start=calendar_date(i).isoformat(), interval_end=calendar_date(i+1).isoformat(),
                original_coverage=float(r["vaccination"]["coverage_f"][i]),
                population_weight=float(r["vaccination"]["population_weight"][i]),
                effective_coverage=float(r["vaccination"]["effective_coverage_f"][i]), kF=float(r["vaccination"]["kF"][i]),
                vaccination_flow_normalized=float(r["vaccination_per_path"][:, i].mean()),
                cumulative_vaccination_normalized=float(r["cumulative"][:, b].mean()),
                Sf_close=float(x[:, b, 0].mean()), Vf_close=float(x[:, b, 1].mean()),
                effective_susceptibility_close=float(ef[:, b].mean()),
                Sf_annual_mean=float(trapezoid(x[:, a:b+1, 0], t[a:b+1], axis=1).mean()),
                Vf_annual_mean=float(trapezoid(x[:, a:b+1, 1], t[a:b+1], axis=1).mean()),
                effective_susceptibility_annual_mean=float(trapezoid(ef[:, a:b+1], t[a:b+1], axis=1).mean()),
                infection_per_100000=float(r["incidence"][:, i, 0].mean()*1e5),
                CC_per_100000=float(r["incidence"][:, i, 1].mean()*1e5),
                max_abs_Nf_minus_1=float(abs(nf[:, a:b+1]-1).max()),
                max_abs_Nm_minus_1=float(abs(nm[:, a:b+1]-1).max()))
            rows.append(row)
    return rows


def comparison_figure(name, variants):
    from matplotlib.figure import Figure
    from matplotlib.backends.backend_agg import FigureCanvasAgg
    figure = Figure(figsize=(13, 11), facecolor="white")
    FigureCanvasAgg(figure)
    axes = figure.subplots(3, 2)
    colors = {"weighted_rate": "#0072B2", "weighted_coverage": "#D55E00"}
    labels = {"weighted_rate": "Tasa ponderada: anterior", "weighted_coverage": "Cobertura ponderada: nueva"}
    for mode, r in variants.items():
        x = r["states"].mean(axis=0)
        curves = [x[:, 0]*100, x[:, 1]*100, (x[:, 0]+.07*x[:, 1])*100, r["cumulative"].mean(axis=0)*100]
        for ax, values in zip(axes.flat[:4], curves):
            ax.plot(2016+r["t"], values, color=colors[mode], linestyle="-" if mode == "weighted_rate" else "--",
                    linewidth=2, label=labels[mode])
        for j, ax in enumerate(axes.flat[4:]):
            ax.plot(YEARS, r["incidence"].mean(axis=0)[:, j]*1e5, color=colors[mode],
                    linestyle="-" if mode == "weighted_rate" else "--", linewidth=2, marker="o", markersize=3)
    titles = ("a  Susceptibles Sf", "b  Vacunadas Vf", "c  Susceptibilidad efectiva Sf + 0,07 Vf",
              "d  Transferencias acumuladas Sf → Vf", "e  Incidencia anual de infección femenina", "f  Incidencia anual de CC")
    for i, (ax, title) in enumerate(zip(axes.flat, titles)):
        ax.set_title(title, loc="left", fontsize=11)
        ax.set_xlabel("Año")
        ax.set_ylabel("% de mujeres de referencia" if i < 4 else "Casos nuevos por 100 000 mujeres")
        ax.set_ylim(bottom=0)
        ax.set_xticks(range(2016, 2025 if i < 4 else 2024, 2 if i < 4 else 1))
        ax.grid(axis="y", color="#DDE2E7", linewidth=.7)
        ax.spines[["top", "right"]].set_visible(False)
    figure.suptitle(f"{name}: sensibilidad de vacunación a parámetros fijos", y=.98, fontsize=16)
    handles, legends = axes[0, 0].get_legend_handles_labels()
    figure.legend(handles, legends, loc="lower center", bbox_to_anchor=(.5, .045), ncol=2, frameon=False)
    figure.text(.5, .018, "Mismas condiciones iniciales y realizaciones brownianas · σ = 0,0003 · sin recalibración · protección agregada, sin identificación individual por edad", ha="center", fontsize=8)
    figure.subplots_adjust(left=.09, right=.97, top=.92, bottom=.13, hspace=.45, wspace=.30)
    return figure


def execute(sources=None, output_root=OUTPUT, progress=print):
    sources = SOURCES if sources is None else sources
    loaded = {name: load_source(path) for name, path in sources.items()}
    output = reserve_run(output_root)
    annual, summary, parameters_rows, seeds = [], [], [], []
    rates_written = False
    for name, source in loaded.items():
        progress(f"{name}: parámetros principales archivados; weighted_rate vs weighted_coverage, sin optimización.", flush=True)
        variants = simulate_pair(source)
        annual.extend(yearly_rows(name, variants))
        folder = output/name
        folder.mkdir()
        initial = source["states"][0, 0]
        for n, value in zip(NAMES, source["theta"]):
            parameters_rows.append((name, n, value, "dimensionless" if n.endswith("0") else "year^-1", str(source["path"])))
        for n, value in source["configuration"]["fixed_parameters"].items():
            parameters_rows.append((name, n, value, "dimensionless" if n == "eV" else "year^-1/2" if n == "sigma" else "year^-1", str(source["path"])))
        for n, value in zip(("Sf0", "Vf0", "If0", "Rf0", "Cf0", "Sm0", "Vm0", "Im0", "Rm0"), initial):
            parameters_rows.append((name, n, value, "dimensionless", str(source["path"])))
        for path, seed in enumerate(source["config"].seeds):
            seeds.append((name, path, seed, source["config"].step, 2016, 2024, MODE, "saved increments; no resampling"))
        arrays = dict(t=source["t"], brownian_increments=source["brownian_increments"])
        trajectory = []
        for mode, r in variants.items():
            arrays.update({mode+"_states": r["states"], mode+"_annual_incidence": r["incidence"],
                mode+"_annual_vaccination": r["vaccination_per_path"], mode+"_cumulative_vaccination": r["cumulative"]})
            mean = r["states"].mean(axis=0)
            for time, state, cumulative in zip(r["t"], mean, r["cumulative"].mean(axis=0)):
                trajectory.append((mode, time, calendar_date(time).isoformat(), *state,
                    state[0]+.07*state[1], sum(state[:5]), sum(state[5:]), cumulative))
            pop = r["population"]
            inc = r["incidence"].mean(axis=0)
            summary.append(dict(experiment=name, formulation=mode, source_run=str(source["path"]),
                start="2016-01-01", end="2024-01-01", Sf_final=float(mean[-1, 0]), Vf_final=float(mean[-1, 1]),
                effective_susceptibility_final=float(mean[-1, 0]+.07*mean[-1, 1]),
                cumulative_vaccination=float(r["cumulative"][:, -1].mean()),
                infection_2022_per_100000=float(inc[6, 0]*1e5), CC_2022_per_100000=float(inc[6, 1]*1e5),
                infection_2023_per_100000=float(inc[7, 0]*1e5), CC_2023_per_100000=float(inc[7, 1]*1e5),
                cumulative_infection_per_100000=float(inc[:, 0].sum()*1e5), cumulative_CC_per_100000=float(inc[:, 1].sum()*1e5),
                legacy_replay_bitwise_equal=r["legacy_replay"], **pop))
        with (folder/"ensemble.npz").open("xb") as stream:
            np.savez_compressed(stream, **arrays)
        write_csv(folder/"trajectories.csv", ("formulation", "elapsed_year", "date", "Sf", "Vf", "If", "Rf", "Cf", "Sm", "Vm", "Im", "Rm", "effective_susceptibility", "Nf", "Nm", "cumulative_vaccination"), trajectory)
        figure = comparison_figure(name, variants)
        figure.savefig(folder/"vaccination_sensitivity.png", dpi=200, facecolor="white")
        figure.clear()
        if not rates_written:
            old, new = (variants[n]["vaccination"] for n in FORMULATIONS)
            write_csv(output/"vaccination_rates.csv", ("year", "original_child_coverage", "CONAPO_population_weight", "target_years", "original_rate", "effective_coverage_weighted_rate", "kF_weighted_rate", "effective_coverage_weighted_coverage", "kF_weighted_coverage"),
                [(int(y), old["coverage_f"][i], old["population_weight"][i], 1., old["original_kF"][i],
                  old["effective_coverage_f"][i], old["kF"][i], new["effective_coverage_f"][i], new["kF"][i]) for i, y in enumerate(YEARS)])
            rates_written = True
        progress(f"{name}: reproducción anterior exacta; Vf finales={[row['Vf_final'] for row in summary if row['experiment']==name]}", flush=True)
    write_csv(output/"annual_comparison.csv", tuple(annual[0]), [tuple(row.values()) for row in annual])
    write_csv(output/"comparison.csv", tuple(summary[0]), [tuple(row.values()) for row in summary])
    write_csv(output/"fixed_parameters.csv", ("experiment", "parameter", "value", "unit", "source_run"), parameters_rows)
    write_csv(output/"seeds.csv", ("experiment", "path", "seed", "step_years", "start_year", "end_year_exclusive", "demography_mode", "brownian_policy"), seeds)
    progress(f"Resultados de sensibilidad: {output}", flush=True)
    return output


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-root", type=Path, default=OUTPUT)
    for name, path in SOURCES.items():
        parser.add_argument("--source-"+name[-2:].lower(), type=Path, default=path)
    args = parser.parse_args(argv)
    return execute({name: getattr(args, "source_"+name[-2:].lower()) for name in SOURCES}, args.output_root)
