# Tr4 — Comparación visual y cuantitativa de E2 y F2

## Alcance y resultados por criterio

Este diagnóstico usa exclusivamente predicciones, SICAM, escalas, ponderaciones y métricas archivadas de E2/F2. **No se ejecutaron optimizadores, integraciones ni simulaciones; no se cambiaron parámetros, ecuaciones, observaciones, pesos ni hipótesis epidemiológicas.** Las comparaciones adicionales describen los candidatos ya congelados y no se usan para seleccionarlos otra vez. Todo 2016–2023 participó en sus ajustes originales: no existe validación independiente.

| Modelo | J_bal archivado y reproducido | Concordancia total | Ajustes nuevos |
| --- | --- | --- | --- |
| E2 | 0.467 | 14/27 | 0 |
| F2 | 0.153 | 19/27 | 0 |

No se presupone que un mismo modelo sea mejor en nivel, dirección, amplitud y forma relativa. En cada columna siguiente se indica únicamente menor error descriptivo o mayor concordancia; «Empate» significa igualdad del valor calculado, sin prueba de significación.

| Indicador | RMSE nivel | MAE nivel | MAPE nivel | Dirección | Magnitud Δ casos | Crecimiento pp | Forma normalizada |
| --- | --- | --- | --- | --- | --- | --- | --- |
| HPV femenino | E2 | E2 | E2 | Empate | E2 | E2 | E2 |
| LSIL | F2 | F2 | F2 | F2 | F2 | E2 | E2 |
| HSIL | F2 | F2 | F2 | F2 | F2 | E2 | F2 |
| CC | F2 | F2 | F2 | F2 | F2 | F2 | F2 |

## Fuentes y comprobaciones

E2: `G:\Mi unidad\4 - Simulación\Python_HPV\results\tr4_four_transmission_blocks_experiment_E\run_20261110_4f29c8d6\E2`

F2: `G:\Mi unidad\4 - Simulación\Python_HPV\results\tr4_four_progression_blocks_experiment_F\run_20261110_9d6a31f4\F2`

Se leyeron annual_predictions_2016_2023.csv y sus observaciones y ponderaciones, verificándolas contra observations_all_fit.csv y scales.csv. Las observaciones coinciden entre archivos y modelos. Se conservan 31 datos: ocho de HPV, LSIL y HSIL y siete de CC. CC 2016 es únicamente predicción. Se registran hashes de fuentes, parámetros/CI y selección en provenance.json y la preservación histórica en preservation_checks.json.

Se reprodujeron J_bal y sus 31 contribuciones con las escalas y pesos originales, sin redefinirlos: suma_j suma_y (w_y/W_j)[(pred−obs)/s_j]². W_j suma sólo los pesos de años con observación. Las métricas de nivel y los signos coinciden con las tablas archivadas; no se sustituye su función objetivo por las métricas adicionales. El mayor número de parámetros de F2 pertenece al experimento original y no se modifica aquí. La comparación descriptiva no es selección estadística de modelos ni prueba de plausibilidad.

## Lectura de las figuras

Se generaron cuatro figuras individuales y una conjunta de cuatro paneles con los valores absolutos. SICAM se muestra en cuadrados negros; E2 en círculos azules y F2 en triángulos naranjas. Los tres comparten exactamente un eje por indicador, con origen vertical cero y sin ejes secundarios. Los puntos conservan el año y valor archivados: **no hay suavizado, interpolación, líneas que conecten puntos ni desplazamiento horizontal**. Esto evita inventar una trayectoria entre observaciones anuales. CC 2016 sólo muestra los dos puntos predichos y se identifica sin observación.

Cada indicador mantiene en su figura individual y panel conjunto la misma escala vertical para las tres series. Los límites varían entre indicadores por sus magnitudes; no deben compararse ángulos o distancias visuales entre paneles como si tuvieran la misma escala. Los datos exactos se encuentran en annual_level_errors.csv.

## Métricas de nivel

RMSE=sqrt(media[(pred−obs)²]); MAE=media|pred−obs|; MAPE=100·media(|pred−obs|/obs) para observaciones no nulas. Son métricas sin ponderación temporal sobre los años observados, separadas del J_bal original. Todos los denominadores MAPE de esta comparación son positivos; los archivos registran el número válido. CC 2016 no entra en ninguna métrica de error de nivel.

| Indicador | Modelo | n | RMSE casos | MAE casos | MAPE % | Aporte J_bal |
| --- | --- | --- | --- | --- | --- | --- |
| HPV femenino | E2 | 8 | 1,839.535 | 1,456.256 | 11.755 | 0.008 |
| HPV femenino | F2 | 8 | 2,212.298 | 1,670.739 | 12.668 | 0.012 |
| LSIL | E2 | 8 | 11,235.853 | 9,544.138 | 45.132 | 0.105 |
| LSIL | F2 | 8 | 8,036.419 | 7,253.115 | 33.187 | 0.081 |
| HSIL | E2 | 8 | 1,551.066 | 1,186.931 | 35.796 | 0.090 |
| HSIL | F2 | 8 | 746.826 | 652.419 | 18.053 | 0.025 |
| CC | E2 | 7 | 1,408.247 | 1,178.821 | 36.853 | 0.263 |
| CC | F2 | 7 | 604.522 | 542.019 | 18.030 | 0.035 |

## Métricas de forma temporal

Para pares consecutivos con SICAM se calcula ΔC_y=C_y−C_(y−1) y r_y=100·ΔC_y/C_(y−1). No se calcula cambio de 2016. Para CC sólo se comparan 2017→2018 hasta 2022→2023, sin crear un cambio SICAM 2016→2017. Hay 27 pares válidos por modelo, 54 filas en formato largo.

La concordancia exige igualdad de signo de Δpred y Δobs. Se evalúan también media|Δpred−Δobs| en casos y media|rpred−robs| en **puntos porcentuales**, conservando los errores con signo en el CSV. El crecimiento de cada modelo usa su propio valor previo; dividir por SICAM en su lugar definiría otra medida. Si un denominador previo fuera cero se omitiría su crecimiento, no el cambio en casos; aquí todos los pares permiten calcularlo.

Se incluye además media||Δpred|−|Δobs|| como error de **sólo amplitud**: puede ser pequeño aunque el sentido del cambio sea incorrecto. Por eso no reemplaza la concordancia ni el error de cambio que conserva el signo.

| Indicador | Modelo | Signos correctos/pares | MAE Δ casos | MAE crecimiento pp | MAE sólo amplitud casos |
| --- | --- | --- | --- | --- | --- |
| HPV femenino | E2 | 6/7 | 2,934.402 | 27.583 | 2,582.638 |
| HPV femenino | F2 | 6/7 | 3,200.437 | 34.539 | 2,711.584 |
| LSIL | E2 | 3/7 | 12,257.835 | 66.378 | 9,333.053 |
| LSIL | F2 | 5/7 | 11,432.052 | 66.583 | 9,636.321 |
| HSIL | E2 | 3/7 | 1,290.609 | 35.458 | 777.868 |
| HSIL | F2 | 5/7 | 1,152.962 | 36.323 | 874.958 |
| CC | E2 | 2/6 | 1,023.250 | 36.485 | 378.902 |
| CC | F2 | 3/6 | 875.475 | 35.557 | 474.867 |

## Cambios por año

### HPV femenino

| Años | Δ SICAM | Δ E2 | Δ F2 | Error absoluto Δ E2 | Error absoluto Δ F2 | Dirección E2/F2 | Error pp E2 | Error pp F2 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2016→2017 | -4,959.000 | -4,157.651 | -4,851.446 | 801.349 | 107.554 | Sí/Sí | 3.291 | 1.141 |
| 2017→2018 | -4,044.000 | -8,934.318 | -9,602.516 | 4,890.318 | 5,558.516 | Sí/Sí | 19.425 | 22.485 |
| 2018→2019 | 4,077.000 | 7,301.397 | 8,227.372 | 3,224.397 | 4,150.372 | Sí/Sí | 26.797 | 36.232 |
| 2019→2020 | -15,707.000 | -13,352.284 | -14,112.437 | 2,354.716 | 1,594.563 | Sí/Sí | 9.957 | 6.839 |
| 2020→2021 | 3,663.000 | -1,231.176 | -1,710.984 | 4,894.176 | 5,373.984 | No/No | 68.725 | 75.701 |
| 2021→2022 | 3,769.000 | 7,143.879 | 8,254.248 | 3,374.879 | 4,485.248 | Sí/Sí | 57.560 | 91.160 |
| 2022→2023 | 1,782.000 | 781.019 | 649.179 | 1,000.981 | 1,132.821 | Sí/Sí | 7.326 | 8.213 |
### LSIL

| Años | Δ SICAM | Δ E2 | Δ F2 | Error absoluto Δ E2 | Error absoluto Δ F2 | Dirección E2/F2 | Error pp E2 | Error pp F2 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2016→2017 | 24,523.000 | 3,280.039 | 3,502.040 | 21,242.961 | 21,020.960 | Sí/Sí | 209.922 | 209.657 |
| 2017→2018 | -2,729.000 | 1,214.689 | -1,399.925 | 3,943.689 | 1,329.075 | No/Sí | 13.157 | 1.787 |
| 2018→2019 | 1,427.000 | 17,898.474 | 9,762.368 | 16,471.474 | 8,335.368 | Sí/Sí | 71.521 | 39.654 |
| 2019→2020 | -18,090.000 | -2,758.992 | -7,190.264 | 15,331.008 | 10,899.736 | Sí/Sí | 46.525 | 30.660 |
| 2020→2021 | 10,115.000 | -3,730.091 | -4,720.062 | 13,845.091 | 14,835.062 | No/No | 73.134 | 82.577 |
| 2021→2022 | 6,096.000 | -3,726.956 | 20,037.748 | 9,822.956 | 13,941.748 | No/Sí | 34.058 | 76.667 |
| 2022→2023 | 1,565.000 | -3,582.668 | -8,097.418 | 5,147.668 | 9,662.418 | No/No | 16.329 | 25.082 |
### HSIL

| Años | Δ SICAM | Δ E2 | Δ F2 | Error absoluto Δ E2 | Error absoluto Δ F2 | Dirección E2/F2 | Error pp E2 | Error pp F2 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2016→2017 | -265.000 | 154.120 | -1,080.815 | 419.120 | 815.815 | No/Sí | 10.284 | 14.502 |
| 2017→2018 | -187.000 | -127.732 | -848.898 | 59.268 | 661.898 | Sí/Sí | 1.316 | 15.813 |
| 2018→2019 | 744.000 | 2,485.469 | 1,102.400 | 1,741.469 | 358.400 | Sí/Sí | 47.139 | 14.088 |
| 2019→2020 | -2,378.000 | -605.999 | -1,102.718 | 1,772.001 | 1,275.282 | Sí/Sí | 41.866 | 26.585 |
| 2020→2021 | 1,514.000 | -668.970 | -663.013 | 2,182.970 | 2,177.013 | No/No | 79.758 | 87.914 |
| 2021→2022 | 1,270.000 | -661.506 | 2,791.195 | 1,931.506 | 1,521.195 | No/Sí | 47.264 | 71.678 |
| 2022→2023 | 310.000 | -617.931 | -951.128 | 927.931 | 1,261.128 | No/No | 20.576 | 23.683 |
### CC

| Años | Δ SICAM | Δ E2 | Δ F2 | Error absoluto Δ E2 | Error absoluto Δ F2 | Dirección E2/F2 | Error pp E2 | Error pp F2 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2017→2018 | 499.000 | -806.179 | -693.317 | 1,305.179 | 1,192.317 | No/No | 40.257 | 40.180 |
| 2018→2019 | 160.000 | 1,306.754 | 865.210 | 1,146.754 | 705.210 | Sí/Sí | 36.905 | 27.049 |
| 2019→2020 | -957.000 | -916.255 | -918.054 | 40.745 | 38.946 | Sí/Sí | 9.083 | 3.968 |
| 2020→2021 | 704.000 | -729.327 | -548.825 | 1,433.327 | 1,252.825 | No/No | 52.244 | 52.251 |
| 2021→2022 | 1,029.000 | -576.043 | 2,083.827 | 1,605.043 | 1,054.827 | No/Sí | 55.749 | 65.477 |
| 2022→2023 | 154.000 | -454.452 | -854.727 | 608.452 | 1,008.727 | No/No | 24.675 | 24.416 |

interannual_changes_comparison.csv contiene además los crecimientos observados y predichos, errores con signo y absolutos en pp y los errores de sólo amplitud. interannual_changes_long.csv conserva una fila por modelo, indicador y par de años. Ninguna fila compara un año no observado de CC.

## Caída de 2020 y recuperaciones

Se comparan 2019→2020, 2021→2022 y 2022→2023. El error principal de magnitud es |Δpred−Δobs|, que penaliza también cambiar en el sentido equivocado. Para expresar tamaño de caída se usa −Δ, y para recuperación +Δ; **se conserva el signo del tamaño predicho**, por lo que un aumento durante una caída esperada no se convierte artificialmente en una caída. event_comparison.csv conserva estos tamaños orientados, el signo, crecimiento y error de sólo amplitud.

| Indicador | Evento | Δ SICAM | Δ E2 | Δ F2 | Error Δ E2 | Error Δ F2 | Error sólo amplitud E2 | Error sólo amplitud F2 | Dirección E2 | Dirección F2 | Error pp E2 | Error pp F2 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| HPV femenino | Caída 2019→2020 | -15,707.000 | -13,352.284 | -14,112.437 | 2,354.716 | 1,594.563 | 2,354.716 | 1,594.563 | Sí | Sí | 9.957 | 6.839 |
| HPV femenino | Recuperación 2021→2022 | 3,769.000 | 7,143.879 | 8,254.248 | 3,374.879 | 4,485.248 | 3,374.879 | 4,485.248 | Sí | Sí | 57.560 | 91.160 |
| HPV femenino | Recuperación 2022→2023 | 1,782.000 | 781.019 | 649.179 | 1,000.981 | 1,132.821 | 1,000.981 | 1,132.821 | Sí | Sí | 7.326 | 8.213 |
| LSIL | Caída 2019→2020 | -18,090.000 | -2,758.992 | -7,190.264 | 15,331.008 | 10,899.736 | 15,331.008 | 10,899.736 | Sí | Sí | 46.525 | 30.660 |
| LSIL | Recuperación 2021→2022 | 6,096.000 | -3,726.956 | 20,037.748 | 9,822.956 | 13,941.748 | 2,369.044 | 13,941.748 | No | Sí | 34.058 | 76.667 |
| LSIL | Recuperación 2022→2023 | 1,565.000 | -3,582.668 | -8,097.418 | 5,147.668 | 9,662.418 | 2,017.668 | 6,532.418 | No | No | 16.329 | 25.082 |
| HSIL | Caída 2019→2020 | -2,378.000 | -605.999 | -1,102.718 | 1,772.001 | 1,275.282 | 1,772.001 | 1,275.282 | Sí | Sí | 41.866 | 26.585 |
| HSIL | Recuperación 2021→2022 | 1,270.000 | -661.506 | 2,791.195 | 1,931.506 | 1,521.195 | 608.494 | 1,521.195 | No | Sí | 47.264 | 71.678 |
| HSIL | Recuperación 2022→2023 | 310.000 | -617.931 | -951.128 | 927.931 | 1,261.128 | 307.931 | 641.128 | No | No | 20.576 | 23.683 |
| CC | Caída 2019→2020 | -957.000 | -916.255 | -918.054 | 40.745 | 38.946 | 40.745 | 38.946 | Sí | Sí | 9.083 | 3.968 |
| CC | Recuperación 2021→2022 | 1,029.000 | -576.043 | 2,083.827 | 1,605.043 | 1,054.827 | 452.957 | 1,054.827 | No | Sí | 55.749 | 65.477 |
| CC | Recuperación 2022→2023 | 154.000 | -454.452 | -854.727 | 608.452 | 1,008.727 | 300.452 | 700.727 | No | No | 24.675 | 24.416 |

| Indicador | Evento | Menor error Δ casos | Menor error crecimiento pp | Menor error sólo amplitud |
| --- | --- | --- | --- | --- |
| HPV femenino | Caída 2019→2020 | F2 | F2 | F2 |
| HPV femenino | Recuperación 2021→2022 | E2 | E2 | E2 |
| HPV femenino | Recuperación 2022→2023 | E2 | E2 | E2 |
| LSIL | Caída 2019→2020 | F2 | F2 | F2 |
| LSIL | Recuperación 2021→2022 | E2 | E2 | E2 |
| LSIL | Recuperación 2022→2023 | E2 | E2 | E2 |
| HSIL | Caída 2019→2020 | F2 | F2 | F2 |
| HSIL | Recuperación 2021→2022 | F2 | E2 | E2 |
| HSIL | Recuperación 2022→2023 | E2 | E2 | E2 |
| CC | Caída 2019→2020 | F2 | F2 | F2 |
| CC | Recuperación 2021→2022 | F2 | E2 | E2 |
| CC | Recuperación 2022→2023 | E2 | F2 | E2 |

Estas tres ventanas no reemplazan la comparación completa ni constituyen validación. Los resultados se presentan por indicador y criterio; no se promedian en una nueva función objetivo.

## Forma normalizada con base propia

En la figura normalizada, SICAM se divide por su propio conteo de 2016 y cada modelo por su propia predicción de 2016. Para CC todos utilizan su base propia de 2017 y se muestran sólo 2017–2023. Todas las series comienzan en uno en ese año; el punto simulado CC 2016 permanece únicamente en las gráficas originales.

**La normalización elimina las diferencias de nivel inicial y puede ocultar errores grandes en casos absolutos.** Por eso se conservan las gráficas originales y se indican los tres denominadores. El RMSE/MAE de razones se añade sólo como descripción de forma relativa, sin redefinir J_bal ni seleccionar candidatos. Las razones son adimensionales, no nuevos casos ni porcentajes de error epidemiológico.

| Indicador | Modelo | Base | SICAM base | Modelo base | RMSE relativo | MAE relativo |
| --- | --- | --- | --- | --- | --- | --- |
| HPV femenino | E2 | 2016 | 27,319.000 | 27,975.635 | 0.069 | 0.052 |
| HPV femenino | F2 | 2016 | 27,319.000 | 28,519.904 | 0.086 | 0.058 |
| LSIL | E2 | 2016 | 10,798.000 | 19,087.068 | 1.312 | 1.125 |
| LSIL | F2 | 2016 | 10,798.000 | 20,068.962 | 1.407 | 1.217 |
| HSIL | E2 | 2016 | 4,317.000 | 3,717.408 | 0.456 | 0.317 |
| HSIL | F2 | 2016 | 4,317.000 | 5,236.466 | 0.236 | 0.202 |
| CC | E2 | 2017 | 2,544.000 | 3,905.470 | 0.631 | 0.455 |
| CC | F2 | 2017 | 2,544.000 | 3,371.370 | 0.385 | 0.319 |

## Qué puede y qué no puede explicar la impresión visual

Los resultados permiten comprobar por indicador si E2 está más próximo en casos, signos, magnitud, crecimientos o forma normalizada. Una discrepancia entre esos criterios no implica error de cálculo: responden a preguntas distintas y la función J_bal pondera residuos de nivel, no diferencias anuales ni formas con base propia. Además, los periodos 2016–2019/2020–2021/2022–2023 pesan 1/0.3/1.5 en el ajuste original; esa influencia tampoco coincide con una inspección visual sin ponderar.

La tabla por criterio y las bases permiten contrastar explicaciones concretas de una preferencia visual. Una serie puede acercarse más a ciertos cambios sin acertar el nivel, o mejorar el nivel pero introducir un salto y una caída posteriores mal reproducidos. Las figuras verifican las etiquetas y coordenadas para descartar intercambio de modelos o escalas distintas entre sus curvas. No se atribuye una causa psicológica a la percepción de la investigadora ni se afirma que E2 o F2 gane en todos los criterios. Las conclusiones deben apoyarse en los valores anteriores, sin nuevas hipótesis epidemiológicas.

## Entregables y apertura

Informe: `G:\Mi unidad\4 - Simulación\Python_HPV\docs\tr4_E2_F2_trajectory_comparison.md`

Resultados: `G:\Mi unidad\4 - Simulación\Python_HPV\results\tr4_E2_F2_trajectory_comparison`

Figuras: `G:\Mi unidad\4 - Simulación\Python_HPV\results\tr4_E2_F2_trajectory_comparison\figures`

| PNG generado | Contenido |
| --- | --- |
| HPV_f_E2_F2_SICAM.png | HPV femenino: SICAM, E2 y F2 en un mismo eje, sin interpolación. |
| LSIL_E2_F2_SICAM.png | LSIL: SICAM, E2 y F2 en un mismo eje, sin interpolación. |
| HSIL_E2_F2_SICAM.png | HSIL: SICAM, E2 y F2 en un mismo eje, sin interpolación. |
| CC_E2_F2_SICAM.png | CC: SICAM, E2 y F2 en un mismo eje, sin interpolación. |
| four_indicators_E2_F2_SICAM.png | Comparación conjunta de los cuatro indicadores en valores absolutos. |
| normalized_shape_E2_F2_SICAM.png | Forma normalizada: base propia 2016 para HPV/LSIL/HSIL y 2017 para CC. |

Se generaron las seis figuras; ninguna categoría solicitada quedó omitida. En Visual Studio Code: **Ctrl+P**, pegar la ruta completa de un PNG y Enter. Abrir este Markdown y usar **Ctrl+Shift+V** para visualizarlo con todas las figuras incrustadas.

### HPV femenino: SICAM, E2 y F2 en un mismo eje, sin interpolación.

![HPV femenino: SICAM, E2 y F2 en un mismo eje, sin interpolación.](../results/tr4_E2_F2_trajectory_comparison/figures/HPV_f_E2_F2_SICAM.png)

### LSIL: SICAM, E2 y F2 en un mismo eje, sin interpolación.

![LSIL: SICAM, E2 y F2 en un mismo eje, sin interpolación.](../results/tr4_E2_F2_trajectory_comparison/figures/LSIL_E2_F2_SICAM.png)

### HSIL: SICAM, E2 y F2 en un mismo eje, sin interpolación.

![HSIL: SICAM, E2 y F2 en un mismo eje, sin interpolación.](../results/tr4_E2_F2_trajectory_comparison/figures/HSIL_E2_F2_SICAM.png)

### CC: SICAM, E2 y F2 en un mismo eje, sin interpolación.

![CC: SICAM, E2 y F2 en un mismo eje, sin interpolación.](../results/tr4_E2_F2_trajectory_comparison/figures/CC_E2_F2_SICAM.png)

### Comparación conjunta de los cuatro indicadores en valores absolutos.

![Comparación conjunta de los cuatro indicadores en valores absolutos.](../results/tr4_E2_F2_trajectory_comparison/figures/four_indicators_E2_F2_SICAM.png)

### Forma normalizada: base propia 2016 para HPV/LSIL/HSIL y 2017 para CC.

![Forma normalizada: base propia 2016 para HPV/LSIL/HSIL y 2017 para CC.](../results/tr4_E2_F2_trajectory_comparison/figures/normalized_shape_E2_F2_SICAM.png)

## Detención

El trabajo termina con este diagnóstico sobre archivos congelados. No se recalibraron E2/F2, no se modificaron Tr4, SICAM, pesos, MATLAB, Tr6/Tr8 ni experimentos previos; no se ejecutaron simulaciones ni se crearon experimentos adicionales.
