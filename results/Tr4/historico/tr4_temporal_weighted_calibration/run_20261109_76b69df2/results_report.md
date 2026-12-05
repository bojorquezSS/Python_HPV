# Tr4 — Calibración descriptiva A/B con ponderación temporal

Fecha: 9 de noviembre de 2026. [Ejecución nueva](../results/tr4_temporal_weighted_calibration/run_20261109_76b69df2/). **Todos los años 2016–2023 forman parte de ambas calibraciones. No existe validación independiente ni un conjunto reservado en este experimento.** Se ejecutó exclusivamente M1, con nueve parámetros y cambio compartido en 2019; las ocho ecuaciones, SICAM, vacunación, demografía y resultados históricos se conservaron.

## Dictamen científico del experimento

**La ponderación temporal mejora el ajuste descriptivo posterior de LSIL, HSIL y CC, pero no de HPV, y no resuelve los problemas de plausibilidad.** Los seis inicios de cada brazo alcanzaron criterios del solver dentro de los límites; se seleccionaron candidatos por J_bal y se conservaron como soluciones numéricas, **sin aceptarlos como estimaciones epidemiológicas definitivas**.

B reduce la pérdida bajo pesos temporales comunes en **14.11%** respecto a A, mientras aumenta la pérdida uniforme común en **10.18%**. Ambos candidatos reproducen el signo de aumento de los cuatro indicadores entre 2022 y 2023, pero conservan la misma concordancia global de **21/27** cambios. En B empeoran los errores pandémicos de los cuatro indicadores. La ganancia principal es de nivel de lesiones/CC posteriores, con compensaciones explícitas.

| Indicador, 2022–2023 | MAPE A | MAPE B | RMSE A, casos | RMSE B, casos |
| --- | --- | --- | --- | --- |
| HPV_f | 7.30% | 14.65% | 1198.7 | 2217.3 |
| LSIL | 12.22% | 5.67% | 4040.8 | 1876.6 |
| HSIL | 14.46% | 5.17% | 757.7 | 281.6 |
| CC | 16.98% | 7.61% | 691.5 | 310.8 |

Estos años participaron en ambos ajustes; la tabla **no mide validación independiente**. No se comparan directamente J_A propio y J_B propio, ni los J antiguos de seis años.

## Diseño y selección

A utiliza pesos uniformes y B los pesos científicos 1.0 (2016–2019), 0.3 (2020–2021), 1.5 (2022–2023). Ambas búsquedas emplean las mismas 31 celdas, medias completas como escalas, condicionantes, seis semillas físicas, calendarios y tolerancias. CC 2016 no se reconstruye ni se incorpora como observación; no se utiliza incidencia masculina sintética. Im0=.05 sigue condicionado.

El objetivo principal es **J_bal=sum_j sum_y[w_y·((pred-obs)/s_j)^2]/sum_y w_y**, con residuos multiplicados por raíz cuadrada de w_y/W_j. J_raw utiliza n_j en lugar de W_j y es exclusivamente descriptivo. La selección nunca utilizó J_raw. Con A, J_bal=J_raw. Los pesos son prioridades exploratorias, sin interpretación como varianzas o detección medida.

Se preservaron los cierres demográficos de 2021 y 2023 y la vacunación quinquenio_15_19. Las dos vistas técnicas de entradas se concatenan sin reiniciar estados y sin reservar observaciones: cada evaluación física comprende los ocho años. CI solo en 2016; PL/PH/PrC constantes y estimables; beta_f2=a2·beta_f1 y beta_m2=a2·beta_m1 desde 2019 hasta cierre de 2023.

La regla predeclarada exige admisibilidad y precisión, prefiere convergencia conjunta y después menor J_bal; si nadie converge, el mejor candidato solo es provisional. **Una selección numérica no equivale a aceptación epidemiológica.** No se inventaron límites o penalizaciones después de observar resultados. `common_configuration.json`, `design_freeze_manifest.json` y los manifiestos por brazo guardan contrato, selección y huellas.

| Brazo | Candidato | Convergió conjunto | J_bal propio | J_raw descriptivo | J uniforme común | a2 |
| --- | --- | --- | --- | --- | --- | --- |
| A_uniform | M0_embedded | True | 0.1997263 | 0.1997263 | 0.1997263 | 1.021534 |
| B_temporal | bibliographic_CI_numeric_rates | True | 0.1350525 | 0.1281874 | 0.2200524 | 1.03488 |

## Comparación con funciones comunes

| Candidato | Pesos de evaluación | J_bal | J_raw descriptivo |
| --- | --- | --- | --- |
| A_uniform | A_uniform | 0.1997263 | 0.1997263 |
| A_uniform | B_temporal | 0.1572406 | 0.1491808 |
| B_temporal | A_uniform | 0.2200524 | 0.2200524 |
| B_temporal | B_temporal | 0.1350525 | 0.1281874 |

Los J propios de A y B corresponden a funciones diferentes y no se comparan directamente como prueba de superioridad. Esta matriz y las métricas comunes permiten examinar el compromiso. Los J históricos de M0/M1 se calcularon con 23 observaciones y otras escalas; no se comparan directamente con los nuevos. Las ocho observaciones antes reservadas ahora participan explícitamente en ambos ajustes descriptivos.

## Ajuste global y por periodo

| Brazo | Indicador | RMSE casos | MAE casos | NRMSE | NMAE | MAPE (%) |
| --- | --- | --- | --- | --- | --- | --- |
| A_uniform | HPV_f | 4380.051 | 3372.586 | 0.2549487 | 0.1963074 | 26.40671 |
| A_uniform | LSIL | 6146.466 | 5158.253 | 0.2229525 | 0.1871068 | 27.77943 |
| A_uniform | HSIL | 958.2775 | 772.1315 | 0.2311958 | 0.1862858 | 23.19634 |
| A_uniform | CC | 560.8927 | 425.6178 | 0.1776744 | 0.1348233 | 14.18776 |
| B_temporal | HPV_f | 4569.294 | 3767.52 | 0.265964 | 0.2192952 | 30.19602 |
| B_temporal | LSIL | 6228.237 | 4725.673 | 0.2259186 | 0.1714157 | 27.88005 |
| B_temporal | HSIL | 1031.292 | 712.6564 | 0.2488114 | 0.1719368 | 23.55679 |
| B_temporal | CC | 602.0351 | 428.329 | 0.1907071 | 0.1356821 | 15.71135 |

| Brazo | Periodo | Indicador | n | RMSE casos | NRMSE | MAPE (%) |
| --- | --- | --- | --- | --- | --- | --- |
| A_uniform | 2016-2019 | HPV_f | 4 | 4914.213 | 0.2860406 | 16.45596 |
| A_uniform | 2016-2019 | LSIL | 4 | 6333.389 | 0.2297328 | 32.05861 |
| A_uniform | 2016-2019 | HSIL | 4 | 610.1211 | 0.1471989 | 11.88618 |
| A_uniform | 2016-2019 | CC | 3 | 78.87988 | 0.02498684 | 2.120503 |
| A_uniform | 2020-2021 | HPV_f | 2 | 5196.501 | 0.3024717 | 65.41891 |
| A_uniform | 2020-2021 | LSIL | 2 | 7386.773 | 0.2679425 | 34.77863 |
| A_uniform | 2020-2021 | HSIL | 2 | 1534.443 | 0.3702024 | 54.55529 |
| A_uniform | 2020-2021 | CC | 2 | 783.3132 | 0.2481307 | 29.49441 |
| A_uniform | 2022-2023 | HPV_f | 2 | 1198.661 | 0.0697702 | 7.29601 |
| A_uniform | 2022-2023 | LSIL | 2 | 4040.811 | 0.1465735 | 12.22186 |
| A_uniform | 2022-2023 | HSIL | 2 | 757.7427 | 0.1828144 | 14.45772 |
| A_uniform | 2022-2023 | CC | 2 | 691.5124 | 0.2190509 | 16.98201 |
| B_temporal | 2016-2019 | HPV_f | 4 | 4650.191 | 0.2706727 | 15.70132 |
| B_temporal | 2016-2019 | LSIL | 4 | 6266.017 | 0.227289 | 31.75916 |
| B_temporal | 2016-2019 | HSIL | 4 | 575.3149 | 0.1388015 | 10.38872 |
| B_temporal | 2016-2019 | CC | 3 | 142.2527 | 0.04506148 | 3.820668 |
| B_temporal | 2020-2021 | HPV_f | 2 | 5945.482 | 0.3460674 | 74.73477 |
| B_temporal | 2020-2021 | LSIL | 2 | 8550.801 | 0.3101656 | 42.33208 |
| B_temporal | 2020-2021 | HSIL | 2 | 1874.293 | 0.4521952 | 68.28071 |
| B_temporal | 2020-2021 | CC | 2 | 1068.452 | 0.3384545 | 41.65132 |
| B_temporal | 2022-2023 | HPV_f | 2 | 2217.316 | 0.1290628 | 14.64666 |
| B_temporal | 2022-2023 | LSIL | 2 | 1876.596 | 0.06807029 | 5.669779 |
| B_temporal | 2022-2023 | HSIL | 2 | 281.6151 | 0.06794298 | 5.169004 |
| B_temporal | 2022-2023 | CC | 2 | 310.834 | 0.09846313 | 7.607393 |

`metrics_by_indicator_period.csv` incluye además errores ponderados bajo los pesos propios y bajo pesos temporales comunes, con sus normalizaciones. Los errores relativos anuales y sus signos están en `annual_comparison.csv`; las contribuciones por periodo suman el J de cada brazo. 2020–2021 permanece visible en tablas, curvas y métricas no ponderadas.

![Incidencias anuales](../results/tr4_temporal_weighted_calibration/run_20261109_76b69df2/figures/annual_incidence_A_B_SICAM.png)

## Cambios de dirección y magnitud

| Brazo | Indicador | Pares concordantes | Pares disponibles | Indeterminados numéricos |
| --- | --- | --- | --- | --- |
| A_uniform | HPV_f | 6 | 7 | 0 |
| A_uniform | LSIL | 6 | 7 | 0 |
| A_uniform | HSIL | 4 | 7 | 0 |
| A_uniform | CC | 5 | 6 | 0 |
| B_temporal | HPV_f | 6 | 7 | 0 |
| B_temporal | LSIL | 6 | 7 | 0 |
| B_temporal | HSIL | 4 | 7 | 0 |
| B_temporal | CC | 5 | 6 | 0 |

| Brazo | Indicador | Cambio SICAM 2022→2023 (%) | Cambio simulado (%) | Dirección simulada |
| --- | --- | --- | --- | --- |
| A_uniform | HPV_f | 12.62218 | 4.156057 | increase |
| A_uniform | LSIL | 4.869322 | 3.320267 | increase |
| A_uniform | HSIL | 6.181456 | 2.155805 | increase |
| A_uniform | CC | 3.870319 | 1.480343 | increase |
| B_temporal | HPV_f | 12.62218 | 4.70917 | increase |
| B_temporal | LSIL | 4.869322 | 4.068093 | increase |
| B_temporal | HSIL | 6.181456 | 3.029752 | increase |
| B_temporal | CC | 3.870319 | 2.373806 | increase |

Se evaluaron 27 pares por candidato: siete por HPV/LSIL/HSIL y seis por CC. `interannual_changes.csv` informa cambios en casos, errores de cambio normalizados, crecimientos y errores en puntos porcentuales. Los pares 2019→2020 y 2021→2022 tienen etiqueta de frontera de ponderación; 2018→2019 se identifica por el cambio de beta. Los cambios son diagnósticos de forma y no residuos adicionales. La resolución numérica del signo proviene del doble de la discrepancia máxima medida entre tolerancias del candidato, no de un umbral clínico.

![Cambios interanuales](../results/tr4_temporal_weighted_calibration/run_20261109_76b69df2/figures/interannual_changes_A_B_SICAM.png)

## Parámetros, CI y plausibilidad

| Parámetro | A uniforme | B temporal |
| --- | --- | --- |
| If0 | 1.478575e-17 | 1.21319e-21 |
| L0 | 0.002387306 | 0.002332213 |
| H0 | 0.0001075546 | 5.186326e-05 |
| beta_f1 | 0.0108714 | 0.01048295 |
| beta_m1 | 161.0471 | 175.855 |
| a2 | 1.021534 | 1.03488 |
| PL | 2.242335 | 2.449667 |
| PH | 0.06218189 | 0.06607707 |
| PrC | 0.8017598 | 0.8432773 |

| Brazo | beta_f2 | beta_m2 | Im máximo | Vf máximo | lambda_f máxima | lambda_m máxima |
| --- | --- | --- | --- | --- | --- | --- |
| A_uniform | 0.0111055 | 164.5151 | 0.3028367 | 0.9076738 | 0.003363152 | 0.6062072 |
| B_temporal | 0.0108486 | 181.9889 | 0.3332255 | 0.9076789 | 0.003615029 | 0.6999411 |

| Brazo | Estado | Tiempo hasta primera salida (años) | Primera progresión en 1 año (%) |
| --- | --- | --- | --- |
| A_uniform | If | 0.3349217 | 71.30803 |
| A_uniform | L | 2.465361 | 5.111611 |
| A_uniform | H | 0.9567564 | 49.73634 |
| B_temporal | If | 0.3131748 | 73.56858 |
| B_temporal | L | 2.441911 | 5.421958 |
| B_temporal | H | 0.920204 | 51.42291 |

Las probabilidades usan riesgos competitivos iniciales: PL+gamma_f+df, r_I+PH+df, r_L+PrC+df. No son tiempos totales hasta cáncer ni riesgos vitales. Las CI bibliográficas preliminares (.024, .0062832, .0007176) no se fijaron ni entraron como observaciones. Se guardan los balances y los estados condicionados. Los indicadores de frontera de `scientific_diagnostics.json` usan 1e-8 exclusivamente como señal numérica, sin considerarlo una cota clínica.

Se deben evaluar las CI, la rapidez de progresión, la asimetría entre betas, las fuerzas de infección y el reservorio masculino conjuntamente. Una beta poblacional no es una probabilidad por pareja; no se fija beta_m a HITCH para fabricar unicidad. Un valor de a2 no demuestra un cambio real de transmisión: puede compensar vacunación, CI o discrepancias del operador de observación. Vf elevado sigue siendo una consecuencia del esquema agregado conservado, sin confirmación de equivalencia con cobertura real. [Evaluación científica y contexto bibliográfico previos](tr4_time_varying_beta_results.md).

Se conserva el supuesto investigador de casos nuevos HPV16; siguen pendientes la definición operativa y la tipificación originales. Los flujos biológicos pueden diferir de primeras detecciones o diagnósticos, y los retornos entre estados permiten nuevos eventos. Reducir el peso de 2020–2021 no identifica ni corrige documentalmente ese problema. No se añadieron factores de detección o pérdida de inmunidad.

## Identificabilidad y compensaciones

| Candidato | Pesos del Jacobiano | Rango numérico | Condición escalada | Coseno beta_f/beta_m | Coseno beta_f/a2 | Coseno beta_m/a2 |
| --- | --- | --- | --- | --- | --- | --- |
| A_uniform | A_uniform | 9 | 930.8127 | 0.9997577 | 0.7706691 | 0.7610035 |
| A_uniform | B_temporal | 9 | 941.4969 | 0.999759 | 0.789433 | 0.7800264 |
| B_temporal | A_uniform | 9 | 1145.522 | 0.9996333 | 0.7835128 | 0.7686701 |
| B_temporal | B_temporal | 9 | 1162.907 | 0.9996258 | 0.8033564 | 0.7888522 |

Se calculó un Jacobiano físico local por candidato con nueve perturbaciones y una trayectoria central, dentro del presupuesto adicional. Las mismas predicciones perturbadas permiten evaluar filas con pesos uniformes y temporales, sin nuevas optimizaciones. Pasos 0.001·max(|theta|,escala física), diferencias unilaterales y escalas explícitas en `identifiability.json`. Es una comprobación focalizada, sin MCMC, perfiles, reajuste de Im0 ni sensibilidad amplia.

La condición y cosenos dependen de punto, escala, pesos y aproximación. Rango completo o convergencia no demuestran identificación práctica/estructural ni precisión de a2. Se conserva el condicionamiento a Im0, recuperación/regresión y entradas externas; no se estimaron intervalos ni errores estándar a partir de la pérdida. Todos los finales permiten examinar si hay parámetros distintos con trayectorias parecidas sin declarar unicidad por repetición entre semillas.

## Convergencia, presupuesto y precisión

| Brazo | Integraciones búsqueda /6000 | Segundos /1200 | Integraciones comprobación /120 | Segundos /60 | Inicios conjuntos convergidos /6 |
| --- | --- | --- | --- | --- | --- |
| A_uniform | 1694 | 67.20043 | 16 | 1.439426 | 6 |
| B_temporal | 1789 | 77.61322 | 16 | 0.9948425 | 6 |

| Brazo | Inicio | Convergió conjunto | J_bal | Integraciones | Estado solver |
| --- | --- | --- | --- | --- | --- |
| A_uniform | M0_embedded | True | 0.1997263 | 242 | 2 |
| A_uniform | historical_M1_provisional | True | 0.1997263 | 221 | 2 |
| A_uniform | bibliographic_CI_numeric_rates | True | 0.1997263 | 407 | 2 |
| A_uniform | independent_1 | True | 0.1997263 | 302 | 2 |
| A_uniform | independent_2 | True | 0.1997263 | 288 | 2 |
| A_uniform | independent_3 | True | 0.1997263 | 234 | 2 |
| B_temporal | M0_embedded | True | 0.1350525 | 275 | 2 |
| B_temporal | historical_M1_provisional | True | 0.1350525 | 246 | 2 |
| B_temporal | bibliographic_CI_numeric_rates | True | 0.1350525 | 399 | 2 |
| B_temporal | independent_1 | True | 0.1350525 | 309 | 2 |
| B_temporal | independent_2 | True | 0.1350525 | 275 | 2 |
| B_temporal | independent_3 | True | 0.1350525 | 285 | 2 |

Los bloques CI/tasas/conjunto tienen máximos 10/15/80 evaluaciones, 1000 integraciones por inicio y los mismos límites globales para A/B. nfev no incluye todas las integraciones de diferencias finitas; se informa el contador real. Estado cero o interrupción por tiempo/integraciones no se etiqueta como convergencia. Los registros `start_*.json` contienen mensajes, optimalidad y fronteras. Un criterio ftol/xtol del solver se distingue de una garantía de óptimo global.

La búsqueda usó LSODA 1e-9/1e-12. Todos los candidatos finales se reevaluaron hasta donde permitió el presupuesto a 1e-11/1e-14 con cuadratura independiente; se exigió cambio de casos/escala ≤1e-5 y discrepancia normalizada de integral ≤1e-8. Los registros de precisión y motivos de exclusión están guardados por brazo. Los parámetros seleccionados se congelaron antes de preparar la comparación, sin ajustes posteriores.

## Acumulados anuales y estados

Los 101 puntos por año proceden directamente de los cuatro acumuladores de los flujos originales, multiplicados por Pob_F del año. Cada acumulador reinicia en cero; los ocho estados continúan. Los 32 finales por brazo se verifican frente a su CSV anual; CC 2016 se simula sin observación.

![HPV femenino](../results/tr4_temporal_weighted_calibration/run_20261109_76b69df2/figures/HPV_f_annual_accumulation_A_B.png)
![LSIL](../results/tr4_temporal_weighted_calibration/run_20261109_76b69df2/figures/LSIL_annual_accumulation_A_B.png)
![HSIL](../results/tr4_temporal_weighted_calibration/run_20261109_76b69df2/figures/HSIL_annual_accumulation_A_B.png)
![CC](../results/tr4_temporal_weighted_calibration/run_20261109_76b69df2/figures/CC_annual_accumulation_A_B.png)

Las líneas horizontales SICAM son exclusivamente totales anuales observados. No se inventó una trayectoria mensual SICAM ni se utilizaron observaciones para modificar los acumuladores. Todas las anualidades son parte del ajuste; las bandas indican pesos, no validación.

![Ocho estados](../results/tr4_temporal_weighted_calibration/run_20261109_76b69df2/figures/eight_compartments_A_B.png)

![Betas por periodo](../results/tr4_temporal_weighted_calibration/run_20261109_76b69df2/figures/transmission_coefficients_A_B.png)

## Archivos y límites de interpretación

El directorio común guarda observaciones, escalas, pesos científicos/efectivos, entradas, semillas y protocolo congelado; cada brazo guarda parámetros, CI, finales de todos los inicios, predicciones, estados, acumuladores, presupuestos, comprobaciones e identificabilidad. Las comparaciones son CSV y ocho figuras PNG/PDF. `focused_tests.txt` registra las pruebas de candidatos fijos con optimización bloqueada. La auditoría final documenta preservación, huellas, pesos, selección y precisión.

La ponderación modifica la prioridad de errores, no la estructura biológica ni el proceso de registro. Este experimento permite comparar dos ajustes descriptivos condicionados; no identifica causas de la pandemia, no prueba que 1/.3/1.5 sean pesos verdaderos y no proporciona validación independiente. La evaluación experta final de estos resultados debe distinguir una trayectoria más cercana de un candidato epidemiológicamente aceptado. La entrega termina aquí; no se ejecutó M2 ni otra modificación posterior.


## Evaluación experta final y límites científicos

### 1. Qué ha cambiado al ponderar

La matriz común da J_temporal(A)=0.1572406365 y J_temporal(B)=0.1350525060; la reducción de 14.11% mide el efecto descriptivo bajo **la misma pérdida temporal**. Para el criterio uniforme, J_uniforme(A)=0.1997263401 y J_uniforme(B)=0.2200523711: incremento de 10.18%. No corresponde anunciar una mejora del 32% dividiendo los dos objetivos propios, pues usan pesos distintos. J_raw(B)=0.1281874268 se conserva como descripción y no intervino en la elección.

En 2016–2019, B reduce algo el RMSE de HPV, LSIL y HSIL; CC empeora de 78.9 a 142.3 casos, aunque el error absoluto siga siendo menor que en otros periodos. LSIL 2016 se sobrestima aproximadamente 94.4% en A y 102.1% en B. Una media por periodo favorable no elimina ese desajuste inicial ni el aumento 2018→2019 de HPV/LSIL que los modelos no reproducen.

En 2020–2021 los RMSE aumentan en los cuatro indicadores al pasar de A a B: HPV 5196.5→5945.5; LSIL 7386.8→8550.8; HSIL 1534.4→1874.3; CC 783.3→1068.5 casos. En 2020, B sobrestima HPV aproximadamente 101.5%, LSIL 73.8%, HSIL 110.4% y CC 59.7%. Esta es la compensación esperable de dar menos prioridad a ese periodo, pero **no prueba que la causa de los registros menores sea detección** ni constituye una corrección de los conteos.

En 2022–2023 B mejora claramente LSIL, HSIL y CC, mientras empeora HPV: el MAPE pasa de 7.30% a 14.65% en HPV. No hay un único candidato superior en todos los indicadores. Los crecimientos finales son:

| Indicador | SICAM 2022→2023 | A | B |
| --- | --- | --- | --- |
| HPV_f | +12.62% | +4.16% | +4.71% |
| LSIL | +4.87% | +3.32% | +4.07% |
| HSIL | +6.18% | +2.16% | +3.03% |
| CC | +3.87% | +1.48% | +2.37% |

Los ocho años forman parte de la estimación: se demuestra capacidad **descriptiva condicionada** de M1 para producir recuperación posterior, sin la pretensión de predecirla fuera de muestra. Que el experimento anterior entrenado solo hasta 2021 no reprodujera esa recuperación no es una imposibilidad estructural general de toda la familia M1. La extensión de observaciones, escalas y estimaciones impide atribuir la diferencia con aquel experimento únicamente a los pesos.

### 2. Forma de las curvas frente a nivel

La concordancia es idéntica en A y B: HPV 6/7, LSIL 6/7, HSIL 4/7 y CC 5/6. Las 21 coincidencias de signo no son un porcentaje de años reproducidos exactamente ni una puntuación predictiva independiente. M1 mantiene trayectorias suaves: no sigue la magnitud de la caída de 2020 y el rebote de 2021–2022. HSIL y CC pueden tener signo de aumento correcto al final pero incrementos menores que SICAM. La figura de cambios interanuales y sus errores en casos permiten ver ese límite, que una tabla de niveles pequeños de 2022–2023 podría ocultar.

### 3. Plausibilidad: candidatas numéricas, sin aceptación epidemiológica

Ambos candidatos llevan If0 prácticamente a cero: A≈1.48e-17 y B≈1.21e-21. L0≈0.002387/0.002332 y H0≈0.0001076/0.00005186 quedan por debajo de sus referencias preliminares .0062832/.0007176; estas eran inciertas, no valores obligatorios. Tener flujo HPV o LSIL positivo durante 2016 no exige un stock If0 positivo, porque la infección desde Im y la regresión desde L abastecen If. Sin embargo, el ajuste en frontera no constituye evidencia epidemiológica de ausencia de HPV16 inicial.

La compensación combina If0 bajo con PL≈2.242 en A y ≈2.450 año⁻¹ en B. Bajo los riesgos competitivos iniciales, la primera progresión If→L antes de otra salida en un año es aproximadamente **71.3% y 73.6%**. Para H→CC resulta **49.7% y 51.4%**, con tiempos hasta primera salida de H de 0.957 y 0.920 años. Esas combinaciones siguen siendo seriamente problemáticas como historia natural del H agregado y de una infección HPV16 no seleccionada por persistencia; la correspondencia de estados, grados, tratamiento y eventos registrados debe comprobarse antes de aceptar una interpretación biológica. Los cálculos no son riesgos vitales ni tiempos completos hasta cáncer. No se impuso una cota clínica inventada para esconder el problema.

La transmisión masculina aumenta respecto a los candidatos históricos: beta_m1≈161.05 y 175.85, beta_m2≈164.52 y 181.99 año⁻¹ en A/B. Las fuerzas masculinas máximas son ≈0.606 y 0.700 año⁻¹; Im máximo≈30.3% y 33.3%. Una beta mayor que uno no es por sí sola inválida, pues es una tasa poblacional; la combinación de escala, asimetría direccional y reservorio masculino no observado necesita sustento externo compatible con HPV16. No se usaron datos masculinos sintéticos ni se declaró que los registros femeninos confirmaran esas prevalencias.

Los factores a2≈1.02153 y 1.03488 representan aumentos de coeficientes de 2.15% y 3.49%, condicionados a todos los demás valores. No prueban que la transmisión real cambiara en esos porcentajes ni que el cambio se distinga estadísticamente de uno. El punto de cambio sigue fijo en 2019; no se optimizó para reproducir la pandemia.

Vf máximo≈90.77% en ambos brazos sigue siendo un condicionante fuerte e incierto del esquema agregado, conservado exactamente. Para interpretar la recuperación sin añadir pérdida de inmunidad, conviene observar las masas guardadas:

| Brazo | Inicio del año | Vf | Sf+(1−eV)Vf | Im |
| --- | --- | --- | --- | --- |
| A_uniform | 2016 | 0.027776 | 0.971356 | 0.050000 |
| A_uniform | 2019 | 0.870330 | 0.186431 | 0.295412 |
| A_uniform | 2020 | 0.907674 | 0.151678 | 0.301095 |
| A_uniform | 2022 | 0.863645 | 0.192552 | 0.298029 |
| A_uniform | 2024 | 0.853206 | 0.202070 | 0.302837 |
| B_temporal | 2016 | 0.027776 | 0.971467 | 0.050000 |
| B_temporal | 2019 | 0.870366 | 0.186403 | 0.313669 |
| B_temporal | 2020 | 0.907679 | 0.151637 | 0.323803 |
| B_temporal | 2022 | 0.863626 | 0.192451 | 0.324423 |
| B_temporal | 2024 | 0.853133 | 0.201931 | 0.333226 |

El nodo 2024 solo representa el cierre de 2023. La evolución de susceptibles efectivos, el ingreso/egreso demográfico, el calendario vacunal y el reservorio masculino contribuyen al cambio de incidencias aun con betas constantes dentro del segundo bloque. No se identifica aquí el efecto aislado de cada mecanismo ni se valida Vf como cobertura observada.

**Conclusión de plausibilidad:** ninguna solución se adopta como conjunto epidemiológico definitivo por su convergencia o menor J_bal. Se conservan los candidatos numéricos para hacer revisables tanto la ganancia de ajuste como el coste científico. No se alteraron observaciones, condiciones o ecuaciones para hacerlos parecer aceptables.

### 4. Identificabilidad y convergencia

| Candidato/Jacobiano propio | Condición escalada | Coseno beta_f/beta_m | Coseno beta_f/a2 | Coseno beta_m/a2 |
| --- | --- | --- | --- | --- |
| A_uniform | 930.81 | 0.99975766 | 0.77067 | 0.76100 |
| B_temporal | 1162.91 | 0.99962575 | 0.80336 | 0.78885 |

La casi colinealidad direccional persiste y está condicionada a Im0=.05. El rango numérico nueve no demuestra separación práctica, incertidumbre pequeña ni identificación estructural. El Jacobiano focalizado usó solo perturbaciones físicas del candidato y dos ponderaciones de las mismas filas, sin reajustes o perfiles. En particular, no cuantifica cuánto cambiarían las estimaciones si Im0 o la definición SICAM fueran distintos.

Los seis finales de cada brazo son cercanos en parámetros y J:

| Brazo | Parámetro | Mínimo entre finales | Máximo entre finales |
| --- | --- | --- | --- |
| A_uniform | beta_f1 | 0.0108670502 | 0.0108782285 |
| A_uniform | beta_m1 | 160.908915 | 161.132039 |
| A_uniform | a2 | 1.02151233 | 1.02154249 |
| A_uniform | PL | 2.24229236 | 2.24234557 |
| A_uniform | PH | 0.0621815779 | 0.0621824405 |
| A_uniform | PrC | 0.801743969 | 0.801767795 |
| B_temporal | beta_f1 | 0.010475849 | 0.0104860446 |
| B_temporal | beta_m1 | 175.783501 | 176.01394 |
| B_temporal | a2 | 1.03485737 | 1.03491456 |
| B_temporal | PL | 2.44956272 | 2.44969748 |
| B_temporal | PH | 0.0660761632 | 0.0660773325 |
| B_temporal | PrC | 0.843258578 | 0.843284052 |

Son rangos **entre soluciones numéricas de este experimento**, no intervalos de confianza ni rangos epidemiológicos. Las diferencias finales de J muy pequeñas no justifican interpretar el orden de semillas como una distinción científica. La reproducibilidad local no demuestra que no exista otra región de soluciones.

Los motivos exactos de parada y la optimalidad informada por el solver son:

| Brazo | Inicio | Estado | Optimalidad | Motivo |
| --- | --- | --- | --- | --- |
| A_uniform | M0_embedded | 2 | 1.017e-05 | `ftol` termination condition is satisfied. |
| A_uniform | historical_M1_provisional | 2 | 0.000101 | `ftol` termination condition is satisfied. |
| A_uniform | bibliographic_CI_numeric_rates | 2 | 2.452e-05 | `ftol` termination condition is satisfied. |
| A_uniform | independent_1 | 2 | 1.068e-05 | `ftol` termination condition is satisfied. |
| A_uniform | independent_2 | 2 | 1.69e-05 | `ftol` termination condition is satisfied. |
| A_uniform | independent_3 | 2 | 0.002988 | `ftol` termination condition is satisfied. |
| B_temporal | M0_embedded | 2 | 0.002229 | `ftol` termination condition is satisfied. |
| B_temporal | historical_M1_provisional | 2 | 0.001332 | `ftol` termination condition is satisfied. |
| B_temporal | bibliographic_CI_numeric_rates | 2 | 0.0007449 | `ftol` termination condition is satisfied. |
| B_temporal | independent_1 | 2 | 0.0002076 | `ftol` termination condition is satisfied. |
| B_temporal | independent_2 | 2 | 2.088e-05 | `ftol` termination condition is satisfied. |
| B_temporal | independent_3 | 2 | 1.616e-05 | `ftol` termination condition is satisfied. |

Se distingue satisfacer ftol/xtol/gtol de agotar límites. La terminación por cambio relativo pequeño de la pérdida no exige por sí misma que se haya satisfecho gtol ni certifica un óptimo global. No se amplió el presupuesto, no se aplicaron reajustes posteriores y no se modificó ninguna selección al inspeccionar las curvas.

### 5. Comprobación final y cierre

Las 38 pruebas focalizadas pasaron. Los seis candidatos de cada brazo pasaron la comprobación estricta; la máxima discrepancia entre tolerancias dividida por escala fue 2.29296e-09 en A y 1.76602e-09 en B. Se usaron 1694 y 1789 integraciones de búsqueda, más 16 de comprobación/Jacobiano por brazo, dentro de todos los límites. No hubo integraciones fallidas en la búsqueda.

La auditoría de artefactos confirmó igualdad de semillas, escalas, condicionantes y configuración numérica: solo cambió la ponderación. Verificó **64 finales anuales**, con diferencia máxima **0 casos** frente a los CSV, continuidad de estados, balances, funciones objetivo recalculadas, selección por J_bal, ocho figuras PNG/PDF y 27 cambios por candidato. Se comprobaron **1902 archivos históricos**; solo cambió el protocolo cuya actualización estaba autorizada. Los resultados anteriores permanecen intactos.

La evidencia apoya que B aproxima mejor los niveles posteriores de lesiones/CC bajo prioridades explícitas, a costa de otros errores y con plausibilidad todavía no resuelta. No demuestra que los pesos midan detección ni que los nueve parámetros sean estimaciones epidemiológicas fiables. **La tarea se detiene tras estos dos experimentos y esta evaluación; no se propone ni ejecuta una modificación adicional en esta entrega.**
