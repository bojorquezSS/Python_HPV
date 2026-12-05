# Tr4: CI epidemiológicas como semillas y progresiones variables desde 2019

## Lectura científica del experimento

**D mejora ligeramente la pérdida ponderada de B, pero no resuelve sus problemas epidemiológicos.** J_bal pasa de 0.1350065812 a 0.1325026657: reducción relativa de 1.8547 %. La concordancia de cambios interanuales permanece en 21/27, con los mismos resultados por indicador: HPV 6/7, LSIL 6/7, HSIL 4/7 y CC 5/6. Las curvas de B y D son próximas; la mayor separación frente a C combina la liberación de CI con la progresión temporal y no permite atribuirle el beneficio a b2.

Las semillas centrales no retienen a la solución cerca del estado bibliográfico. If0 pasa de 0.024 a 2.2232×10⁻²¹; L0 se reduce 54.52 % y H0 84.69 %. Los seis inicios, incluidos los tres que comienzan exactamente con las CI centrales, llevan If0 hacia la frontera: los valores finales van aproximadamente de 2.54×10⁻²⁸ a 1.27×10⁻¹⁹. Esa estabilidad numérica no convierte el cero en una estimación epidemiológica confiable. Indica que, bajo este operador de incidencia y los condicionantes vigentes, el ajuste favorece escaso stock inicial en If y obtiene flujos posteriores a partir de la transmisión y los reingresos por regresión. No se realizó una nueva descomposición de fuentes para atribuirles porcentajes.

El cambio temporal estimado es moderado: a2=1.09690 (+9.69 % en ambas betas) y b2=1.12317 (+12.32 % en las tres progresiones). Las tasas del segundo bloque son beta_f=0.01077883, beta_m=173.97119, PL=2.24254, PH=0.064651 y PrC=0.804303 años⁻¹. b2 no identifica cuál transición necesitaría un cambio ni demuestra que éste haya ocurrido biológicamente.

| Comparación ponderada B → D | B | D | Lectura |
|---|---:|---:|---|
| Aporte HPV a J_bal | 0.054451 | 0.053366 | Mejora pequeña |
| Aporte LSIL | 0.036737 | 0.034150 | Principal reducción por indicador |
| Aporte HSIL | 0.028127 | 0.026766 | Mejora ponderada; RMSE sin pesos empeora |
| Aporte CC | 0.015692 | 0.018220 | Empeora |
| Aporte 2016–2019 | 0.076771 | 0.069460 | Concentra la mejora |
| Aporte 2020–2021 | 0.043675 | 0.048204 | Empeora |
| Aporte 2022–2023 | 0.014560 | 0.014839 | Empeora ligeramente; también es ajuste |

LSIL 2016 sigue siendo una discrepancia marcada: 21 358.72 casos predichos frente a 10 798 observados (+97.80 %). En 2023 los errores de D son HPV +9.50 %, LSIL −7.15 %, HSIL −6.95 % y CC −8.74 %. El mejor objetivo agregado no significa una mejora uniforme de forma ni de magnitud; tampoco reproduce la caída pandémica y la recuperación de todos los indicadores.

Persisten tres tensiones relevantes. Primero, Im alcanza 32.93 % al cierre, frente a 34.03 % en B: disminuye sólo 1.11 puntos porcentuales y no queda resuelta su plausibilidad poblacional para HPV16. Segundo, Vf alcanza 90.58 % y termina en 85.18 %, muy próximo a B, aun partiendo de cero: eliminar el stock inicial no corrige el efecto acumulado del calendario vacunal aprobado. Tercero, las probabilidades de primera progresión anual son If→L 68.16 % en 2016 y 71.28 % en 2019; H→CC 46.04 % y 49.81 %, respectivamente. Se requieren fuentes externas y equivalencia clínica de los estados para defender esas magnitudes; el ajuste no las valida. Las observaciones de SICAM no miden directamente Im, Vf ni esas probabilidades.

La casi colinealidad local de beta_f y beta_m persiste: coseno de columnas del Jacobiano 0.999640; condición reescalada ≈1468 y dirección local más débil dominada por beta_m. Es un diagnóstico geométrico de los residuos, no una correlación posterior ni un intervalo. El coseno a2–b2 ≈0.409 no prueba identificación de ambos factores frente a combinaciones con otras tasas y CI. No se cambia beta_m para forzar una solución única.

**Recomendación para revisión:** conservar D como comprobación exploratoria de esta familia, sin declararlo estado de enlace históricamente alcanzable. Antes de añadir flexibilidad, resolver la correspondencia de If/L/H con las prevalencias bibliográficas y de los flujos con nuevos registros SICAM; contrastar la cobertura vacunal efectiva y obtener información masculina y de duración/progresión con riesgos competitivos. Cualquier modificación de condicionantes, restricciones, observación o parámetros requiere una decisión científica posterior; no se implementó aquí. El experimento no demuestra imposibilidad global de compatibilizar otros estados o tasas.

La primera generación del informe se interrumpió por una etiqueta ausente de C. Se conservaron los archivos parciales y el módulo original en reporting_attempt_01; reporting_source_revision.json registra la corrección exclusivamente de etiquetas. La búsqueda, los seis candidatos, sus verificaciones y la selección ya estaban terminados y no se repitieron. Las figuras y el informe se completaron desde los artefactos congelados, bloqueando explícitamente las funciones de simulación y optimización.

## Resultado y alcance

Se ejecutó **una única calibración nueva D de diez parámetros**, con If0/L0/H0 libres, Vf0=0 y factores compartidos a2 para transmisión y b2 para progresión desde 2019. El candidato numérico seleccionado procede de **alternative_large_CI_M3_rates**; convergencia conjunta: **True**. Las referencias A, B y C se copiaron con verificación SHA-256 y no se reajustaron. No se ejecutaron M4 ni reconstrucciones anteriores a 2016.

| Objetivo | A | B | C | D |
| --- | --- | --- | --- | --- |
| J_bal | 0.1350525 | 0.1350066 | 1.555997 | 0.1325027 |
| J_raw | 0.1281874 | 0.1281442 | 1.476053 | 0.1257474 |
| J_uniform | 0.2200524 | 0.2201828 | 1.316116 | 0.227715 |

D reduce J_bal frente a B en **1.8547 %**, y equivale a 0.085156 veces C. Son mínimos locales de búsquedas acotadas y pérdidas descriptivas; no verosimilitudes ni pruebas de significación. J_raw y J_uniform se registran sin seleccionar por ellos. Las 31 observaciones de 2016–2023 forman parte de todos los ajustes: **no existe validación independiente**.

**A**: M1 con CI libres y Vf0 positivo; **B**: M1 con CI libres y Vf0=0; **C**: M1 con CI centrales fijas y Vf0=0; **D**: nuevo ajuste con CI libres desde semillas centrales y progresiones por bloques. D añade b2 respecto a B; frente a C, libera tres CI y añade b2, por lo que la diferencia no puede atribuirse sólo a progresiones temporales. Los inicios de D también difieren de los de B: la comparación de óptimos locales incluye la búsqueda y no aísla una mejora causal del mecanismo.

## CI: semillas, valores estimados y balance

La función central calculate_initial_conditions(coverage=0.) aporta la semilla principal: If0=0.024, L0=0.05280×0.119=0.0062832 y H0=0.00230×0.312=0.0007176. Im0=0.05, Cf0=0.000318 y Vf0=0 permanecen condicionados. Sf0=1−If0−L0−H0−Cf0; Sm0=1−Im0. La cobertura cero sólo afecta al stock inicial local; el calendario de vacunación sigue activo desde 2016. Fuente, valores predeterminados y sustitución explícita: central_seed_source.json.

| Estado | Semilla central | D final | D − semilla | Diferencia % | Tratamiento |
| --- | --- | --- | --- | --- | --- |
| Sf | 0.9686812 | 0.9967143 | 0.02803311 | 2.893946 | population_balance |
| Vf | 0 | 0 | 0 | No definida: semilla cero | conditioned |
| If | 0.024 | 2.223231e-21 | -0.024 | -100 | estimated |
| L | 0.0062832 | 0.002857825 | -0.003425375 | -54.51641 | estimated |
| H | 0.0007176 | 0.0001098613 | -0.0006077387 | -84.69046 | estimated |
| Cf | 0.000318 | 0.000318 | 0 | 0 | conditioned |
| Sm | 0.95 | 0.95 | 0 | 0 | population_balance |
| Im | 0.05 | 0.05 | 0 | 0 | conditioned |

| Estado | A | B | C | D |
| --- | --- | --- | --- | --- |
| Sf | 0.9695223 | 0.9973029 | 0.9686812 | 0.9967143 |
| Vf | 0.0277756 | 0 | 0 | 0 |
| If | 1.21319e-21 | 2.057308e-23 | 0.024 | 2.223231e-21 |
| L | 0.002332213 | 0.002327358 | 0.0062832 | 0.002857825 |
| H | 5.186326e-05 | 5.177707e-05 | 0.0007176 | 0.0001098613 |
| Cf | 0.000318 | 0.000318 | 0.000318 | 0.000318 |
| Sm | 0.95 | 0.95 | 0.95 | 0.95 |
| Im | 0.05 | 0.05 | 0.05 | 0.05 |

Las prevalencias son **semillas, sin prior, penalización, residuo o límite artificial de proximidad**. No se conservaron fijas durante el bloque conjunto. If0 representa infección fuera de L/H; Bf0=If0+L0+H0. La semilla Bf0 es 0.0310008; la interpretación epidemiológica de las referencias no se convierte en un dato medido SICAM. El estado final no se declara históricamente alcanzable.

## Parámetros y ecuaciones

| Parámetro | A | B | C | D | Unidad |
| --- | --- | --- | --- | --- | --- |
| If0 | 1.21319e-21 | 2.057308e-23 | 0.024 | 2.223231e-21 | fraction |
| L0 | 0.002332213 | 0.002327358 | 0.0062832 | 0.002857825 | fraction |
| H0 | 5.186326e-05 | 5.177707e-05 | 0.0007176 | 0.0001098613 | fraction |
| beta_f1 | 0.01048295 | 0.01009827 | 0.007774463 | 0.009826668 | year^-1 |
| beta_m1 | 175.855 | 179.7306 | 35.96452 | 158.6032 | year^-1 |
| a2 | 1.03488 | 1.045431 | 2.222348 | 1.096896 | dimensionless |
| PL | 2.449667 | 2.451304 | 0.1260789 | 1.996611 | year^-1 |
| PH | 0.06607707 | 0.06610679 | 0.04678394 | 0.05756106 | year^-1 |
| PrC | 0.8432773 | 0.8437957 | 0.2348045 | 0.716099 | year^-1 |
| b2 | 1 | 1 | 1 | 1.123173 | dimensionless |

Los valores de b2=1 para A/B/C son equivalencias de parametrización, no estimaciones; las CI de C son fijas. D estima los diez componentes; PL/PH/PrC de esta tabla son los del primer bloque. Desde el inicio de 2019 se aplican a2=1.096896 a ambas betas y b2=1.123173 a las tres progresiones, tanto en las ocho ecuaciones como en los acumuladores. No se reinicia ningún estado. Las tasas y coeficientes completos por año figuran en rates_by_year.csv.

LSODA, quinquenio_15_19, constant_population_differentiated, eV=0.93, recuperaciones gamma_f=0.72/gamma_m=1.36 y regresiones rI=0.32/rL=0.22 años⁻¹ permanecen iguales. No se cambiaron las ecuaciones, el operador de observación, las fuentes centralizadas o los calendarios. Los acumulados son Pob_F(y) por la integral anual de qf, PL(t)If, PH(t)L y PrC(t)H; no stocks ni diferencias netas.

## Ajuste por indicador y periodo

| Modelo | Indicador | RMSE casos | MAPE % | Aporte J_bal |
| --- | --- | --- | --- | --- |
| reference_A | HPV_f | 4569.3 | 30.20 | 0.05459001 |
| reference_A | LSIL | 6228.2 | 27.88 | 0.03661362 |
| reference_A | HSIL | 1031.3 | 23.56 | 0.02810533 |
| reference_A | CC | 602.0 | 15.71 | 0.01574355 |
| reference_B | HPV_f | 4570.4 | 30.29 | 0.05445092 |
| reference_B | LSIL | 6237.9 | 27.93 | 0.03673716 |
| reference_B | HSIL | 1031.3 | 23.55 | 0.02812677 |
| reference_B | CC | 601.5 | 15.70 | 0.01569174 |
| reference_C | HPV_f | 6362.4 | 45.65 | 0.07733279 |
| reference_C | LSIL | 23282.1 | 98.76 | 0.8309535 |
| reference_C | HSIL | 2124.5 | 44.25 | 0.3475287 |
| reference_C | CC | 1422.5 | 31.04 | 0.3001822 |
| D_epidemiological_seed_M3 | HPV_f | 4570.5 | 30.54 | 0.05336601 |
| D_epidemiological_seed_M3 | LSIL | 6178.5 | 27.75 | 0.03415037 |
| D_epidemiological_seed_M3 | HSIL | 1057.0 | 24.07 | 0.02676626 |
| D_epidemiological_seed_M3 | CC | 644.5 | 17.27 | 0.01822002 |

| Modelo | Periodo | Aporte J_bal |
| --- | --- | --- |
| reference_A | 2016-2019 | 0.07681237 |
| reference_A | 2020-2021 | 0.04360686 |
| reference_A | 2022-2023 | 0.01463327 |
| reference_B | 2016-2019 | 0.07677132 |
| reference_B | 2020-2021 | 0.04367478 |
| reference_B | 2022-2023 | 0.01456048 |
| reference_C | 2016-2019 | 0.5582551 |
| reference_C | 2020-2021 | 0.06134527 |
| reference_C | 2022-2023 | 0.9363968 |
| D_epidemiological_seed_M3 | 2016-2019 | 0.06946 |
| D_epidemiological_seed_M3 | 2020-2021 | 0.04820396 |
| D_epidemiological_seed_M3 | 2022-2023 | 0.0148387 |

El objetivo es J_bal = suma_j suma_y [w_y/W_j] [(pred_yj−obs_yj)/s_j]² sobre los datos existentes, W_j=suma_y w_y de ese indicador. Las escalas son [17180.125, 27568.5, 4144.875, 3156.8571428571427]; pesos 1.0 / 0.3 / 1.5 en 2016–2019 / 2020–2021 / 2022–2023. Se conservan esas proporciones y la máscara de 31 datos. CC 2016 se muestra como predicción sin observación y no aporta residuo. No se incluyeron datos masculinos sintéticos.

Los CSV metrics_by_indicator_period y objective_period_contributions incluyen RMSE, MAE, MAPE, NRMSE ponderado y descomposición de J_bal. Los tres periodos de ponderación particionan el objetivo; las vistas 2016–2018 y 2019–2023 se solapan con ellos y no deben sumarse de nuevo. annual_comparison.csv y los CSV de cada modelo conservan errores anuales y observaciones originales. El menor peso pandémico no estima ni corrige subregistro. El supuesto de casos nuevos asociados a HPV16 procede de la investigadora; la definición operativa del registro sigue pendiente de verificación documental.

## Concordancia temporal y forma

| Modelo | Indicador | Signos concordantes | Pares | Indeterminados |
| --- | --- | --- | --- | --- |
| reference_A | HPV_f | 6 | 7 | 0 |
| reference_A | LSIL | 6 | 7 | 0 |
| reference_A | HSIL | 4 | 7 | 0 |
| reference_A | CC | 5 | 6 | 0 |
| reference_B | HPV_f | 6 | 7 | 0 |
| reference_B | LSIL | 6 | 7 | 0 |
| reference_B | HSIL | 4 | 7 | 0 |
| reference_B | CC | 5 | 6 | 0 |
| reference_C | HPV_f | 4 | 7 | 0 |
| reference_C | LSIL | 2 | 7 | 0 |
| reference_C | HSIL | 3 | 7 | 0 |
| reference_C | CC | 1 | 6 | 0 |
| D_epidemiological_seed_M3 | HPV_f | 6 | 7 | 0 |
| D_epidemiological_seed_M3 | LSIL | 6 | 7 | 0 |
| D_epidemiological_seed_M3 | HSIL | 4 | 7 | 0 |
| D_epidemiological_seed_M3 | CC | 5 | 6 | 0 |

Totales: reference_A: 21/27, reference_B: 21/27, reference_C: 10/27, D_epidemiological_seed_M3: 21/27. Las magnitudes de cambios y errores de crecimiento están en interannual_changes.csv. Un cambio menor que 7.189e-05 casos (dos veces la mayor diferencia normal/estricta) se clasifica indeterminado por precisión; no es una tolerancia epidemiológica. Coincidencia de signo no implica reproducir el tamaño de la caída o recuperación. Ningún año se empleó después para cambiar pesos o restricciones.

## Estados y plausibilidad epidemiológica

| Magnitud | A | B | C | D |
| --- | --- | --- | --- | --- |
| Im máximo % | 33.32255 | 34.03466 | 33.47957 | 32.92941 |
| Im cierre 2023 % | 33.32255 | 34.03466 | 16.33118 | 32.92941 |
| Vf máximo % | 90.76789 | 90.61479 | 89.9439 | 90.58278 |
| Vf cierre 2023 % | 85.31333 | 85.20703 | 84.73575 | 85.18156 |
| Bf cierre 2023 % | 0.3846065 | 0.3845278 | 0.2991814 | 0.3932894 |
| lambda_f rango | 0.0005241474–0.003615029 | 0.0005049137–0.003593054 | 0.0003887232–0.005089588 | 0.0004913334–0.003549405 |
| lambda_m rango | 0.4192517–0.6999411 | 0.4276034–0.722512 | 0.2391228–1.114929 | 0.4706846–0.6909682 |

Los rangos son extremos de la malla guardada, no intervalos de incertidumbre. El punto 2024.0 cierra 2023. Las fuerzas lambda_f=beta_f Im/Nm y lambda_m=beta_m(If+L+H)/Nf son tasas poblacionales; no probabilidades por pareja. La susceptibilidad efectiva es Sf+0.07Vf. Vf0=0 no asegura una acumulación posterior pequeña: el calendario aprobado mantiene tasas altas de vacunación al inicio del horizonte.

La aceptación epidemiológica no se deriva del J. Se deben revisar simultáneamente el alejamiento de las semillas, la prevalencia masculina, el stock vacunado y la rapidez de progresión. If0 pequeño puede compensar progresiones elevadas y fuentes posteriores de infección/regresión; no demuestra ausencia real de infección al inicio de 2016. Tampoco un salto b2 prueba un cambio biológico: detección, tamizaje y definición de diagnóstico pueden contribuir a la misma discrepancia observacional. No se añadieron factores de detección.

## Progresiones y riesgos competitivos

| Modelo | Año | Estado | Tasa | Tiempo local años | Progresión % | Recup./regresión % | Egreso % | Sin salida % |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| reference_A | 2016 | If | 2.449667 | 0.3131748 | 73.567 | 21.623 | 0.707 | 4.104 |
| reference_A | 2016 | L | 0.06607707 | 2.441911 | 5.422 | 26.256 | 1.939 | 66.383 |
| reference_A | 2016 | H | 0.8432773 | 0.920204 | 51.420 | 13.415 | 1.440 | 33.725 |
| reference_A | 2019 | If | 2.449667 | 0.3130568 | 73.541 | 21.615 | 0.747 | 4.098 |
| reference_A | 2019 | L | 0.06607707 | 2.434758 | 5.418 | 26.240 | 2.053 | 66.289 |
| reference_A | 2019 | H | 0.8432773 | 0.9191863 | 51.392 | 13.408 | 1.523 | 33.677 |
| reference_B | 2016 | If | 2.451304 | 0.3130143 | 73.583 | 21.613 | 0.707 | 4.097 |
| reference_B | 2016 | L | 0.06610679 | 2.441734 | 5.424 | 26.256 | 1.939 | 66.381 |
| reference_B | 2016 | H | 0.8437957 | 0.9197653 | 51.441 | 13.412 | 1.439 | 33.708 |
| reference_B | 2019 | If | 2.451304 | 0.3128964 | 73.557 | 21.605 | 0.746 | 4.091 |
| reference_B | 2019 | L | 0.06610679 | 2.434581 | 5.421 | 26.239 | 2.053 | 66.287 |
| reference_B | 2019 | H | 0.8437957 | 0.9187486 | 51.413 | 13.405 | 1.523 | 33.660 |
| reference_C | 2016 | If | 0.1260789 | 1.150064 | 8.422 | 48.094 | 1.578 | 41.907 |
| reference_C | 2016 | L | 0.04678394 | 2.562642 | 3.873 | 26.493 | 1.957 | 67.677 |
| reference_C | 2016 | H | 0.2348045 | 2.090988 | 18.662 | 17.485 | 1.878 | 61.974 |
| reference_C | 2019 | If | 0.1260789 | 1.148474 | 8.417 | 48.067 | 1.669 | 41.847 |
| reference_C | 2019 | L | 0.04678394 | 2.554765 | 3.871 | 26.477 | 2.072 | 67.581 |
| reference_C | 2019 | H | 0.2348045 | 2.085741 | 18.651 | 17.475 | 1.988 | 61.886 |
| D_epidemiological_seed_M3 | 2016 | If | 1.996611 | 0.3649569 | 68.161 | 24.580 | 0.804 | 6.455 |
| D_epidemiological_seed_M3 | 2016 | L | 0.05756106 | 2.49377 | 4.742 | 26.360 | 1.947 | 66.951 |
| D_epidemiological_seed_M3 | 2016 | H | 0.716099 | 1.042169 | 46.039 | 14.144 | 1.518 | 38.299 |
| D_epidemiological_seed_M3 | 2019 | If | 2.242539 | 0.3347639 | 71.282 | 22.886 | 0.791 | 5.041 |
| D_epidemiological_seed_M3 | 2019 | L | 0.064651 | 2.443241 | 5.305 | 26.257 | 2.054 | 66.384 |
| D_epidemiological_seed_M3 | 2019 | H | 0.8043027 | 0.9533396 | 49.811 | 13.625 | 1.548 | 35.016 |

La tabla completa progression_competing_risks.csv contiene 96 filas. Para una persona en If/L/H al inicio del año, con progresión p, recuperación/regresión r y df(u)=df0+s·u, S(u)=exp[−(p+r+df0)u−s·u²/2]. Se integra p·S(u) para la probabilidad de primera progresión, r·S(u) y df(u)·S(u) para los otros riesgos, más S(1) sin salida: suman uno. Es un cálculo de primera salida desde ese estado; no riesgo vital de cáncer ni probabilidad de cualquier progresión después de regresiones o reingresos. El tiempo 1/(p+r+df0) congela el riesgo inicial y no es duración total hasta CC. No se divide una tasa clínica de largo plazo por años para inventar un comparador anual.

## Identificabilidad y búsqueda

Condición del Jacobiano local reescalado: 1468.119; coseno de columnas beta_f–beta_m: 0.9996404; a2–b2: 0.4089865. Las columnas corresponden a los 31 residuos ponderados y diez parámetros físicos.

Se calculó un único Jacobiano local físico de 31×10 y su versión reescalada, con pasos unilaterales 0.001×max(|theta|,escala). Los parámetros próximos a cero requieren una interpretación de frontera. Ni el rango numérico completo, ni la convergencia, ni la similitud entre varios inicios demuestran identificación estructural. Se conservan matrices, pasos, valores singulares, cosenos y dirección más débil en identifiability.json. No hay intervalos, perfiles de verosimilitud, MCMC ni análisis amplio de sensibilidad.

Las compensaciones beta_f–beta_m, a2–b2 y CI–progresiones se examinan mediante este diagnóstico y los candidatos multistart; seis inicios no excluyen otros mínimos. Im0=0.05 sigue condicionando el reservorio masculino, y las CI no cuentan con observaciones de prevalencia en el objetivo.

| Inicio | J_bal búsqueda | Convergencia conjunta | Estado/motivo | Integraciones | Segundos |
| --- | --- | --- | --- | --- | --- |
| epidemiological_primary | 0.1325027 | True | `ftol` termination condition is satisfied. | 420 | 19.23 |
| epidemiological_numeric | 0.1325027 | True | `ftol` termination condition is satisfied. | 413 | 18.01 |
| epidemiological_M1B_rates | 0.1325027 | True | `ftol` termination condition is satisfied. | 208 | 9.50 |
| alternative_small_CI | 0.1325027 | True | `ftol` termination condition is satisfied. | 313 | 15.16 |
| alternative_half_CI | 0.1325027 | True | `ftol` termination condition is satisfied. | 341 | 15.02 |
| alternative_large_CI_M3_rates | 0.1325027 | True | `ftol` termination condition is satisfied. | 164 | 10.22 |

Se predeclararon seis inicios físicos en execution_contract.json: tres con las CI centrales exactas y tasas de C, numéricas originales o B; tres con CI a 0.1, 0.5 y 1.5 veces las centrales y tasas reproducibles, incluyendo únicamente tasas del M3 archivado en el último. Las CI optimizadas históricas no reemplazaron la semilla principal. Valores, etiquetas y hashes de fuentes quedaron congelados antes de optimizar en el [protocolo](tr4_epidemiological_seed_time_varying_progression_protocol.md).

Se reutilizó el optimizador M3: transformaciones simplex/log1p, trf, pérdida lineal, cotas de no negatividad y balance, diferencias finitas y escalas originales; ftol=xtol=1e-7 y gtol=1e-6. Bloques CI/tasas/conjunto de dimensiones 3/7/10, con límites de 10/15/80 evaluaciones. Las evaluaciones nfev no equivalen al número de integraciones: las aproximaciones del Jacobiano también consumen presupuesto. Hasta 1100 integraciones por inicio.

Búsqueda real: **1859/6600 integraciones**, **87.381/1320 segundos**; fallos numéricos: 0. Reserva: **22/120 integraciones**, **2.409/60 segundos**, incluyendo cinco trayectorias de pruebas, verificaciones estrictas y el Jacobiano local. Cada inicio conserva sus motivos de terminación, nfev/njev y bloques. Agotamiento no se etiqueta como convergencia; selección: admisibilidad y precisión, preferencia por convergencia conjunta, J_bal estricto y orden, sin preferencia por cercanía a las semillas. La selección es numérica y no implica aceptación epidemiológica.

## Verificaciones y preservación

Las ocho pruebas focalizadas pasaron: lectura central y semillas; diez parámetros y CI libres; idénticos 31 residuos; cambio exacto de 2019 en ecuaciones y flujos; equivalencia exacta con M1 para b2=1; continuidad, balances y Vf0 cero con vacunación durante 2016; acumuladores e integrales independientes; reproducibilidad y cachés separados. Se reprodujo C con sus parámetros congelados, sin optimizarlo. No se cambiaron pruebas históricas.

El candidato se verificó con LSODA rtol=1e-11/atol=1e-14 (búsqueda 1e-9/1e-12, paso máximo 0.2 años): error máximo de balance 2.44e-15, mínimo de estado 0, error de cuadratura normalizado 2.3e-14, continuidad de 2022 0. Los 128 extremos de acumulados de A/B/C/D coinciden con sus incidencias anuales, diferencia máxima 0 casos; cada acumulador empieza en cero cada año. Las probabilidades suman uno dentro de 1e-12.

Se verificó la conservación por SHA-256 de **2374 archivos históricos** y las copias A/B/C. No se modificaron SICAM, ecuaciones, prevalencias centrales, MATLAB, Tr6, Tr8 o resultados anteriores. No hubo integración anterior a 2016 ni calibraciones adicionales.

## Ubicación y figuras

Informe: `G:\Mi unidad\4 - Simulación\Python_HPV\docs\tr4_epidemiological_seed_time_varying_progression_results.md`

Resultados: `G:\Mi unidad\4 - Simulación\Python_HPV\results\tr4_epidemiological_seed_time_varying_progression\run_20261110_b73e60a2`

Figuras: `G:\Mi unidad\4 - Simulación\Python_HPV\results\tr4_epidemiological_seed_time_varying_progression\run_20261110_b73e60a2\figures`

| Archivo PNG | Contenido |
| --- | --- |
| annual_incidence_A_B_C_D_SICAM.png | Incidencias anuales de A, B, C y D frente a SICAM. |
| interannual_changes_A_B_C_D.png | Cambios interanuales de los cuatro candidatos y de los registros. |
| HPV_f_annual_accumulation_A_B_C_D.png | HPV femenino: acumulación intranual en ocho paneles; totales SICAM sin trayectoria mensual inventada. |
| LSIL_annual_accumulation_A_B_C_D.png | LSIL: acumulación intranual en ocho paneles; totales SICAM sin trayectoria mensual inventada. |
| HSIL_annual_accumulation_A_B_C_D.png | HSIL: acumulación intranual en ocho paneles; totales SICAM sin trayectoria mensual inventada. |
| CC_annual_accumulation_A_B_C_D.png | CC: acumulación intranual en ocho paneles; totales SICAM sin trayectoria mensual inventada. |
| eight_compartments_A_B_C_D.png | Evolución de los ocho compartimentos de los cuatro candidatos. |
| forces_of_infection_A_B_C_D.png | Fuerzas de infección femenina y masculina. |
| vaccination_effective_susceptibility_A_B_C_D.png | Evolución de Vf y susceptibilidad efectiva femenina. |
| transmission_by_period_A_B_C_D.png | Coeficientes de transmisión de ambos sexos por periodo. |
| progression_rates_by_period_A_B_C_D.png | PL, PH y PrC por periodo; escalones sin reinicialización de estados. |
| competitive_progression_probabilities_A_B_C_D.png | Probabilidades anuales de progresión con recuperación/regresión y salida demográfica. |
| epidemiological_seeds_vs_estimated_CI_D.png | Comparación de If0, L0 y H0 centrales con los valores finales libres de D. |

Se generaron las trece figuras; ninguna categoría solicitada quedó omitida. En Visual Studio Code: **Ctrl+P**, pegar la ruta completa del PNG y pulsar Enter. Para el informe, abrir el Markdown y usar **Ctrl+Shift+V**. La línea de 2019 muestra el cambio de tasas y los fondos los periodos de ponderación; 2022–2023 también se ajustaron. En los paneles de acumulación, SICAM es sólo una línea de total anual observado, nunca una trayectoria mensual. CC 2016 dice «Sin observación SICAM».

### Incidencias anuales de A, B, C y D frente a SICAM.

![Incidencias anuales de A, B, C y D frente a SICAM.](../results/tr4_epidemiological_seed_time_varying_progression/run_20261110_b73e60a2/figures/annual_incidence_A_B_C_D_SICAM.png)

### Cambios interanuales de los cuatro candidatos y de los registros.

![Cambios interanuales de los cuatro candidatos y de los registros.](../results/tr4_epidemiological_seed_time_varying_progression/run_20261110_b73e60a2/figures/interannual_changes_A_B_C_D.png)

### HPV femenino: acumulación intranual en ocho paneles; totales SICAM sin trayectoria mensual inventada.

![HPV femenino: acumulación intranual en ocho paneles; totales SICAM sin trayectoria mensual inventada.](../results/tr4_epidemiological_seed_time_varying_progression/run_20261110_b73e60a2/figures/HPV_f_annual_accumulation_A_B_C_D.png)

### LSIL: acumulación intranual en ocho paneles; totales SICAM sin trayectoria mensual inventada.

![LSIL: acumulación intranual en ocho paneles; totales SICAM sin trayectoria mensual inventada.](../results/tr4_epidemiological_seed_time_varying_progression/run_20261110_b73e60a2/figures/LSIL_annual_accumulation_A_B_C_D.png)

### HSIL: acumulación intranual en ocho paneles; totales SICAM sin trayectoria mensual inventada.

![HSIL: acumulación intranual en ocho paneles; totales SICAM sin trayectoria mensual inventada.](../results/tr4_epidemiological_seed_time_varying_progression/run_20261110_b73e60a2/figures/HSIL_annual_accumulation_A_B_C_D.png)

### CC: acumulación intranual en ocho paneles; totales SICAM sin trayectoria mensual inventada.

![CC: acumulación intranual en ocho paneles; totales SICAM sin trayectoria mensual inventada.](../results/tr4_epidemiological_seed_time_varying_progression/run_20261110_b73e60a2/figures/CC_annual_accumulation_A_B_C_D.png)

### Evolución de los ocho compartimentos de los cuatro candidatos.

![Evolución de los ocho compartimentos de los cuatro candidatos.](../results/tr4_epidemiological_seed_time_varying_progression/run_20261110_b73e60a2/figures/eight_compartments_A_B_C_D.png)

### Fuerzas de infección femenina y masculina.

![Fuerzas de infección femenina y masculina.](../results/tr4_epidemiological_seed_time_varying_progression/run_20261110_b73e60a2/figures/forces_of_infection_A_B_C_D.png)

### Evolución de Vf y susceptibilidad efectiva femenina.

![Evolución de Vf y susceptibilidad efectiva femenina.](../results/tr4_epidemiological_seed_time_varying_progression/run_20261110_b73e60a2/figures/vaccination_effective_susceptibility_A_B_C_D.png)

### Coeficientes de transmisión de ambos sexos por periodo.

![Coeficientes de transmisión de ambos sexos por periodo.](../results/tr4_epidemiological_seed_time_varying_progression/run_20261110_b73e60a2/figures/transmission_by_period_A_B_C_D.png)

### PL, PH y PrC por periodo; escalones sin reinicialización de estados.

![PL, PH y PrC por periodo; escalones sin reinicialización de estados.](../results/tr4_epidemiological_seed_time_varying_progression/run_20261110_b73e60a2/figures/progression_rates_by_period_A_B_C_D.png)

### Probabilidades anuales de progresión con recuperación/regresión y salida demográfica.

![Probabilidades anuales de progresión con recuperación/regresión y salida demográfica.](../results/tr4_epidemiological_seed_time_varying_progression/run_20261110_b73e60a2/figures/competitive_progression_probabilities_A_B_C_D.png)

### Comparación de If0, L0 y H0 centrales con los valores finales libres de D.

![Comparación de If0, L0 y H0 centrales con los valores finales libres de D.](../results/tr4_epidemiological_seed_time_varying_progression/run_20261110_b73e60a2/figures/epidemiological_seeds_vs_estimated_CI_D.png)

## Revisión pendiente

Este candidato se conserva como resultado descriptivo exploratorio. Corresponde revisar sus compensaciones y plausibilidad antes de autorizar otro experimento. No se presenta como estado de enlace histórico definitivo. Se detiene la ejecución después de D y su comparación A/B/C.
