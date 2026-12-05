"""Genera una figura de R0/Rv leyendo solo el CSV anual validado de Tr0.

Ejecución desde la raíz: .venv/Scripts/python.exe -B
examples/model_analysis/plot_tr0_r0_rv_2016_2023.py
No importa el modelo, recalcula indicadores ni ejecuta simulaciones.
"""

import argparse
import csv
import hashlib
from math import isfinite
from pathlib import Path

from matplotlib import rc_context
from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.figure import Figure

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_CSV = ROOT / "results/Tr0/model_analysis/ea_2016_2023_4181a6c0/annual_R0_Rv.csv"
FIGURE_NAME = "Tr0_R0_Rv_2016_2023"


# Lee los valores publicados sin modificar su precisión ni volver a calcularlos.
def read_annual_results(csv_path: Path) -> list[dict]:
    with csv_path.open(encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.DictReader(stream))
    values = []
    # Recupera únicamente las columnas necesarias para la figura y sus bloques.
    for row in rows:
        record = dict(year=int(row["year"]), block=int(row["ea_block"]),
                      R0=float(row["R0"]), Rv=float(row["Rv"]))
        # Rechaza datos no finitos sin corregir ni recortar los indicadores.
        if not all(isfinite(record[name]) and record[name] >= 0 for name in ("R0", "Rv")):
            raise ValueError("El CSV contiene indicadores inválidos.")
        values.append(record)
    # Exige los ocho años ordenados para evitar omisiones o duplicaciones visuales.
    if [row["year"] for row in values] != list(range(2016, 2024)):
        raise ValueError("El CSV debe contener exactamente los años 2016–2023 en orden.")
    if [row["block"] for row in values] != [1, 1, 1, 2, 3, 3, 4, 4]:
        raise ValueError("Los bloques del CSV no corresponden a la referencia eA.")
    return values


# Construye una sola figura con textos en inglés y bloques de calibración discretos.
def build_figure(rows: list[dict]) -> Figure:
    fig = Figure(figsize=(10.5, 6.2), facecolor="white")
    FigureCanvasAgg(fig)
    ax = fig.subplots()
    fig.subplots_adjust(left=0.10, right=0.98, bottom=0.18, top=0.97)
    # Marca los periodos tomando sus límites directamente de los años del CSV.
    for block in dict.fromkeys(row["block"] for row in rows):
        years = [row["year"] for row in rows if row["block"] == block]
        left, right = years[0] - 0.5, years[-1] + 0.5
        ax.axvspan(left, right, color="#CBD5E1", alpha=0.19 if block % 2 else 0.06, zorder=0)
        ax.text((left + right) / 2, 0.965, f"Period {block}",
                transform=ax.get_xaxis_transform(), ha="center", va="top",
                fontsize=9.5, color="#64748B")
        # Separa los bloques sin añadir otra entrada a la leyenda.
        if block != rows[0]["block"]:
            ax.axvline(left, color="#94A3B8", linewidth=0.8, linestyle=(0, (2, 4)), zorder=1)
    years = [row["year"] for row in rows]
    ax.plot(years, [row["R0"] for row in rows], color="#D62728", linewidth=2.3,
            marker="o", markersize=6, label=r"$R_0$", zorder=3)
    ax.plot(years, [row["Rv"] for row in rows], color="#0072B2", linewidth=2.3,
            marker="s", markersize=6, markerfacecolor="white", markeredgewidth=1.6,
            label=r"$R_0^v$", zorder=4)
    ax.axhline(1, color="#4B5563", linewidth=1.35, linestyle=(0, (5, 4)),
               label=r"$R_0 = 1$", zorder=2)
    near_threshold = next(row for row in rows if row["year"] == 2020)
    ax.annotate(f"2020: $R_0^v$ = {near_threshold['Rv']:.6f}",
                xy=(2020, near_threshold["Rv"]), xytext=(2020.05, 0.78),
                fontsize=9, color="#475569", ha="left",
                arrowprops=dict(arrowstyle="-", color="#94A3B8", linewidth=0.8))
    ax.set(xlabel="Year", ylabel="Reproduction number value", xlim=(2015.5, 2023.5),
           ylim=(0, 2.1), xticks=years, yticks=(0, 0.5, 1, 1.5, 2))
    ax.set_axisbelow(True)
    ax.grid(axis="y", color="#E2E8F0", linewidth=0.7)
    # Conserva solo los bordes que ayudan a leer los ejes.
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    # Atenúa los bordes restantes para mantener el contraste de las curvas.
    for side in ("left", "bottom"):
        ax.spines[side].set_color("#94A3B8")
    ax.tick_params(colors="#334155", labelsize=10)
    fig.legend(*ax.get_legend_handles_labels(), loc="center", bbox_to_anchor=(0.54, 0.055),
               ncol=3, frameon=False, fontsize=10, handlelength=2.5, columnspacing=1.6)
    return fig


# Exporta la misma figura a PNG y PDF y comprueba que el CSV permanezca intacto.
def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--csv", type=Path, default=DEFAULT_CSV)
    parser.add_argument("--output-dir", type=Path)
    args = parser.parse_args(argv)
    source = args.csv.resolve()
    original_hash = hashlib.sha256(source.read_bytes()).hexdigest()
    rows = read_annual_results(source)
    output = args.output_dir.resolve() if args.output_dir else source.parent / "figures"
    output.mkdir(parents=True, exist_ok=True)
    # Limita el estilo a esta exportación sin alterar la configuración de otros gráficos.
    with rc_context({"font.family": "DejaVu Sans", "axes.labelsize": 11,
                     "pdf.fonttype": 42, "savefig.facecolor": "white"}):
        figure = build_figure(rows)
        png = output / f"{FIGURE_NAME}.png"
        pdf = output / f"{FIGURE_NAME}.pdf"
        figure.savefig(png, dpi=300, metadata={"Title": "Tr0: annual R0 and Rv, 2016–2023",
                       "Description": f"Source: {source.name}; SHA-256: {original_hash}"})
        figure.savefig(pdf, metadata={"Title": "Tr0: annual R0 and Rv, 2016–2023",
                       "Subject": f"Frozen-parameter DFE evaluations; CSV SHA-256: {original_hash}",
                       "Creator": Path(__file__).name, "CreationDate": None, "ModDate": None})
    # Comprueba la conservación del archivo validado antes de informar las salidas.
    if hashlib.sha256(source.read_bytes()).hexdigest() != original_hash:
        raise RuntimeError("El CSV cambió durante la exportación.")
    print(png)
    print(pdf)
    return png, pdf


# Permite reproducir las exportaciones desde la terminal de VS Code.
if __name__ == "__main__":
    main()
