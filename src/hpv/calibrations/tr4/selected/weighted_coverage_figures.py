"""Shared recovered Tr4 graphical style, reading each new run's saved results.

No model, integrator or optimizer is imported. Historical files provide only
static graphical constants; all numerical series come from supplied run folders.
"""
import ast
import csv
import json
from pathlib import Path

import numpy as np


ROOT = Path(__file__).resolve().parents[5]
STYLE_SOURCES = {
    "F1": ROOT / "src/hpv/models/tr4/four_progression_blocks_experiment_F_report.py",
    "G": ROOT / "src/hpv/models/tr4/joint_epidemiological_CI_experiment_G_report.py",
}
STATES = ("Sf", "Vf", "If", "L", "H", "Cf", "Sm", "Im")
INDICATORS = ("HPV_f", "LSIL", "HSIL", "CC")
NAMES = ("incidencias_vs_SICAM.png", "compartimentos.png", "Sf_Vf.png", "poblaciones_totales.png")


def read_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def original_style(label):
    """Recover literal colors/titles without importing historical report code."""
    tree = ast.parse(STYLE_SOURCES[label].read_text(encoding="utf-8"))
    literals = {target.id: ast.literal_eval(node.value)
                for node in tree.body if isinstance(node, ast.Assign)
                for target in node.targets if isinstance(target, ast.Name)
                and target.id in ("COLORS", "TITLES")}
    return dict(color=literals["COLORS"][label], titles=literals["TITLES"],
                font_size=9, dpi=170)


def load_saved(label, folder):
    """Validate the CSV against its own saved calibration configuration."""
    folder = Path(folder)
    configuration = json.loads((folder/"configuracion.json").read_text(encoding="utf-8"))
    if (configuration["model"] != "Tr4" or configuration["scenario"] != label
            or configuration["vaccination_formulation"] != "weighted_coverage"):
        raise ValueError("Expected the saved weighted_coverage Tr4 recalibration")
    annual = read_csv(folder/"incidencias_anuales.csv")
    if len(annual) != 32:
        raise ValueError("Exactly 32 annual prediction cells are required")
    lookup = {(int(row["year"]), row["indicator"]): row for row in annual}
    years = np.arange(2016, 2024)
    expected_keys = {(int(year), indicator) for year in years for indicator in INDICATORS}
    if set(lookup) != expected_keys:
        raise ValueError("Duplicate/missing years or indicators in saved predictions")
    predicted = np.empty((8, 4))
    observed = np.full((8, 4), np.nan)
    mask = np.zeros((8, 4), bool)
    denominator = np.empty((8, 4))
    for i, year in enumerate(years):
        for j, indicator in enumerate(INDICATORS):
            row = lookup[int(year), indicator]
            predicted[i, j] = float(row["predicted"])
            mask[i, j] = row["observed"] != ""
            if mask[i, j]:
                observed[i, j] = float(row["observed"])
            if row["included"] != str(bool(mask[i, j])):
                raise ValueError("Inconsistent saved observation mask")
            denominator[i, j] = float(row["denominator"])
    spec = configuration["observations"]
    np.testing.assert_array_equal(years, spec["years"])
    np.testing.assert_array_equal(observed, np.asarray(spec["counts"], float))
    np.testing.assert_array_equal(mask, spec["mask"])
    np.testing.assert_array_equal(denominator, np.broadcast_to(np.asarray(spec["denominators"])[:, None], (8, 4)))
    if mask.sum() != 31 or mask[0, 3] or not mask[:, :3].all() or not mask[1:, 3].all():
        raise ValueError("SICAM must retain 31 observations and absent CC in 2016")
    if not np.isfinite(predicted).all() or np.any(predicted < 0):
        raise ValueError("Annual counts must be finite and nonnegative")
    # Detect a rescaling of predictions/observations relative to the saved fit.
    residual = predicted-observed
    metrics = read_csv(folder/"metricas.csv")
    for j, indicator in enumerate(("HPV", "LSIL", "HSIL", "CC")):
        saved = next(row for row in metrics if row["period"] == "2016-2023" and row["indicator"] == indicator)
        error = residual[mask[:, j], j]
        values = (np.mean(abs(error)), np.sqrt(np.mean(error**2)),
                  100*np.mean(abs(error/observed[mask[:, j], j])))
        np.testing.assert_allclose(values, [float(saved[k]) for k in ("MAE", "RMSE", "MAPE_percent")], rtol=1e-13)
    trajectory = read_csv(folder/"trayectorias.csv")
    time = np.asarray([float(row["t"]) for row in trajectory])
    calendar = np.asarray([float(row["year"]) for row in trajectory])
    states = np.asarray([[float(row[name]) for name in STATES] for row in trajectory])
    if (len(time) != 801 or np.any(np.diff(time) <= 0) or time[0] != 0 or time[-1] != 8
            or not np.isfinite(states).all() or np.min(states) < 0):
        raise ValueError("Invalid saved compartment trajectory")
    np.testing.assert_array_equal(calendar, 2016+time)
    np.testing.assert_array_equal(states[0], [configuration["initial_state"][name] for name in STATES])
    nf, nm = states[:, :6].sum(axis=1), states[:, 6:].sum(axis=1)
    np.testing.assert_array_equal(nf, [float(row["Nf"]) for row in trajectory])
    np.testing.assert_array_equal(nm, [float(row["Nm"]) for row in trajectory])
    np.testing.assert_allclose(np.r_[nf, nm], 1., atol=1e-9, rtol=0)
    return dict(label=label, years=years, predicted=predicted, observed=observed,
                mask=mask, denominator=denominator[:, 0], calendar=calendar,
                states=states, nf=nf, nm=nm, style=original_style(label))


def padded_limits(values):
    values = np.asarray(values, float)
    finite = values[np.isfinite(values)]
    lo, hi = float(finite.min()), float(finite.max())
    span = hi-lo
    padding = .05*span if span else .05*max(hi, 1.)
    return max(0., lo-padding), hi+padding


def common_limits(data):
    return dict(incidence=[padded_limits(np.concatenate([
                    np.r_[item["predicted"][:, j], item["observed"][:, j]] for item in data.values()]))
                          for j in range(4)],
                states=[padded_limits(np.concatenate([item["states"][:, j] for item in data.values()]))
                        for j in range(8)])


def bands(axis):
    """Original F/G report bands, change-year lines and grid."""
    axis.axvspan(2016, 2020, color="#80b5d0", alpha=.10)
    axis.axvspan(2020, 2022, color="#999999", alpha=.12)
    axis.axvspan(2022, 2024, color="#e4b265", alpha=.15)
    axis.axvline(2019, color="#8555a4", ls=":", lw=1, label="Cambio de tasas: 2019")
    axis.axvline(2020, color="#888888", ls=":", lw=.7)
    axis.axvline(2022, color="#a87516", ls=":", lw=.7)
    axis.grid(alpha=.2)


def build_figures(data, limits):
    from matplotlib.backends.backend_agg import FigureCanvasAgg
    from matplotlib.figure import Figure

    label, style = data["label"], data["style"]
    color = style["color"]
    legend_label = f"{label}: weighted_coverage"
    products = {}

    def new(shape, size):
        fig = Figure(figsize=size, layout="constrained", facecolor="white")
        FigureCanvasAgg(fig)
        axes = fig.subplots(*shape, squeeze=False)
        for axis in axes.flat:
            for spine in ("top", "right"):
                axis.spines[spine].set_visible(False)
        return fig, axes

    def finish(fig, first, title, name):
        handles, labels = first.get_legend_handles_labels()
        fig.legend(handles, labels, loc="outside lower center", ncols=2)
        fig.suptitle(title)
        products[name] = fig

    fig, axes = new((2, 2), (12, 8))
    for j, (axis, title) in enumerate(zip(axes.flat, style["titles"])):
        axis.plot(data["years"], data["predicted"][:, j], "o-", color=color, label=legend_label)
        mask = data["mask"][:, j]
        axis.scatter(data["years"][mask], data["observed"][mask, j], color="black", marker="s",
                     label="SICAM anual", zorder=5)
        bands(axis)
        axis.set(title=title, xlabel="Año", ylabel="Casos nuevos anuales",
                 xlim=(2015.8, 2023.5), xticks=data["years"], ylim=limits["incidence"][j])
        axis.tick_params(axis="x", rotation=35)
    finish(fig, axes.flat[0], f"Tr4-{label} · weighted_coverage · mismos 31 datos y pesos 1.0 / 0.3 / 1.5",
           "incidencias_vs_SICAM.png")

    fig, axes = new((2, 4), (18, 8))
    for j, (axis, name) in enumerate(zip(axes.flat, STATES)):
        axis.plot(data["calendar"], data["states"][:, j], color=color, label=legend_label)
        bands(axis)
        axis.set(title=name, xlabel="Año", ylabel="Fracción del mismo sexo",
                 xlim=(2016, 2024), ylim=limits["states"][j])
        axis.ticklabel_format(axis="y", style="sci", scilimits=(-3, 3))
    finish(fig, axes.flat[0], f"Tr4-{label} · ocho estados continuos · 2024.0 es sólo cierre de 2023",
           "compartimentos.png")

    fig, axes = new((1, 2), (12, 5))
    for j, (axis, name) in enumerate(zip(axes.flat, ("Sf", "Vf"))):
        axis.plot(data["calendar"], data["states"][:, j], color=color, label=legend_label)
        bands(axis)
        axis.set(title=name, xlabel="Año", ylabel="Fracción femenina", xlim=(2016, 2024),
                 ylim=limits["states"][j])
    finish(fig, axes.flat[0], f"Tr4-{label} · susceptibles y vacunadas · weighted_coverage", "Sf_Vf.png")

    fig, axes = new((1, 2), (12, 5))
    for axis, name, values in zip(axes.flat, ("Nf", "Nm"), (data["nf"], data["nm"])):
        axis.plot(data["calendar"], values, color=color, label=legend_label)
        bands(axis)
        axis.set(title=name, xlabel="Año", ylabel="Total normalizado del mismo sexo",
                 xlim=(2016, 2024), ylim=(0, 1.05))
        axis.text(.03, .06, f"Máx. |{name}−1| = {np.max(abs(values-1)):.2e}", transform=axis.transAxes)
    finish(fig, axes.flat[0], f"Tr4-{label} · totales poblacionales normalizados", "poblaciones_totales.png")
    verify_figure_data(products, data, limits)
    return products


def verify_figure_data(figures, data, limits):
    """Check displayed arrays and bounds directly; never infer incidence from stocks."""
    incidence = figures["incidencias_vs_SICAM.png"]
    if len(incidence.axes) != 4 or len(figures["compartimentos.png"].axes) != 8:
        raise ValueError("Original incidence/state panel distribution differs")
    for j, axis in enumerate(incidence.axes):
        line = axis.lines[0]
        np.testing.assert_array_equal(line.get_xdata(), data["years"])
        np.testing.assert_array_equal(line.get_ydata(), data["predicted"][:, j])
        selected = data["mask"][:, j]
        offsets = axis.collections[0].get_offsets()
        np.testing.assert_array_equal(offsets, np.column_stack((data["years"][selected], data["observed"][selected, j])))
        if len(offsets) != (8 if j < 3 else 7):
            raise ValueError("Incorrect SICAM marker count")
        values = np.r_[line.get_ydata(), offsets[:, 1]]
        if np.min(values) < axis.get_ylim()[0] or np.max(values) > axis.get_ylim()[1]:
            raise ValueError("Incidence axis hides data")
        np.testing.assert_array_equal(axis.get_ylim(), limits["incidence"][j])
        if axis.get_ylabel() != "Casos nuevos anuales":
            raise ValueError("Annual case-count unit differs")
    for j, axis in enumerate(figures["compartimentos.png"].axes):
        line = axis.lines[0]
        np.testing.assert_array_equal(line.get_xdata(), data["calendar"])
        np.testing.assert_array_equal(line.get_ydata(), data["states"][:, j])
        if np.min(line.get_ydata()) < axis.get_ylim()[0] or np.max(line.get_ydata()) > axis.get_ylim()[1]:
            raise ValueError("State axis hides data")


def write_saved_figures(folders):
    """Write the recovered figures beside supplied CSV/JSON files, never refit.

    The calibration executor owns run creation. This function neither creates a
    second run nor reads fixed historical run folders. Existing PNGs are rejected.
    """
    import matplotlib
    from matplotlib import rc_context
    matplotlib.use("Agg")

    if not folders or any(label not in ("F1", "G") for label in folders):
        raise ValueError("Supply saved F1 and/or G run folders")
    folders = {label: Path(folder) for label, folder in folders.items()}
    data = {label: load_saved(label, folder) for label, folder in folders.items()}
    first = next(iter(data.values()))
    for item in data.values():
        np.testing.assert_array_equal(first["observed"], item["observed"])
        np.testing.assert_array_equal(first["denominator"], item["denominator"])
    for folder in folders.values():
        for name in NAMES:
            if (folder/"figuras"/name).exists():
                raise FileExistsError("Figure already exists: "+str(folder/"figuras"/name))
    limits = common_limits(data)
    destinations = {}
    with rc_context({"font.size": 9, "axes.spines.top": False, "axes.spines.right": False}):
        for label, item in data.items():
            figures = build_figures(item, limits)
            try:
                folder = folders[label]
                (folder/"figuras").mkdir(exist_ok=True)
                for name, figure in figures.items():
                    with (folder/"figuras"/name).open("xb") as stream:
                        figure.savefig(stream, format="png", dpi=item["style"]["dpi"], bbox_inches="tight")
                destinations[label] = [str(folder/"figuras"/name) for name in NAMES]
                for path in destinations[label]:
                    print(path, flush=True)
            finally:
                for figure in figures.values():
                    figure.clear()
    return destinations
