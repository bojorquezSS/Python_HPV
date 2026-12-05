# Visualización Tr0: originales, opcionales y comparaciones

## Entrega

Se creó src/hpv/models/tr0/plotting.py, tests/test_tr0_plotting.py y
examples/tr0_visualization.py. Se generaron 12 muestras, cada una en PNG/PDF/SVG,
en results/Tr0/visualizacion_referencia/. El índice README.md muestra las imágenes y enlaza sus
versiones vectoriales. Su manifest.json identifica datos, entorno, incrementos
aleatorios por hash y hashes de los 36 archivos gráficos.

No se modificaron MATLAB, la base centralizada, parámetros, condiciones iniciales,
ecuaciones, integrador, diagnósticos ni utilidades compartidas.
tests/fixtures/tr0_plotting/manifest.json registra todos los hashes anteriores
y los de los nuevos archivos Python, enlazando las referencias MATLAB existentes.

Las pruebas de datos/estructura y la inspección de las muestras no constituyen
una comparación visual con MATLAB. No hay capturas MATLAB de referencia en esta
entrega: no se afirma equivalencia visual exacta ni píxel a píxel.

## Inventario

| Categoría | Fuente original | Función Python | Contenido |
|---|---|---|---|
| Flujo principal | F_Paso5_Graficar.m | plot_main_matlab | Devuelve las tres figuras principales, sin guardarlas. |
| Flujo principal | f_fig_Ambas_Pob.m | plot_both_populations_matlab | Paneles femenino/masculino; N,S,V,I,R,C femenino y N,S,V,I,R masculino. |
| Flujo principal | f_fig_PobFemenina.m | plot_female_population_matlab | Todas las series femeninas y población total. |
| Flujo principal | Bloque final de F_Paso5_Graficar.m | plot_infected_matlab | If e Im por 100000 habitantes iniciales; rojo sólido/discontinuo. |
| Auxiliar opcional | f_fig_Esenarios.m | plot_scenarios_matlab | Paneles 2×N, coberturas suministradas mediante resultados independientes. |
| Auxiliar opcional | f_fig_impacto_muertes.m | plot_death_impact_matlab | Barras apiladas de una matriz de contribuciones ya calculada. |
| Análisis opcional | Analisis_Estocastico_Tr0.m, sección gráfica | plot_stochastic_matlab | Banda 2.5–97.5, media y determinista; permite superponer trayectorias como ampliación. |
| Adicional | Sin función idéntica original | plot_compartments | Compartimentos/poblaciones seleccionados, con trayectoria completa. |
| Adicional | Sin función idéntica original | plot_scenario_comparison | Un compartimento superpuesto para varios escenarios. |
| Adicional | Bloque beta de main_A2.m sólo imprime cifras | plot_beta_comparison | Paneles comparando ambas políticas beta, claramente identificadas. |
| Adicional | Validacion_Incidencia_Tr0.m imprime tabla | plot_cancer_incidence | Flujo instantáneo e integrales anuales precalculadas, con unidades separadas. |

Todas las fuentes originales están en:
Matlab/2 - A2_267-Mex/B2 - Parametrización revisada.

Los auxiliares de escenarios e impacto no se incorporan automáticamente al flujo
principal. La figura estocástica pertenece a otro script, no al principal.

## Fidelidad de datos y particularidades originales

- Ambas poblaciones usan 250 de las 251 muestras predeterminadas: MATLAB 1:n,
  con n=250. El máximo tiempo visible es 24.9, no 25.
- Población femenina e infectados usan las 251 muestras.
- La figura de ambas poblaciones conserva tamaño 12×5 pulgadas y la femenina
  7×5. Se preservan los colores explícitos y títulos/leyendas de la fuente.
- N: negro; S: #1A66CC; V: #2E7D32; I: #D91919; R: #bb98de; C: #6F574E.
- El gráfico de infectados representa niveles If/Im, no incidencias.
- Los paneles opcionales conservan el truncamiento final, etiquetas calendario
  2022:5:2047, títulos kF*100/kM*100 con símbolo % y marcas Y cada 50000.
  Estas dos últimas reglas son inconsistentes para tasas/datos normalizados,
  pero se reproducen y un pie aclara que k tiene unidades año^-1.
- El impacto opcional conserva el límite Y 0–40000 y pasos 5000 por defecto.
  Con los indicadores actuales las barras pueden resultar casi invisibles.
  legacy_limits=False es una opción de presentación explícita, sin cambiar datos.
- Ninguna función interpreta la normalización como proporción de la población
  actual ni vuelve a dividir por Nf(t) o Nm(t).

## Separación entre cálculos y presentación

Las funciones sólo reciben SimulationResult, StochasticStatistics, CancerIncidence
o una matriz de contribuciones ya calculada. No llaman a simulate, drift,
diagnose_matlab, ensemble_statistics_matlab ni cancer_incidence_matlab.
La selección de series, escalado para presentación y apilado de barras son
operaciones gráficas; no se recalculan indicadores epidemiológicos.

Los totales Nf/Nm se obtienen mediante el adaptador matlab_outputs() existente
de SimulationResult, sin duplicar sus sumas ni la agrupación de la última muestra.

El gráfico de impacto recibe Y de forma explícita, no integra muertes ni
calcula reducciones a partir de trayectorias. El controlador externo conserva
la preparación original:
female=D0-D1; male=D1-D2; extra70=D2-D3; extra90=D3-D4;
Y=[[female,0,0],[female,male,0],[female,male,extra70],
   [female,male,extra70+extra90]].
D se ordena según los escenarios 0,1,4,5,6. El indicador sigue siendo el
If-basado de los diagnósticos; no se presenta como una corrección de mortalidad.

Las comparaciones validan alineación temporal y configuraciones:
- Escenarios: mismos parámetros no vacunales, estados iniciales y política beta.
- Beta: primera entrada MATLAB_REPRODUCTION, segunda TR0_CALCULATED;
  mismos parámetros restantes, condiciones iniciales y tiempos.
- Si sigma no es cero, la comparación beta requiere los mismos incrementos
  brownianos conocidos, finitos y completos. Dos vectores vacíos no bastan.
- Estadísticas: tiempos coincidentes, referencia determinista con sigma=0 y
  parámetros correspondientes. Los paths superpuestos pueden ser un subconjunto
  del ensemble, pero deben coincidir con sus parámetros.

Las funciones gráficas no pueden certificar la procedencia de estadísticas
suministradas manualmente sin recalcularlas: esa responsabilidad queda en el
llamador y se registra en el manifiesto de los ejemplos.

## Unidades y escalas

scale="normalized" conserva los niveles de personas normalizadas.
scale="per_100k" multiplica esos mismos niveles por 100000 habitantes iniciales.
No cambia el significado del compartimento ni lo convierte en tasa o incidencia.

plot_infected_matlab siempre utiliza la escala original por 100000.
plot_cancer_incidence recibe las magnitudes ya escaladas de CancerIncidence:
- flujo: casos / 100000 mujeres iniciales / año;
- integral anual: casos / 100000 mujeres iniciales durante [j,j+1].
No se multiplica por 100000 por segunda vez.

## Reutilización y efectos secundarios

Se utilizan exclusivamente los auxiliares existentes para:
- FigureStyle y plotting_style: estilos configurables y contexto temporal;
- create_figure/configure_axes: figura y formato general;
- hex_to_rgb/select_color: conversión y selección de colores;
- save_figure, desde el llamador/controlador: exportación.

No hay funciones nuevas de exportación ni un conversor de color duplicado.
Las funciones devuelven matplotlib.figure.Figure sin registro automático en pyplot.
No guardan, muestran, seleccionan backend, cambian el RNG ni modifican entradas.
Importar hpv.models.tr0.plotting no importa Matplotlib ni abre archivos.

## Diferencias visuales documentadas

- Matplotlib y MATLAB tienen diferentes motores de texto, fuentes por defecto,
  ajuste de márgenes, marcas automáticas y ubicación de leyendas.
- Donde MATLAB no fija tamaño o tipografía se adopta FigureStyle configurable.
- Algunas etiquetas largas se parten en líneas para evitar recortes sin cambiar
  sus palabras/unidades. Los márgenes se adaptan a los paneles beta.
- La leyenda opcional de escenarios usa 12 pt por defecto para caber en la fila;
  la fuente usaba 14. El usuario puede suministrar otro FigureStyle.
- Se añaden notas de unidades/inconsistencias a los dos auxiliares opcionales.
- En las barras originales no se especifica una paleta RGB: se utiliza el ciclo
  de Matplotlib o style.colors, sin atribuirle identidad con el ciclo MATLAB.
- fill_between reproduce los datos de los percentiles, con diferencias posibles
  de antialiasing/transparencia frente a fill de MATLAB.
- Las comparaciones adicionales muestran todas las muestras y no heredan el
  truncamiento de los paneles originales.
- Las muestras PNG usan 160 dpi para revisión, no el valor predeterminado de
  600 dpi de save_figure. PDF y SVG también están disponibles.

Se inspeccionaron los renders y se corrigieron etiquetas recortadas.
No se modificó ningún dato o escala para lograr esos ajustes.

## Ejemplos de uso

~~~python
from hpv.models.tr0.plotting import (
    plot_main_matlab, plot_scenario_comparison,
    plot_beta_comparison, plot_stochastic_matlab, plot_cancer_incidence
)
from hpv.utils.plotting import save_figure

# Todas estas variables fueron calculadas antes, fuera de la visualización.
figures = plot_main_matlab(result)
comparison = plot_beta_comparison(
    reference_result, calculated_beta_result, scale="per_100k"
)
scenario_figure = plot_scenario_comparison(scenario_results, "Cf", scale="per_100k")
stochastic_figure = plot_stochastic_matlab(
    statistics, deterministic_result,
    stochastic_parameters=stochastic_parameters,
    trajectories=existing_paths[:20],
)
incidence_figure = plot_cancer_incidence(precomputed_incidence)

# Exportación explícita, sólo si se solicita:
# save_figure(comparison, "comparison.png", dpi=300)
# save_figure(comparison, "comparison.pdf")
# save_figure(comparison, "comparison.svg")
~~~

En un cuaderno/Interactive Window con backend inline configurado:
~~~python
from IPython.display import display
display(comparison)
~~~

Las figuras son deliberadamente no gestionadas por pyplot. No se llama a
Figure.show() automáticamente; la visualización en una interfaz GUI requiere que
el llamador la integre con su backend. Los PNG se pueden abrir directamente en el IDE.

Para regenerar las muestras solicitadas:
~~~powershell
.\.venv\Scripts\python.exe -B examples/tr0_visualization.py --output-dir results/Tr0/visualizacion_nueva
~~~
El controlador exige una ruta de salida explícita. Sólo este ejemplo ejecuta
simulaciones y diagnósticos antes de crear figuras, y guarda archivos al solicitarlo.

## Muestras para revisión

results/Tr0/visualizacion_referencia/README.md contiene las 12 figuras:
1–3: flujo principal, utilizando directamente BD_param.mat guardado por MATLAB.
4: auxiliar de escenarios, casos 0/1/4, Euler determinista Python.
5–6: impacto con límites originales y vista ampliada de los mismos valores.
7: compartimentos individuales por 100000, trayectoria MATLAB guardada.
8: cáncer Cf en los siete escenarios deterministas.
9: comparación beta, caso 0, sigma=0, condiciones iniciales y tiempos comunes.
10: media y percentiles de 100 trayectorias NumPy, sigma=0.1.
11: 20 de esas trayectorias con los resúmenes de las 100, por 100000.
12: incidencia instantánea e integral anual, referencia determinista.

El ensemble utiliza NumPy PCG64, seed=123, consumiendo antes 250 normales en
la llamada determinista como en el orden del análisis MATLAB. Esto no asegura
la misma secuencia que rng(123) de MATLAB. No es una referencia MATLAB nueva.

## Pruebas

Comando:
~~~powershell
.\.venv\Scripts\python.exe -B -m unittest discover -s tests -q
~~~
137 pruebas aprobadas, sin omisiones: 120 anteriores y 17 nuevas.

Cobertura nueva:
- hashes de todos los módulos anteriores y archivos MATLAB;
- curvas principales, colores literales fuente, títulos, leyendas, dimensiones,
  escalas y diferencias entre 250/251 muestras;
- configuración de estilos, escenarios opcionales y contribuciones apiladas;
- identificación y alineación de ambas configuraciones beta;
- estadísticas/percentiles precalculados y unidades de incidencia;
- no mutación, ausencia de recálculos y bloqueos de exportación/mostrado implícitos;
- importación limpia en proceso separado sin Matplotlib y sin alterar RNG;
- exportación real de todos los tipos de figura a PNG/PDF/SVG;
- límites renderizados de las etiquetas en diseños simples y múltiples.

Se validan datos y organización gráfica; no hay una prueba de semejanza visual
con capturas MATLAB, por lo que esa comparación exacta permanece pendiente.
