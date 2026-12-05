# Calibración del modelo Tr0 mediante mínimos cuadrados

**Creación:** 13/11/2026  
**Actualización:** 13/11/2026  
**Periodo de análisis:** 2016–2023

## 1. Objetivo

Calibrar el modelo epidemiológico Tr0 para reproducir las incidencias históricas de HPV femenino y CC registradas en SICAM durante 2016–2023, mediante la estimación de condiciones iniciales y parámetros epidemiológicos variables por bloques temporales.

Se desarrollaron tres experimentos de calibración: Tr0_eA, Tr0_eB y Tr0_eC. Finalmente, se seleccionó **Tr0_eA** como referencia principal para continuar los análisis de simulación.

## 2. Configuración del modelo

Se conservaron las siguientes condiciones:

- Poblaciones femenina y masculina inicialmente normalizadas a uno.
- Parámetros demográficos y de recuperación de referencia de 2022.
- Demografía `constant_population_differentiated`.
- Vacunación histórica femenina de 2016–2023.
- Formulación de vacunación `weighted_coverage`.
- Vacunación masculina nula.
- Condiciones iniciales vacunadas y recuperadas iguales a cero.
- Coeficiente estocástico \(\sigma=0.0003\).

La vacunación femenina se calculó mediante:

\[
w_y=\frac{P_{15-19,f}(y)}{P_{15-49,f}(y)}
\]

\[
\boxed{k_{f,y}=-\frac{\ln(1-w_yc_y)}{T}}
\]

con \(T=1\) año.

La simulación comprendió del 01/01/2016 al 01/01/2024, utilizando 16 realizaciones brownianas con semillas fijas.

## 3. Metodología de calibración

### 3.1. Ajuste inicial con datos de 2022

Inicialmente se estimaron seis parámetros:

\[
\theta=(I_{f0},I_{m0},C_{f0},\beta_f,\beta_m,prC).
\]

Se utilizaron dos observaciones de SICAM correspondientes a 2022.

Aunque se consiguieron ajustes prácticamente exactos, los parámetros no pudieron identificarse de forma única y las simulaciones presentaron discrepancias importantes en los demás años.

Por tanto, se modificó la estrategia para calibrar toda la trayectoria histórica.

### 3.2. Calibración por bloques temporales

Se establecieron cuatro periodos:

| Bloque | Periodo |
|---|---|
| 1 | 2016–2018 |
| 2 | 2019 |
| 3 | 2020–2021 |
| 4 | 2022–2023 |

Se estimaron **12 parámetros efectivos**:

- Tres condiciones iniciales: \(I_{f0}\), \(I_{m0}\) y \(C_{f0}\).
- Dos coeficientes basales de transmisión: \(\beta_{f,1}\) y \(\beta_{m,1}\).
- Tres multiplicadores temporales compartidos para ambas betas.
- Cuatro valores efectivos de progresión hacia CC, parametrizados mediante un valor basal y tres multiplicadores.

Los coeficientes permanecieron constantes dentro de cada bloque y cambiaron al comenzar el siguiente, sin reinicializar los estados epidemiológicos.

### 3.3. Observaciones y función objetivo

Se utilizaron 15 observaciones históricas:

- Ocho observaciones anuales de HPV femenino + LSIL + HSIL, de 2016–2023.
- Siete observaciones anuales de CC, de 2017–2023.

Las incidencias simuladas se obtuvieron integrando los flujos epidemiológicos correspondientes durante cada año, por trayectoria estocástica, y posteriormente promediando.

Se aplicó la ponderación temporal:

\[
w=[1,1,1,1,0.3,0.3,1.5,1.5].
\]

La función objetivo fue:

\[
\boxed{
J=\sum_{y,j}
\left[
\frac{\widehat C_{y,j}-C_{y,j}}{\overline C_j}
\sqrt{\frac{w_y}{\sum_{z\in A_j}w_z}}
\right]^2
}
\]

donde \(A_j\) representa los años con observaciones disponibles del indicador \(j\).

No se aplicó regularización adicional (\(\lambda=0\)).

La comparación de HPV femenino + LSIL + HSIL con el flujo de nuevas infecciones de Tr0 constituye una hipótesis operativa y no una equivalencia epidemiológica demostrada.

## 4. Resultados de los experimentos

| Indicador | Tr0_eA | Tr0_eB | Tr0_eC |
|---|---:|---:|---:|
| Función objetivo | 0.01088035 | 0.01088035 | 0.04232604 |
| RMSE infección, por 100,000 | 28.52 | 28.52 | 33.86 |
| RMSE CC, por 100,000 | 1.35 | 1.35 | 2.55 |
| MAPE infección | 12.32 % | 12.32 % | 16.34 % |
| MAPE CC | 8.61 % | 8.61 % | 16.46 % |
| Convergencia del candidato seleccionado | Sí | Sí | No |

Los experimentos eA y eB produjeron resultados idénticos debido a que las restricciones adicionales de eB resultaron redundantes.

En eC, el mejor candidato no convergió formalmente y presentó \(C_{f0}\approx0.473\), condición inicial epidemiológicamente problemática.

Se seleccionó **Tr0_eA** por su convergencia y mejor ajuste entre los candidatos evaluados.

## 5. Parámetros seleccionados de Tr0_eA

### 5.1. Condiciones iniciales

| Variable | Valor |
|---|---:|
| \(I_{f0}\) | 0.0029912372 |
| \(I_{m0}\) | 0.0070221724 |
| \(C_{f0}\) | 0.00000029220 |
| \(S_{f0}\) | 0.9970084706 |
| \(S_{m0}\) | 0.9929778276 |

Los compartimentos vacunados y recuperados comienzan en cero.

### 5.2. Parámetros por bloque

| Periodo | \(\beta_f\) | \(\beta_m\) | \(prC\) |
|---|---:|---:|---:|
| 2016–2018 | 0.087830 | 22.658721 | 0.040563 |
| 2019 | 0.099973 | 25.791416 | 0.043530 |
| 2020–2021 | 0.083102 | 21.439118 | 0.039669 |
| 2022–2023 | 0.123684 | 31.908541 | 0.068925 |

Las tasas tienen unidades año⁻¹.

## 6. Comparación de incidencias con SICAM

Resultados correspondientes al experimento seleccionado Tr0_eA:

| Año | Infección SICAM | Infección Tr0 | CC SICAM | CC Tr0 |
|---|---:|---:|---:|---:|
| 2016 | 187.72 | 188.88 | — | 10.99 |
| 2017 | 269.50 | 257.99 | 11.11 | 11.78 |
| 2018 | 236.06 | 245.47 | 13.11 | 12.51 |
| 2019 | 259.82 | 255.06 | 13.64 | 13.64 |
| 2020 | 104.67 | 180.46 | 9.46 | 11.56 |
| 2021 | 167.54 | 145.02 | 12.31 | 9.66 |
| 2022 | 212.15 | 210.97 | 16.46 | 15.96 |
| 2023 | 225.30 | 221.97 | 16.95 | 17.42 |

Todas las incidencias están expresadas por 100,000 mujeres.

Se observó una buena aproximación en varios años, especialmente 2016–2019 y 2022–2023. Las discrepancias principales permanecieron en 2020–2021, particularmente en la infección femenina.

## 7. Validación y limitaciones

Se verificaron estados finitos y no negativos, conservación de la población masculina y oscilaciones estocásticas pequeñas de la población femenina alrededor de uno.

Para Tr0_eA, la población femenina permaneció aproximadamente en:

\[
0.9999993796\le N_f\le1.0000005347.
\]

La desviación máxima de la población masculina respecto de uno fue \(2.66\times10^{-15}\).

El Jacobiano presentó rango numérico 12, pero un número de condición aproximado de \(2.54\times10^9\), lo que indica identificabilidad práctica deficiente.

En consecuencia, la convergencia y el ajuste obtenido no garantizan que los parámetros sean únicos ni que sus valores constituyan estimaciones epidemiológicas definitivas.

## 8. Selección y conclusión

Se seleccionó **Tr0_eA** como configuración principal para las siguientes simulaciones, manteniendo Tr0_eB y Tr0_eC como antecedentes de calibración.

La metodología por bloques permitió mejorar la reproducción de la trayectoria histórica frente al ajuste realizado únicamente con las observaciones de 2022.

Persisten limitaciones relacionadas con la identificabilidad, la interpretación epidemiológica del objetivo de infección y las discrepancias de 2020–2021.

**Resultados seleccionados:**

`results/Tr0/calibracion/Tr0_eA/run_20261113_163241/`

**Comparación de experimentos:**

`results/Tr0/calibracion/vs_es_ABC/run_20261113_170521/`