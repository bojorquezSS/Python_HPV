# Tr4 — Diagnóstico E2–F2 frente a SICAM: informe completado

## Estado recuperado y trabajo completado

Al retomar el diagnóstico se revisaron íntegramente `examples/tr4_E2_F2_trajectory_comparison.py` y `examples/audit_tr4_E2_F2_trajectory_comparison.py`. El primero ya implementaba la lectura de fuentes congeladas, la reproducción de J_bal, los errores de nivel, los cambios interanuales, las tres ventanas de caída/recuperación, la normalización, las seis figuras y el informe. Entre las salidas de ambos scripts estaban presentes: **14 CSV, seis PNG y el informe original**.

El segundo implementaba una auditoría aritmética independiente y tres tablas adicionales: comparación por año, recuento de años más próximos a SICAM y descomposición de la reducción de J_bal. Esas tres tablas ya estaban guardadas, pero **faltaba `artifact_checks.json`**, evidencia de finalización de la auditoría. Tampoco estaban integradas en el informe. No faltaban PNG de los seis previstos: se comprobaron y conservaron, sin regenerarlos.

Se ejecutó la auditoría pendiente, se contrastaron todas las celdas de las **13 tablas de resultados** contra los cálculos sobre las predicciones archivadas, y se integraron las tres tablas complementarias y las conclusiones en este informe. Estas 13 tablas incluyen las comparaciones de criterios y eventos. El CSV restante es el inventario de figuras, validado por la auditoría y por sus archivos.

El informe anterior, los dos scripts previos, todos sus CSV/PNG y los experimentos E2/F2 permanecen intactos. Esta versión conserva íntegro el cuerpo del informe anterior y añade el cierre. No se ejecutaron simulaciones ni optimizaciones ni se cambiaron ecuaciones, parámetros, condiciones iniciales, pesos o candidatos.

## Conclusiones de la comparación

**F2 reduce J_bal de 0.466679025 a 0.153088352: 67.196 %. E2 conserva el menor error de nivel para HPV femenino.** F2 tiene menor RMSE, MAE y MAPE para LSIL, HSIL y CC. Los signos de los cambios anuales concordantes pasan de 14/27 en E2 a 19/27 en F2. Esto describe los mismos datos utilizados en los ajustes originales, sin validación independiente ni selección nueva de modelos.

La forma temporal depende del criterio. E2 tiene menor error de crecimiento en puntos porcentuales para HPV, LSIL y HSIL; F2 para CC. El RMSE de las series divididas por su propia base favorece E2 en HPV y LSIL, y F2 en HSIL y CC. En LSIL la ventaja de E2 en crecimiento es pequeña (66.378 frente a 66.583 pp); no demuestra una diferencia estadísticamente significativa. Dividir por bases diferentes oculta el error de nivel inicial y no cambia los resultados en casos absolutos.

F2 aproxima mejor la caída 2019→2020 de los cuatro indicadores por error de cambio en casos, aunque los dos modelos subestiman el tamaño de las cuatro caídas. Ambos predicen descensos de los cuatro indicadores entre 2020 y 2021 cuando SICAM registra aumentos: ninguno reproduce el sentido de esa recuperación.

En 2021→2022, F2 acierta los cuatro sentidos de recuperación; E2 sólo HPV. Sin embargo, F2 exagera los cuatro aumentos. En LSIL predice +20,037.748 casos frente a +6,096 observados: su error de cambio (13,941.748) supera el de E2 (9,822.956), aunque E2 se equivoca de dirección. En HSIL y CC F2 sí reduce ese error de cambio.

En 2022→2023 ambos modelos aciertan el aumento de HPV, pero predicen descensos de LSIL, HSIL y CC frente a aumentos observados. E2 tiene menor error de cambio en casos en los cuatro indicadores durante ese último intervalo; F2 sigue más próximo al **nivel final** de LSIL, HSIL y CC. Esta distinción explica por qué una curva puede mejorar el objetivo de ajuste y conservar discrepancias visibles en su evolución anual. No se infiere un mecanismo epidemiológico a partir de estos residuos.

## Comparación de cercanía por año

| Indicador | Años observados | E2 más próximo | F2 más próximo | Empates |
| --- | --- | --- | --- | --- |
| HPV_f | 8 | 4 | 4 | 0 |
| LSIL | 8 | 3 | 5 | 0 |
| HSIL | 8 | 2 | 6 | 0 |
| CC | 7 | 2 | 5 | 0 |

F2 queda más próximo en 20 de los 31 datos observados y E2 en 11. En HPV hay cuatro años a favor de cada uno, pero E2 tiene menor RMSE y MAE: contar años no mide el tamaño de los errores. No se agrega este recuento al objetivo original.

| Año | Indicador | SICAM | E2 | F2 | Error absoluto E2 | Error absoluto F2 | Más próximo |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 2016 | HPV_f | 27,319.000 | 27,975.635 | 28,519.904 | 656.635 | 1,200.904 | E2 |
| 2017 | HPV_f | 22,360.000 | 23,817.984 | 23,668.458 | 1,457.984 | 1,308.458 | F2 |
| 2018 | HPV_f | 18,316.000 | 14,883.666 | 14,065.942 | 3,432.334 | 4,250.058 | E2 |
| 2019 | HPV_f | 22,393.000 | 22,185.063 | 22,293.314 | 207.937 | 99.686 | F2 |
| 2020 | HPV_f | 6,686.000 | 8,832.779 | 8,180.877 | 2,146.779 | 1,494.877 | F2 |
| 2021 | HPV_f | 10,349.000 | 7,601.604 | 6,469.893 | 2,747.396 | 3,879.107 | E2 |
| 2022 | HPV_f | 14,118.000 | 14,745.483 | 14,724.142 | 627.483 | 606.142 | F2 |
| 2023 | HPV_f | 15,900.000 | 15,526.502 | 15,373.320 | 373.498 | 526.680 | E2 |
| 2016 | LSIL | 10,798.000 | 19,087.068 | 20,068.962 | 8,289.068 | 9,270.962 | E2 |
| 2017 | LSIL | 35,321.000 | 22,367.107 | 23,571.002 | 12,953.893 | 11,749.998 | F2 |
| 2018 | LSIL | 32,592.000 | 23,581.796 | 22,171.077 | 9,010.204 | 10,420.923 | E2 |
| 2019 | LSIL | 34,019.000 | 41,480.270 | 31,933.445 | 7,461.270 | 2,085.555 | F2 |
| 2020 | LSIL | 15,929.000 | 38,721.278 | 24,743.182 | 22,792.278 | 8,814.182 | F2 |
| 2021 | LSIL | 26,044.000 | 34,991.187 | 20,023.120 | 8,947.187 | 6,020.880 | F2 |
| 2022 | LSIL | 32,140.000 | 31,264.230 | 40,060.868 | 875.770 | 7,920.868 | E2 |
| 2023 | LSIL | 33,705.000 | 27,681.562 | 31,963.449 | 6,023.438 | 1,741.551 | F2 |
| 2016 | HSIL | 4,317.000 | 3,717.408 | 5,236.466 | 599.592 | 919.466 | E2 |
| 2017 | HSIL | 4,052.000 | 3,871.529 | 4,155.651 | 180.471 | 103.651 | F2 |
| 2018 | HSIL | 3,865.000 | 3,743.797 | 3,306.753 | 121.203 | 558.247 | E2 |
| 2019 | HSIL | 4,609.000 | 6,229.267 | 4,409.153 | 1,620.267 | 199.847 | F2 |
| 2020 | HSIL | 2,231.000 | 5,623.267 | 3,306.434 | 3,392.267 | 1,075.434 | F2 |
| 2021 | HSIL | 3,745.000 | 4,954.298 | 2,643.421 | 1,209.298 | 1,101.579 | F2 |
| 2022 | HSIL | 5,015.000 | 4,292.792 | 5,434.616 | 722.208 | 419.616 | F2 |
| 2023 | HSIL | 5,325.000 | 3,674.860 | 4,483.488 | 1,650.140 | 841.512 | F2 |
| 2016 | CC | Sin observación | 4,919.376 | 4,240.864 | No calculable | No calculable | Sin observación |
| 2017 | CC | 2,544.000 | 3,905.470 | 3,371.370 | 1,361.470 | 827.370 | F2 |
| 2018 | CC | 3,043.000 | 3,099.290 | 2,678.054 | 56.290 | 364.946 | E2 |
| 2019 | CC | 3,203.000 | 4,406.044 | 3,543.264 | 1,203.044 | 340.264 | F2 |
| 2020 | CC | 2,246.000 | 3,489.789 | 2,625.210 | 1,243.789 | 379.210 | F2 |
| 2021 | CC | 2,950.000 | 2,760.462 | 2,076.385 | 189.538 | 873.615 | E2 |
| 2022 | CC | 3,979.000 | 2,184.419 | 4,160.212 | 1,794.581 | 181.212 | F2 |
| 2023 | CC | 4,133.000 | 1,729.967 | 3,305.485 | 2,403.033 | 827.515 | F2 |

CC 2016 conserva ambas predicciones, sin imputar observación ni error. Los cambios de CC comienzan en 2017→2018 y su normalización utiliza 2017.

## De dónde procede la reducción del objetivo original

| Indicador | J_bal E2 | J_bal F2 | Reducción E2−F2 | % de reducción neta |
| --- | --- | --- | --- | --- |
| HPV_f | 0.008393 | 0.012205 | -0.003812 | -1.216 |
| LSIL | 0.105399 | 0.081334 | 0.024065 | 7.674 |
| HSIL | 0.090296 | 0.024854 | 0.065443 | 20.869 |
| CC | 0.262590 | 0.034695 | 0.227895 | 72.673 |

La reducción neta es 0.313590673. CC explica el 72.673 % y HSIL el 20.869 % de esa reducción; LSIL aporta 7.674 %, mientras el empeoramiento de HPV resta 1.216 %. Son diferencias algebraicas entre los aportes del **J_bal original**, con las mismas escalas y pesos. El porcentaje negativo de HPV es necesario para que los aportes netos sumen 100 %; no se convierte en una mejora ni se toma su valor absoluto.

## Auditoría, preservación y reproducción

La auditoría independiente terminó con `passed=true`: 3075 archivos históricos conservan sus SHA-256; hay 31 observaciones por modelo, 54 filas de cambios interanuales, 62 filas normalizadas, seis PNG válidos y 12 paneles registrados. El cierre verifica además las tablas de eventos, las métricas normalizadas, las comparaciones por criterio, las tres tablas complementarias y las contribuciones originales de J_bal, además de conservar hashes de todos los entregables previos.

La comprobación adicional reutiliza exclusivamente las funciones aritméticas `prepare_data()` y `calculate()` del generador original; no se presenta como un segundo cálculo independiente. La independencia aritmética corresponde al script `audit_tr4_E2_F2_trajectory_comparison.py`. Los hashes y los controles de coordenadas documentan la procedencia; la inspección visual confirma títulos, etiquetas, leyendas y tratamiento de CC 2016.

Evidencia original: `G:\Mi unidad\4 - Simulación\Python_HPV\results\tr4_E2_F2_trajectory_comparison\artifact_checks.json`.

Evidencia de cierre: `G:\Mi unidad\4 - Simulación\Python_HPV\results\tr4_E2_F2_trajectory_comparison\completion\completion_checks.json`.

Inventario con rutas, filas y hashes: `G:\Mi unidad\4 - Simulación\Python_HPV\results\tr4_E2_F2_trajectory_comparison\completion\delivery_inventory.csv`.

Informe final: `G:\Mi unidad\4 - Simulación\Python_HPV\docs\tr4_E2_F2_trajectory_comparison_completed.md`.

Informe anterior conservado: `G:\Mi unidad\4 - Simulación\Python_HPV\docs\tr4_E2_F2_trajectory_comparison.md`.

El generador original utiliza creación exclusiva y no debe ejecutarse sobre sus destinos existentes. El auditor original también crea `artifact_checks.json` una sola vez. Para volver a verificar este cierre sin sobrescribir archivos, desde la raíz del proyecto:

```powershell
& '.\.venv\Scripts\python.exe' -B 'examples/complete_tr4_E2_F2_trajectory_comparison.py' --verify-only
```

## Inventario exacto de tablas y figuras conservadas

| Archivo | Tipo | Filas de datos | Ruta completa de Windows |
| --- | --- | --- | --- |
| annual_level_errors.csv | CSV conservado | 64 | `G:\Mi unidad\4 - Simulación\Python_HPV\results\tr4_E2_F2_trajectory_comparison\annual_level_errors.csv` |
| descriptive_criterion_comparison.csv | CSV conservado | 28 | `G:\Mi unidad\4 - Simulación\Python_HPV\results\tr4_E2_F2_trajectory_comparison\descriptive_criterion_comparison.csv` |
| event_comparison.csv | CSV conservado | 24 | `G:\Mi unidad\4 - Simulación\Python_HPV\results\tr4_E2_F2_trajectory_comparison\event_comparison.csv` |
| event_criterion_comparison.csv | CSV conservado | 12 | `G:\Mi unidad\4 - Simulación\Python_HPV\results\tr4_E2_F2_trajectory_comparison\event_criterion_comparison.csv` |
| figure_inventory.csv | CSV conservado | 6 | `G:\Mi unidad\4 - Simulación\Python_HPV\results\tr4_E2_F2_trajectory_comparison\figure_inventory.csv` |
| interannual_changes_comparison.csv | CSV conservado | 27 | `G:\Mi unidad\4 - Simulación\Python_HPV\results\tr4_E2_F2_trajectory_comparison\interannual_changes_comparison.csv` |
| interannual_changes_long.csv | CSV conservado | 54 | `G:\Mi unidad\4 - Simulación\Python_HPV\results\tr4_E2_F2_trajectory_comparison\interannual_changes_long.csv` |
| level_metrics.csv | CSV conservado | 8 | `G:\Mi unidad\4 - Simulación\Python_HPV\results\tr4_E2_F2_trajectory_comparison\level_metrics.csv` |
| normalized_series.csv | CSV conservado | 62 | `G:\Mi unidad\4 - Simulación\Python_HPV\results\tr4_E2_F2_trajectory_comparison\normalized_series.csv` |
| normalized_shape_metrics.csv | CSV conservado | 8 | `G:\Mi unidad\4 - Simulación\Python_HPV\results\tr4_E2_F2_trajectory_comparison\normalized_shape_metrics.csv` |
| objective_difference_decomposition.csv | CSV conservado | 4 | `G:\Mi unidad\4 - Simulación\Python_HPV\results\tr4_E2_F2_trajectory_comparison\objective_difference_decomposition.csv` |
| pointwise_level_comparison.csv | CSV conservado | 32 | `G:\Mi unidad\4 - Simulación\Python_HPV\results\tr4_E2_F2_trajectory_comparison\pointwise_level_comparison.csv` |
| pointwise_level_summary.csv | CSV conservado | 4 | `G:\Mi unidad\4 - Simulación\Python_HPV\results\tr4_E2_F2_trajectory_comparison\pointwise_level_summary.csv` |
| shape_metrics.csv | CSV conservado | 8 | `G:\Mi unidad\4 - Simulación\Python_HPV\results\tr4_E2_F2_trajectory_comparison\shape_metrics.csv` |
| HPV_f_E2_F2_SICAM.png | PNG conservado | No aplica | `G:\Mi unidad\4 - Simulación\Python_HPV\results\tr4_E2_F2_trajectory_comparison\figures\HPV_f_E2_F2_SICAM.png` |
| LSIL_E2_F2_SICAM.png | PNG conservado | No aplica | `G:\Mi unidad\4 - Simulación\Python_HPV\results\tr4_E2_F2_trajectory_comparison\figures\LSIL_E2_F2_SICAM.png` |
| HSIL_E2_F2_SICAM.png | PNG conservado | No aplica | `G:\Mi unidad\4 - Simulación\Python_HPV\results\tr4_E2_F2_trajectory_comparison\figures\HSIL_E2_F2_SICAM.png` |
| CC_E2_F2_SICAM.png | PNG conservado | No aplica | `G:\Mi unidad\4 - Simulación\Python_HPV\results\tr4_E2_F2_trajectory_comparison\figures\CC_E2_F2_SICAM.png` |
| four_indicators_E2_F2_SICAM.png | PNG conservado | No aplica | `G:\Mi unidad\4 - Simulación\Python_HPV\results\tr4_E2_F2_trajectory_comparison\figures\four_indicators_E2_F2_SICAM.png` |
| normalized_shape_E2_F2_SICAM.png | PNG conservado | No aplica | `G:\Mi unidad\4 - Simulación\Python_HPV\results\tr4_E2_F2_trajectory_comparison\figures\normalized_shape_E2_F2_SICAM.png` |

## Cuerpo íntegro del informe previo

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
