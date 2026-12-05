# Tr4 — Resultados de calibración conjunta y validación temporal

Fecha del estudio: 9 de noviembre de 2026. Informe generado exclusivamente desde artefactos guardados; no vuelve a integrar, optimizar ni seleccionar parámetros usando validación.

## 1. Resultado y alcance

Candidata seleccionada: **numeric_seed_5**. Objetivo de entrenamiento registrado: **J=0.17912877**. La candidata seleccionada tiene convergencia declarada.

**Dictamen científico del primer experimento.** El procedimiento funciona y permite estimar un candidato sin utilizar los ocho objetivos reservados, pero esta configuración todavía no ofrece una calibración epidemiológicamente convincente que siga las trayectorias SICAM de validación. En 2022–2023 subestima sistemáticamente los cuatro indicadores y entre esos años predice descensos donde los cuatro conteos registrados aumentan. Las alertas clínicas principales son `If0≈0`, un reservorio masculino HPV16 elevado no observado y una probabilidad de primera salida H→CC de aproximadamente 49.8% en un año bajo las tasas iniciales congeladas. El candidato numérico se conserva para mostrar estas limitaciones, no se acepta como una estimación biológica validada.

Se ejecutaron seis inicios con 1796 simulaciones de entrenamiento en 30.87 segundos, dentro del límite de 3000/600 s. Cuatro finales del bloque conjunto declararon convergencia y dos alcanzaron su límite de evaluaciones. Las comprobaciones estrictas y los diagnósticos focalizados utilizaron otras 18 integraciones en 0.49 segundos, dentro de su presupuesto compartido de 120/60 s. No se ejecutaron nuevos ajustes después de congelar la selección. Este J usa otra ventana y otra escala que los ejercicios históricos; no debe compararse directamente con sus valores de función objetivo.

Regla de selección registrada: Admissible, numerically verified joint-block converged candidates first; lowest training objective within that category; otherwise lowest admissible training objective explicitly provisional; deterministic seed-order tie break. Clinical problems are reported, not converted to new post-hoc thresholds..

El menor J finito registrado es 0.17912877, de `numeric_seed_5` (convergencia declarada: Sí). El menor J entre registros declarados convergidos es 0.17912877, de `numeric_seed_5`. Estos extremos describen el multistart guardado. La selección final aplica además sus verificaciones estrictas de precisión y utiliza su J reevaluado; un registro finito no queda aprobado numéricamente por figurar en estas tablas. Un final que agotó el presupuesto y un mínimo declarado convergido se distinguen expresamente; ninguno acredita un mínimo global.

Entrenamiento: 2016–2021, 23 celdas femeninas registradas. Validación temporal: 2022–2023, 8 celdas. CC 2016 no es una observación y está excluido. Los datos masculinos sintéticos no cuentan como observaciones. Las incidencias HPV16/lesiones se interpretan conforme al supuesto científico de la investigadora; la definición operativa y tipificación documental originales siguen siendo limitaciones.

El diagnóstico no asigna plausibilidad epidemiológica por defecto a una candidata de bajo error. Las CI estimadas no son prevalencias observadas y las referencias bibliográficas son preliminares. `Im0=0.05` permanece condicionado: separar ambas betas o alcanzar un rango numérico completo no elimina esa dependencia externa.

## 2. Configuración, parámetros y condiciones iniciales

Se mantienen las ocho ecuaciones de Tr4, vacunación `quinquenio_15_19`, demografía `constant_population_differentiated` e integración LSODA. El artefacto de configuración es la referencia para calendario, tolerancias, objetivo, condicionantes y presupuesto:

| Campo | Configuración registrada |
| --- | --- |
| names | ["If0", "L0", "H0", "beta_f", "beta_m", "PL", "PH", "PrC"] |
| conditioning.vf0 | 0.027775595742206824 |
| conditioning.cf0 | 0.00031800000000000003 |
| conditioning.im0 | 0.05 |
| conditioning.gamma_f | 0.72 |
| conditioning.gamma_m | 1.36 |
| conditioning.r_I | 0.32 |
| conditioning.r_L | 0.22 |
| conditioning.eV | 0.93 |
| budget.starts | 6 |
| budget.max_simulations | 3000 |
| budget.max_seconds | 600.0 |
| budget.simulations_per_start | 450 |
| budget.block_nfev | [10, 15, 35] |
| budget.strict_seconds | 60.0 |
| budget.diagnostic_max_simulations | 120 |
| seeds | [{"label": "bibliographic_CI_numeric_rates", "theta": [0.024, 0.0062832, 0.0007176, 0.1, 1.0, 0.1, 0.1, 0.1]}, {"label": "numeric_seed_1", "theta": [0.005587975618270032, 0.004935477926801468, 0.0010601417938070768, 0.1160402063619029, 9.347092861539549, 0.22394959185012633, 0.3576016106566574, 0.12474559339022442]}, {"label": "numeric_seed_2", "theta": [0.00562688597968589, 0.002214724204476384, 8.341330571056236e-05, 0.16287729440890975, 15.201821325326467, 0.14811834472885677, 0.31369536913172497, 0.0393042207952169]}, {"label": "numeric_seed_3", "theta": [0.011710301890918106, 0.00556531834192773, 0.0010031210272434127, 0.17390507901240326, 0.33742585644507883, 0.09080839624504113, 0.06295714588570378, 0.0690673899223566]}, {"label": "numeric_seed_4", "theta": [0.0033657032254495066, 0.0032961864451482863, 0.00023917140567781934, 0.09802245201249511, 4.225063838223105, 0.13958605301324956, 0.04231379913628981, 0.033626503533586184]}, {"label": "numeric_seed_5", "theta": [0.0141826916678933, 0.0008600988613730665, 0.00018052867267488596, 0.2996860134256662, 16.6864864165688, 0.039084689528213014, 0.05440911830222494, 0.010220074628043405]}] |
| rng_seed | 20261109 |
| method | least_squares/trf; LSODA |
| training_years | [2016, 2021] |
| validation_years | [2022, 2023] |
| training_observations | 23 |
| validation_observations | 8 |
| selection_rule | Admissible, numerically verified joint-block converged candidates first; lowest training objective within that category; otherwise lowest admissible training objective explicitly provisional; deterministic seed-order tie break. Clinical problems are reported, not converted to new post-hoc thresholds. |
| loss | linear |
| weights_per_indicator | [1, 1, 1, 1] |
| metric_units.MAPE | fraction |
| metric_units.relative_error | fraction |
| metric_units.NRMSE | RMSE / training mean |
| metric_units.NMAE | MAE / training mean |
| objective | sum_j mean_y(((prediction-observed)/training_mean_j)^2), 23 training cells |
| rate_upper_bounds | none; nonnegative mathematical domain |
| coordinate_scales | [0.01, 0.005, 0.001, 1.0, 1.0, 1.0, 1.0, 1.0] |
| rate_encoding_scales | [0.1, 1.0, 0.1, 0.1, 0.05] |
| versions.python | 3.13.16 |
| versions.numpy | 2.5.4 |
| versions.scipy | 1.18.1 |
| rtol | 1e-09 |
| atol | 1e-12 |
| vaccination_population | quinquenio_15_19 |
| demography_mode | constant_population_differentiated |
| created_utc | 2026-11-09T19:42:57.521059+00:00 |

Parámetros seleccionados:

| Parámetro | Valor | Unidad |
| --- | --- | --- |
| If0 | 5.1302469e-20 | Cantidad normalizada |
| L0 | 0.0046596152 | Cantidad normalizada |
| H0 | 2.7005722e-05 | Cantidad normalizada |
| beta_f | 0.011103728 | año⁻¹ |
| beta_m | 102.50521 | año⁻¹ |
| PL | 1.1997657 | año⁻¹ |
| PH | 0.044413918 | año⁻¹ |
| PrC | 0.80257958 | año⁻¹ |

Estado inicial guardado; `Sf0` y `Sm0` proceden de los balances:

| Compartimento | Cantidad normalizada |
| --- | --- |
| Sf | 0.96721978 |
| Vf | 0.027775596 |
| If | 5.1302469e-20 |
| L | 0.0046596152 |
| H | 2.7005722e-05 |
| Cf | 0.000318 |
| Sm | 0.95 |
| Im | 0.05 |

Contraste de las CI libres con referencias bibliográficas, sin convertir estas en observaciones exactas:

| CI | Referencia preliminar | Seleccionada |
| --- | --- | --- |
| If0 | 0.024 | 5.1302469e-20 |
| L0 | 0.0062832 | 0.0046596152 |
| H0 | 0.0007176 | 2.7005722e-05 |

`Vf0`, `Cf0`, `Im0` y las tasas externas permanecen condicionadas según `configuration.json`; esta decisión corresponde al presente experimento y no excluye su estimación en etapas posteriores. El estado normalizado no debe multiplicarse por una población y presentarse como nuevos casos anuales.

## 3. Ajuste de entrenamiento y evaluación de validación

Objetivo principal: sum_j mean_y(((prediction-observed)/training_mean_j)^2), 23 training cells. RMSE y MAE se reproducen de los artefactos; NRMSE y NMAE son divisiones por las medias observadas del entrenamiento, conservadas en validación. MAPE y máximo error relativo de estas tablas se calculan en porcentaje desde el CSV, sin utilizar CC 2016. Las escalas guardadas son:

| Indicador | n entrenamiento | Escala, casos |
| --- | --- | --- |
| HPV_f | 6 | 17903.833 |
| LSIL | 6 | 25783.833 |
| HSIL | 6 | 3803.1667 |
| CC | 5 | 2797.2 |

### Entrenamiento 2016–2021

| Indicador | n | RMSE, casos | MAE, casos | NRMSE | NMAE | MAPE, % | Máx. error relativo absoluto, % |
| --- | --- | --- | --- | --- | --- | --- | --- |
| HPV_f | 6 | 5033.583 | 3831.1753 | 0.28114555 | 0.21398631 | 25.163009 | 59.861873 |
| LSIL | 6 | 6137.7851 | 5395.5074 | 0.23804781 | 0.20925932 | 30.283938 | 85.400321 |
| HSIL | 6 | 659.05701 | 480.31602 | 0.17329165 | 0.12629371 | 15.944107 | 58.084408 |
| CC | 5 | 323.66871 | 251.69427 | 0.11571168 | 0.08998079 | 9.7313943 | 27.807557 |

### Validación 2022–2023

| Indicador | n | RMSE, casos | MAE, casos | NRMSE | NMAE | MAPE, % | Máx. error relativo absoluto, % |
| --- | --- | --- | --- | --- | --- | --- | --- |
| HPV_f | 2 | 3496.2194 | 3351.5452 | 0.1952777 | 0.18719707 | 22.014136 | 27.33888 |
| LSIL | 2 | 12039.451 | 11979.204 | 0.46693799 | 0.46460137 | 36.319745 | 39.110337 |
| HSIL | 2 | 2206.273 | 2193.0432 | 0.58011473 | 0.57663611 | 42.316767 | 45.714441 |
| CC | 2 | 1615.3248 | 1607.9621 | 0.57747919 | 0.57484702 | 39.586198 | 42.632821 |

![annual_incidence](<../results/tr4_joint_calibration/run_20261109_1c0e0fe1/figures/annual_incidence.png>)

[PNG](<../results/tr4_joint_calibration/run_20261109_1c0e0fe1/figures/annual_incidence.png>) · [PDF](<../results/tr4_joint_calibration/run_20261109_1c0e0fe1/figures/annual_incidence.pdf>)

La línea vertical marca el inicio de validación. Los puntos son conteos registrados; las curvas representan integrales anuales de flujos sobre la trayectoria. La predicción CC 2016, si aparece, carece de observación comparable y no participa en el objetivo.

Resultados por año e indicador; error firmado = predicción − observación:

| Año | Fase | Indicador | Observado | Predicho | Error firmado | Error absoluto | Error relativo, % |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 2016 | Entrenamiento | HPV_f | 27319 | 28946.298 | 1627.2978 | 1627.2978 | 5.9566521 |
| 2016 | Entrenamiento | LSIL | 10798 | 20019.527 | 9221.5267 | 9221.5267 | 85.400321 |
| 2016 | Entrenamiento | HSIL | 4317 | 4180.5115 | -136.48852 | 136.48852 | -3.1616521 |
| 2016 | Entrenamiento | CC | — | 1548.18 | — | — | — |
| 2017 | Entrenamiento | HPV_f | 22360 | 25841.412 | 3481.4122 | 3481.4122 | 15.569822 |
| 2017 | Entrenamiento | LSIL | 35321 | 33666.465 | -1654.5352 | 1654.5352 | -4.684282 |
| 2017 | Entrenamiento | HSIL | 4052 | 4002.7424 | -49.257615 | 49.257615 | -1.2156371 |
| 2017 | Entrenamiento | CC | 2544 | 2565.2891 | 21.289121 | 21.289121 | 0.83683654 |
| 2018 | Entrenamiento | HPV_f | 18316 | 16287.155 | -2028.8447 | 2028.8447 | -11.076898 |
| 2018 | Entrenamiento | LSIL | 32592 | 30370.775 | -2221.2247 | 2221.2247 | -6.8152452 |
| 2018 | Entrenamiento | HSIL | 3865 | 3973.5165 | 108.51645 | 108.51645 | 2.8076701 |
| 2018 | Entrenamiento | CC | 3043 | 2911.7705 | -131.22948 | 131.22948 | -4.3125034 |
| 2019 | Entrenamiento | HPV_f | 22393 | 11624.797 | -10768.203 | 10768.203 | -48.087362 |
| 2019 | Entrenamiento | LSIL | 34019 | 26048.054 | -7970.9463 | 7970.9463 | -23.430866 |
| 2019 | Entrenamiento | HSIL | 4609 | 3790.3303 | -818.66973 | 818.66973 | -17.762415 |
| 2019 | Entrenamiento | CC | 3203 | 2972.0446 | -230.95537 | 230.95537 | -7.2105954 |
| 2020 | Entrenamiento | HPV_f | 6686 | 10688.365 | 4002.3648 | 4002.3648 | 59.861873 |
| 2020 | Entrenamiento | LSIL | 15929 | 23297.679 | 7368.6794 | 7368.6794 | 46.259523 |
| 2020 | Entrenamiento | HSIL | 2231 | 3526.8631 | 1295.8631 | 1295.8631 | 58.084408 |
| 2020 | Entrenamiento | CC | 2246 | 2870.5577 | 624.55774 | 624.55774 | 27.807557 |
| 2021 | Entrenamiento | HPV_f | 10349 | 11427.929 | 1078.9293 | 1078.9293 | 10.425445 |
| 2021 | Entrenamiento | LSIL | 26044 | 22107.868 | -3936.1318 | 3936.1318 | -15.113392 |
| 2021 | Entrenamiento | HSIL | 3745 | 3271.8993 | -473.10066 | 473.10066 | -12.632862 |
| 2021 | Entrenamiento | CC | 2950 | 2699.5604 | -250.43962 | 250.43962 | -8.4894788 |
| 2022 | Validación | HPV_f | 14118 | 11761.792 | -2356.2084 | 2356.2084 | -16.689393 |
| 2022 | Validación | LSIL | 32140 | 21363.73 | -10776.27 | 10776.27 | -33.529152 |
| 2022 | Validación | HSIL | 5015 | 3063.2075 | -1951.7925 | 1951.7925 | -38.919092 |
| 2022 | Validación | CC | 3979 | 2525.0904 | -1453.9096 | 1453.9096 | -36.539574 |
| 2023 | Validación | HPV_f | 15900 | 11553.118 | -4346.8819 | 4346.8819 | -27.33888 |
| 2023 | Validación | LSIL | 33705 | 20522.861 | -13182.139 | 13182.139 | -39.110337 |
| 2023 | Validación | HSIL | 5325 | 2890.706 | -2434.294 | 2434.294 | -45.714441 |
| 2023 | Validación | CC | 4133 | 2370.9855 | -1762.0145 | 1762.0145 | -42.632821 |

La validación contiene solo dos años. Su resultado no demuestra generalización a otras poblaciones, estabilidad de parámetros ni efectos causales de vacunación. La caída de 2020 está en entrenamiento; el modelo la suaviza y sobreestima ese año en las cuatro series, sin que se hayan introducido parámetros para forzar su reproducción. También subestima el repunte HPV de 2019 y sobreestima LSIL 2016. El error de entrenamiento no es uniforme.

Las variaciones de los conteos anuales, calculadas sin modificar la simulación, muestran:

| Indicador | SICAM 2021→2022, % | Modelo 2021→2022, % | SICAM 2022→2023, % | Modelo 2022→2023, % |
| --- | ---: | ---: | ---: | ---: |
| HPV femenino | 36.42 | 2.92 | 12.62 | −1.77 |
| LSIL | 23.41 | −3.37 | 4.87 | −3.94 |
| HSIL | 33.91 | −6.38 | 6.18 | −5.63 |
| CC | 34.88 | −6.46 | 3.87 | −6.10 |

La transición 2021→2022 cruza el corte temporal; 2022→2023 es la única variación interna de validación por indicador. La concordancia es 1/4 al cruzar el corte y 0/4 dentro del periodo reservado. Esto describe una discrepancia de forma además del sesgo de magnitud; no es una prueba de tendencia con potencia suficiente para generalizar.

## 4. Trayectorias y lectura epidemiológica

![compartment_stocks](<../results/tr4_joint_calibration/run_20261109_1c0e0fe1/figures/compartment_stocks.png>)

[PNG](<../results/tr4_joint_calibration/run_20261109_1c0e0fe1/figures/compartment_stocks.png>) · [PDF](<../results/tr4_joint_calibration/run_20261109_1c0e0fe1/figures/compartment_stocks.pdf>)

Estos ocho paneles muestran stocks normalizados con escalas propias. No son incidencias SICAM ni observaciones adicionales. Las trayectorias masculinas y vacunales son resultados condicionados del modelo.

Diagnósticos epidemiológicos guardados:

| Cantidad | Valor |
| --- | --- |
| Bf0 | 0.0046866209 |
| lambda_f0 | 0.00055518641 |
| lambda_m0 | 0.48040308 |
| Permanencia inicial If, años | 0.51461403 |
| Permanencia inicial L, años | 2.5783019 |
| Permanencia inicial H, años | 0.95600664 |
| Primera salida progresiva desde If en 1 año | 0.5289749 |
| Primera salida progresiva desde L en 1 año | 0.036814318 |
| Primera salida progresiva desde H en 1 año | 0.49770285 |

`Bf0=If0+L0+H0` es la carga femenina inicial compuesta del modelo, no una prevalencia conjunta observada. Las fuerzas de infección iniciales `lambda_f0` y `lambda_m0` están en año⁻¹.

Las tasas están en año⁻¹. La permanencia inicial en If/L/H corresponde al inverso de la suma de todos sus riesgos de salida bajo las tasas iniciales; no es el tiempo total hasta cáncer. La probabilidad de primera salida progresiva en un año considera riesgos competitivos con esas tasas congeladas; no es un riesgo vital ni una probabilidad de toda la cadena con regresiones. Las betas son coeficientes: sus fuerzas de infección y los estados que las multiplican también deben examinarse.

Diagnósticos adicionales, reproducidos sin clasificación clínica automática:

| Campo | Valor registrado |
| --- | --- |
| interpretation | Numerical candidate conditional on Im0 and external recovery/regression. No hard clinical cutoff was invented; first-exit times are not lifetime cancer risks. |
| clinical_success_not_implied | Sí |

Una comparación clínica exige compatibilidad entre HPV16, HSIL agregado, CIN2/CIN3, edades y atención/tratamiento. El ajuste no resuelve esas diferencias ni transforma un límite operativo en una cota clínica. El diagnóstico científico previo documenta estas limitaciones.

## 5. Inicios, presupuesto, límites y familias de candidatas

| Etiqueta | J entrenamiento | Convergió | Agotó presupuesto | Estado | nfev | Simulaciones registradas | Máscara de coordenadas | Límites físicos registrados |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| bibliographic_CI_numeric_rates | 0.17913966 | No | Sí | 0 | 58 | 357 | [-1, 0, 0, 0, 0, 0, 0, 0] | No registrado |
| numeric_seed_1 | 0.17912882 | Sí | No | 2 | 47 | 271 | [-1, 0, 0, 0, 0, 0, 0, 0] | No registrado |
| numeric_seed_2 | 0.17912877 | Sí | No | 2 | 43 | 258 | [-1, 0, 0, 0, 0, 0, 0, 0] | No registrado |
| numeric_seed_3 | 0.17982807 | No | Sí | 0 | 55 | 348 | [-1, 0, 0, 0, 0, 0, 0, 0] | No registrado |
| numeric_seed_4 | 0.17912878 | Sí | Sí | 2 | 51 | 298 | [-1, 0, 0, 0, 0, 0, 0, 0] | No registrado |
| numeric_seed_5 | 0.17912877 | Sí | No | 2 | 45 | 264 | [-1, 0, 0, 0, 0, 0, 0, 0] | No registrado |

Mensajes de terminación y registros por bloques:

| Etiqueta | Mensaje | Bloques registrados |
| --- | --- | --- |
| bibliographic_CI_numeric_rates | The maximum number of function evaluations is exceeded. | [{"label": "A_CI", "indices": [0, 1, 2], "theta_initial": [0.024, 0.0062832, 0.0007176, 0.1, 1.0, 0.1, 0.1, 0.1], "theta": [0.014824649638832354, 0.0014437740813265164, 0.0021824030284460835, 0.1, 1.0, 0.1, 0.1, 0.10000000000000003], "J": 1.665922991363065, "success": true, "status": 1, "message": "`gtol` termination condition is satisfied.", "nfev": 8, "njev": 8, "optimality": 6.387173077182451e-07, "active_mask": [0, 0, 0], "actual_simulations": 32, "elapsed_seconds": 0.521583899972029, "budget_exhausted": false, "numerical_failure": false}, {"label": "B_rates", "indices": [3, 4, 5, 6, 7], "theta_initial": [0.014824649638832354, 0.0014437740813265164, 0.0021824030284460835, 0.1, 1.0, 0.1, 0.1, 0.10000000000000003], "theta": [0.014824649638832354, 0.0014437740813265164, 0.0021824030284460835, 0.006341962155151522, 95.58075744137967, 0.15255874248134443, 0.07740520846577599, 0.10033890099819794], "J": 0.9545272650065432, "success": false, "status": 0, "message": "The maximum number of function evaluations is exceeded.", "nfev": 15, "njev": 12, "optimality": 0.006315593729493543, "active_mask": [0, 0, 0, 0, 0], "actual_simulations": 74, "elapsed_seconds": 1.2483408000553027, "budget_exhausted": true, "numerical_failure": false}, {"label": "C_joint", "indices": [0, 1, 2, 3, 4, 5, 6, 7], "theta_initial": [0.014824649638832354, 0.0014437740813265164, 0.0021824030284460835, 0.006341962155151522, 95.58075744137967, 0.15255874248134443, 0.07740520846577599, 0.10033890099819794], "theta": [3.376082606409637e-25, 0.0046528180089011545, 3.6086279210396245e-05, 0.011226489778748641, 100.98008861227503, 1.2011720456219155, 0.04447732651080153, 0.7872466540589939], "J": 0.1791396601907355, "success": false, "status": 0, "message": "The maximum number of function evaluations is exceeded.", "nfev": 35, "njev": 27, "optimality": 0.008909674839526857, "active_mask": [-1, 0, 0, 0, 0, 0, 0, 0], "actual_simulations": 251, "elapsed_seconds": 4.303564099944197, "budget_exhausted": true, "numerical_failure": false}] |
| numeric_seed_1 | `ftol` termination condition is satisfied. | [{"label": "A_CI", "indices": [0, 1, 2], "theta_initial": [0.005587975618270032, 0.004935477926801468, 0.0010601417938070768, 0.1160402063619029, 9.347092861539549, 0.22394959185012633, 0.3576016106566574, 0.12474559339022442], "theta": [3.202184440316404e-15, 0.0002839794146331384, 0.00102567877520746, 0.11604020636190288, 9.34709286153955, 0.22394959185012633, 0.35760161065665735, 0.12474559339022445], "J": 1.9350516733814984, "success": true, "status": 1, "message": "`gtol` termination condition is satisfied.", "nfev": 10, "njev": 10, "optimality": 9.252075344051855e-07, "active_mask": [-1, 0, 0], "actual_simulations": 40, "elapsed_seconds": 0.6844200999476016, "budget_exhausted": false, "numerical_failure": false}, {"label": "B_rates", "indices": [3, 4, 5, 6, 7], "theta_initial": [3.202184440316404e-15, 0.0002839794146331384, 0.00102567877520746, 0.11604020636190288, 9.34709286153955, 0.22394959185012633, 0.35760161065665735, 0.12474559339022445], "theta": [3.202184440316404e-15, 0.0002839794146331384, 0.00102567877520746, 0.032971948174425614, 55.061786965973, 2.7843086901175065, 0.08387626148836674, 0.26055281940373076], "J": 0.44087452858487935, "success": true, "status": 2, "message": "`ftol` termination condition is satisfied.", "nfev": 7, "njev": 7, "optimality": 6.733329111044406e-05, "active_mask": [0, 0, 0, 0, 0], "actual_simulations": 41, "elapsed_seconds": 0.8067616999614984, "budget_exhausted": false, "numerical_failure": false}, {"label": "C_joint", "indices": [0, 1, 2, 3, 4, 5, 6, 7], "theta_initial": [3.202184440316404e-15, 0.0002839794146331384, 0.00102567877520746, 0.032971948174425614, 55.061786965973, 2.7843086901175065, 0.08387626148836674, 0.26055281940373076], "theta": [8.347621435533297e-25, 0.004657791960836806, 2.7839548425033738e-05, 0.011106873226939554, 102.48574325004286, 1.200079759436175, 0.04442666828579861, 0.8012036014950477], "J": 0.17912882265400326, "success": true, "status": 2, "message": "`ftol` termination condition is satisfied.", "nfev": 30, "njev": 20, "optimality": 0.002251706414410455, "active_mask": [-1, 0, 0, 0, 0, 0, 0, 0], "actual_simulations": 190, "elapsed_seconds": 3.299151699990034, "budget_exhausted": false, "numerical_failure": false}] |
| numeric_seed_2 | `ftol` termination condition is satisfied. | [{"label": "A_CI", "indices": [0, 1, 2], "theta_initial": [0.00562688597968589, 0.002214724204476384, 8.341330571056236e-05, 0.16287729440890975, 15.201821325326467, 0.14811834472885677, 0.31369536913172497, 0.0393042207952169], "theta": [1.6146540402288435e-13, 1.4250000870741417e-10, 9.424289903486293e-14, 0.16287729440890977, 15.201821325326463, 0.14811834472885677, 0.3136953691317249, 0.03930422079521691], "J": 4.603361654944794, "success": true, "status": 1, "message": "`gtol` termination condition is satisfied.", "nfev": 9, "njev": 9, "optimality": 2.963622499241917e-08, "active_mask": [-1, -1, -1], "actual_simulations": 36, "elapsed_seconds": 0.6192246000282466, "budget_exhausted": false, "numerical_failure": false}, {"label": "B_rates", "indices": [3, 4, 5, 6, 7], "theta_initial": [1.6146540402288435e-13, 1.4250000870741417e-10, 9.424289903486293e-14, 0.16287729440890977, 15.201821325326463, 0.14811834472885677, 0.3136953691317249, 0.03930422079521691], "theta": [1.6146540402288435e-13, 1.4250000870741417e-10, 9.424289903486293e-14, 0.05692269165241557, 41.664422298953454, 3.5052016556147785, 0.08453084344854511, 3.4058128238251864], "J": 0.5938249504683093, "success": true, "status": 2, "message": "`ftol` termination condition is satisfied.", "nfev": 9, "njev": 9, "optimality": 5.775842513205953e-05, "active_mask": [0, 0, 0, 0, 0], "actual_simulations": 53, "elapsed_seconds": 1.0059230000479147, "budget_exhausted": false, "numerical_failure": false}, {"label": "C_joint", "indices": [0, 1, 2, 3, 4, 5, 6, 7], "theta_initial": [1.6146540402288435e-13, 1.4250000870741417e-10, 9.424289903486293e-14, 0.05692269165241557, 41.664422298953454, 3.5052016556147785, 0.08453084344854511, 3.4058128238251864], "theta": [6.888689524250957e-20, 0.004659841613088691, 2.7009108837702968e-05, 0.011098075609842327, 102.57231227986604, 1.1997265816447262, 0.044412614113906124, 0.8025781246707506], "J": 0.17912877249567694, "success": true, "status": 2, "message": "`ftol` termination condition is satisfied.", "nfev": 25, "njev": 18, "optimality": 5.460387332494939e-05, "active_mask": [-1, 0, 0, 0, 0, 0, 0, 0], "actual_simulations": 169, "elapsed_seconds": 2.954317199997604, "budget_exhausted": false, "numerical_failure": false}] |
| numeric_seed_3 | The maximum number of function evaluations is exceeded. | [{"label": "A_CI", "indices": [0, 1, 2], "theta_initial": [0.011710301890918106, 0.00556531834192773, 0.0010031210272434127, 0.17390507901240326, 0.33742585644507883, 0.09080839624504113, 0.06295714588570378, 0.0690673899223566], "theta": [0.013173299464306905, 0.0030931897417633466, 0.0033238939440367967, 0.17390507901240326, 0.33742585644507883, 0.09080839624504111, 0.06295714588570378, 0.0690673899223566], "J": 3.045168575396526, "success": true, "status": 2, "message": "`ftol` termination condition is satisfied.", "nfev": 5, "njev": 5, "optimality": 4.775041263655038e-05, "active_mask": [0, 0, 0], "actual_simulations": 20, "elapsed_seconds": 0.33366350003052503, "budget_exhausted": false, "numerical_failure": false}, {"label": "B_rates", "indices": [3, 4, 5, 6, 7], "theta_initial": [0.013173299464306905, 0.0030931897417633466, 0.0033238939440367967, 0.17390507901240326, 0.33742585644507883, 0.09080839624504111, 0.06295714588570378, 0.0690673899223566], "theta": [0.013173299464306905, 0.0030931897417633466, 0.0033238939440367967, 0.007694189501289777, 63.85978209885651, 0.17396267091633302, 0.05112411051724806, 0.0675897908051506], "J": 0.8633504928775837, "success": false, "status": 0, "message": "The maximum number of function evaluations is exceeded.", "nfev": 15, "njev": 11, "optimality": 0.01962115384822819, "active_mask": [0, 0, 0, 0, 0], "actual_simulations": 69, "elapsed_seconds": 1.1221529999747872, "budget_exhausted": true, "numerical_failure": false}, {"label": "C_joint", "indices": [0, 1, 2, 3, 4, 5, 6, 7], "theta_initial": [0.013173299464306905, 0.0030931897417633466, 0.0033238939440367967, 0.007694189501289777, 63.85978209885651, 0.17396267091633302, 0.05112411051724806, 0.0675897908051506], "theta": [1.553174855588925e-16, 0.004692443598219384, 8.864874227089097e-05, 0.011305744079032, 98.276383979895, 1.194784403231644, 0.04468336083396027, 0.669095052086113], "J": 0.1798280675918023, "success": false, "status": 0, "message": "The maximum number of function evaluations is exceeded.", "nfev": 35, "njev": 28, "optimality": 2.585827160775512, "active_mask": [-1, 0, 0, 0, 0, 0, 0, 0], "actual_simulations": 259, "elapsed_seconds": 4.227711800020188, "budget_exhausted": true, "numerical_failure": false}] |
| numeric_seed_4 | `ftol` termination condition is satisfied. | [{"label": "A_CI", "indices": [0, 1, 2], "theta_initial": [0.0033657032254495066, 0.0032961864451482863, 0.00023917140567781934, 0.09802245201249511, 4.225063838223105, 0.13958605301324956, 0.04231379913628981, 0.033626503533586184], "theta": [7.992332157266972e-15, 0.003945605589777739, 0.005976174252331373, 0.09802245201249511, 4.225063838223105, 0.13958605301324956, 0.042313799136289805, 0.033626503533586184], "J": 1.7635987485655673, "success": true, "status": 1, "message": "`gtol` termination condition is satisfied.", "nfev": 8, "njev": 8, "optimality": 1.268494924774135e-08, "active_mask": [-1, 0, 0], "actual_simulations": 32, "elapsed_seconds": 0.49639380001462996, "budget_exhausted": false, "numerical_failure": false}, {"label": "B_rates", "indices": [3, 4, 5, 6, 7], "theta_initial": [7.992332157266972e-15, 0.003945605589777739, 0.005976174252331373, 0.09802245201249511, 4.225063838223105, 0.13958605301324956, 0.042313799136289805, 0.033626503533586184], "theta": [7.992332157266972e-15, 0.003945605589777739, 0.005976174252331373, 0.011047430805648763, 52.17247182774826, 0.8923987568714431, 0.03621850730169957, 0.03957018028415004], "J": 0.285455622090967, "success": false, "status": 0, "message": "The maximum number of function evaluations is exceeded.", "nfev": 15, "njev": 11, "optimality": 0.0002771613600288242, "active_mask": [0, 0, 0, 0, 0], "actual_simulations": 70, "elapsed_seconds": 1.1371314000571147, "budget_exhausted": true, "numerical_failure": false}, {"label": "C_joint", "indices": [0, 1, 2, 3, 4, 5, 6, 7], "theta_initial": [7.992332157266972e-15, 0.003945605589777739, 0.005976174252331373, 0.011047430805648763, 52.17247182774826, 0.8923987568714431, 0.03621850730169957, 0.03957018028415004], "theta": [2.3932665208209957e-37, 0.0046584801610738465, 2.748703832112773e-05, 0.011104500444397926, 102.50883193736068, 1.1999607112840003, 0.04442165323964071, 0.8017915319127582], "J": 0.17912878219032205, "success": true, "status": 2, "message": "`ftol` termination condition is satisfied.", "nfev": 28, "njev": 21, "optimality": 0.00026104243612418056, "active_mask": [-1, 0, 0, 0, 0, 0, 0, 0], "actual_simulations": 196, "elapsed_seconds": 3.256048900075257, "budget_exhausted": false, "numerical_failure": false}] |
| numeric_seed_5 | `ftol` termination condition is satisfied. | [{"label": "A_CI", "indices": [0, 1, 2], "theta_initial": [0.0141826916678933, 0.0008600988613730665, 0.00018052867267488596, 0.2996860134256662, 16.6864864165688, 0.039084689528213014, 0.05440911830222494, 0.010220074628043405], "theta": [8.550832902760406e-14, 5.858717113798598e-15, 1.2070874270452001e-15, 0.2996860134256662, 16.686486416568798, 0.039084689528213014, 0.054409118302224946, 0.010220074628043405], "J": 53.13673257863938, "success": true, "status": 1, "message": "`gtol` termination condition is satisfied.", "nfev": 7, "njev": 7, "optimality": 7.010335413007003e-10, "active_mask": [-1, -1, -1], "actual_simulations": 28, "elapsed_seconds": 0.4785561999306083, "budget_exhausted": false, "numerical_failure": false}, {"label": "B_rates", "indices": [3, 4, 5, 6, 7], "theta_initial": [8.550832902760406e-14, 5.858717113798598e-15, 1.2070874270452001e-15, 0.2996860134256662, 16.686486416568798, 0.039084689528213014, 0.054409118302224946, 0.010220074628043405], "theta": [8.550832902760406e-14, 5.858717113798598e-15, 1.2070874270452001e-15, 0.056923152860473294, 41.663793820867596, 3.505220602037705, 0.08453034263962698, 3.4055048995113704], "J": 0.5938249966043553, "success": true, "status": 2, "message": "`ftol` termination condition is satisfied.", "nfev": 11, "njev": 11, "optimality": 6.691060560831685e-05, "active_mask": [0, 0, 0, 0, 0], "actual_simulations": 65, "elapsed_seconds": 1.2155056999763474, "budget_exhausted": false, "numerical_failure": false}, {"label": "C_joint", "indices": [0, 1, 2, 3, 4, 5, 6, 7], "theta_initial": [8.550832902760406e-14, 5.858717113798598e-15, 1.2070874270452001e-15, 0.056923152860473294, 41.663793820867596, 3.505220602037705, 0.08453034263962698, 3.4055048995113704], "theta": [5.130246883979845e-20, 0.004659615226553327, 2.7005722191754424e-05, 0.011103728135099022, 102.50521287858247, 1.1997656579614298, 0.04441391833203755, 0.8025795826861821], "J": 0.1791287669052337, "success": true, "status": 2, "message": "`ftol` termination condition is satisfied.", "nfev": 27, "njev": 18, "optimality": 0.004348776996162074, "active_mask": [-1, 0, 0, 0, 0, 0, 0, 0], "actual_simulations": 171, "elapsed_seconds": 2.998210599995218, "budget_exhausted": false, "numerical_failure": false}] |

La máscara de coordenadas no se interpreta automáticamente como un límite epidemiológico físico. Los límites activos deben analizarse en la parametrización registrada. Ausencia de un registro de actividad no equivale a ausencia de fronteras. Una tasa mayor que uno no es una probabilidad inválida; tampoco un valor dentro de una caja de búsqueda queda validado biológicamente.

Dentro del 1% del menor J de entrenamiento: 6 registros, 4 declarados convergidos. Etiquetas: bibliographic_CI_numeric_rates, numeric_seed_1, numeric_seed_2, numeric_seed_3, numeric_seed_4, numeric_seed_5.

| Parámetro | Mínimo, todos | Máximo, todos | Mínimo, convergidos | Máximo, convergidos |
| --- | --- | --- | --- | --- |
| If0 | 2.3932665e-37 | 1.5531749e-16 | 2.3932665e-37 | 6.8886895e-20 |
| L0 | 0.004652818 | 0.0046924436 | 0.004657792 | 0.0046598416 |
| H0 | 2.7005722e-05 | 8.8648742e-05 | 2.7005722e-05 | 2.7839548e-05 |
| beta_f | 0.011098076 | 0.011305744 | 0.011098076 | 0.011106873 |
| beta_m | 98.276384 | 102.57231 | 102.48574 | 102.57231 |
| PL | 1.1947844 | 1.201172 | 1.1997266 | 1.2000798 |
| PH | 0.044412614 | 0.044683361 | 0.044412614 | 0.044426668 |
| PrC | 0.66909505 | 0.80257958 | 0.8012036 | 0.80257958 |

Dentro del 5% del menor J de entrenamiento: 6 registros, 4 declarados convergidos. Etiquetas: bibliographic_CI_numeric_rates, numeric_seed_1, numeric_seed_2, numeric_seed_3, numeric_seed_4, numeric_seed_5.

| Parámetro | Mínimo, todos | Máximo, todos | Mínimo, convergidos | Máximo, convergidos |
| --- | --- | --- | --- | --- |
| If0 | 2.3932665e-37 | 1.5531749e-16 | 2.3932665e-37 | 6.8886895e-20 |
| L0 | 0.004652818 | 0.0046924436 | 0.004657792 | 0.0046598416 |
| H0 | 2.7005722e-05 | 8.8648742e-05 | 2.7005722e-05 | 2.7839548e-05 |
| beta_f | 0.011098076 | 0.011305744 | 0.011098076 | 0.011106873 |
| beta_m | 98.276384 | 102.57231 | 102.48574 | 102.57231 |
| PL | 1.1947844 | 1.201172 | 1.1997266 | 1.2000798 |
| PH | 0.044412614 | 0.044683361 | 0.044412614 | 0.044426668 |
| PrC | 0.66909505 | 0.80257958 | 0.8012036 | 0.80257958 |

Los rangos anteriores describen un conjunto finito de finales guardados, incluidos refinamientos que pueden depender de semillas anteriores. No son intervalos de confianza, muestras posteriores ni una prueba de unicidad. Las candidatas no convergidas conservan su condición y la selección de familia utiliza únicamente J de entrenamiento.

## 6. Identificabilidad local, precisión y congelamiento

Rango numérico de máquina registrado: **8**. Condición del Jacobiano escalado: **788.16081**. Estos diagnósticos dependen de la escala, el punto, las fronteras y los condicionantes; no acreditan identificación estructural, intervalos finitos o separación global de las ocho incógnitas.

![local_identifiability](<../results/tr4_joint_calibration/run_20261109_1c0e0fe1/figures/local_identifiability.png>)

[PNG](<../results/tr4_joint_calibration/run_20261109_1c0e0fe1/figures/local_identifiability.png>) · [PDF](<../results/tr4_joint_calibration/run_20261109_1c0e0fe1/figures/local_identifiability.pdf>)

Cosenos de mayor magnitud entre columnas, cuando están disponibles:

| Parámetro 1 | Parámetro 2 | Coseno |
| --- | --- | --- |
| beta_f | beta_m | 0.99983831 |
| H0 | PrC | 0.85060671 |
| If0 | L0 | 0.83899014 |
| L0 | PL | 0.81922519 |
| If0 | PL | 0.80255993 |
| L0 | beta_f | 0.78651093 |
| L0 | beta_m | 0.78518498 |
| L0 | PH | 0.73152518 |

Dirección singular más débil y escalas registradas:

| Campo | Valor |
| --- | --- |
| parameter_names | ["If0", "L0", "H0", "beta_f", "beta_m", "PL", "PH", "PrC"] |
| parameter_scales | [0.01, 0.005, 0.001, 0.1, 102.50521287858247, 1.1997656579614298, 0.1, 0.8025795826861821] |
| weakest_direction | [0.00500577447379858, -0.000204240072125971, 0.001769725823396226, -0.081891630372851, 0.9965493228801972, -0.011603448180148072, -0.0001123482235778479, -0.004508202360643587] |
| singular_values | [13.672787858681849, 3.36532977538302, 1.8887843205730759, 0.6473034471408954, 0.5282085975721511, 0.24403549868906985, 0.13257125398733238, 0.017347713315086513] |
| ranks_relative | No registrado |

Un coseno cercano a ±1 señala respuestas locales parecidas u opuestas, no una correlación estadística estimada. Deben considerarse las compensaciones CI–progresión y `Im0–beta_f–beta_m`; `Im0` está fijado en este experimento. Serían necesarios perfiles con los restantes parámetros reestimados o información externa adicional si se requieren conclusiones inferenciales sobre esas direcciones.

Dependencia adicional respecto de Im0, cuando se guardó; una perturbación con los otros parámetros congelados no es un perfil ni un intervalo de confianza:

| Dependencia de Im0 | Resultado registrado |
| --- | --- |
| status | parameters frozen; no refitting |
| reference_Im0 | 0.05 |
| changes | [{"Im0": 0.045000000000000005, "max_absolute_change_cases": 485.7728804162325, "max_change_training_scale": 0.027132339280204382}, {"Im0": 0.05500000000000001, "max_absolute_change_cases": 485.508264949789, "max_change_training_scale": 0.02711755945839098}] |
| factors_status | 0.9/1.1 numerical perturbations, not bibliographic intervals |
| limitation | This diagnostic shows dependence only; it does not measure profile uncertainty or infer Im0. |

Comprobaciones numéricas registradas; se muestran también fallos o precisiones no disponibles, sin sustituirlos por resultados favorables:

| Comprobación | Resultado |
| --- | --- |
| training.finite | Sí |
| training.nonnegative_within_tolerance | Sí |
| training.min_state | 5.130246883979845e-20 |
| training.min_accumulator | 0.0 |
| training.max_balance_error | 8.881784197001252e-16 |
| training.negative_tolerance | 2e-13 |
| training.max_quadrature_error_normalized | 3.629301720264877e-14 |
| training.rtol | 1e-11 |
| training.atol | 1e-14 |
| training.rhs_calls | 610 |
| training.method | LSODA |
| training.demography_mode | constant_population_differentiated |
| training.start_year | 2016 |
| training.end_year_exclusive | 2022 |
| validation.finite | Sí |
| validation.nonnegative_within_tolerance | Sí |
| validation.min_state | 0.00011707250099075479 |
| validation.min_accumulator | 0.0 |
| validation.max_balance_error | 1.7763568394002505e-15 |
| validation.negative_tolerance | 2e-13 |
| validation.max_quadrature_error_normalized | 2.1115921511327684e-14 |
| validation.rtol | 1e-11 |
| validation.atol | 1e-14 |
| validation.rhs_calls | 161 |
| validation.method | LSODA |
| validation.demography_mode | constant_population_differentiated |
| validation.start_year | 2022 |
| validation.end_year_exclusive | 2024 |
| precision.max_relative_case_difference | 3.205328288727946e-10 |
| precision.validation_precision_passed | Sí |
| precision.training_precision_passed | Sí |
| precision.difference_units | absolute case difference / training indicator mean |
| precision.boundary_state_continuity_error | 0.0 |

El chequeo guardado confirma coincidencia de la configuración/solución congelada antes y después de la validación.

| Congelamiento | Registro |
| --- | --- |
| matches | Sí |
| frozen_files.selected_solution.json | d502d41e957769bdfde73da37c6c53f065f8efe311e6a8b411c04e6fb42c4c8b |
| frozen_files.configuration.json | 7c9725850ab9ce6594207c8388e24f55ffe79eb9a83dfc5adf6476d65a0c13b5 |
| frozen_files.scientific_diagnostics.json | 66d4b41a0a29b8105414d2f1a045536aecf77aa62ae497302ea3c67e391e736b |
| frozen_files.protocol_frozen.md | 02fc654100a5ca5a7a19e19201d7cbc92eaf7de41e2ab2cc66642183cf3eb8d0 |
| frozen_files.source_hashes.json | a9e140b73de7b30bd5a92b25f2f296931b6220130132de0c187cda53112a5bba |
| frozen_files.input_provenance.json | 3d7394e58078a2aa68ac579f69c70fff22baad00f4364764a2b35c193d2f78a8 |
| frozen_files.training_scales.csv | f0296aa9a1f01138ea62ea62ccfb98c344cc7e5a10c235439afc88d28f43bb74 |
| frozen_files.observations_training.csv | 80745e89613bb392819495d68813f34fb95dd0a40804290cb6bb7abd1c65341b |
| frozen_files.training_external_inputs.csv | 1e4180d048461f798a8426137083cfef0ee23f49f405a94fe21908f5d964ed25 |
| same_parameters | Sí |
| same_initial_conditions | Sí |
| no_refitting | Sí |
| validation_opened_after_selection | Sí |

No se registra una huella global única en la solución; las huellas por archivo aparecen en el chequeo de congelamiento y en su manifiesto cuando está disponible. La coincidencia de huellas respalda integridad del artefacto; la exclusión de validación del objetivo y de la selección debe comprobarse además en el protocolo, configuración y ejecución.

## 7. Interpretación, límites y siguientes decisiones

### 7.1 Qué permite concluir este experimento

Se demostró viabilidad computacional del ajuste conjunto de ocho candidatos con balances conservados, observación anual por flujos y aislamiento temporal. Varios inicios llegaron a un entorno numérico muy próximo; eso respalda reproducibilidad local de esta exploración y no una identificación global o una estimación definitiva.

No se obtuvo una solución que reproduzca la recuperación de lesiones y CC de 2022–2023 sin reajuste. En validación, MAPE fue aproximadamente 22.0% para HPV, 36.3% para LSIL, 42.3% para HSIL y 39.6% para CC; los ocho errores son negativos. Los casos predichos de CC descienden de 2525 a 2371 frente a 3979 y 4133 registrados. Las tres series de lesiones/cáncer se alejan más al extender el horizonte, aunque CC fuese el indicador de menor error normalizado en entrenamiento.

Estos resultados corresponden a tasas constantes, recuperación/regresión/eficacia externas condicionadas, CI de vacunación/cáncer/varones condicionadas y al operador de casos incidentes acordado. **No prueban que toda parametrización posible de Tr4 sea incapaz de seguir SICAM**, ni identifican cuál supuesto causa por sí solo la discrepancia. Sí muestran que prolongar la trayectoria de este candidato de entrenamiento no resuelve el objetivo científico.

### 7.2 Plausibilidad de las CI y las progresiones

`If0≈5.13e−20` está efectivamente en la frontera inferior, pese a las referencias preliminares positivas. No se exige conservar If0=0.024, pero el resultado requiere una explicación biológica y observacional: la optimización desplaza la infección inicial hacia un reservorio de lesiones y su alimentación posterior. `L0≈0.00466` equivale al 74.2% de su referencia compuesta; `H0≈0.0000270`, al 3.76% de la referencia de HSIL. La suma `If0+L0+H0≈0.004687` no es comparable sin reservas con una prevalencia bibliográfica de infección que incluya lesiones.

PL≈1.200 y PrC≈0.803 año⁻¹ implican probabilidades de primera salida progresiva de If y H en un año de aproximadamente 52.9% y 49.8%, respectivamente, con el resto de riesgos iniciales congelados. El tiempo medio hasta cualquier salida de H es aproximadamente 0.956 años. La agregación HSIL/CIN2/CIN3 y la ausencia de tratamiento explícito impiden traducir directamente un estudio clínico en una cota, pero una progresión H→CC tan rápida es una alerta que no queda resuelta por PrC<1. Como contraste, la cohorte de CIN3 insuficientemente tratado de [McCredie et al.](https://pubmed.ncbi.nlm.nih.gov/18407790/) encontró un riesgo acumulado de cáncer de 31.3% a 30 años; no son estados ni poblaciones equivalentes y no se impone su cifra como restricción automática.

Por estas razones no se presentan las tasas como una reconstrucción plausible confirmada de historia natural. Si las fuentes externas resultan compatibles con los estados, aportarían una forma de contrastar o regularizar conjuntamente CI y tasas; no se impondrán los valores originales como verdades exactas.

### 7.3 Transmisión masculina y alcance de la identificabilidad

La compensación concreta no es solo que beta_m sea grande. Beta_m≈102.5 año⁻¹ produce una fuerza masculina inicial `lambda_m0≈0.4804 año⁻¹` y el modelo eleva Im desde 5% a un máximo de aproximadamente 27.67%, terminando cerca de 20.62% al inicio de 2024. No hay una serie masculina independiente que contraste ese reservorio HPV16. Su incremento permite sostener adquisiciones femeninas con beta_f≈0.01110; una beta menor no significa una fuerza femenina proporcionalmente pequeña si el reservorio masculino aumenta.

Las columnas locales de beta_f y beta_m tienen coseno ≈0.999838; la dirección singular más débil está dominada por beta_m. Es evidencia de respuestas casi paralelas y compensación local en el punto seleccionado. El rango numérico ocho y el condicionamiento ≈788 no demuestran separación global ni proporcionan intervalos de confianza, especialmente con If0 en la frontera. Entre los seis finales guardados beta_m varía aproximadamente 98.28–102.57, un rango estrecho dentro de este conjunto finito: no se observó una familia que cubra órdenes de magnitud de beta_m, pero tampoco se exploró un perfil reestimando los demás parámetros. No corresponde afirmar ni identificación global ni no identificabilidad estructural demostrada.

Al perturbar Im0 en ±10% sin reestimar los ocho parámetros, la mayor variación de una celda de entrenamiento fue de unos 486 casos, equivalente a 0.0271 de la escala correspondiente. Es una comprobación local de dependencia, no una inferencia de Im0 ni una prueba de robustez de las betas tras reestimación. Una estimación con otro Im0 sería otro experimento condicionado; no se realizó.

### 7.4 Alternativas fundamentadas, pendientes de autorización

1. Verificar la correspondencia de las prevalencias bibliográficas con los estados excluyentes de Tr4 y la definición de los casos nuevos SICAM. Esto permitiría usar información externa incierta sin confundir infección total con If aislado ni imponer CI exactas.
2. Examinar perfiles focalizados de transmisión y de las parejas CI–progresión, con los demás parámetros libres reestimados, si se necesita conocer su incertidumbre. La convergencia repetida y el Jacobiano actual no sustituyen esos perfiles; no se propone fijar beta_m arbitrariamente para hacer única la solución.
3. Incorporar información sobre volumen de tamizaje/diagnóstico y atención durante y después de 2020. La recuperación de notificaciones podría diferir de la evolución biológica; el experimento no la separa. Un operador de detección o tratamiento explícito exigiría un nuevo supuesto autorizado, no añadir parámetros anuales para imitar cada conteo.
4. Revisar las referencias de progresión/regresión y su correspondencia con HSIL agregado y tratamiento. Si no hay una parametrización defendible dentro de la formulación actual, documentar esa incompatibilidad antes de proponer cambios estructurales.

No se realiza otra calibración en esta entrega. Cambiar bloques, pesos, condicionantes o supuestos después de examinar estos ocho errores requeriría otro protocolo y reconocer que 2022–2023 ya informaron el desarrollo posterior. El resultado actual queda preservado, con sus limitaciones científicas y sin reinterpretarlo como éxito por la convergencia.

## 8. Trazabilidad y artefactos

| Artefacto | Archivo |
| --- | --- |
| configuration.json | [abrir](<../results/tr4_joint_calibration/run_20261109_1c0e0fe1/configuration.json>) |
| multistart.json | [abrir](<../results/tr4_joint_calibration/run_20261109_1c0e0fe1/multistart.json>) |
| selected_solution.json | [abrir](<../results/tr4_joint_calibration/run_20261109_1c0e0fe1/selected_solution.json>) |
| metrics_training.json | [abrir](<../results/tr4_joint_calibration/run_20261109_1c0e0fe1/metrics_training.json>) |
| metrics_validation.json | [abrir](<../results/tr4_joint_calibration/run_20261109_1c0e0fe1/metrics_validation.json>) |
| annual_predictions_2016_2023.csv | [abrir](<../results/tr4_joint_calibration/run_20261109_1c0e0fe1/annual_predictions_2016_2023.csv>) |
| trajectories.csv | [abrir](<../results/tr4_joint_calibration/run_20261109_1c0e0fe1/trajectories.csv>) |
| scientific_diagnostics.json | [abrir](<../results/tr4_joint_calibration/run_20261109_1c0e0fe1/scientific_diagnostics.json>) |
| identifiability.json | [abrir](<../results/tr4_joint_calibration/run_20261109_1c0e0fe1/identifiability.json>) |
| numerical_checks.json | [abrir](<../results/tr4_joint_calibration/run_20261109_1c0e0fe1/numerical_checks.json>) |
| validation_freeze_check.json | [abrir](<../results/tr4_joint_calibration/run_20261109_1c0e0fe1/validation_freeze_check.json>) |
| input_provenance.json | [abrir](<../results/tr4_joint_calibration/run_20261109_1c0e0fe1/input_provenance.json>) |
| candidate_precision_checks.json | [abrir](<../results/tr4_joint_calibration/run_20261109_1c0e0fe1/candidate_precision_checks.json>) |
| selection_freeze_manifest.json | [abrir](<../results/tr4_joint_calibration/run_20261109_1c0e0fe1/selection_freeze_manifest.json>) |
| Im0_dependence.json | [abrir](<../results/tr4_joint_calibration/run_20261109_1c0e0fe1/Im0_dependence.json>) |
| training_scales.csv | [abrir](<../results/tr4_joint_calibration/run_20261109_1c0e0fe1/training_scales.csv>) |
| candidate_parameters.csv | [abrir](<../results/tr4_joint_calibration/run_20261109_1c0e0fe1/candidate_parameters.csv>) |
| initial_conditions.csv | [abrir](<../results/tr4_joint_calibration/run_20261109_1c0e0fe1/initial_conditions.csv>) |
| estimated_parameters.csv | [abrir](<../results/tr4_joint_calibration/run_20261109_1c0e0fe1/estimated_parameters.csv>) |

Las figuras PNG y PDF se producen directamente a partir de predicciones, trayectorias y diagnósticos guardados. No se importan módulos de optimización ni simulación para generar este informe. Los resultados anteriores no se sobrescriben; cuando se actualiza el informe autorizado, su versión anterior se conserva literalmente en `report_before.md` dentro de esta ejecución.

Verificación de entrega: pasaron **16 pruebas focalizadas**, cero fallos y cero errores, con los optimizadores bloqueados. La versión final volvió a pasar esas 16 pruebas. Se comprobó la preservación de **1680 archivos previos protegidos**, sin cambios ni archivos faltantes. Las huellas del candidato congelado y de las fuentes utilizadas para ajustar siguen coincidiendo; no hubo reajuste ni reselección durante validación. Los balances y la precisión pasaron las comprobaciones registradas.

Registros: [pruebas focalizadas](../results/tr4_joint_calibration/run_20261109_1c0e0fe1/focused_tests.txt), [pruebas de la versión final](../results/tr4_joint_calibration/run_20261109_1c0e0fe1/focused_tests_final.txt), [preservación](../results/tr4_joint_calibration/run_20261109_1c0e0fe1/preservation_after.json), [integridad de entrega](../results/tr4_joint_calibration/run_20261109_1c0e0fe1/delivery_integrity.json), [variaciones anuales](../results/tr4_joint_calibration/run_20261109_1c0e0fe1/temporal_changes.csv), [resumen temporal](../results/tr4_joint_calibration/run_20261109_1c0e0fe1/temporal_summary.json) y [reproducción y fuentes archivadas](../results/tr4_joint_calibration/run_20261109_1c0e0fe1/reproduction_README.md).

La interpretación específica de las secciones 1, 3 y 7 fue añadida por revisión científica de los artefactos después de la generación automática. No altera las predicciones, la selección o los diagnósticos congelados y no ejecuta otra calibración.
