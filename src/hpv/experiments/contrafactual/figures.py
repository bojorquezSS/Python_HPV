"""Figuras de casos anuales independientes del simulador de cada modelo."""
import matplotlib

matplotlib.use("Agg")  # Permite generar figuras sin abrir ventanas.
import matplotlib.pyplot as plt
from matplotlib.ticker import MaxNLocator, StrMethodFormatter

from .comparison import INDICATORS, REFERENCE_LABEL, COUNTERFACTUAL_LABEL

COLORS = ("#0072B2", "#D55E00", "#009E73", "#CC79A7")


# Configura unidades, calendario y legibilidad de un indicador.
def format_axis(axis, years, indicator, *, difference=False):
    axis.set_title(indicator)
    axis.set_xlabel("Año")
    axis.set_ylabel("Diferencia de casos/año" if difference else "Casos incidentes/año")
    axis.set_xticks(years)
    axis.yaxis.set_major_locator(MaxNLocator(nbins=6))
    axis.yaxis.set_major_formatter(StrMethodFormatter("{x:,.0f}"))
    axis.grid(alpha=0.25)


# Dibuja las dos trayectorias anuales con colores, marcadores y trazos distintos.
def plot_pair(axis, comparison, indicator):
    years = comparison["years"]
    axis.plot(years, comparison["reference"]["counts"][:, indicator], color=COLORS[0],
              marker="o", linewidth=2, label=REFERENCE_LABEL)
    axis.plot(years, comparison["counterfactual"]["counts"][:, indicator], color=COLORS[1],
              marker="s", linestyle="--", linewidth=2, label=COUNTERFACTUAL_LABEL)
    format_axis(axis, years, INDICATORS[indicator])


# Guarda las seis figuras solicitadas directamente en la carpeta de ejecución.
def write_figures(destination, comparison):
    paths = []
    figure, axes = plt.subplots(2, 2, figsize=(14, 9))
    # Presenta cada indicador en un panel con su propia escala de casos.
    for indicator, axis in enumerate(axes.flat):
        plot_pair(axis, comparison, indicator)
    figure.legend(*axes.flat[0].get_legend_handles_labels(), loc="upper center", ncol=2)
    figure.tight_layout(rect=(0, 0, 1, 0.94))
    path = destination / "HPV_LSIL_HSIL_CC_comparacion.png"
    figure.savefig(path, dpi=180)
    plt.close(figure)
    paths.append(path)
    # Genera una figura independiente por indicador sin cambiar los datos.
    for indicator, name in enumerate(INDICATORS):
        figure, axis = plt.subplots(figsize=(10, 6))
        plot_pair(axis, comparison, indicator)
        axis.legend(loc="best", fontsize=9)
        figure.tight_layout()
        path = destination / f"{name}_comparacion.png"
        figure.savefig(path, dpi=180)
        plt.close(figure)
        paths.append(path)
    figure, axes = plt.subplots(2, 2, figsize=(14, 9))
    # Separa las escalas para que también sean visibles las diferencias de menor magnitud.
    for indicator, axis in enumerate(axes.flat):
        axis.plot(comparison["years"], comparison["absolute"][:, indicator],
                  color=COLORS[indicator], marker="D", linewidth=2,
                  label=f"{COUNTERFACTUAL_LABEL} − {REFERENCE_LABEL}")
        axis.axhline(0, color="#555555", linewidth=0.8)
        format_axis(axis, comparison["years"], INDICATORS[indicator], difference=True)
    figure.legend(*axes.flat[0].get_legend_handles_labels(), loc="upper center", fontsize=10)
    figure.tight_layout(rect=(0, 0, 1, 0.94))
    path = destination / "HPV_LSIL_HSIL_CC_diferencias_anuales.png"
    figure.savefig(path, dpi=180)
    plt.close(figure)
    paths.append(path)
    return paths
