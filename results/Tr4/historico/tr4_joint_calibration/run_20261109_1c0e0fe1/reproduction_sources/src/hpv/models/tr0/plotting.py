"""
    SBS - 22/10/2026 - 28/10/2026

    VISUALIZACIÓN DE RESULTADOS DEL MODELO Tr0

    Representa gráficamente los resultados previamente calculados
    del modelo Tr0, sin ejecutar simulaciones ni diagnósticos.

    Procedimiento:
        Genera figuras de poblaciones, compartimentos epidemiológicos,
        escenarios de vacunación, políticas beta, trayectorias
        estocásticas e incidencia de CC.

    Consideraciones:
        Las funciones con sufijo _matlab conservan las representaciones
        originales de MATLAB y sus convenciones gráficas.
        Las demás funciones permiten comparaciones adicionales.
        Las figuras se devuelven como objetos de Matplotlib;
        su visualización y exportación se realizan por separado.

    Integración:
        Utiliza las herramientas compartidas de hpv.utils.plotting
        para configurar y guardar las figuras.
"""

from collections.abc import Mapping                                                         # Reconoce diccionarios de escenarios y otras colecciones con claves.
from dataclasses import replace                                                             # Crea una variante de referencia para comprobar parámetros sin modificar la trayectoria.
import numpy as np                                                                          # Valida dimensiones y aplica escalas de presentación.
from hpv.utils.plotting import FigureStyle, plotting_style, create_figure, configure_axes   # Reutiliza estilos temporales, creación de figuras y configuración de ejes.
from hpv.utils.colors import hex_to_rgb, select_color                                       # Reutiliza la conversión de colores y la selección cíclica de paletas.
from .simulation import SimulationResult                                                    # Describe las trayectorias recibidas; no ejecuta el integrador.
from .initial_conditions import COMPARTMENTS                                                # Conserva los nombres y el orden de los nueve compartimentos.
from .parameters import BetaMode, Tr0Parameters                                             # Identifica las políticas beta y los parámetros de cada trayectoria.
from .diagnostics import CancerIncidence, StochasticStatistics                              # Recibe incidencia de CC y estadísticas previamente calculadas.

# Paleta por tipo de compartimento, compartida por las figuras de población.
_GROUP_COLORS = {"N":"#000000","S":"#1A66CC","V":"#2E7D32",
                 "I":"#D91919","R":"#bb98de","C":"#6F574E"}
_COMPARISON_COLORS = ("#1A66CC","#D91919","#2E7D32","#7B1FA2","#F4A300","#6F574E","#008B8B")  # Colores para distinguir escenarios o políticas beta.
# Etiquetas que distinguen reproducción MATLAB y beta calculada para Tr0.
_MODE_LABELS = {BetaMode.MATLAB_REPRODUCTION:"MATLAB reproduction (incidence as beta)",
                BetaMode.TR0_CALCULATED:"Tr0 calculated beta"}

# Selecciona el estilo recibido o crea uno con el tamaño de figura indicado.
def _style(style, size):
    return FigureStyle(figsize=size) if style is None else style

# Obtiene el factor de presentación para cantidades normalizadas o por 100 000 habitantes iniciales.
def _factor(scale):
    # Selecciona la convención de presentación correspondiente a la escala.
    if scale == "normalized":
        return 1.0
    # Selecciona la convención de presentación correspondiente a la escala.
    if scale == "per_100k":
        return 1e5
    raise ValueError("scale must be 'normalized' or 'per_100k'.")

# Selecciona la etiqueta de población correspondiente a la escala gráfica.
def _population_label(scale, original=False):
    # Selecciona la convención de presentación correspondiente a la escala.
    if scale == "normalized":
        return "Population" if original else "Normalized population"
    return "Population per 100,000\ninitial inhabitants"

# Combina los colores por compartimento con las opciones explícitas del usuario.
def _palette(colors=None):
    chosen = dict(_GROUP_COLORS)
    # Aplica colores personalizados solo cuando se proporcionan.
    if colors is not None:
        # Rechaza claves ajenas a los grupos de compartimentos.
        if set(colors)-set(chosen):
            raise ValueError("Compartment colors use N,S,V,I,R,C keys.")
        chosen.update(colors)
    return {key:hex_to_rgb(value) if isinstance(value,str) and value.startswith("#") else value
            for key,value in chosen.items()}

# Valida una trayectoria existente y obtiene sus series con la interfaz MATLAB.
def _data(result):
    t = np.asarray(result.t)
    # Comprueba la alineación y validez de los tiempos y de los datos representados.
    if (t.ndim != 1 or len(t)<2 or np.any(np.diff(t)<=0)
            or not np.all(np.isfinite(t)) or np.shape(result.states)!=(len(t),9)
            or not np.all(np.isfinite(result.states))):
        raise ValueError("Expected an existing finite Tr0 trajectory with increasing times.")
    # El adaptador de salida proporciona los totales poblacionales; no se recalculan indicadores epidemiológicos.
    M, _ = result.matlab_outputs()
    return t, M

# Dibuja las series solicitadas con su escala y color de compartimento.
def _series(ax,t,M,names,palette,factor,slice_=slice(None),legend=True):
    # Dibuja cada compartimento con el factor de presentación seleccionado.
    for name in names:
        ax.plot(t[slice_],M[name][slice_]*factor,color=palette[name[0]],label=name[0])
    # Añade la leyenda cuando la organización de paneles lo requiere.
    if legend:
        ax.legend(loc="best")

# Construye el título del escenario con las convenciones originales de MATLAB.
def _legacy_title(result):
    s = result.parameters.scenario
    # Selecciona el texto original correspondiente al escenario de vacunación.
    if s.case in (0,1):
        return ""
    # Selecciona el texto original correspondiente al escenario de vacunación.
    if s.case in (2,3):
        return f"Caso {s.case}. Female vaccination rate {s.coverage_f*100:.0f} %"
    return f"Caso {s.case}. Vaccination rate {s.coverage_f*100:.0f}/{s.coverage_m*100:.0f}"

# Representa las poblaciones femenina y masculina en los dos paneles originales.
def plot_both_populations_matlab(result: SimulationResult, *, scale="normalized", style=None, colors=None):
    """Figura principal f_fig_Ambas_Pob.m: dos paneles; [:n] con n igual al número de actualizaciones MATLAB."""
    t,M = _data(result)
    factor = _factor(scale)  # Cambia la presentación, no los estados almacenados.
    chosen = _style(style,(12,5))
    palette = _palette(colors)
    with plotting_style(chosen):
        fig = create_figure(chosen)
        axes = fig.subplots(1,2,sharex=True,sharey=True)
        _series(axes[0],t,M,("Nf","Sf","Vf","If","Rf","Cf"),palette,factor,slice(None,-1))
        _series(axes[1],t,M,("Nm","Sm","Vm","Im","Rm"),palette,factor,slice(None,-1),legend=False)
        # Configura los paneles femenino y masculino con sus títulos originales.
        for ax,title in zip(axes,("(A) Female population","(B) Male population")):
            ax.set(xlabel="Year",title=title)
            configure_axes(ax,chosen,scientific=False)
        axes[0].set_ylabel(_population_label(scale,original=True))
        axes[1].tick_params(labelleft=False)
        ymax=max(np.max(M["Nf"][:-1]),np.max(M["Nm"][:-1]))*factor
        axes[0].set(xlim=(t[0],t[-2]),ylim=(0,ymax))
        title=_legacy_title(result)
        # Añade el título general únicamente cuando el escenario lo define.
        if title:
            fig.suptitle(title,fontsize=chosen.title_size,fontweight="bold")
        fig.subplots_adjust(left=.09,right=.98,bottom=.20,top=.83 if title else .88,wspace=.12)
    return fig

# Representa todos los compartimentos femeninos y su población total.
def plot_female_population_matlab(result: SimulationResult, *, scale="normalized", style=None, colors=None):
    """Figura principal f_fig_PobFemenina.m: trayectoria completa, incluida la muestra final."""
    t,M = _data(result)
    chosen = _style(style,(7,5))
    with plotting_style(chosen):
        fig = create_figure(chosen)
        ax = fig.subplots()
        _series(ax,t,M,("Nf","Sf","Vf","If","Rf","Cf"),_palette(colors),_factor(scale))
        ax.set(title="Female population",xlabel="Year",ylabel=_population_label(scale,original=True),
               xlim=(t[0],t[-1]))
        configure_axes(ax,chosen)
        fig.subplots_adjust(left=.19,right=.97,bottom=.20,top=.88)
    return fig

# Representa If e Im por 100 000 habitantes iniciales, sin interpretarlos como incidencias.
def plot_infected_matlab(result: SimulationResult, *, style=None, colors=None):
    """Tercera figura principal: cantidades If e Im multiplicadas por 1e5, no incidencias ni tasas."""
    t,M = _data(result)
    chosen = _style(style,(8,5))
    palette = _palette(colors)
    with plotting_style(chosen):
        fig = create_figure(chosen)
        ax = fig.subplots()
        ax.plot(t,M["If"]*1e5,color=palette["I"],label="Mujeres")
        ax.plot(t,M["Im"]*1e5,"--",color=palette["I"],label="Hombres")
        ax.set(xlabel="Años",ylabel="Infectados por 100,000\nhabitantes iniciales")
        ax.legend(loc="best")
        configure_axes(ax,chosen)
        fig.subplots_adjust(left=.22,right=.97,bottom=.20,top=.95)
    return fig

# Reúne las tres figuras del flujo principal de MATLAB sin guardarlas ni mostrarlas.
def plot_main_matlab(result: SimulationResult, *, style=None, colors=None):
    """Reúne las tres figuras del flujo principal original, sin guardado ni presentación automáticos."""
    return {
        "both_populations":plot_both_populations_matlab(result,style=style,colors=colors),
        "female_population":plot_female_population_matlab(result,style=style,colors=colors),
        "infected_100k":plot_infected_matlab(result,style=style,colors=colors),
    }

# Comprueba que dos trayectorias compartan la configuración, salvo las excepciones indicadas.
def _same_configuration(first,second,except_fields=()):
    a,b = first.parameters,second.parameters
    # Rechaza políticas beta diferentes salvo excepción explícita.
    if a.beta_mode != b.beta_mode and "beta_mode" not in except_fields:
        return False
    av,bv = a.as_model_parameters().values,b.as_model_parameters().values
    return (first.initial == second.initial
            and all(av[key]==bv[key] for key in av if key not in except_fields))

# Valida escenarios precalculados con tiempos y parámetros no vacunales compatibles.
def _scenarios(results):
    paths = tuple(results.values()) if isinstance(results,Mapping) else tuple(results)
    # Exige al menos un escenario ya simulado.
    if not paths:
        raise ValueError("At least one precomputed scenario is required.")
    t,_ = _data(paths[0])
    cases=[]
    # Comprueba cada trayectoria antes de incluirla en la comparación.
    for result in paths:
        other_t,_ = _data(result)
        # Exige la misma malla temporal y los parámetros compatibles.
        if not np.array_equal(t,other_t) or not _same_configuration(paths[0],result,("kF","kM")):
            raise ValueError("Scenarios must share times, initial state and non-vaccination parameters.")
        cases.append(result.parameters.scenario.case)
    # Evita representar escenarios con identificadores repetidos.
    if len(set(cases))!=len(cases):
        raise ValueError("Scenario identifiers must be distinct.")
    return paths

# Organiza la figura opcional original en filas por sexo y columnas por escenario.
def plot_scenarios_matlab(results, *, scale="normalized", style=None, colors=None):
    """
    Figura OPCIONAL f_fig_Esenarios.m, no llamada por el programa principal MATLAB actual.

    Conserva la omisión del punto final, las etiquetas desde 2022 y el espaciado vertical de 50000
    incluso con datos normalizados, y los títulos originales k*100 en porcentaje. Estos presentan
    una inconsistencia entre tasa y etiqueta, identificada explícitamente al pie.
    """
    paths = _scenarios(results)
    chosen = FigureStyle(figsize=(14,6),legend_size=12) if style is None else style
    palette = _palette(colors)
    factor = _factor(scale)  # Cambia la presentación, no los estados almacenados.
    with plotting_style(chosen):
        fig = create_figure(chosen)
        axes = fig.subplots(2,len(paths),sharex=True,sharey=True,squeeze=False)
        ymax=max(max(np.max(r.matlab_outputs()[0][key][:-1]) for key in ("Nf","Nm")) for r in paths)*factor
        # Dibuja cada escenario o trayectoria proporcionada.
        for i,result in enumerate(paths):
            t,M = _data(result)
            p = result.parameters
            # Organiza los compartimentos femeninos y masculinos en filas separadas.
            for row,names in enumerate((("Nf","Sf","Vf","If","Rf","Cf"),("Nm","Sm","Vm","Im","Rm"))):
                ax=axes[row,i]
                _series(ax,t,M,names,palette,factor,slice(None,-1),legend=(row==0 and i==0))
                ax.set_title(f"kF={100*p.kF:.0f}%, kM={100*p.kM:.0f}%")  # Conserva la etiqueta original 100*k, aunque k es una tasa anual.
                ax.set_xticks(np.arange(0,26,5),labels=[str(y) for y in range(2022,2048,5)])
                ax.set_yticks(np.arange(0,ymax+1e-12,50000))             # Conserva el espaciado original incluso en escala normalizada.
                ax.set(xlim=(t[0],t[-2]),ylim=(0,ymax))
                # Muestra las etiquetas temporales en la fila inferior.
                if row==1:
                    ax.set_xlabel("Year")
                # Oculta las etiquetas repetidas en los paneles restantes.
                else:
                    ax.tick_params(labelbottom=False)
                # Muestra las etiquetas de población en la primera columna.
                if i==0:
                    label=("Female population" if row==0 else "Male population")
                    ax.set_ylabel(label.replace(" ","\n",1) if scale=="normalized"
                                  else label.replace(" ","\n",1)+"\nper 100,000\ninitially")
                # Oculta las etiquetas repetidas en los paneles restantes.
                else:
                    ax.tick_params(labelleft=False)
                configure_axes(ax,chosen,scientific=False)
        fig.text(.5,.015,"Legacy titles show 100×k: k is a rate (year⁻¹), not a coverage. "
                 +("Population normalized." if scale=="normalized" else "Population per 100,000 initially."),
                 ha="center",fontsize=min(chosen.tick_size,10))
        fig.subplots_adjust(left=.10,right=.98,bottom=.18,top=.91,hspace=.5,wspace=.15)
    return fig

# Representa las contribuciones precalculadas del indicador original de muertes en barras apiladas.
def plot_death_impact_matlab(contributions, scenario_labels, *, scale="normalized",
                             legacy_limits=True, style=None):
    """
    Figura OPCIONAL original de barras apiladas; recibe la matriz Y precalculada de forma (4,3).

    Quien llama proporciona las contribuciones incrementales originales, no trayectorias:
    [base_fem,0,0], [base_fem,base_male,0],
    [base_fem,base_male,extra70], [base_fem,base_male,extra70+extra90].
    No recalcula integraciones de mortalidad ni contrastes epidemiológicos.
    Conserva por defecto el límite vertical original de 0 a 40000.
    """
    values=np.asarray(contributions,dtype=float)
    # Exige cuatro escenarios con tres contribuciones finitas cada uno.
    if values.shape!=(4,3) or not np.all(np.isfinite(values)) or len(scenario_labels)!=4:
        raise ValueError("Provide a finite (4,3) contribution matrix and four labels.")
    chosen = _style(style,(11,7))
    heights=values*_factor(scale)
    with plotting_style(chosen):
        fig=create_figure(chosen)
        ax=fig.subplots()
        positive=np.zeros(4);negative=np.zeros(4)
        labels=("Female vaccination","Male inclusion","Coverage increase")
        # Apila por separado las contribuciones positivas y negativas.
        for i,label in enumerate(labels):
            height=heights[:,i]
            ax.bar(np.arange(1,5),height,bottom=np.where(height>=0,positive,negative),label=label)
            positive+=np.where(height>=0,height,0)
            negative+=np.where(height<0,height,0)
        ax.set_xticks(range(1,5),labels=scenario_labels)
        ax.set(xlabel="Vaccination scenario",ylabel="Avoided deaths")
        # Conserva los límites y marcas verticales originales cuando se solicita.
        if legacy_limits:
            ax.set_ylim(0,40000)
            ax.set_yticks(np.arange(0,40001,5000))
        ax.legend(ncol=3,loc="upper center",fontsize=chosen.legend_size)
        configure_axes(ax,chosen,scientific=False)
        unit="normalized persons" if scale=="normalized" else "per 100,000 initial inhabitants"
        fig.text(.5,.015,f"Original If-based indicator; contributions in {unit}.",ha="center",
                 fontsize=min(chosen.tick_size,10))
        fig.subplots_adjust(left=.15,right=.98,bottom=.20,top=.94)
    return fig

# Valida los nombres de compartimentos o poblaciones que se quieren representar.
def _compartments(names):
    names=tuple(names)
    # Exige nombres válidos sin repeticiones.
    if not names or len(set(names))!=len(names) or any(name not in COMPARTMENTS+("Nf","Nm") for name in names):
        raise ValueError("Select distinct existing compartment/population names.")
    return names

# Representa los compartimentos seleccionados utilizando la trayectoria completa.
def plot_compartments(result: SimulationResult, compartments=("If","Im","Cf"), *,
                      scale="normalized", style=None, colors=None):
    """Figura ADICIONAL de cantidades en toda la trayectoria; no las etiqueta como incidencia."""
    names=_compartments(compartments)
    t,M=_data(result)
    chosen=_style(style,(10,5))
    palette=_palette(colors)
    with plotting_style(chosen):
        fig=create_figure(chosen)
        ax=fig.subplots()
        # Dibuja cada compartimento con el factor de presentación seleccionado.
        for name in names:
            ax.plot(t,M[name]*_factor(scale),color=palette[name[0]],
                    linestyle="--" if name.endswith("m") else "-",label=name)
        ax.set(xlabel="Elapsed years",ylabel=_population_label(scale),title="Tr0 compartments")
        ax.legend()
        configure_axes(ax,chosen)
        fig.subplots_adjust(left=.18,right=.97,bottom=.20,top=.89)
    return fig

# Compara un compartimento entre escenarios de vacunación ya simulados.
def plot_scenario_comparison(results, compartment="Cf", *, scale="normalized", style=None):
    """Figura ADICIONAL de un compartimento para todos los escenarios y muestras temporales recibidos."""
    _compartments((compartment,))
    paths=_scenarios(results)
    chosen=_style(style,(11,5))
    palette=chosen.colors or _COMPARISON_COLORS
    with plotting_style(chosen):
        fig=create_figure(chosen)
        ax=fig.subplots()
        # Dibuja cada escenario o trayectoria proporcionada.
        for i,result in enumerate(paths):
            t,M=_data(result)
            scenario=result.parameters.scenario
            label=f"Case {scenario.case}: coverage {100*scenario.coverage_f:.0f}/{100*scenario.coverage_m:.0f}%"
            color=select_color(palette,i)
            # Convierte el color hexadecimal utilizando la utilidad compartida.
            if isinstance(color,str) and color.startswith("#"):color=hex_to_rgb(color)
            ax.plot(t,M[compartment]*_factor(scale),color=color,label=label)
        ax.set(xlabel="Elapsed years",ylabel=_population_label(scale),
               title=f"{compartment} — vaccination scenarios")
        ax.legend(fontsize=chosen.legend_size)
        configure_axes(ax,chosen)
        fig.subplots_adjust(left=.17,right=.97,bottom=.20,top=.89)
    return fig

# Compara las dos políticas beta con el resto de la configuración compatible.
def plot_beta_comparison(matlab_result: SimulationResult, calculated_result: SimulationResult, *,
                         compartments=("If","Im","Cf"), scale="normalized", style=None):
    """Figura ADICIONAL para comparar políticas beta mediante trayectorias existentes compatibles."""
    # Exige las dos políticas beta en el orden indicado.
    if (matlab_result.parameters.beta_mode is not BetaMode.MATLAB_REPRODUCTION
            or calculated_result.parameters.beta_mode is not BetaMode.TR0_CALCULATED):
        raise ValueError("Supply MATLAB reproduction first, then Tr0 calculated beta.")
    t,left=_data(matlab_result)
    other_t,right=_data(calculated_result)
    # Comprueba igualdad temporal y compatibilidad de parámetros y CIs.
    if (not np.array_equal(t,other_t)
            or not _same_configuration(matlab_result,calculated_result,("beta_mode","beta_f","beta_m"))):
        raise ValueError("Beta comparison requires equal times and other model settings.")
    # Exige ruido compartido cuando la comparación beta es estocástica.
    if matlab_result.parameters.sigma!=0:
        left_noise=np.asarray(matlab_result.brownian_increments)
        right_noise=np.asarray(calculated_result.brownian_increments)
        # Comprueba que los incrementos brownianos sean conocidos, finitos e idénticos.
        if (left_noise.shape!=(len(t)-1,) or not np.all(np.isfinite(left_noise))
                or not np.array_equal(left_noise,right_noise)):
            raise ValueError("Stochastic beta comparison requires identical known Brownian increments.")
    names=_compartments(compartments)
    chosen=_style(style,(5*len(names),5))
    palette=chosen.colors or _COMPARISON_COLORS
    with plotting_style(chosen):
        fig=create_figure(chosen)
        axes=fig.subplots(1,len(names),squeeze=False)[0]
        # Dedica un panel a cada compartimento comparado.
        for ax,name in zip(axes,names):
            # Superpone las dos políticas beta con estilos de línea distintos.
            for i,(M,mode,line_style) in enumerate(((left,BetaMode.MATLAB_REPRODUCTION,"-"),
                                                  (right,BetaMode.TR0_CALCULATED,"--"))):
                color=select_color(palette,i)
                # Convierte el color hexadecimal utilizando la utilidad compartida.
                if isinstance(color,str) and color.startswith("#"):color=hex_to_rgb(color)
                ax.plot(t,M[name]*_factor(scale),color=color,linestyle=line_style,label=_MODE_LABELS[mode])
            ax.set(title=name,xlabel="Elapsed years",ylabel=_population_label(scale))
            configure_axes(ax,chosen)
        handles,labels=axes[0].get_legend_handles_labels()
        fig.legend(handles,labels,loc="lower center",ncol=2,fontsize=chosen.legend_size)
        fig.suptitle("Beta configurations — "
                     f"case {matlab_result.parameters.scenario.case}, sigma={matlab_result.parameters.sigma:g}",
                     fontsize=chosen.title_size)
        fig.subplots_adjust(left=min(.36,1.8/chosen.figsize[0]),right=.98,
                            bottom=.26,top=.82,wspace=.55)
    return fig

# Representa Cf determinista, media, percentiles y trayectorias estocásticas ya calculadas.
def plot_stochastic_matlab(statistics: StochasticStatistics, deterministic: SimulationResult, *,
                            stochastic_parameters: Tr0Parameters, trajectories=(),
                            scale="normalized", style=None):
    """
    Figura del análisis original con banda, media y referencia determinista; trayectorias superpuestas opcionales.

    Las estadísticas deben estar calculadas. No recalcula medias, cuantiles, simulaciones
    ni incidencia. Las trayectorias recibidas pueden ser un subconjunto del conjunto resumido.
    """
    t,M=_data(deterministic)
    p=stochastic_parameters
    # Comprueba que la referencia determinista tenga sigma nulo.
    if deterministic.parameters.sigma!=0:
        raise ValueError("The deterministic reference must have sigma=0.")
    reference=replace(deterministic,parameters=p)  # Copia de comprobación; no ejecuta otra simulación.
    # Exige parámetros compatibles salvo la intensidad del ruido.
    if not _same_configuration(deterministic,reference,("sigma",)):
        raise ValueError("Stochastic parameters must match the deterministic reference except sigma.")
    # Comprueba igualdad temporal y compatibilidad de parámetros y condiciones iniciales.
    if (not np.array_equal(statistics.t,t) or
            any(np.shape(value)!=t.shape or not np.all(np.isfinite(value))
                for value in (statistics.mean,statistics.p025,statistics.p975))
            or np.any(statistics.p025>statistics.p975)):
        raise ValueError("Supplied statistics must align with the reference time axis.")
    paths=tuple(trajectories)
    # Impide mostrar más trayectorias que las resumidas en las estadísticas.
    if len(paths)>statistics.trajectory_count:
        raise ValueError("Cannot show more paths than the summarized ensemble.")
    # Comprueba cada trayectoria antes de incluirla en la comparación.
    for result in paths:
        other_t,_=_data(result)
        # Comprueba igualdad temporal y compatibilidad de parámetros y condiciones iniciales.
        if (not np.array_equal(other_t,t) or result.parameters!=p or result.initial!=deterministic.initial):
            raise ValueError("Overlaid paths must match the stochastic parameters and reference times.")
    chosen=_style(style,(8,5))
    brown=_palette()["C"]
    factor=_factor(scale)
    with plotting_style(chosen):
        fig=create_figure(chosen)
        ax=fig.subplots()
        # Dibuja cada escenario o trayectoria proporcionada.
        for i,result in enumerate(paths):
            ax.plot(t,np.asarray(result.states)[:,4]*factor,color=brown,alpha=.12,
                    label="Trayectorias (muestra)" if i==0 else "_nolegend_")
        ax.fill_between(t,statistics.p025*factor,statistics.p975*factor,color=brown,alpha=.18,
                        label="Percentiles 2.5-97.5")
        ax.plot(t,statistics.mean*factor,color=brown,label="Media estocástica")
        ax.plot(t,M["Cf"]*factor,"k--",label="Determinista")
        ax.axhline(0,color=(.5,.5,.5),linestyle=":",label="_nolegend_")
        ax.set(title=f"Cáncer cervicouterino - sigma = {p.sigma:.3f}",xlabel="Años",
               ylabel="Población normalizada" if scale=="normalized" else "Casos por 100,000\nmujeres iniciales",
               xlim=(t[0],t[-1]))
        ax.legend(loc="best")
        configure_axes(ax,chosen)
        fig.subplots_adjust(left=.20,right=.97,bottom=.19,top=.87)
    return fig

# Distingue el flujo instantáneo de CC de los casos integrados en intervalos anuales.
def plot_cancer_incidence(indicator: CancerIncidence, *, style=None):
    """Figura ADICIONAL del flujo instantáneo de CC y los casos anuales integrados, ya calculados."""
    t=np.asarray(indicator.t)
    # Comprueba la alineación y validez de los tiempos y de los datos representados.
    if (t.ndim!=1 or not len(t) or np.shape(indicator.flow_100k)!=t.shape
            or np.shape(indicator.annual_cases_100k)!=np.shape(indicator.years)):
        raise ValueError("Incidence fields must have aligned time and annual dimensions.")
    chosen=_style(style,(14,5))
    with plotting_style(chosen):
        fig=create_figure(chosen)
        axes=fig.subplots(1,2)
        axes[0].plot(t,indicator.flow_100k,color=_palette()["I"])
        axes[0].set(title="Instantaneous cancer incidence",xlabel="Elapsed years",
                    ylabel="Cases / 100,000 initial women / year")
        axes[1].bar(indicator.years,indicator.annual_cases_100k,color=_palette()["C"])
        axes[1].set(title="New cases integrated over [j, j+1]",xlabel="Interval start (elapsed year)",
                    ylabel="Cases / 100,000 initial women")
        # Aplica a ambos paneles la configuración de ejes compartida.
        for ax in axes:configure_axes(ax,chosen)
        fig.subplots_adjust(left=.10,right=.98,bottom=.23,top=.87,wspace=.38)
    return fig

# # END # #