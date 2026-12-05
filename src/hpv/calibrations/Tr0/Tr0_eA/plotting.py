"""Presentación de Tr0_eA: dos paneles, sin cargar resultados de otros modelos."""
import numpy as np
from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.figure import Figure
from matplotlib.ticker import FuncFormatter, MaxNLocator


def comparison_figure(annual_mean, observations, config):
    figure = Figure(figsize=(12, 5.8), facecolor="white")
    FigureCanvasAgg(figure)
    axes = figure.subplots(1, 2, sharex=True)
    figure.subplots_adjust(left=.09, right=.98, bottom=.30, top=.80, wspace=.28)
    formatter = FuncFormatter(lambda value, _: f"{value:,.1f}".replace(",", "\u2009").replace(".", ","))
    years = observations["years"]
    annual_mean = np.asarray(annual_mean)
    if annual_mean.shape != (8, 2):
        raise ValueError("Se requieren ocho incidencias anuales para cada uno de los dos flujos.")
    for j, (axis, title) in enumerate(zip(axes, ("a  HPV + LSIL + HSIL", "b  CC"))):
        axis.axvspan(2021.75, 2022.25, color="#F0F0F0", zorder=0)
        axis.plot(years, annual_mean[:, j]*1e5, color="#0072B2", linewidth=2.2,
                  label="Tr0: incidencia anual media", zorder=2)
        used = observations["used_in_objective"][:, j]
        compare = observations["observed"][:, j] & ~used
        axis.scatter(years[compare], observations["normalized"][compare, j]*1e5,
                     color="black", edgecolor="white", linewidth=.7, s=40,
                     label="SICAM: solo comparación", zorder=3)
        axis.scatter(years[used], observations["normalized"][used, j]*1e5,
                     color="black", marker="*", s=125, label="SICAM 2022: calibración", zorder=4)
        axis.set_title(title, loc="left", fontsize=12, fontweight="bold", pad=10)
        axis.set(xlim=(2015.8, 2023.2), ylim=(0, None), ylabel="Casos nuevos anuales por 100 000 mujeres",
                 xlabel="Año calendario")
        axis.set_xticks(years)
        axis.yaxis.set_major_locator(MaxNLocator(nbins=5))
        axis.yaxis.set_major_formatter(formatter)
        axis.grid(axis="y", color="#DDE2E7", linewidth=.7)
        axis.set_axisbelow(True)
        axis.tick_params(labelsize=9)
        for side in ("top", "right"):
            axis.spines[side].set_visible(False)
    figure.suptitle("Tr0_eA: incidencias anuales frente a SICAM · 2016–2023", y=.965, fontsize=16, fontweight="bold")
    figure.text(.5, .885, f"{len(config.seeds)} trayectorias · σ = 0,0003 · parámetros de 2022 · vacunación histórica anual · ajuste solo 2022",
                ha="center", fontsize=10, color="#46515C")
    handles, labels = axes[0].get_legend_handles_labels()
    figure.legend(handles, labels, loc="lower center", bbox_to_anchor=(.5, .15), ncol=3, frameon=False, fontsize=9)
    figure.text(.5, .085, "Líneas: integrales anuales por trayectoria y media posterior. Puntos: registros anuales SICAM normalizados.",
                ha="center", fontsize=9, color="#46515C")
    figure.text(.5, .045, "Hipótesis operativa: HPV+LSIL+HSIL como objetivo de infección de Tr0. CC 2016 sin observación.",
                ha="center", fontsize=9, color="#46515C")
    return figure
