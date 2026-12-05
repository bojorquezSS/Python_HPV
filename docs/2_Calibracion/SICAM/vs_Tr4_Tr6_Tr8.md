# Comparación de las calibraciones F1 y G entre Tr4, Tr6 y Tr8

Creación: 12/11/2026
Actualización: 12/11/2026

**Periodo de análisis:** 2016–2023  
**Modelos:** Tr4, Tr6 y Tr8  
**Datos observados:** SICAM  
**Experimentos:** F1-A16, F1-B16, G-A16 y G-B16

## 1. Objetivos

Comparar las predicciones de los modelos Tr4, Tr6 y Tr8 después de incorporar la pérdida de protección y recalibrar los parámetros de Tr6 mediante mínimos cuadrados.

Los objetivos específicos fueron:

- Comparar el ajuste de las calibraciones originales F1 y G de Tr4 con las nuevas calibraciones de Tr6.
- Evaluar las diferencias entre las tasas de pérdida de protección obtenidas para A16 y B16.
- Comprobar la equivalencia entre Tr6 y Tr8 cuando la vacunación masculina es nula.
- Cuantificar las diferencias entre las predicciones mediante MAE, RMSE, MAPE y diferencias máximas absolutas.

## 2. Trabajo realizado

Se recuperaron las calibraciones originales F1 y G de Tr4 y las cuatro soluciones recalibradas de Tr6:

- F1-A16.
- F1-B16.
- G-A16.
- G-B16.

Las soluciones de Tr6 se transfirieron a Tr8 estableciendo vacunación masculina nula.

Posteriormente, se compararon las predicciones anuales de los tres modelos contra SICAM, generando cuatro figuras independientes, una por escenario, con los indicadores HPV, LSIL, HSIL y CC.

La comparación se realizó a partir de los archivos CSV existentes, sin ejecutar nuevas simulaciones ni optimizaciones.

## 3. Metodología

### 3.1. Configuración científica

Tr4 conserva los parámetros originales de sus calibraciones F1 y G.

Tr6 utiliza los parámetros estimados nuevamente por mínimos cuadrados, incorporando una tasa fija de pérdida de protección.

Tr8 utiliza las soluciones recalibradas de Tr6, transferidas a su formulación de nueve estados, bajo las condiciones:

\[
k_m(t)=0,\qquad V_m(0)=0.
\]

En consecuencia, el compartimento masculino vacunado permanece nulo y Tr8 recupera la dinámica de Tr6 para los ocho estados compartidos.

Se conservaron los parámetros no calibrados, las restricciones científicas de F1 y G, las condiciones iniciales correspondientes, la vacunación femenina histórica y el modo demográfico `constant_population_differentiated`.

### 3.2. Pérdida de protección

Se utilizaron las tasas centrales estimadas para los grupos A16 y B16 de HPV16, con \(\alpha=0.01\):

| Grupo | \(\omega\) (año⁻¹) |
|---|---:|
| A16 | 0.103029996723 |
| B16 | 0.196747176166 |

El umbral del 1 % fue seleccionado mediante la combinación de criterios relativos de decaimiento de anticuerpos utilizados como referencia en estudios de otras enfermedades y la concordancia aproximada con el límite superior de la banda de anticuerpos asociada con infección natural.

En particular, el candidato del 1 % presentó concordancia visual con dicha banda para A16. Esta elección constituye un supuesto operacional de pérdida de protección, no una demostración de pérdida de protección clínica.

Las tasas de omega permanecieron fijas durante la recalibración y no fueron estimadas mediante SICAM.

### 3.3. Comparación de predicciones

Se utilizaron las incidencias anuales de:

\[
HPV,\quad LSIL,\quad HSIL,\quad CC.
\]

Para evaluar el ajuste frente a SICAM se consideraron 31 observaciones: ocho de HPV, LSIL y HSIL, y siete de CC correspondientes a 2017–2023.

Se calcularon:

\[
MAE=\frac{1}{n}\sum_{i=1}^{n}|y_i-\hat y_i|
\]

\[
RMSE=\sqrt{\frac{1}{n}\sum_{i=1}^{n}(y_i-\hat y_i)^2}
\]

\[
MAPE=\frac{100}{n}\sum_{i=1}^{n}\left|\frac{y_i-\hat y_i}{y_i}\right|.
\]

Adicionalmente, se calcularon las diferencias entre las predicciones de:

- Tr6 − Tr4.
- Tr8 − Tr4.
- Tr8 − Tr6.

Estas diferencias se evaluaron sobre las 32 predicciones anuales disponibles, incluida la predicción de CC de 2016, aunque ese año no tiene observación SICAM para calcular errores de ajuste.

## 4. Resultados

### 4.1. Comparación global frente a SICAM

Los valores de MAPE global fueron:

| Escenario | Tr4 (%) | Tr6 (%) | Tr8 (%) |
|---|---:|---:|---:|
| F1-A16 | 13.14 | 12.22 | 12.22 |
| F1-B16 | 13.14 | 12.44 | 12.44 |
| G-A16 | 35.61 | 35.05 | 35.05 |
| G-B16 | 35.61 | 34.63 | 34.63 |

Las cuatro calibraciones de Tr6 presentaron menores errores porcentuales globales que sus correspondientes calibraciones originales de Tr4.

En F1, el MAPE disminuyó de 13.14 % a 12.22 % con A16 y 12.44 % con B16.

En G, disminuyó de 35.61 % a 35.05 % con A16 y 34.63 % con B16.

Estas reducciones son relativamente pequeñas respecto a los errores originales, pero muestran que la incorporación de pérdida de protección no impide recuperar un ajuste descriptivo comparable mediante una nueva estimación de parámetros.

### 4.2. Ajuste por indicador

Los MAPE por indicador permiten identificar diferencias que no son evidentes en el promedio global.

| Escenario y modelo | HPV (%) | LSIL (%) | HSIL (%) | CC (%) |
|---|---:|---:|---:|---:|
| Tr4-F1 | 12.09 | 22.65 | 10.22 | 6.79 |
| Tr6-F1-A16 | 9.60 | 21.63 | 9.95 | 7.03 |
| Tr6-F1-B16 | 9.93 | 22.33 | 9.60 | 7.25 |
| Tr4-G | 27.74 | 71.22 | 23.45 | 17.82 |
| Tr6-G-A16 | 25.97 | 70.98 | 23.38 | 17.70 |
| Tr6-G-B16 | 24.60 | 70.84 | 23.34 | 17.63 |

Los resultados de Tr8 coinciden exactamente con los de Tr6 y, por tanto, no se duplican en esta tabla.

**Experimento F1.** La recalibración mejoró el ajuste de HPV, LSIL y HSIL con A16, mientras que CC presentó un incremento pequeño del error. Con B16 se observaron mejoras en HPV, LSIL y HSIL, pero también un aumento del MAPE de CC.

**Experimento G.** Las calibraciones con A16 y B16 redujeron ligeramente el MAPE de los cuatro indicadores. Sin embargo, LSIL conserva errores cercanos al 71 %, lo que evidencia una limitación del ajuste bajo las restricciones de G.

### 4.3. Diferencias entre Tr4 y Tr6

Las diferencias máximas absolutas entre las predicciones de Tr4 y Tr6 fueron:

| Escenario | HPV | LSIL | HSIL | CC |
|---|---:|---:|---:|---:|
| F1-A16 | 1,937.91 | 669.81 | 110.80 | 66.01 |
| F1-B16 | 3,364.63 | 1,240.18 | 212.60 | 121.64 |
| G-A16 | 2,265.72 | 184.26 | 9.42 | 12.29 |
| G-B16 | 3,852.34 | 331.86 | 14.09 | 19.54 |

*Valores en casos nuevos anuales.*

Las diferencias de mayor magnitud correspondieron a HPV. Para los cuatro escenarios, la diferencia máxima de este indicador se presentó en 2018.

En F1, la mayor discrepancia de LSIL se registró en 2016 para A16 y en 2017 para B16. En G ocurrió en 2019 para ambos grupos.

Las diferencias observadas con B16 fueron superiores a las de A16 en los cuatro indicadores y ambas calibraciones.

Sin embargo, estas diferencias no representan exclusivamente el efecto de cambiar omega, debido a que los parámetros de Tr6 fueron estimados nuevamente.

### 4.4. Comparación cuantitativa global entre modelos

La diferencia media absoluta entre las 32 predicciones anuales de Tr6 y Tr4 fue:

| Escenario | MAE entre modelos | RMSE entre modelos | Diferencia máxima absoluta |
|---|---:|---:|---:|
| F1-A16 | 228.42 | 459.38 | 1,937.91 |
| F1-B16 | 351.54 | 743.27 | 3,364.63 |
| G-A16 | 177.95 | 475.58 | 2,265.72 |
| G-B16 | 281.33 | 797.04 | 3,852.34 |

Estas métricas describen la distancia entre las predicciones y no constituyen errores frente a SICAM.

### 4.5. Equivalencia entre Tr6 y Tr8

En los cuatro escenarios se obtuvo:

\[
MAE_{\mathrm{Tr8-Tr6}}=0
\]

\[
RMSE_{\mathrm{Tr8-Tr6}}=0
\]

\[
\max|\mathrm{Tr8}-\mathrm{Tr6}|=0.
\]

La igualdad se observó en las 32 predicciones anuales de HPV, LSIL, HSIL y CC.

Este resultado confirma la equivalencia numérica de las predicciones de Tr6 y Tr8 bajo las configuraciones evaluadas de vacunación masculina nula.

La equivalencia no implica que Tr8 haya sido calibrado independientemente: sus parámetros fueron estimados originalmente en Tr6 y posteriormente transferidos.

## 5. Interpretación de los resultados

La comparación permite distinguir tres efectos.

**Primero, la incorporación de pérdida de protección.** En las simulaciones anteriores sin recalibración, añadir omega provocó aumentos importantes del error frente a SICAM. Al volver a estimar los parámetros de Tr6, el ajuste global se recuperó y mejoró ligeramente respecto a Tr4.

**Segundo, las diferencias entre F1 y G.** F1 conserva una capacidad descriptiva considerablemente mayor para las observaciones analizadas. En G, las restricciones aplicadas a las condiciones iniciales se mantienen asociadas con un error elevado, particularmente en LSIL.

**Tercero, la equivalencia entre Tr6 y Tr8.** La coincidencia exacta de las predicciones confirma que introducir el compartimento masculino vacunado no cambia la dinámica cuando no existe vacunación masculina y su condición inicial es cero.

Las similitudes visuales de las curvas no deben interpretarse como igualdad entre Tr4 y Tr6, ya que ambos utilizan parámetros estimados bajo formulaciones diferentes.

Asimismo, la reducción de los errores dentro del periodo utilizado para calibrar no demuestra capacidad predictiva fuera de muestra ni garantiza plausibilidad epidemiológica.

## 6. Decisiones y conclusiones

Se conservaron las calibraciones originales F1 y G de Tr4 como referencias para comparar las nuevas estimaciones de Tr6.

Las nuevas calibraciones de Tr6 incorporaron omega fija, derivada de los grupos A16 y B16 de HPV16, con \(\alpha=0.01\). Las soluciones seleccionadas convergieron y fueron reevaluadas numéricamente.

Los resultados mostraron que:

1. Tr6 puede recuperar un ajuste global cercano o ligeramente mejor que Tr4 cuando sus parámetros se recalibran considerando la pérdida de protección.
2. F1 mantiene menores errores globales que G.
3. A16 produce el menor MAPE global dentro de F1, mientras que B16 produce el menor MAPE global dentro de G.
4. Las diferencias entre las predicciones recalibradas de Tr4 y Tr6 son mayores para HPV.
5. Tr8 reproduce exactamente las predicciones recalibradas de Tr6 bajo vacunación masculina nula.

**Se concluye que incorporar pérdida de protección no ocasiona necesariamente un deterioro del ajuste cuando se permite recalibrar los parámetros del modelo.**

No obstante, las similitudes entre curvas deben evaluarse junto con las condiciones iniciales estimadas, los valores de transmisión y progresión, las restricciones activas y la plausibilidad epidemiológica.

La siguiente etapa científica deberá considerar estas propiedades antes de seleccionar definitivamente una calibración para estudios posteriores.

---

## 7. Ubicación de resultados

Las figuras comparativas y sus métricas se encuentran en:

`results/vs_Tr4_Tr6_Tr8/calibration/F1_G_calibration_HPV16/run_20261112_194055/`

Se generaron cuatro figuras:

