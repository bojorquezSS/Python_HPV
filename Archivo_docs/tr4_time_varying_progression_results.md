# Tr4 — Resultados de progresiones variables M3 frente a M1-B

Fecha: 9 de noviembre de 2026. [Ejecución M3 nueva](../results/tr4_time_varying_progression/run_20261109_5a73c9e1/). **Ajuste descriptivo de las 31 observaciones femeninas 2016–2023; no existe validación temporal independiente.** Se ejecutó exclusivamente M3. M1-B se conserva como referencia archivada, sin reajuste; no se ejecutó M4 ni otra calibración posterior.

## Dictamen científico de esta ejecución

**M3 aporta una reducción modesta del objetivo (1.897%) y no resuelve los problemas de plausibilidad ni mejora uniformemente las trayectorias.** J_bal pasa de 0.135052506 a 0.132491153 con un parámetro adicional; la pérdida uniforme común aumenta 3.451%. Los seis inicios M3 alcanzaron un criterio del solver dentro del presupuesto. El resultado se conserva como candidato numérico, **sin aceptarlo como estimación epidemiológica definitiva**.

b2=1.124525 implica +12.45% de las tres tasas desde 2019 respecto al primer periodo del propio M3; a2=1.08647. Las tasas M3 siguen siendo menores que las constantes de M1-B en ambos periodos. No corresponde describir b2 como un aumento del 12.45% respecto a M1-B ni como cambio real de detección o biología demostrado.

| Indicador, 2022–2023 | MAPE M1-B | MAPE M3 | RMSE M1-B, casos | RMSE M3, casos |
| --- | --- | --- | --- | --- |
| HPV_f | 14.647% | 14.129% | 2217.3 | 2153.8 |
| LSIL | 5.670% | 6.353% | 1876.6 | 2121.2 |
| HSIL | 5.169% | 5.038% | 281.6 | 285.1 |
| CC | 7.607% | 7.611% | 310.8 | 314.2 |

Ambos modelos conservan **21/27** signos interanuales correctos y reproducen el aumento final de los cuatro indicadores. La mejora se concentra en partes del periodo temprano, mientras el error pandémico empeora para los cuatro indicadores. Todos los años participaron en el ajuste; ninguna de estas comparaciones es validación independiente.

## Resultado numérico y alcance

M1-B tiene J_bal=0.135052506; M3 obtuvo J_bal=0.132491153: reducción descriptiva de **1.897% bajo la misma función**. M3 incorpora b2=1.1245254; convergencia conjunta del candidato: **True**. La mejora de una familia con un parámetro adicional no demuestra un cambio biológico real ni aceptación epidemiológica. La selección archivada es numérica; la interpretación científica debe examinar las tasas y compensaciones de ambas fases.

| Modelo | Candidato | Convergió conjunto | J_bal temporal | J_raw descriptivo | J_uniforme descriptivo | a2 |
| --- | --- | --- | --- | --- | --- | --- |
| M1_B_reference | bibliographic_CI_numeric_rates | True | 0.1350525 | 0.1281874 | 0.2200524 | 1.03488 |
| M3 | historical_M1_provisional | True | 0.1324912 | 0.1257358 | 0.2276456 | 1.08647 |

## Contrato, comparabilidad y selección

Se conservaron exactamente observaciones, máscara, escalas, condicionantes y nodos externos de M1-B. Las escalas son 17180.125, 27568.5, 4144.875 y 22098/7 casos; hay 8/8/8/7 observaciones. CC 2016 se predice sin incorporar una observación reconstruida; no se usa incidencia masculina sintética. Pesos científicos 1.0 para 2016–2019, .3 para 2020–2021 y 1.5 para 2022–2023; W_j=7.6/7.6/7.6/6.6.

J_bal=sum_j sum_y[w_y·((pred-obs)/s_j)^2]/W_j y los 31 residuos llevan raíz cuadrada de w_y/W_j. J_raw es exclusivamente descriptivo, sin selección posterior. Las mismas predicciones se evalúan también con pesos uniformes para hacer visible el compromiso; los objetivos históricos de 23 observaciones no se comparan directamente.

| Modelo | Función descriptiva común | J_bal | J_raw |
| --- | --- | --- | --- |
| M1_B_reference | uniform_descriptive | 0.2200524 | 0.2200524 |
| M1_B_reference | temporal_common | 0.1350525 | 0.1281874 |
| M3 | uniform_descriptive | 0.2276456 | 0.2276456 |
| M3 | temporal_common | 0.1324912 | 0.1257358 |

M3 tiene diez coordenadas: If0,L0,H0,beta_f1,beta_m1,a2,PL1,PH1,PrC1,b2. Desde 2019 se aplican a2 a ambas betas y b2 a las tres progresiones, tanto en derivadas como en flujos. No se reinician los estados en 2019 ni 2022. Se mantuvieron las ocho ecuaciones originales, LSODA, demografía diferenciada, quinquenio_15_19, eficacia y calendarios, incluidos cierres demográficos de 2021 y 2023. Im0=.05 y los demás condicionantes permanecen fijos como referencias inciertas.

Los seis vectores iniciales son exactamente los del protocolo ponderado archivado, añadiendo b2=1. Se estimó conjuntamente todo 2016–2023 en bloques CI/tasas/conjunto con máximos 10/15/80 evaluaciones. La selección priorizó admisibilidad, precisión y convergencia conjunta, después menor J_bal; si nadie convergía, el mejor admisible quedaría provisional. No se inventaron cotas clínicas ni penalizaciones después del resultado. Fuente, contrato y solución se congelaron; `reference_manifest.json` verifica que las copias M1-B coinciden con los originales.

## Estimaciones y progresiones

| Parámetro | M1-B | M3 |
| --- | --- | --- |
| If0 | 1.21319e-21 | 1.102316e-23 |
| L0 | 0.002332213 | 0.002868774 |
| H0 | 5.186326e-05 | 0.0001105901 |
| beta_f1 | 0.01048295 | 0.01017194 |
| beta_m1 | 175.855 | 155.5818 |
| a2 | 1.03488 | 1.08647 |
| PL | 2.449667 | 1.990994 |
| PH | 0.06607707 | 0.0574508 |
| PrC | 0.8432773 | 0.7144152 |
| b2 | 1 (fijo) | 1.124525 |

| Modelo | Periodo | Nodo de referencia | PL | PH | PrC | Factor de progresión |
| --- | --- | --- | --- | --- | --- | --- |
| M1_B_reference | 2016-2018 | 2016 | 2.449667 | 0.06607707 | 0.8432773 | 1 |
| M1_B_reference | 2019-2023 | 2019 | 2.449667 | 0.06607707 | 0.8432773 | 1 |
| M3 | 2016-2018 | 2016 | 1.990994 | 0.0574508 | 0.7144152 | 1 |
| M3 | 2019-2023 | 2019 | 2.238923 | 0.06460489 | 0.803378 | 1.124525 |

Las betas/tasas tienen unidades año⁻¹; a2 y b2 son adimensionales. b2=1 en M1 es una restricción, no una estimación adicional. Las CI bibliográficas preliminares no entraron como observaciones ni se fijaron. Se guardan las CI completas y los cierres de ambos balances poblacionales.

| Modelo | Periodo | Nodo | Estado | Tiempo hasta primera salida, años | Primera progresión en 1 año, % |
| --- | --- | --- | --- | --- | --- |
| M1_B_reference | 2016-2018 | 2016 | If | 0.3131748 | 73.56858 |
| M1_B_reference | 2016-2018 | 2016 | L | 2.441911 | 5.421958 |
| M1_B_reference | 2016-2018 | 2016 | H | 0.920204 | 51.42291 |
| M1_B_reference | 2019-2023 | 2019 | If | 0.3130568 | 73.54466 |
| M1_B_reference | 2019-2023 | 2019 | L | 2.434758 | 5.418919 |
| M1_B_reference | 2019-2023 | 2019 | H | 0.9191863 | 51.39748 |
| M3 | 2016-2018 | 2016 | If | 0.3657066 | 68.08423 |
| M3 | 2016-2018 | 2016 | L | 2.494456 | 4.73313 |
| M3 | 2016-2018 | 2016 | H | 1.044001 | 45.96558 |
| M3 | 2019-2023 | 2019 | If | 0.3351695 | 71.24386 |
| M3 | 2019-2023 | 2019 | L | 2.443516 | 5.301822 |
| M3 | 2019-2023 | 2019 | H | 0.9541808 | 49.7785 |

Estos cálculos mantienen localmente el egreso del nodo indicado y suman riesgos competidores: PL+gamma_f+df, PH+r_I+df y PrC+r_L+df. No son riesgos vitales, tiempos totales hasta CC ni probabilidades exactas de un año que atraviese un cambio de parámetros. Multiplicar una tasa por b2 no multiplica linealmente su probabilidad de progresión.

| Modelo | beta_f2 | beta_m2 | Im máximo | Vf máximo | lambda_f máxima | lambda_m máxima |
| --- | --- | --- | --- | --- | --- | --- |
| M1_B_reference | 0.0108486 | 181.9889 | 0.3332255 | 0.9076789 | 0.003615029 | 0.6999411 |
| M3 | 0.01105151 | 169.035 | 0.3230695 | 0.9073551 | 0.003570405 | 0.6728318 |

Se deben interpretar los stocks y la transmisión junto a las progresiones. If0 próximo a cero puede compensarse con entrada por infección/regresión y PL alta. Una beta poblacional no es una probabilidad por pareja. No se fijó beta_m a HITCH ni se utilizó su magnitud como único filtro. El reservorio masculino y el Vf agregado elevado siguen sin validación externa. [Contexto científico y fuentes revisadas](tr4_time_varying_progression_protocol.md).

## Errores por indicador y periodo

| Modelo | Indicador | RMSE casos | MAE casos | NRMSE | NMAE | MAPE % |
| --- | --- | --- | --- | --- | --- | --- |
| M1_B_reference | HPV_f | 4569.294 | 3767.52 | 0.265964 | 0.2192952 | 30.19602 |
| M1_B_reference | LSIL | 6228.237 | 4725.673 | 0.2259186 | 0.1714157 | 27.88005 |
| M1_B_reference | HSIL | 1031.292 | 712.6564 | 0.2488114 | 0.1719368 | 23.55679 |
| M1_B_reference | CC | 602.0351 | 428.329 | 0.1907071 | 0.1356821 | 15.71135 |
| M3 | HPV_f | 4567.71 | 3742.386 | 0.2658718 | 0.2178323 | 30.46048 |
| M3 | LSIL | 6167.961 | 4705.289 | 0.2237322 | 0.1706763 | 27.69592 |
| M3 | HSIL | 1057.534 | 722.3762 | 0.2551424 | 0.1742818 | 24.08765 |
| M3 | CC | 645.4524 | 474.5325 | 0.2044604 | 0.150318 | 17.30262 |

| Modelo | Periodo | Indicador | n | RMSE casos | NRMSE | MAPE % |
| --- | --- | --- | --- | --- | --- | --- |
| M1_B_reference | 2016-2019 | HPV_f | 4 | 4650.191 | 0.2706727 | 15.70132 |
| M1_B_reference | 2016-2019 | LSIL | 4 | 6266.017 | 0.227289 | 31.75916 |
| M1_B_reference | 2016-2019 | HSIL | 4 | 575.3149 | 0.1388015 | 10.38872 |
| M1_B_reference | 2016-2019 | CC | 3 | 142.2527 | 0.04506148 | 3.820668 |
| M1_B_reference | 2020-2021 | HPV_f | 2 | 5945.482 | 0.3460674 | 74.73477 |
| M1_B_reference | 2020-2021 | LSIL | 2 | 8550.801 | 0.3101656 | 42.33208 |
| M1_B_reference | 2020-2021 | HSIL | 2 | 1874.293 | 0.4521952 | 68.28071 |
| M1_B_reference | 2020-2021 | CC | 2 | 1068.452 | 0.3384545 | 41.65132 |
| M1_B_reference | 2022-2023 | HPV_f | 2 | 2217.316 | 0.1290628 | 14.64666 |
| M1_B_reference | 2022-2023 | LSIL | 2 | 1876.596 | 0.06807029 | 5.669779 |
| M1_B_reference | 2022-2023 | HSIL | 2 | 281.6151 | 0.06794298 | 5.169004 |
| M1_B_reference | 2022-2023 | CC | 2 | 310.834 | 0.09846313 | 7.607393 |
| M1_B_reference | 2016-2018 | HPV_f | 3 | 1833.512 | 0.1067229 | 7.923018 |
| M1_B_reference | 2016-2018 | LSIL | 3 | 6473.207 | 0.2348045 | 36.85976 |
| M1_B_reference | 2016-2018 | HSIL | 3 | 663.378 | 0.1600478 | 13.40946 |
| M1_B_reference | 2016-2018 | CC | 2 | 64.3939 | 0.0203981 | 2.157138 |
| M1_B_reference | 2019-2023 | HPV_f | 5 | 5602.54 | 0.3261059 | 43.55982 |
| M1_B_reference | 2019-2023 | LSIL | 5 | 6076.517 | 0.2204152 | 22.49222 |
| M1_B_reference | 2019-2023 | HSIL | 5 | 1199.024 | 0.2892788 | 29.64518 |
| M1_B_reference | 2019-2023 | CC | 5 | 711.1724 | 0.2252786 | 21.13303 |
| M3 | 2016-2019 | HPV_f | 4 | 4576.606 | 0.2663895 | 15.65867 |
| M3 | 2016-2019 | LSIL | 4 | 5801.199 | 0.2104285 | 29.97271 |
| M3 | 2016-2019 | HSIL | 4 | 468.8455 | 0.1131145 | 9.384643 |
| M3 | 2016-2019 | CC | 3 | 209.5172 | 0.06636892 | 5.701985 |
| M3 | 2020-2021 | HPV_f | 2 | 6076.712 | 0.3537059 | 76.39538 |
| M3 | 2020-2021 | LSIL | 2 | 8964.792 | 0.3251824 | 44.48519 |
| M3 | 2020-2021 | HSIL | 2 | 1988.112 | 0.4796554 | 72.54291 |
| M3 | 2020-2021 | CC | 2 | 1137.345 | 0.3602777 | 44.39484 |
| M3 | 2022-2023 | HPV_f | 2 | 2153.797 | 0.1253656 | 14.12919 |
| M3 | 2022-2023 | LSIL | 2 | 2121.241 | 0.07694437 | 6.353074 |
| M3 | 2022-2023 | HSIL | 2 | 285.1111 | 0.06878641 | 5.0384 |
| M3 | 2022-2023 | CC | 2 | 314.2142 | 0.09953386 | 7.611342 |
| M3 | 2016-2018 | HPV_f | 3 | 1811.828 | 0.1054607 | 8.078936 |
| M3 | 2016-2018 | LSIL | 3 | 6237.953 | 0.226271 | 35.82042 |
| M3 | 2016-2018 | HSIL | 3 | 523.0138 | 0.1261832 | 10.76161 |
| M3 | 2016-2018 | CC | 2 | 128.3514 | 0.04065798 | 3.647641 |
| M3 | 2019-2023 | HPV_f | 5 | 5604.706 | 0.326232 | 43.88941 |
| M3 | 2019-2023 | LSIL | 5 | 6125.583 | 0.222195 | 22.82122 |
| M3 | 2019-2023 | HSIL | 5 | 1274.864 | 0.3075759 | 32.08327 |
| M3 | 2019-2023 | CC | 5 | 759.3831 | 0.2405504 | 22.76461 |

`metrics_by_indicator_period.csv` conserva errores ponderados y no ponderados. Se muestran dos particiones temporales diferentes: periodos de ponderación 2016–2019/2020–2021/2022–2023 y periodos de parámetros 2016–2018/2019–2023. No se suman entre sí periodos superpuestos. `objective_period_contributions.csv` identifica la partición; cada partición por separado recupera el mismo J de cada candidato. No se ocultan los errores pandémicos.

![Incidencias](../results/tr4_time_varying_progression/run_20261109_5a73c9e1/figures/annual_incidence_M1B_M3_SICAM.png)

## Forma y cambios interanuales

| Modelo | Indicador | Pares concordantes | Pares disponibles | Indeterminados numéricos |
| --- | --- | --- | --- | --- |
| M1_B_reference | HPV_f | 6 | 7 | 0 |
| M1_B_reference | LSIL | 6 | 7 | 0 |
| M1_B_reference | HSIL | 4 | 7 | 0 |
| M1_B_reference | CC | 5 | 6 | 0 |
| M3 | HPV_f | 6 | 7 | 0 |
| M3 | LSIL | 6 | 7 | 0 |
| M3 | HSIL | 4 | 7 | 0 |
| M3 | CC | 5 | 6 | 0 |

| Modelo | Indicador | Cambio SICAM 2022→2023 % | Cambio simulado % | Dirección simulada |
| --- | --- | --- | --- | --- |
| M1_B_reference | HPV_f | 12.62218 | 4.70917 | increase |
| M1_B_reference | LSIL | 4.869322 | 4.068093 | increase |
| M1_B_reference | HSIL | 6.181456 | 3.029752 | increase |
| M1_B_reference | CC | 3.870319 | 2.373806 | increase |
| M3 | HPV_f | 12.62218 | 3.962658 | increase |
| M3 | LSIL | 4.869322 | 3.086702 | increase |
| M3 | HSIL | 6.181456 | 1.899034 | increase |
| M3 | CC | 3.870319 | 1.260883 | increase |

Los 27 pares por candidato excluyen el cambio CC 2016→2017 por falta de observación inicial. Los CSV muestran cambios en casos, errores normalizados, crecimientos y diferencias en puntos porcentuales. La resolución numérica del signo se deriva de la diferencia medida entre tolerancias; no es un umbral clínico. Los cambios no se añadieron como residuos. Todos estos años participaron en el ajuste.

![Cambios](../results/tr4_time_varying_progression/run_20261109_5a73c9e1/figures/interannual_changes_M1B_M3_SICAM.png)

## Identificabilidad y compensaciones

| Candidato | Pesos del Jacobiano | Rango numérico | Condición escalada | Coseno beta_f/beta_m | Coseno beta_f/a2 | Coseno beta_m/a2 |
| --- | --- | --- | --- | --- | --- | --- |
| M1_B_reference | A_uniform | 9 | 1145.522 | 0.9996333 | 0.7835128 | 0.7686701 |
| M1_B_reference | B_temporal | 9 | 1162.907 | 0.9996258 | 0.8033564 | 0.7888522 |
| M3 | A_uniform | 10 | 1365.573 | 0.9996874 | 0.7853407 | 0.7713536 |
| M3 | B_temporal | 10 | 1384.933 | 0.9996868 | 0.8037735 | 0.7902498 |

| Pesos del Jacobiano M3 | Parámetro | Parámetro | Coseno local |
| --- | --- | --- | --- |
| A_uniform | beta_f1 | beta_m1 | 0.9996874 |
| A_uniform | a2 | b2 | 0.3607631 |
| A_uniform | If0 | PL | 0.8438247 |
| A_uniform | L0 | PH | 0.7185112 |
| A_uniform | H0 | PrC | 0.6823219 |
| A_uniform | PL | b2 | 0.7690026 |
| A_uniform | PH | b2 | 0.8177287 |
| A_uniform | PrC | b2 | 0.4475459 |
| B_temporal | beta_f1 | beta_m1 | 0.9996868 |
| B_temporal | a2 | b2 | 0.4079592 |
| B_temporal | If0 | PL | 0.8315704 |
| B_temporal | L0 | PH | 0.7059754 |
| B_temporal | H0 | PrC | 0.6832223 |
| B_temporal | PL | b2 | 0.77479 |
| B_temporal | PH | b2 | 0.8009882 |
| B_temporal | PrC | b2 | 0.4110016 |

El Jacobiano físico M3 tiene 31 filas y diez columnas. Se usaron once trayectorias (centro y diez perturbaciones) dentro de la reserva de comprobación, sin perfiles, MCMC, reajustes auxiliares o sensibilidad amplia. Se evalúan las mismas perturbaciones con pesos temporales y uniformes. Los pasos y escalas están explícitos en el archivo. El Jacobiano archivado M1 tiene nueve columnas y se refiere a otro punto: no se comparan condiciones como si fueran una prueba estadística de familia.

Rango completo, seis inicios próximos o convergencia no demuestran identificación estructural ni precisión. Deben examinarse a2–b2, CI–progresiones y la transmisión direccional no observada en hombres. Un cambio de progresión también redistribuye If/L/H y afecta la fuerza masculina; no es una corrección de detección. La definición original de eventos SICAM y especificidad HPV16 siguen pendientes, manteniendo el supuesto autorizado y los conteos intactos.

## Convergencia y precisión

| Modelo | Integraciones búsqueda / límite | Segundos / límite | Integraciones de comprobación | Segundos comprobación | Inicios conjuntos convergidos /6 |
| --- | --- | --- | --- | --- | --- |
| M1_B_reference | 1789 / 6000 | 77.613 / 1200 | 16 | 0.9948425 | 6 |
| M3 | 1918 / 6600 | 78.709 / 1320 | 17 | 1.183583 | 6 |

| Modelo | Inicio | Convergió conjunto | J_bal | Integraciones | Estado solver |
| --- | --- | --- | --- | --- | --- |
| M1_B_reference | M0_embedded | True | 0.1350525 | 275 | 2 |
| M1_B_reference | historical_M1_provisional | True | 0.1350525 | 246 | 2 |
| M1_B_reference | bibliographic_CI_numeric_rates | True | 0.1350525 | 399 | 2 |
| M1_B_reference | independent_1 | True | 0.1350525 | 309 | 2 |
| M1_B_reference | independent_2 | True | 0.1350525 | 275 | 2 |
| M1_B_reference | independent_3 | True | 0.1350525 | 285 | 2 |
| M3 | M0_embedded | True | 0.1324912 | 227 | 2 |
| M3 | historical_M1_provisional | True | 0.1324912 | 275 | 2 |
| M3 | bibliographic_CI_numeric_rates | True | 0.1324912 | 417 | 2 |
| M3 | independent_1 | True | 0.1324912 | 318 | 2 |
| M3 | independent_2 | True | 0.1324912 | 356 | 2 |
| M3 | independent_3 | True | 0.1324912 | 325 | 2 |

M1-B es referencia histórica (presupuesto 6000/1200 s); no se recalibró. M3 recibió 1100 integraciones por inicio, 6600 y 1320 s globales, con 10/15/80 evaluaciones por bloque, como se autorizó para su dimensión. Se distinguen mensajes ftol/xtol/gtol de límite de evaluaciones, tiempo o integraciones; ftol por sí solo no exige gtol ni prueba óptimo global. Se guardan cada motivo, optimalidad, fronteras y todos los finales.

La búsqueda usó LSODA rtol=1e-9, atol=1e-12; reevaluación estricta 1e-11/1e-14 y cuadratura independiente. Se exigió diferencia de casos/s_j≤1e-5 y de integral normalizada≤1e-8. La reserva de 120 trayectorias/60 s del protocolo se compartió entre precisión y diagnóstico local. Los 32 finales de acumuladores por modelo se verifican contra los CSV anuales. La equivalencia M3–M1 con b2=1 se prueba con las mismas entradas a dos tolerancias, incluyendo el candidato M1-B archivado.

## Acumulación anual, estados y parámetros

Cada acumulador comienza en cero cada enero; los ocho estados continúan. Los puntos intranuales proceden de los flujos originales integrados y multiplicados por Pob_F del año. La línea SICAM es el total anual observado, sin trayectoria mensual inventada. CC 2016 muestra únicamente las curvas simuladas.

![HPV femenino](../results/tr4_time_varying_progression/run_20261109_5a73c9e1/figures/HPV_f_annual_accumulation_M1B_M3.png)
![LSIL](../results/tr4_time_varying_progression/run_20261109_5a73c9e1/figures/LSIL_annual_accumulation_M1B_M3.png)
![HSIL](../results/tr4_time_varying_progression/run_20261109_5a73c9e1/figures/HSIL_annual_accumulation_M1B_M3.png)
![CC](../results/tr4_time_varying_progression/run_20261109_5a73c9e1/figures/CC_annual_accumulation_M1B_M3.png)

![Estados](../results/tr4_time_varying_progression/run_20261109_5a73c9e1/figures/eight_compartments_M1B_M3.png)

![Betas](../results/tr4_time_varying_progression/run_20261109_5a73c9e1/figures/transmission_coefficients_M1B_M3.png)

![Progresiones](../results/tr4_time_varying_progression/run_20261109_5a73c9e1/figures/progression_rates_M1B_M3.png)

## Dónde están las figuras y cómo abrirlas

Ruta completa de Windows:

```text
G:\Mi unidad\4 - Simulación\Python_HPV\results\tr4_time_varying_progression\run_20261109_5a73c9e1\figures
```

| Archivo PNG | Qué representa |
| --- | --- |
| annual_incidence_M1B_M3_SICAM.png | Incidencias anuales de los dos modelos frente a SICAM. |
| interannual_changes_M1B_M3_SICAM.png | Cambios en casos entre años consecutivos. |
| HPV_f_annual_accumulation_M1B_M3.png | HPV femenino: acumulación intranual en ocho paneles. |
| LSIL_annual_accumulation_M1B_M3.png | LSIL: acumulación intranual en ocho paneles. |
| HSIL_annual_accumulation_M1B_M3.png | HSIL: acumulación intranual en ocho paneles. |
| CC_annual_accumulation_M1B_M3.png | CC: acumulación anual; 2016 sin observación SICAM. |
| eight_compartments_M1B_M3.png | Los ocho estados continuos de 2016 a cierre de 2023. |
| transmission_coefficients_M1B_M3.png | beta_f y beta_m por periodo y modelo. |
| progression_rates_M1B_M3.png | PL, PH y PrC antes y después del cambio de 2019. |

También se guardó cada figura en PDF. En Visual Studio Code, abra esta carpeta del proyecto y navegue en el Explorador a la ruta indicada; haga clic en un PNG para abrir el visor de imágenes. También puede pulsar **Ctrl+P**, pegar la ruta completa de un PNG y pulsar Enter. Para ver todas las imágenes incrustadas, abra `docs/tr4_time_varying_progression_results.md` y pulse **Ctrl+Shift+V**. El nodo 2024 de estados/parámetros representa el cierre de 2023, no una observación ni una proyección adicional.

## Límites y cierre del experimento

Se conservan como candidatas numéricas las soluciones verificadas, sin declararlas epidemiológicamente aceptadas por menor J. Un b2 libre añade flexibilidad y puede absorber heterogeneidad o discrepancias de registro, pero mueve personas en las ecuaciones: no identifica un proceso de detección. El escalón es de 2019 y no un mecanismo pandémico de 2020–2021. No se modificaron vacunación, eficacia, CI condicionadas, datos, ecuaciones o resultados anteriores. La evaluación científica final debe considerar las tasas por periodo, tiempos competitivos, stocks e identificabilidad, además de las trayectorias.

La entrega se detiene al comparar M3 con M1-B. No se ejecutó M4 ni se realizaron calibraciones adicionales.


## Interpretación experta final

### Ganancia de ajuste y forma

La reducción absoluta de J_bal es 0.002561353. Su descomposición muestra dónde mejora y dónde empeora el candidato, con idénticos pesos y escalas:

| Indicador | J_bal M1-B | J_bal M3 | Reducción, positiva si mejora |
| --- | --- | --- | --- |
| HPV_f | 0.054590011 | 0.053429985 | +0.001160026 |
| LSIL | 0.036613618 | 0.033990548 | +0.002623069 |
| HSIL | 0.028105327 | 0.026765244 | +0.001340083 |
| CC | 0.015743551 | 0.018305375 | -0.002561825 |

No se seleccionó por J_raw, MAPE o el criterio uniforme. La pérdida uniforme común sube de 0.220052371 a 0.227645637 (+3.451%). Una reducción del 1.90% en una familia anidada con un parámetro adicional no es una prueba de cambio de progresión ni una mejora estadísticamente significativa demostrada con esta pérdida.

| Indicador, ocho años | RMSE M1-B | RMSE M3 | MAPE M1-B | MAPE M3 |
| --- | --- | --- | --- | --- |
| HPV_f | 4569.3 | 4567.7 | 30.20% | 30.46% |
| LSIL | 6228.2 | 6168.0 | 27.88% | 27.70% |
| HSIL | 1031.3 | 1057.5 | 23.56% | 24.09% |
| CC | 602.0 | 645.5 | 15.71% | 17.30% |

En 2016–2019, los RMSE bajan de 4650.2→4576.6 casos para HPV, 6266.0→5801.2 para LSIL y 575.3→468.8 para HSIL; CC empeora de 142.3→209.5. En 2020–2021 aumentan los cuatro: HPV 5945.5→6076.7, LSIL 8550.8→8964.8, HSIL 1874.3→1988.1 y CC 1068.5→1137.3. No se ocultan estos errores por tener peso .3.

En 2022–2023, HPV mejora modestamente; LSIL empeora, CC cambia muy poco y HSIL presenta un MAPE algo menor con RMSE ligeramente mayor. Esto último es posible porque MAPE y RMSE ponderan de manera diferente los tamaños de error y sus denominadores. No hay una mejora posterior uniforme atribuible a b2.

La concordancia por indicador sigue en HPV 6/7, LSIL 6/7, HSIL 4/7 y CC 5/6. Para HSIL, M3 acierta el signo de la caída 2019→2020 pero falla el de recuperación 2020→2021; M1-B hace lo contrario. La caída simulada es mucho menor que la observada. Un mismo total de signos acertados no implica los mismos años bien descritos.

| Indicador | SICAM 2022→2023 | M1-B | M3 |
| --- | --- | --- | --- |
| HPV_f | +12.62% | +4.71% | +3.96% |
| LSIL | +4.87% | +4.07% | +3.09% |
| HSIL | +6.18% | +3.03% | +1.90% |
| CC | +3.87% | +2.37% | +1.26% |

El cambio común se sitúa en 2019, no en 2020; la familia no incorpora un mecanismo específico de interrupción de registro y recuperación de servicios. La posibilidad de detección, retrasos o cambios de categorías sigue siendo una hipótesis científica pendiente. No se alteraron conteos o genotipo para producir un mejor ajuste.

### Tasas, CI y transmisión: mejora parcial, plausibilidad no resuelta

M3 estima If0≈1.102e-23, L0≈0.002868774 y H0≈0.0001105901. If0 continúa en una frontera práctica; L0 y H0 aumentan frente a M1-B, mientras las progresiones iniciales disminuyen. El H0 aproximadamente duplicado compensa parcialmente una PrC inicial menor. La ausencia de CC 2016 deja sin contrastar el conteo predicho de ese año: no se inventa una observación para resolver esa compensación.

En el primer periodo, PL/PH/PrC son 1.99099/0.05745/0.71442; en el segundo, 2.23892/0.06460/0.80338 año⁻¹. Son menores que 2.44967/0.06608/0.84328 de M1-B en ambas fases, a pesar de b2>1. La reestimación conjunta del nivel y del factor es esencial para interpretar la comparación.

Las probabilidades locales de primera progresión If→L en un año son 68.1% y 71.2% en M3, frente a aproximadamente 73.6% en M1-B. Para H→CC son **46.0% y 49.8%**, con tiempos hasta primera salida de H de 1.044 y 0.954 años; en M1-B eran aproximadamente 51.4% y 0.920 años. La moderación es parcial y persiste una progresión hacia CC muy rápida para interpretar sin más el H agregado como historia natural de HSIL. La compatibilidad de grados, persistencia, tratamiento y diagnóstico tiene que estar sustentada antes de aceptar esos valores. No se aplica una cota de otra cohorte a una transición con desenlace distinto.

beta_m1≈155.58 y beta_m2≈169.03 año⁻¹ bajan respecto a M1-B, pero Im aún alcanza **32.3%** y la fuerza masculina máxima≈0.673 año⁻¹. No existen observaciones masculinas en este ajuste para validar ese reservorio; la tasa no se interpreta como probabilidad por pareja. Las fuerzas, composición de If/L/H y condiciones de Im0=.05 deben evaluarse conjuntamente. La redistribución vacunal conservada mantiene Vf máximo≈90.74%, sin que se haya confirmado su equivalencia con cobertura observada.

Se ha preservado el supuesto autorizado de casos nuevos HPV16 y el operador de flujos. Una tasa efectiva variable mueve personas en las ecuaciones y puede absorber discrepancias de registro, pero no las identifica como detección. La mejora numérica **no resuelve la plausibilidad global**, y ninguna solución se adopta como conjunto epidemiológico definitivo en esta entrega.

### Identificabilidad y precisión de la interpretación

El coseno beta_f1–beta_m1 es **0.99968679**, con condición local escalada **1384.93** y rango numérico diez. La dirección más débil está dominada por aumentar beta_m1 y reducir beta_f1; este problema persiste tras añadir b2. La condición de M1-B era ≈1162.9 en nueve dimensiones: esa comparación no es una prueba estadística de superioridad o identificación de familias.

El coseno a2–b2 es **0.40796**: no muestra la misma casi colinealidad pareada que las dos betas. Los cosenos If0–PL1, L0–PH1 y H0–PrC1 son 0.83157, 0.70598 y 0.68322. No deben confundirse esos diagnósticos locales con correlaciones posteriores o perfiles tras reajuste de los otros parámetros. No hay intervalos para a2 o b2 ni prueba de separación de b2 respecto a uno. El diagnóstico en frontera es unilateral y condicionado a las tasas externas y al operador SICAM.

| Parámetro M3 | Mínimo entre los seis finales | Máximo entre los seis finales |
| --- | --- | --- |
| beta_f1 | 0.0101607562 | 0.0101776939 |
| beta_m1 | 155.44986 | 155.825701 |
| a2 | 1.08645516 | 1.08649869 |
| PL | 1.99079828 | 1.99117328 |
| PH | 0.0574471801 | 0.0574532998 |
| PrC | 0.714357916 | 0.714493884 |
| b2 | 1.12448431 | 1.12457445 |

Estos rangos entre inicios indican reproducibilidad local bajo las mismas hipótesis; no son intervalos de incertidumbre ni descartan otras regiones del objetivo. Se conservan todos los finales y no se fijó una beta después para producir unicidad. No se ejecutaron perfiles, MCMC ni sensibilidad amplia.

### Convergencia y comprobación final

| Inicio | Estado solver | Optimalidad | Motivo de parada |
| --- | --- | --- | --- |
| M0_embedded | 2 | 2.306e-05 | `ftol` termination condition is satisfied. |
| historical_M1_provisional | 2 | 0.0002464 | `ftol` termination condition is satisfied. |
| bibliographic_CI_numeric_rates | 2 | 1.169e-05 | `ftol` termination condition is satisfied. |
| independent_1 | 2 | 1.592e-05 | `ftol` termination condition is satisfied. |
| independent_2 | 2 | 0.0006199 | `ftol` termination condition is satisfied. |
| independent_3 | 2 | 9.481e-05 | `ftol` termination condition is satisfied. |

Todos los inicios alcanzaron el criterio del solver antes de sus límites; las condiciones de parada y la optimalidad se muestran para distinguir ftol/xtol/gtol de agotamiento y de un óptimo global. Se consumieron **1918/6600 integraciones y 78.71/1320 s** de búsqueda, con cero integraciones fallidas; **17/120 integraciones y 1.18/60 s** adicionales para seis reevaluaciones estrictas y once trayectorias del Jacobiano. No se hizo ningún ajuste posterior.

Los seis candidatos pasaron precisión estricta; máximo cambio de casos/s_j entre tolerancias=2.15383e-09. El error máximo de balance de M3 es 1.78e-15 y la discrepancia máxima de cuadratura normalizada 2.30e-14. Los acumuladores de los dos modelos cierran en los **64 valores anuales** guardados, con diferencia máxima **0 casos**. Las 48 pruebas pasaron con los optimizadores bloqueados, incluida igualdad exacta con M1 a dos tolerancias y con los conteos archivados M1-B cuando b2=1.

Se verificaron **1999 archivos históricos**, todos intactos, incluidos el protocolo científico previo, ecuaciones, calendarios y resultados M1-B. Las copias de referencia coinciden con los originales. Las nueve figuras PNG/PDF y `figure_index.csv` contienen las comparaciones solicitadas; su ruta completa y apertura en Visual Studio Code se detallan arriba. M4 no se implementó ni ejecutó.

**Conclusión:** la ampliación M3 obtiene una ganancia descriptiva pequeña y redistribuye errores, con cierta moderación de las tasas frente a M1-B, pero sin mejorar uniformemente las tendencias o resolver CI, progresión rápida e identificación de transmisión. Esta ejecución no demuestra un cambio biológico de progresión ni justifica por sí sola preferir M3 como modelo epidemiológico definitivo. La tarea se detiene después de esta comparación; no se propone ni ejecuta otra calibración o modificación.
