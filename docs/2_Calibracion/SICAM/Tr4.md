# Calibración del modelo Tr4

Creación: 12/11/2026

Actualización: 13/11/2026

## 1. Objetivo

La calibración del modelo Tr4 tuvo como propósito estimar condiciones iniciales y parámetros epidemiológicos que permitieran reproducir las incidencias anuales observadas de HPV femenino, LSIL, HSIL y CC durante 2016–2023.

Se buscó mejorar simultáneamente el ajuste numérico, la evolución temporal de las variables y la plausibilidad epidemiológica de los parámetros estimados.

Durante el proceso se evaluaron distintas formulaciones de calibración, culminando en la selección de **\*\*F1 como candidato descriptivo y G como candidato con CI restringidas\*\***.


## 2. Antecedentes de calibración

Los primeros experimentos utilizaron mínimos cuadrados para estimar condiciones iniciales, coeficientes de transmisión y tasas de progresión. Aunque se obtuvieron reducciones importantes de las funciones objetivo, persistieron dificultades para reproducir simultáneamente las observaciones y mantener parámetros epidemiológicamente plausibles.

\| Experimento | Características principales | Resultados y limitaciones |

\|---|---|---|

\| **\*\*2B.1–2B.3\*\*** | Ajuste de progresión LSIL, estimación conjunta de seis parámetros y restricciones exploratorias. | Mejoraron el ajuste, pero aparecieron \\(I\_{f0}\approx0\\), tasas de transmisión masculina elevadas y compensaciones entre parámetros. |

\| **\*\*Progresiones constantes\*\*** | Estimación conjunta de CI, transmisión y tres progresiones constantes. | Se obtuvieron soluciones con estados iniciales muy diferentes y problemas de identificabilidad. |

\| **\*\*M0–M1\*\*** | Calibración con 2016–2021 y evaluación temporal en 2022–2023; incorporación de transmisión en dos periodos. | La predicción de los años reservados fue insuficiente. |

\| **\*\*Ponderación temporal y M3\*\*** | Pesos temporales y progresiones diferenciadas en dos periodos. | Se observaron mejoras moderadas sin resolver las compensaciones paramétricas. |

\| **\*\*B\*\*** | Vacunación femenina inicial nula. | Eliminó el stock vacunal inicial, pero persistieron condiciones epidemiológicas poco plausibles. |

\| **\*\*C\*\*** | Condiciones iniciales epidemiológicas fijas. | Se conservaron las CI propuestas, pero empeoró considerablemente el ajuste. |

\| **\*\*D\*\*** | CI libres desde semillas epidemiológicas y progresiones en dos periodos. | Mejoró moderadamente el ajuste, pero las CI estimadas volvieron a alejarse de sus referencias. |

Estos experimentos no fueron necesariamente descartados por errores de implementación; se conservaron como antecedentes que permitieron identificar las limitaciones de cada estrategia y motivaron nuevas formulaciones de calibración.


## 3. Experimentos E, F y G

Los experimentos recientes utilizaron el modelo Tr4 con ocho variables de estado, integración **\*\*LSODA\*\*** y la alternativa demográfica \`constant_population_differentiated\`. Las recalibraciones actuales de F1 y G utilizan la formulación de vacunación `weighted_coverage`.

Se mantuvieron fijos:

\\[

V\_{f0}=0,\qquad C\_{f0}=0.000318,\qquad I\_{m0}=0.05.

\\]

También se conservaron la eficacia vacunal de 0.93, las tasas de recuperación femenina y masculina de 0.72 y 1.36, respectivamente, y las regresiones de 0.32 y 0.22.

Para la vacunación histórica femenina se pondera primero la cobertura por la proporción del quinquenio de 15–19 años y luego se calcula la tasa continua:

\[

w_y=\frac{P_{15-19,f}(y)}{P_{15-49,f}(y)},\qquad c_{f,y}=w_yc_y,\qquad k_{f,y}=-\frac{\ln(1-w_yc_y)}{T},\quad T=1\ \text{año}.

\]

La transición conserva el flujo \(k_{f,y}S_f\), sin una segunda ponderación por \(w_y\).

Se consideraron cuatro periodos:

\- 2016–2018.

\- 2019.

\- 2020–2021.

\- 2022–2023.



### 3.1. Experimento E: transmisión en cuatro bloques

Se introdujeron cuatro bloques temporales de transmisión y dos de progresión, estimando doce parámetros.

Se obtuvieron dos candidatos:

\- **\*\*E1:\*\*** condiciones iniciales de infección y lesiones libres.

\- **\*\*E2:\*\*** infección femenina inicial restringida a \\(0.021\leq I\_{f0}\leq0.028\\).

E1 mejoró el ajuste de HPV, pero presentó nuevamente infección femenina inicial prácticamente nula. E2 mantuvo una infección inicial positiva, aunque requirió reservas elevadas de lesiones y produjo un peor ajuste conjunto.

### 3.2. Experimento F: transmisión y progresión en cuatro bloques

Se conservaron los cuatro bloques de transmisión y se ampliaron las progresiones a cuatro bloques.

Se estimaron catorce parámetros: tres CI, dos coeficientes de transmisión base, tres factores temporales de transmisión, tres progresiones base y tres factores temporales de progresión.

Las tasas se expresaron mediante factores relativos al primer bloque:

\\[

\beta\_{z,k}=a_k\beta\_{z,1},

\\]

\\[

(PL_k,PH_k,PrC_k)=b_k(PL_1,PH_1,PrC_1).

\\]

Se obtuvieron:

\- **\*\*F1:\*\*** condiciones iniciales libres.

\- **\*\*F2:\*\*** infección femenina inicial restringida, conservando el criterio de E2.

En la calibración original, F1 redujo la función objetivo un **\*\*55.17 % respecto a E1\*\***, mejorando los cuatro indicadores. F2 redujo la pérdida un **\*\*67.20 % respecto a E2\*\***, pero mantuvo cantidades iniciales de lesiones considerablemente elevadas. F1 fue posteriormente recalibrado con `weighted_coverage`.

### 3.3. Experimento G: condiciones iniciales epidemiológicas restringidas**

Se mantuvo la formulación de F, con catorce parámetros estimables, pero se impusieron restricciones simultáneas sobre las tres CI:

\\[

0.021\leq I\_{f0}\leq0.028,

\\]

\\[

0.0053856\leq L_0\leq0.0072336,

\\]

\\[

0.0005911\leq H_0\leq0.0008556.

\\]

Estos intervalos se utilizaron como restricciones epidemiológicas condicionadas, no como intervalos de confianza estadísticos.

G cumplió los dominios establecidos; en la recalibración con `weighted_coverage`, las tres CI volvieron a alcanzar sus fronteras y el ajuste fue inferior al de F1.

Su finalidad fue evaluar el costo numérico de exigir simultáneamente condiciones iniciales epidemiológicamente condicionadas.

## 4. Comparación de resultados**

Los candidatos se evaluaron con **\*\*31 observaciones SICAM\*\***: ocho años de HPV femenino, LSIL y HSIL, y siete años de CC, correspondientes a 2017–2023 para este último indicador.

Se utilizó una función objetivo de mínimos cuadrados balanceada por indicador:

\\[

J\_{\mathrm{bal}}=

\sum_j\sum\_{y\in O_j}

\frac{w_y}{W_j}

\left(

\frac{\widehat Y\_{y,j}-Y\_{y,j}}{s_j}

\right)^2.

\\]

Donde \\(\widehat Y\_{y,j}\\) representa los casos anuales estimados, \\(Y\_{y,j}\\) las observaciones, \\(s_j\\) la escala de cada indicador y \\(W_j\\) la suma de sus pesos temporales.

Se asignaron pesos de:

\- **\*\*1.0:\*\*** 2016–2019.

\- **\*\*0.3:\*\*** 2020–2021.

\- **\*\*1.5:\*\*** 2022–2023.



Estos pesos permitieron reducir la influencia relativa del periodo 2020–2021 y priorizar los años anteriores y posteriores; no constituyen estimaciones del subregistro.



### 4.1. Comparación histórica de E1, E2, F1 y F2

\| Candidato | \\(J\_{\mathrm{bal}}\\) | RMSE HPV | RMSE LSIL | RMSE HSIL | RMSE CC |

\|---|---:|---:|---:|---:|---:|

\| E1 | 0.094888 | 2,399.63 | 6,526.59 | 1,134.41 | 622.90 |

\| E2 | 0.466679 | 1,839.54 | 11,235.85 | 1,551.07 | 1,408.25 |

\| **\*\*F1\*\*** | **\*\*0.042541\*\*** | **\*\*1,827.88\*\*** | **\*\*4,992.87\*\*** | **\*\*462.01\*\*** | **\*\*295.23\*\*** |

\| F2 | 0.153088 | 2,212.30 | 8,036.42 | 746.83 | 604.52 |

Los RMSE están expresados en casos anuales.

En esta comparación anterior a `weighted_coverage`, F1 presentó el menor error conjunto y mejoró los cuatro indicadores respecto a E1. También reprodujo correctamente **\*\*22 de 27 cambios interanuales\*\***, frente a 20/27 de E1, 14/27 de E2 y 19/27 de F2.

Las principales mejoras se observaron en HSIL y CC. Sin embargo, persistieron discrepancias en LSIL y en las incidencias del periodo 2020–2021.

La figura comparativa de E1, E2, F1 y F2 se conserva en:

\`results/Tr4/calibracion/F1/run_20261110_9d6a31f4/figures/annual_incidence_E1_F1_E2_F2_SICAM.png\`

### 4.2. Comparación de los candidatos seleccionados

Los resultados siguientes corresponden a las recalibraciones de F1 y G con `weighted_coverage` del 13/11/2026.

| Característica | F1 | G |
|---|---:|---:|
| \(J_{\mathrm{bal}}\) | **0.04037759** | 0.49335090 |
| \(I_{f0}\) | \(4.72931\times10^{-20}\) | 0.021 |
| \(L_0\) | 0.00573122 | 0.00723360 |
| \(H_0\) | 0.000164119 | 0.000855600 |
| RMSE HPV | 1,644.59 | 3,259.42 |
| RMSE LSIL | 5,165.95 | 16,490.73 |
| RMSE HSIL | 468.40 | 1,000.55 |
| RMSE CC | 316.28 | 659.48 |
| MAPE global | **13.45 %** | 33.97 % |
| Convergencia | 6/6 arranques | 6/6 arranques |

Los RMSE están expresados en casos anuales. F1 presentó un mejor ajuste numérico, mientras que G permitió evaluar la formulación bajo restricciones simultáneas de infección y lesiones iniciales.

Los parámetros recalibrados, en el mismo orden de la parametrización de catorce parámetros, fueron:

| Parámetro | F1 | G |
|---|---:|---:|
| \(\beta_{f,1}\) | 0.0258223 | 0.0151725 |
| \(\beta_{m,1}\) | 11.5495 | 8.06960 |
| \(a_2\) | 1.24527 | 1.59805 |
| \(a_3\) | 0.724927 | 1.26449 |
| \(a_4\) | 1.25475 | 1.95156 |
| \(PL_1\) | 1.06950 | 0.123292 |
| \(PH_1\) | 0.0381284 | 0.0195498 |
| \(PrC_1\) | 0.558957 | 0.154239 |
| \(b_2\) | 1.20008 | 2.36588 |
| \(b_3\) | 0.902283 | 1.79162 |
| \(b_4\) | 1.70479 | 4.57516 |

No obstante, **\*\*ninguno resolvió completamente el compromiso entre calidad del ajuste y plausibilidad epidemiológica\*\***. F1 presenta \(I_{f0}\) prácticamente nulo y G alcanza los límites de sus tres condiciones iniciales.

## 5. Selección de candidatos y consideraciones

Se decidió conservar dos candidatos con propósitos diferentes.

**\*\*F1: candidato descriptivo.\*\*** En la recalibración con `weighted_coverage` presentó la menor función objetivo (0.04037759) y un MAPE global de 13.45 %. Sin embargo, mantiene una infección femenina inicial prácticamente nula, transmisión masculina elevada y progresiones que requieren justificación epidemiológica.

**\*\*G: candidato restringido.\*\*** Se conservó porque permite estudiar el comportamiento del modelo cuando las tres CI se limitan a dominios epidemiológicos propuestos. Con `weighted_coverage`, su objetivo fue 0.49335090 y el MAPE global 33.97 %; las tres condiciones iniciales alcanzaron límites activos.

E1 se mantiene como referencia para evaluar el efecto de ampliar los bloques de progresión, mientras que E2 y F2 documentan las consecuencias de restringir únicamente la infección femenina inicial.

Las principales limitaciones pendientes son:

\- Identificabilidad y compensación entre parámetros.

\- Plausibilidad de las tasas de transmisión y progresión.

\- Correspondencia entre los flujos del modelo y las observaciones SICAM.

\- Falta de información independiente sobre infección masculina y vacunación efectiva.

\- Ausencia de validación temporal independiente para E, F y G.

Los parámetros estimados por bloques representan tasas efectivas de ajuste y no demuestran por sí mismos cambios biológicos en los periodos considerados.

## 6. Conclusión

La calibración de Tr4 evolucionó desde ajustes de pocos parámetros hasta formulaciones con transmisión y progresión diferenciadas temporalmente, buscando reproducir simultáneamente las incidencias de HPV femenino, LSIL, HSIL y CC.

La ampliación de los bloques temporales y la recalibración con `weighted_coverage` permitieron ajustar las observaciones, especialmente en F1 (MAPE global 13.45 % frente a 33.97 % de G), pero no eliminaron las dificultades asociadas con las condiciones iniciales y la plausibilidad de las tasas.

Por ello, **\*\*F1 y G se conservaron como candidatos complementarios para continuar el análisis científico\*\***, sin considerarlos parametrizaciones epidemiológicas definitivas.

Las recalibraciones con `weighted_coverage` están en `results/Tr4/calibracion/F1/run_20261113_181039/` y `results/Tr4/calibracion/G/run_20261113_181039/`, mientras que los protocolos e informes históricos se conservan en `Archivo_docs/`.

## 7. Archivos&#x20;

Todos están bajo Archivo_docs/:

### 7.1 Antecedentes:**

tr4_retrospective_least_squares.md;

tr4_stage2_initial_conditions_identifiability.md;

tr4_stage2_discrepancy_diagnosis.md;

tr4_stage2_pl_calibration.md;

tr4_stage2_joint_least_squares.md;

tr4_stage2_constrained_calibration.md;

tr4_constant_progression_calibration.md;

tr4_joint_calibration_results.md;

tr4_time_varying_beta_results.md;

tr4_temporal_weighted_calibration_results.md;

tr4_time_varying_progression_results.md;

tr4_zero_initial_vaccination_results.md;

tr4_fixed_epidemiological_initial_conditions_results.md;

tr4_epidemiological_seed_time_varying_progression_results.md.


### 7.2 Experimentos principales:

[protocolo E]\(G:/Mi unidad/4 - Simulación/Python_HPV/Archivo_docs/tr4_four_transmission_blocks_experiment_E_protocol.md) y [resultados E]\(G:/Mi unidad/4 - Simulación/Python_HPV/Archivo_docs/tr4_four_transmission_blocks_experiment_E_results.md);

[resultados F]\(G:/Mi unidad/4 - Simulación/Python_HPV/Archivo_docs/tr4_four_progression_blocks_experiment_F_results.md);

[protocolo G]\(G:/Mi unidad/4 - Simulación/Python_HPV/Archivo_docs/tr4_joint_epidemiological_CI_experiment_G_protocol.md) y [resultados G]\(G:/Mi unidad/4 - Simulación/Python_HPV/Archivo_docs/tr4_joint_epidemiological_CI_experiment_G_results.md).