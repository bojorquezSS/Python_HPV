# Figuras de caída de anticuerpos HPV

## Ejecución desde la raíz de Python_HPV (PowerShell)

    .\.venv\Scripts\Activate.ps1
    python -m hpv.visualization.antibodies

La ejecución predeterminada representa A16 con K recalculadas en Python (medición final de 61 meses) y el flujo Caida.
No necesita MATLAB ni cargar MAT en producción. Si falta la instalación del
paquete o Matplotlib, instalar en el entorno:

    python -m pip install -e ".[plotting]"

Comparar ambos conjuntos de K en figuras independientes:

    python -m hpv.visualization.antibodies --groups A16 --k-source both --dpi 300

Grupos HPV16 opcionales de las llamadas comentadas del script:

    python -m hpv.visualization.antibodies --groups A16 B16 C16 D16 --k-source historical

Todos los grupos y genotipos:

    python -m hpv.visualization.antibodies --groups all --k-source both

Salida configurable:

    python -m hpv.visualization.antibodies --output results/antibodies --dpi 600

Cada comando crea una carpeta nueva run_<UTC>_<identificador> dentro de la salida.
Se exportan PNG, configuration.json y curves.csv. No se sobrescriben ejecuciones.
Los nombres K-historical y K-recalculated, la etiqueta interna de la figura y los
metadatos PNG identifican explícitamente el conjunto de K. Se conserva el título
MATLAB sin añadir elementos gráficos para indicar la variante.

## Estructura y dependencias

- src/hpv/visualization/antibodies.py: preparación de datos, figura y CLI.
- prepare_data(): consume funciones de hpv.parameters.waning. Solo esta etapa
  prepara K y curvas; historical y recalculated nunca se sustituyen entre sí.
- plot_antibodies(): recibe AntibodyPlotData; no ajusta K ni calcula nuevas curvas.
- export_run(): utiliza hpv.utils.plotting.save_figure y exporta los datos usados.
- Se reutilizan hpv.utils.colors.hex_to_rgb y el redondeo MATLAB compartido.
- waning.py y recalculate.py permanecen intactos.

## Procedencia y elementos reproducidos

Fuentes en Matlab/4 - Perdida de inmunidad/:

| Fuente | Uso |
|---|---|
| BD_param.m / BD_params.mat | GTM, ICL, ICH y tiempos originales |
| k_8Grupos.mat del snapshot antiguo | Referencia de resultados anteriores, solo por selección historical |
| Decaimiento_D_Anticuerpos.m | Opción recalculated: ajuste actual documentado |
| CaidaDeAnticuerpos.m | Malla 7:150, curvas, umbrales, estilos y llamadas |
| f_Graf_CaidaAnticuerpos.m | Figura principal, IC, marcadores, umbrales y etiquetas |
| Auto_CaidaDeAnticuerpos.m | Malla alternativa 7:60 y llamada de interfaz antigua |
| f_Graf_CaidaAnticuerposVS.m | Compatibilidad gráfica explícita con la interfaz de nueve argumentos |

El flujo caida conserva IC gris, puntos naranjas y curva amarilla, umbrales
14.6 EU/mL, 1 % y 5 %, banda 7–64 EU/mL (R491/R492 en waning.py), cruce HPV16,
pico y última medición o refuerzo. Eje Y logarítmico. Las coordenadas X siguen
en meses y solo las etiquetas se redondean a años, como MATLAB. El pico es 7.

Todas las curvas: GTM del mes 7 * exp(-K*(t-7)).
Los cruces HPV16 usan 7+log(pico/umbral_1%)/K en el mismo calendario del estudio.
C/D no tienen medición basal: sus datos siguen en [7,21,48,61]. B16 conserva refuerzo (60,GTM[-1])
aunque la última medición experimental está en 61.

Las mediciones, IC y tiempos no cambian al elegir K recalculadas. La variante
usa los títulos específicos y tiempos de fit_exponential_decay(), conservando
C16=17861 y mes 61 para A/C; B/D excluyen la medición posterior al booster.
El gráfico conserva C16=17861 y medición final en mes 61.
No se sustituye silenciosamente ningún conjunto de datos.

## Flujo principal, opciones y límites de fidelidad

1. CaidaDeAnticuerpos.m solo tiene activa la llamada A16. B16, C16 y D16 son
   opciones de llamadas comentadas. Se reproducen con las mismas entradas.
2. HPV18 tiene curvas, pero el original no define t_cross activo para HPV18:
   el helper actual falla si se llama con ese genotipo. La opción Python
   permite verlo sin inventar la línea de cruce; no es una ejecución literal
   de una llamada MATLAB válida para HPV18.
3. Auto_CaidaDeAnticuerpos.m usa nueve argumentos, incompatibles con los trece
   del helper actual. No puede afirmarse una reproducción ejecutable exacta.
   --workflow auto-compat es una reconstrucción explícita usando la función VS
   que sí acepta nueve argumentos. Usa meses, tres entradas de leyenda y solo
   el umbral natural; no añade banda ni umbrales relativos ni cruce.

Ejemplo de compatibilidad:

    python -m hpv.visualization.antibodies --workflow auto-compat --groups A16 --k-source historical

4. Tamaño nominal: 1000x600 a 100 dpi; fuentes y grosores del bloque e del
   flujo principal. La muestra se exporta a 300 dpi, 3000x1800 píxeles.
5. Colores de datos y modelo corresponden a la figura A16 PNG disponible
   (paleta MATLAB); la función original no fija esos dos colores explícitamente.
6. Posición de leyendas, límites automáticos, tipografía y patrón de trazos se
   aproximan en Matplotlib. La leyenda principal incluye Detectable range,
   como en el PNG MATLAB disponible. No se afirma equivalencia píxel a píxel.
7. No se añaden curvas comparativas, paneles o indicadores nuevos.

## Verificación

    python -m unittest discover -s tests -p test_antibody_plotting.py -q

Las pruebas verifican los ocho grupos con K y mediciones MAT independientes,
ecuaciones y tiempos exactos, IC, umbrales, cruces, selección de K, preservación
de entradas, exportación PNG/CSV/JSON, importación y ejecución como módulo.
Las bases MAT son referencias de prueba; el programa no las carga para calcular.


## Comparación numérica de K y curvas

    python -m hpv.visualization.antibodies --compare

Agrega comparison.csv con los ocho grupos, independientemente de --groups,
y muestra una tabla en la terminal. Las opciones anteriores conservan su efecto.

    python -m hpv.visualization.antibodies --groups all --compare --overlay --dpi 300

--overlay implica --compare y agrega una figura de dos curvas superpuestas por
grupo seleccionado. No cambia las figuras de reproducción principal. Las leyendas
indican K histórica/recalculada y su valor en meses^-1.

Para cada grupo se calcula:

- Error absoluto de K: abs(K_recalculada-K_histórica), en meses^-1.
- Error relativo porcentual de K: 100*abs(K_recalculada-K_histórica)/abs(K_histórica).
  La K histórica es referencia del cociente; no se supone verdadera.
  Si es cero, el porcentaje es indefinido: campo CSV vacío y n/d en la tabla.
- MAE: promedio de abs(curva_recalculada-curva_histórica), en EU/mL.
- RMSE: raíz del promedio de diferencias cuadradas, en EU/mL.
- Máxima diferencia absoluta y primer mes donde ocurre en la malla evaluada.

Las métricas de curvas usan la escala original, no logaritmos ni porcentajes,
aunque la superposición tenga eje Y logarítmico. No son errores frente a los
datos experimentales ni criterios que declaren incorrecta una de las K.

Ambas curvas usan exactamente la misma malla: 7:150 (144 puntos) en caida,
o 7:60 (54 puntos) en auto-compat. No se interpola ni se busca un máximo
continuo entre muestras. El CSV también registra inicio, final y número de
puntos: MAE/RMSE dependen del periodo y la malla. Las mediciones y las ecuaciones
son comunes; se conservan los desplazamientos originales A/B y C/D.

configuration.json registra ambas K, la malla y las convenciones de comparación.
comparison.csv conserva la precisión numérica; solo la tabla terminal redondea.

    python -m unittest discover -s tests -p test_antibody_comparison.py -q


## Actualización autorizada: K calculadas y medición final en 61 meses

El valor predeterminado de prepare_data, export_run y --k-source es recalculated.
historical reproduce únicamente las K antiguas del snapshot; both conserva las
dos ramas explícitas, sin interpretar una de ellas como verdad experimental.

El cálculo central reutiliza una sola estimación de K para omega, curvas
exponenciales y variante lineal. Las mediciones gráficas y los títulos de ajuste
siguen separados para conservar sus datos originales, incluida la diferencia C16.
No se cambia la amplitud medida de las curvas por la amplitud extrapolada A0.

    python -m hpv.visualization.antibodies --groups all --dpi 300
    python -m hpv.visualization.antibodies --groups all --k-source both --compare --overlay --dpi 300

Las referencias corregidas están en tests/fixtures/waning_month61.
Los snapshots anteriores de 60 meses permanecen intactos.


## Correcciones científicas confirmadas

C16 utiliza 17861 tanto en mediciones como en ajuste, con IC 95 % [16351,19511].
Todas las curvas representan meses desde el inicio del estudio: P corresponde
al mes 7, también para C/D. Los intervalos y calendarios experimentales no cambian.
historical selecciona las K archivadas, pero mantiene el calendario oficial
corregido; no significa reproducir todos los errores de las figuras antiguas.

Las matrices de omega HPV18 utilizan B18/D18 en las dos celdas corregidas.
No se agregan cruces HPV18. Las cuatro líneas MATLAB con protect.alpha siguen
pendientes; comentar esas líneas permitiría ejecutar las figuras actuales
HPV16, pero esa solución no se aplica por falta de autorización específica.

La referencia científica actual está en
tests/fixtures/waning_scientific_20261028; contiene resultados obtenidos
ejecutando MATLAB en una carpeta aislada. Las versiones anteriores se conservan.
Auto permanece como compatibilidad experimental, no como migración necesaria.
