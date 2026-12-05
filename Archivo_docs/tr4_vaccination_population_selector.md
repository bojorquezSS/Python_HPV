# Tr4 — Selector de población vacunada

Fecha: 9 de noviembre de 2026. Se implementó el selector autorizado en la parametrización, sin cambiar las ocho ecuaciones, sus compartimentos, las CI, la eficacia, las coberturas ni las demás tasas. No se ejecutaron mínimos cuadrados, incluidos ajustes auxiliares de anticuerpos. [Estudio previo](tr4_vaccination_quinquennial_study.md) y [auditoría científica](tr4_vaccination_scientific_audit.md).

## Opciones y aplicación única

| Opción | Tasa entregada a las ecuaciones | Uso |
|---|---|---|
| `quinquenio_15_19` | `k_efectiva[y]=k_original[y]·P15_19_f[y]/Nf_datos[y]` | Predeterminada en `adapt_parameters` y simulaciones ordinarias |
| `poblacion_total` | `k_efectiva=k_original`, sin operaciones aritméticas adicionales | Reproducción de la parametrización anterior |

El flujo sigue siendo `qV=k_efectiva·Sf`. La ponderación se aplica **solo en adapt_parameters**, sobre una copia de la tasa original. `at_time`, las ecuaciones, los acumuladores y los integradores no vuelven a ponderarla. No se multiplica por eV. Las entradas explícitas `k_f=` y `schedule.k_f` deben ser tasas originales sin ponderar; para reutilizar tasas ya efectivas sin transformación adicional se debe seleccionar explícitamente `poblacion_total` y registrar su procedencia. No puede inferirse de un vector arbitrario si fue ponderado fuera de esta API.

Se validan los 25 años, poblaciones finitas positivas y `P15_19_f≤Nf_datos`. Los datos proceden de `general.inputs.original_data.demography`, usando el escenario central recibido; nunca Pob_F de SICAM. La opción total no exige leer poblaciones adicionales y conserva el tipo escalar/vector de k original. Si k sigue pendiente (`None`), el selector no la inventa.

Se mantiene la selección por valor anual previo de k_f, los cortes en años enteros y el uso del límite izquierdo al cerrar cada intervalo. El producto anual w·k se calcula antes de seleccionar el escalón; no se interpola w por separado. Las demás series conservan su interpolación original.

Los metadatos `vaccination_population` registran selección, calendario, pesos, tasa original y efectiva, fórmula, punto único de aplicación y ausencia de ponderación por eficacia o denominador SICAM. La serie también expone `.vaccination_population`.

## Compatibilidad histórica

La ruta ordinaria que llama `adapt_parameters` usa el nuevo valor predeterminado. Las series directas `Tr4ParameterSeries` utilizadas por los módulos históricos y por `load_frozen` conservan explícitamente el campo `vaccination_population="poblacion_total"`, sin transformación automática de sus valores. Sus fuentes de calibración y JSON archivados no se editaron ni migraron. La política se registra además en [historical_population_policy.json](../results/tr4_vaccination_population_selector/validation_20261109/historical_population_policy.json), como archivo nuevo, sin reescribir configuraciones anteriores.

Para llamadas históricas al adaptador se debe indicar `vaccination_population="poblacion_total"`. Las pruebas históricas de Tr4 lo fijan explícitamente. No se garantiza el comportamiento anterior de una llamada antigua que omita el nuevo argumento: el cambio de valor predeterminado es deliberado para las simulaciones ordinarias.

La validación cargó una copia del adaptador anterior guardada **antes de editarlo**. Con `poblacion_total` se verificó igualdad exacta de todas sus tasas y reproducción **bit a bit** de trayectorias e incidencias bajo idéntico integrador y condiciones. Se conservaron las configuraciones/resultados archivados por huellas SHA-256. Esto valida compatibilidad de parametrización; no recalibra ni reinterpreta estimaciones anteriores.

## Archivos modificados y añadidos

Modificados: `src/hpv/models/tr4/parameters.py` (selector, pesos y metadatos), `src/hpv/models/tr4/__init__.py` (exportaciones), `examples/tr4_deterministic.py` (argumento CLI, visualización de la opción y carpeta por población), `tests/test_tr4.py` y `tests/test_tr4_simulation.py` (configuración total histórica explícita y construcción sin ajustes).

Añadidos: `src/hpv/models/tr4/central_inputs.py`, `tests/test_tr4_vaccination_population.py`, `examples/tr4_vaccination_population_validation.py`, este informe y los resultados nuevos. `central_inputs` reutiliza los constructores centrales de demografía, transmisión, progresión, CI y proyecciones que requiere Tr4, con sus mismas fórmulas y entradas; omite los bloques de anticuerpos/waning que Tr4 no utiliza. Su selección anual conserva el orden de precedencia central. Las tasas históricas se contrastaron con la configuración congelada de 2A. No es una nueva parametrización científica.

Permanecen intactos `equations.py`, las CI centrales y de Tr4, el módulo compartido de vacunación, las fuentes de calibración anteriores, MATLAB, Tr6 y Tr8. No se añadió ningún campo al objeto instantáneo `Tr4Parameters` ni se alteró la estructura de derivadas.

## Tasas 2016–2023

Todas las tasas están en año⁻¹. T=1 año, `k_original=−ln(1−c)`. La columna original es exactamente la opción total.

| Año | Cobertura % | w=P15–19/Nf | k original | k quinquenio |
|---|---|---|---|---|
| 2016 | 98.3600 | 0.167322865917 | 4.110473944152 | 0.687776280612 |
| 2017 | 99.2100 | 0.166024517732 | 4.840892519509 | 0.803706845946 |
| 2018 | 98.8400 | 0.164555262739 | 4.456750180870 | 0.733381696974 |
| 2019 | 97.0000 | 0.162791520260 | 3.506557897320 | 0.570837890983 |
| 2020 | 11.2200 | 0.160891009579 | 0.119008786582 | 0.019147443822 |
| 2021 | 0.4500 | 0.159147795002 | 0.004510155478 | 0.000717781299 |
| 2022 | 48.0100 | 0.157705621503 | 0.654118793592 | 0.103158210880 |
| 2023 | 57.7500 | 0.156613962235 | 0.861565832185 | 0.134933238705 |

[CSV de 2016–2040 con precisión completa](../results/tr4_vaccination_population_selector/validation_20261109/vaccination_rates_2016_2040.csv). Se conserva la serie indicada por la usuaria como histórica OMS; los metadatos Python mantienen la atribución interna a la investigadora y OFFICIAL de 2018. Esta implementación no aporta una nueva verificación externa de fuente, dosis o edad objetivo.

## Diseño de las simulaciones comparativas

Horizon­te: inicio de 2016 a inicio de 2024, incluyendo ocho años completos. Mismas CI centrales: `[0.9409056042577931, 0.027775595742206824, 0.024, 0.0062832, 0.0007176, 0.00031800000000000003, 0.95, 0.05]`. Betas constantes archivadas anchor2016: `[0.025636122368848543, 0.06014420963108964]`; se fijaron antes de comparar y no se recalcularon al cambiar la población. Se conservaron PL/PH/PrC históricas, recuperaciones, regresiones, demografía y eV=0.93. No se usó la candidata no convergida de once parámetros como si fuera una estimación validada.

Modo explícito `constant_population_differentiated` para comprobar Nf=Nm=1. No se cambió el modo predeterminado del simulador ordinario, `original`, cuyos ingresos/egresos no garantizan población constante. LSODA con reinicios anuales, rtol=1e-10 y atol=1e-13; malla de salida 0.01 años. Se evaluó cada opción con ocho estados y, adicionalmente, con cinco acumuladores auxiliares sobre la misma dinámica. Los acumuladores no son compartimentos epidemiológicos.

El calendario ordinario completo conserva la interpolación de tasas **no vacunales hacia el nodo 2024 durante 2023**; no se cambió ese supuesto para esta comparación. Algunas calibraciones archivadas usaron un cierre distinto de tasas no vacunales durante el último año. No se confunden esos contratos ni se exige reproducir sus predicciones con entradas distintas.

HPV femenino, LSIL, HSIL y CC son integrales anuales de los flujos existentes. Los casos equivalentes se obtienen multiplicando por Pob_F SICAM, como operador de presentación; ese denominador no se usa en w. CC 2016 se muestra solo como predicción entre escenarios, no como observación independiente. No se calculó una función objetivo ni se compararon stocks con casos SICAM.

## Resultados de incidencias

| Indicador | Suma de casos equivalentes 2016–2023, total | Suma, quinquenio | Diferencia % |
|---|---|---|---|
| HPV_f | 6387.111178 | 14479.419235 | 126.697467 |
| LSIL | 660345.137316 | 669758.875767 | 1.425579 |
| HSIL | 241277.228615 | 243864.469113 | 1.072310 |
| CC | 181068.662192 | 182856.453651 | 0.987356 |

Esta tabla describe una comparación con parámetros centrales fijos, no un ajuste ni evidencia de mayor precisión epidemiológica. La menor presión vacunal produce más incidencia en esta configuración; la magnitud no debe extrapolarse a otro conjunto de parámetros.

### HPV_f

| Año | Total, casos | Quinquenio, casos | Diferencia, casos | Diferencia % |
|---|---|---|---|---|
| 2016 | 5782.948930 | 12032.877677 | 6249.928748 | 108.075116 |
| 2017 | 346.240538 | 1812.944863 | 1466.704325 | 423.608493 |
| 2018 | 105.816267 | 338.557058 | 232.740792 | 219.948028 |
| 2019 | 46.533629 | 105.275518 | 58.741889 | 126.235349 |
| 2020 | 31.821255 | 60.130540 | 28.309285 | 88.963447 |
| 2021 | 29.452145 | 49.912458 | 20.460313 | 69.469689 |
| 2022 | 25.242173 | 43.280509 | 18.038336 | 71.461104 |
| 2023 | 19.056241 | 36.440611 | 17.384370 | 91.226647 |

### LSIL

| Año | Total, casos | Quinquenio, casos | Diferencia, casos | Diferencia % |
|---|---|---|---|---|
| 2016 | 260219.944135 | 262556.486894 | 2336.542759 | 0.897911 |
| 2017 | 124711.108242 | 127520.645261 | 2809.537018 | 2.252836 |
| 2018 | 66079.934852 | 67292.840627 | 1212.905776 | 1.835513 |
| 2019 | 59252.446054 | 60146.277667 | 893.831613 | 1.508514 |
| 2020 | 50919.111191 | 51651.178450 | 732.067260 | 1.437706 |
| 2021 | 39989.034632 | 40561.543129 | 572.508497 | 1.431664 |
| 2022 | 32004.950432 | 32465.680268 | 460.729835 | 1.439558 |
| 2023 | 27168.607778 | 27564.223471 | 395.615693 | 1.456150 |

### HSIL

| Año | Total, casos | Quinquenio, casos | Diferencia, casos | Diferencia % |
|---|---|---|---|---|
| 2016 | 52344.833719 | 52466.662042 | 121.828323 | 0.232742 |
| 2017 | 34426.290111 | 34777.439764 | 351.149652 | 1.020004 |
| 2018 | 33446.980564 | 33881.621359 | 434.640795 | 1.299492 |
| 2019 | 30261.953726 | 30674.245504 | 412.291778 | 1.362410 |
| 2020 | 26465.690743 | 26831.583945 | 365.893202 | 1.382519 |
| 2021 | 23244.730377 | 23568.385700 | 323.655322 | 1.392381 |
| 2022 | 19950.730750 | 20230.221143 | 279.490393 | 1.400903 |
| 2023 | 21136.018626 | 21434.309657 | 298.291031 | 1.411292 |

### CC

| Año | Total, casos | Quinquenio, casos | Diferencia, casos | Diferencia % |
|---|---|---|---|---|
| 2016 | 16918.084887 | 16934.996937 | 16.912049 | 0.099964 |
| 2017 | 29313.823420 | 29448.112808 | 134.289388 | 0.458109 |
| 2018 | 27676.997465 | 27922.790279 | 245.792814 | 0.888076 |
| 2019 | 28564.954651 | 28896.861186 | 331.906535 | 1.161936 |
| 2020 | 24521.304994 | 24837.064017 | 315.759023 | 1.287693 |
| 2021 | 19456.805118 | 19719.660329 | 262.855212 | 1.350968 |
| 2022 | 17440.844724 | 17681.323840 | 240.479116 | 1.378827 |
| 2023 | 17175.846932 | 17415.644255 | 239.797323 | 1.396131 |

[Tabla anual completa](../results/tr4_vaccination_population_selector/validation_20261109/annual_incidence_comparison.csv). ![Incidencias anuales](../results/tr4_vaccination_population_selector/validation_20261109/annual_incidence.png)

## Trayectorias y balances

| Estado al inicio de 2024 | poblacion_total | quinquenio_15_19 |
|---|---|---|
| Sf | 0.036800338796 | 0.145848721467 |
| Vf | 0.953561692577 | 0.844393588086 |
| If | 0.000423113774 | 0.000429317338 |
| L | 0.003696517581 | 0.003748897723 |
| H | 0.000816433837 | 0.000827895059 |
| Cf | 0.004701903435 | 0.004751580326 |
| Sm | 0.999746094520 | 0.999742529654 |
| Im | 0.000253905480 | 0.000257470346 |

La diferencia máxima de un estado en la malla entre opciones fue 0.548530656328. La mayor separación puede ocurrir antes del final, por lo que no equivale a una diferencia de prevalencia final ni a casos nuevos.

Ambas opciones resultaron finitas y no negativas sin recorte ni renormalización. En los estados/acumuladores, el error máximo de conservación fue 1.78e-15. La mayor diferencia de estados entre las integraciones de ocho y trece variables fue 2.02e-12. [Chequeos detallados](../results/tr4_vaccination_population_selector/validation_20261109/comparison_summary.json).

![Stocks normalizados, separados de incidencias](../results/tr4_vaccination_population_selector/validation_20261109/state_trajectories.png)

## Pruebas y preservación

Pasaron **57 pruebas**, con cero fallos/errores. Se ejecutaron `test_tr4.py`, `test_tr4_simulation.py`, `test_tr4_vaccination_population.py` y `test_vaccination_schedule.py`. Cubren los pesos de los 25 años, escenarios demográficos recibidos, exclusión del denominador SICAM, producto único w·k, tasas originales exactas, todas las demás tasas/CI, copias independientes, fronteras temporales, escalares y pendientes, entradas inválidas, reproducción determinista y balances. [Registro completo](../results/tr4_vaccination_population_selector/validation_20261109/focused_tests.txt).

Se bloquearon `scipy.optimize.least_squares` y `numpy.polyfit` durante las pruebas: cero llamadas. No se ejecutó la batería de optimización. Las tres integraciones de referencia/total/quinquenio en ocho variables y las tres con acumuladores son deterministas y no realizan búsqueda de parámetros.

Se verificaron 1657 archivos previos sin cambios; solo cambiaron los cinco archivos existentes autorizados enumerados anteriormente. [Preservación](../results/tr4_vaccination_population_selector/validation_20261109/preservation_check.json). El presupuesto de pruebas y comparación antes de figuras/comprobación de huellas fue 4.33 segundos; no hubo presupuesto de calibración.

## Uso desde Python y ejecución

```python
from hpv.models.tr4 import adapt_parameters

# Predeterminada; las tasas suministradas deben ser originales, sin ponderar.
p = adapt_parameters(general, beta_mode="tr4_calculated",
                     vaccination_schedule=schedule)

# Reproducción de la parametrización histórica.
p_total = adapt_parameters(general, beta_mode="tr4_calculated",
                           vaccination_schedule=schedule,
                           vaccination_population="poblacion_total")
```

```powershell
python examples/tr4_deterministic.py --vaccination-population quinquenio_15_19 --demography-mode constant_population_differentiated --output results/tr4_nueva_simulacion_quinquenio
python examples/tr4_deterministic.py --vaccination-population poblacion_total --demography-mode constant_population_differentiated --output results/tr4_nueva_simulacion_total
python examples/tr4_vaccination_population_validation.py --output results/tr4_vaccination_population_selector/otra_validacion --report docs/otra_validacion_selector.md
```

Los destinos deben ser nuevos. La validación reproducible reutiliza la copia protegida del adaptador original en `validation_20261109/baseline_parameters.py.txt`. El ejemplo ordinario imprime la población elegida en su configuración y la incluye en títulos y en su carpeta predeterminada; usa betas anuales `tr4_calculated` como antes, mientras la comparación de este informe usa las dos betas anchor2016 constantes indicadas arriba. Son dos diseños explícitamente distintos.

## Limitaciones científicas

La implementación está autorizada como aproximación agregada. Requiere `Sf15–19≈(P15–19/P15–49)·Sf`, que no se deduce de los conteos demográficos. Infección, recuperación, vacunación y recambio pueden cambiar la composición de susceptibles. No se rastrea edad, elegibilidad, agotamiento del grupo o historia de vacunación; no demuestra vacunación exclusiva de 15–19.

Multiplicar la tasa por w no conserva automáticamente la cobertura del grupo original: en un grupo cerrado y con w constante, la fracción agregada sería `1−(1−c)^w`, diferente de `w·c` para un subconjunto elegible fijo. Tampoco representa por sí sola vacunación previa de niñas de 9–11 ni corrige la incertidumbre de Vf0. Se preservan eficacia, CI y convenciones HPV/CC. Una tasa menor o más casos simulados no valida epidemiológicamente el selector ni demuestra mejor identificabilidad; no se continuó con otras calibraciones.
