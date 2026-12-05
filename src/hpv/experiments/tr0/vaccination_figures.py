"""Genera las figuras principales de compartimentos desde las trayectorias archivadas."""

import argparse
import json
from pathlib import Path

import numpy as np
from matplotlib import rc_context
from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.figure import Figure
from matplotlib.ticker import StrMethodFormatter

ROOT = Path(__file__).resolve().parents[4]

from hpv.experiments.contrafactual.tr0_historical import source_hashes

DEFAULT_RESULTS = ROOT / "results/Tr0/proyecciones/vacunacion_historical"
PANELS = (("A) Women", ("Sf", "Vf", "If", "Rf", "Cf"), "N0F"),
          ("B) Men", ("Sm", "Vm", "Im", "Rm"), "N0M"))
STYLES = {
    "S": ("#0072B2", "-"),
    "V": ("#D9A400", "--"),
    "I": ("#D62728", "-."),
    "R": ("#228833", "-"),
    "C": ("#8E1538", (0, (1.5, 1.2))),
}


# Lee los nueve compartimentos sin ejecutar simulaciones ni calcular incidencias.
def load_trajectories(path):
    with np.load(path, allow_pickle=False) as archive:
        times = archive["times"].copy()
        states = archive["states"].copy()
        compartments = tuple(str(name) for name in archive["compartments"])
    expected = tuple(name for _, names, _ in PANELS for name in names)
    if (compartments != expected or times.ndim != 1 or len(times) < 2
            or states.ndim != 3 or states.shape[0] < 1
            or states.shape[1:] != (len(times), len(expected))
            or not np.isfinite(times).all() or np.any(np.diff(times) <= 0)
            or not np.isfinite(states).all() or np.any(states < 0)):
        raise ValueError(f"Trayectorias incompatibles o no finitas: {path}")
    return 2016 + times, states, compartments


# Grafica medias por sexo y verifica que las curvas coincidan con los datos archivados.
def write_all_compartments(folder, scenario, initial):
    years, states, compartments = load_trajectories(folder / f"{scenario}_trajectories.npz")
    mean = states.mean(axis=0)
    references = {key: float(initial[key]) for _, _, key in PANELS}
    if any(not np.isfinite(value) or value <= 0 for value in references.values()):
        raise ValueError("Las poblaciones de referencia deben ser finitas y positivas.")
    upper = max(100000., np.ceil(mean.max() * 1e5 / min(references.values()) / 10000) * 10000)
    with rc_context({"font.family": "DejaVu Sans", "font.size": 10,
                     "pdf.fonttype": 42, "axes.titleweight": "bold"}):
        figure = Figure(figsize=(13.5, 5.4), facecolor="white")
        FigureCanvasAgg(figure)
        axes = figure.subplots(1, 2)
        figure.subplots_adjust(left=.08, right=.985, bottom=.23, top=.90, wspace=.25)
        # Distingue los compartimentos por color y trazo, manteniendo una escala lineal común.
        for axis, (title, names, reference) in zip(axes, PANELS):
            # Reescala las medias por la población fija de referencia del sexo correspondiente.
            for name in names:
                values = mean[:, compartments.index(name)] * 1e5 / references[reference]
                color, style = STYLES[name[0]]
                line, = axis.plot(years, values, color=color, linestyle=style,
                                  linewidth=2.4, label=name)
                np.testing.assert_array_equal(line.get_ydata(), values)
            axis.set_title(title, fontsize=13, pad=12)
            axis.set_xlabel("Year", labelpad=8)
            axis.set_ylabel("Population per 100,000", labelpad=8)
            axis.set_xlim(years[0], years[-1])
            axis.set_ylim(0, upper)
            axis.set_xticks((2016, 2020, 2024, 2028, 2032, 2036, 2040))
            axis.yaxis.set_major_formatter(StrMethodFormatter("{x:,.0f}"))
            axis.grid(axis="y", color="#E2E8F0", linewidth=.7)
            axis.set_axisbelow(True)
            axis.spines["top"].set_visible(False)
            axis.spines["right"].set_visible(False)
            axis.legend(loc="upper center", bbox_to_anchor=(.5, -.22), ncol=len(names),
                        frameon=False, handlelength=2.1, columnspacing=1.1,
                        handletextpad=.5, borderaxespad=0)
        stem = folder / f"{scenario}_Tr0_all_compartments_2016_2040"
        paths = stem.with_suffix(".png"), stem.with_suffix(".pdf")
        figure.savefig(paths[0], dpi=300)
        figure.savefig(paths[1], metadata={"CreationDate": None, "ModDate": None})
        figure.clear()
    return paths


# Regenera solamente las figuras principales y comprueba la integridad de las demás salidas.
def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--results", type=Path, default=DEFAULT_RESULTS)
    args = parser.parse_args(argv)
    directory = args.results.resolve()
    initial = json.loads((directory / "initial_conditions.json").read_text(encoding="utf-8"))
    outputs = {f"E{i}/E{i}_Tr0_all_compartments_2016_2040.{extension}"
               for i in range(1, 8) for extension in ("png", "pdf")}
    protected = {name: digest for name, digest in source_hashes(directory).items()
                 if Path(name).as_posix() not in outputs}
    paths = []
    # Lee cada escenario existente y escribe únicamente sus dos figuras de compartimentos.
    for number in range(1, 8):
        scenario = f"E{number}"
        paths.extend(write_all_compartments(directory / scenario, scenario, initial))
    after = source_hashes(directory)
    if any(after.get(name) != digest for name, digest in protected.items()):
        raise RuntimeError("Se modificó una salida previa ajena a las figuras de compartimentos.")
    # Informa las rutas completas y la conservación de datos y figuras adicionales.
    for path in paths:
        print(path)
    print(f"Verified: 9 mean curves per scenario; {len(protected)} existing files unchanged.")


# Permite reproducir las figuras desde VS Code sin invocar el ejecutor de simulación.
if __name__ == "__main__":
    main()
