"""
    SBS - 22/10/2026

    CONFIGURACIÓN Y EXPORTACIÓN DE GRÁFICAS

    Proporciona herramientas auxiliares para configurar estilos,
    crear figuras, ajustar ejes y exportar imágenes en Python.

    Componentes:
        FigureStyle: almacena la configuración visual de las figuras.
        plotting_style(): establece los estilos gráficos.
        create_figure(): crea figuras con la configuración seleccionada.
        configure_axes(): configura los ejes de las gráficas.
        save_figure(): guarda las figuras como archivos de imagen.

    Integración:
        Centraliza las herramientas de visualización utilizadas por
        otros módulos, manteniendo una presentación consistente.
"""

from contextlib import contextmanager   # Define contextos de configuración temporal.
from dataclasses import dataclass       # Agrupa las opciones de estilo.
import math                             # Comprueba que la resolución sea finita.
from pathlib import Path                # Representa las rutas de exportación.

# Genera una estructura cuyos atributos no pueden reasignarse.
@dataclass(frozen=True)
# Reúne las opciones generales de tamaño, colores y presentación.
class FigureStyle:
    """Opciones configurables procedentes de los bloques e.* originales, sin paleta biológica."""
    figsize: tuple[float, float] = (12, 5)  # Pulgadas, como en f_fig_Ambas_Pob de B2.
    facecolor: str = "white"
    label_size: float = 24
    tick_size: float = 14
    legend_size: float = 14
    title_size: float = 14
    line_width: float = 2
    axes_width: float = 2
    colors: tuple = ()
    grid: bool = True

    # Traduce las opciones de estilo a la configuración de Matplotlib.
    def rc_parameters(self):
        values = {
            "figure.figsize": self.figsize, "figure.facecolor": self.facecolor,
            "axes.facecolor": self.facecolor, "axes.labelsize": self.label_size,
            "axes.titlesize": self.title_size, "axes.linewidth": self.axes_width,
            "xtick.labelsize": self.tick_size, "ytick.labelsize": self.tick_size,
            "legend.fontsize": self.legend_size, "lines.linewidth": self.line_width,
            "axes.grid": self.grid,
        }
        # Sustituye el ciclo de colores solo cuando se proporciona una paleta.
        if self.colors:
            from cycler import cycler  # Construye el ciclo de colores.
            values["axes.prop_cycle"] = cycler(color=self.colors)
        return values

# Permite usar la función como contexto de configuración temporal.
@contextmanager
# Aplica un estilo temporal y restaura la configuración al salir.
def plotting_style(style: FigureStyle | None = None, *, rc=None):
    """Configuración temporal restaurada al salir normalmente o ante excepciones."""
    from matplotlib import rc_context  # Importación diferida del contexto de estilo.
    values = (FigureStyle() if style is None else style).rc_parameters()
    # Admite ajustes adicionales explícitos sobre el estilo seleccionado.
    if rc is not None:
        # Impide cambiar el motor gráfico dentro del contexto de estilo.
        if "backend" in rc:
            raise ValueError("Select a Matplotlib backend outside this scoped style utility.")
        values.update(rc)
    with rc_context(rc=values):
        yield  # Ejecuta el bloque del usuario con el estilo temporal.

# Crea una figura sin abrir ventanas ni exportar archivos.
def create_figure(style: FigureStyle | None = None, **figure_kwargs):
    """
    Figura sin ventanas, registro en pyplot ni exportación implícita.

    Para aplicar estilo a ejes y líneas posteriores, créelos dentro de plotting_style()
    o llame explícitamente a configure_axes().
    """
    from matplotlib.figure import Figure  # Importa la figura únicamente al solicitarla.
    selected = FigureStyle() if style is None else style
    options = {"figsize": selected.figsize, "facecolor": selected.facecolor}
    options.update(figure_kwargs)  # Las opciones explícitas prevalecen sobre las predeterminadas.
    with plotting_style(selected):
        return Figure(**options)

# Ajusta la presentación de un eje existente sin modificar sus datos.
def configure_axes(ax, style: FigureStyle | None = None, *, scientific=None):
    """
    Configura un eje explícito sin cambiar datos, límites, etiquetas ni unidades.

    scientific=False desactiva la presentación de exponentes científicos.
    None conserva el formateador existente, incluidos los ejes logarítmicos.
    """
    selected = FigureStyle() if style is None else style
    ax.set_facecolor(selected.facecolor)
    ax.xaxis.label.set_size(selected.label_size)
    ax.yaxis.label.set_size(selected.label_size)
    ax.title.set_size(selected.title_size)
    ax.tick_params(axis="both", labelsize=selected.tick_size)
    # Aplica el grosor seleccionado a los bordes del eje.
    for spine in ax.spines.values():
        spine.set_linewidth(selected.axes_width)
    ax.grid(selected.grid)
    # Configura la paleta para las líneas que se creen posteriormente.
    if selected.colors:
        ax.set_prop_cycle(color=selected.colors)
    # Actualiza el grosor de las líneas existentes.
    for line in ax.get_lines():
        line.set_linewidth(selected.line_width)
    legend = ax.get_legend()
    # Ajusta la leyenda únicamente cuando ya existe.
    if legend is not None:
        # Aplica el tamaño de letra a cada entrada de la leyenda.
        for text in legend.get_texts():
            text.set_fontsize(selected.legend_size)
    # Modifica el formato numérico solo cuando se solicita.
    if scientific is not None:
        from matplotlib.ticker import ScalarFormatter  # Identifica formateadores escalares compatibles.
        # Revisa por separado los ejes horizontal y vertical.
        for axis in (ax.xaxis, ax.yaxis):
            formatter = axis.get_major_formatter()
            # Conserva los formateadores de otros tipos, como los logarítmicos.
            if isinstance(formatter, ScalarFormatter):
                formatter.set_scientific(scientific)
                formatter.set_useOffset(False)
    return ax

# Exporta la figura recibida sin cerrarla ni mostrarla.
def save_figure(figure, path, *, format: str | None = None, dpi: float = 600,
                transparent: bool = False, bbox_inches=None, **savefig_kwargs) -> Path:
    """
    Exporta únicamente la figura suministrada, sin cerrarla ni mostrarla.

    PDF/SVG utilizan representación vectorial; los elementos rasterizados siguen rasterizados.
    La resolución PNG predeterminada conserva los 600 dpi de los ejemplos originales.
    No crea directorios automáticamente ni deduce un formato
    si no se proporciona una extensión o un formato explícito.
    """
    target = Path(path)
    selected_format = target.suffix.lstrip(".") if format is None else format
    # Exige un formato indicado mediante la extensión o el argumento format.
    if not isinstance(selected_format, str) or not selected_format:
        raise ValueError("Provide a filename extension or an explicit format.")
    # Rechaza resoluciones no finitas o no positivas.
    if not math.isfinite(dpi) or dpi <= 0:
        raise ValueError("dpi must be positive and finite.")
    figure.savefig(target, format=selected_format, dpi=dpi, transparent=transparent,
                   bbox_inches=bbox_inches, **savefig_kwargs)
    return target

# # END # #