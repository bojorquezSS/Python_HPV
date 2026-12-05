# Tr4 — Experimento G: compatibilidad conjunta de condiciones iniciales

## Dictamen y alcance

Se ejecutó únicamente G, con catorce parámetros estimables y las ecuaciones y los cuatro bloques de transmisión/progresión de F. Se mantuvieron los dominios aprobados simultáneamente y las referencias congeladas F1, F2 y E2. J_bal de G=0.525832553; cambios relativos frente a referencias: F1: +1136.070 %, F2: +243.483 %, E2: +12.675 %. El candidato seleccionado es convergente en el bloque conjunto y estrictamente verificado.

| Modelo | J_bal | J_raw | J_uniform | Concordancia |
| --- | --- | --- | --- | --- |
| F1 | 0.04254069 | 0.04038683 | 0.0652906 | 22/27 |
| F2 | 0.1530884 | 0.1451861 | 0.1706938 | 19/27 |
| E2 | 0.466679 | 0.4414694 | 0.5166038 | 14/27 |
| G | 0.5258326 | 0.4992513 | 0.5267357 | 17/27 |

Por indicador: HPV_f: mayor aporte J_bal que F2; LSIL: mayor aporte J_bal que F2; HSIL: mayor aporte J_bal que F2; CC: mayor aporte J_bal que F2. La concordancia de G es 17/27, frente a 19/27 en F2. Estos resultados cuantifican el coste descriptivo de exigir las tres CI dentro de sus dominios; cumplirlos no prueba adecuación epidemiológica de todas las demás tasas o estados. Todos los años 2016–2023 participaron en el ajuste: no hay validación independiente ni prueba de mínimo global. No se definió ni se inventó un umbral de «deterioro excesivo».

## Lectura conjunta para revisión

**G cumple las tres restricciones aprobadas, pero no conserva la calidad de ajuste de F2.** Su pérdida aumenta 243.48 % y LSIL concentra el 73.69 % de J_bal. Los RMSE de G frente a F2 son HPV 4247.4/2212.3, LSIL 16593.8/8036.4, HSIL 1006.3/746.8 y CC 665.0/604.5 casos. Los cuatro RMSE empeoran; la comparación por año y otros criterios sigue siendo necesaria: el MAPE de CC mejora ligeramente, de 18.030 % a 17.816 %.

Las tres CI terminan en límites activos: If0≈0.021 en el inferior, L0≈0.0072336 y H0≈0.0008556 en los superiores. Los seis inicios convergen, con pérdidas de búsqueda entre 0.5258325528 y 0.5258325614. Es evidencia de presión hacia esas fronteras dentro de esta búsqueda, no prueba de un mínimo global ni permiso para ampliar los dominios.

Frente a F2, las tasas base PL1, PH1 y PrC1 se multiplican por 3.78, 7.85 y 31.07, respectivamente. La reducción de las reservas de lesión se acompaña de progresiones más rápidas; no desaparece la compensación entre stocks y tasas. La probabilidad anual inicial H→CC es 12.60 % y llega a 45.48 % en 2022; If→L pasa de 8.24 % a 31.65 %. En particular, la primera progresión anual H→CC sigue exigiendo una justificación clínica específica de qué representa H y de sus riesgos competitivos. Estar dentro de los intervalos iniciales no valida esas progresiones.

G reproduce el sentido de las cuatro caídas de 2020 y los cuatro aumentos de 2022, pero predice descensos de los cuatro indicadores en 2021 y 2023 cuando SICAM registra aumentos. Su concordancia total es 17/27, frente a 19/27 en F2, 22/27 en F1 y 14/27 en E2. La caída de 2020 tampoco queda representada uniformemente: los errores de nivel de G son HPV +114.17 %, LSIL −14.81 %, HSIL +36.72 % y CC +7.50 %.

Im alcanza 33.47 % y cierra 2023 en 18.68 %; Vf alcanza 89.94 %. Son reservas adicionales de plausibilidad bajo condicionantes fijos y sin series observadas que las validen. El resultado se conserva como **prueba condicionada del coste de compatibilizar las tres CI**, sin aceptación epidemiológica definitiva ni demostración de imposibilidad para toda la familia Tr4. No se ajustaron de nuevo restricciones, pesos, parámetros fijos o referencias para resolver estas discrepancias.

## Autorización y significado de los dominios

La investigadora aprobó expresamente If0∈[0.021,0.028], L0∈[0.0053856,0.0072336] y H0∈[0.0005911,0.0008556] y autorizó implementar y ejecutar G. [Protocolo aprobado](tr4_joint_epidemiological_CI_experiment_G_protocol.md). L0/H0 son **intervalos de sensibilidad condicionados a prevalencias generales fijas** de LSIL=0.0528 y HSIL=0.0023; no son intervalos de confianza completos. Faltan las incertidumbres de esas prevalencias y sus dependencias. La interpretación If0 de R521 sigue condicionada a infección fuera de L/H/Cf y no se verificó su equivalencia documental. La caja no es una región de confianza conjunta ni un prior.

Cf0=0.000318, Im0=0.05 y Vf0=0 permanecieron condicionados; Sf0 y Sm0 por balance. Las referencias centrales If0=0.024, L0=0.0062832 y H0=0.0007176 no cambiaron. Bf=If+L+H sigue siendo el reservorio transmisible femenino y no se impuso sobre él el intervalo de If.

## Condiciones iniciales, restricciones y parámetros

| Estado | F1 | F2 | E2 | G |
| --- | --- | --- | --- | --- |
| Sf | 0.9949627 | 0.8300213 | 0.7682998 | 0.9705928 |
| Vf | 0 | 0 | 0 | 0 |
| If | 7.457372e-24 | 0.021 | 0.021 | 0.021 |
| L | 0.004589472 | 0.1056443 | 0.06492462 | 0.0072336 |
| H | 0.0001298007 | 0.04301642 | 0.1454576 | 0.0008556 |
| Cf | 0.000318 | 0.000318 | 0.000318 | 0.000318 |
| Sm | 0.95 | 0.95 | 0.95 | 0.95 |
| Im | 0.05 | 0.05 | 0.05 | 0.05 |

| CI | Estimación | Inferior | Superior | Distancia relativa inferior | Distancia relativa superior | Estado |
| --- | --- | --- | --- | --- | --- | --- |
| If0 | 0.021 | 0.021 | 0.028 | 7.982964e-10 | 1 | lower |
| L0 | 0.0072336 | 0.0053856 | 0.0072336 | 1 | 9.387032e-16 | upper |
| H0 | 0.0008556 | 0.0005911 | 0.0008556 | 1 | 4.634401e-12 | upper |

La clasificación de límite activo usa distancia ≤1e-5 del ancho del dominio. Es una tolerancia diagnóstica numérica, no una ampliación de las cotas ni una tolerancia epidemiológica. Todas las restricciones se impusieron durante la optimización; no se recortaron estimaciones o trayectorias a posteriori. active_parameter_constraints.csv incluye los catorce parámetros y sus límites de no negatividad.

| Parámetro | F1 | F2 | E2 | G | Unidad |
| --- | --- | --- | --- | --- | --- |
| If0 | 7.457372e-24 | 0.021 | 0.021 | 0.021 | fraction |
| L0 | 0.004589472 | 0.1056443 | 0.06492462 | 0.0072336 | fraction |
| H0 | 0.0001298007 | 0.04301642 | 0.1454576 | 0.0008556 | fraction |
| beta_f1 | 0.009170031 | 0.01015073 | 0.01151711 | 0.007603003 | year^-1 |
| beta_m1 | 118.8897 | 4.135621 | 2.725596 | 37.43281 | year^-1 |
| a2 | 1.664188 | 1.807822 | 1.648383 | 2.457893 | dimensionless |
| a3 | 0.8603578 | 0.8277001 | 0.7773645 | 1.709082 | dimensionless |
| a4 | 1.241227 | 1.621033 | 1.294245 | 2.220936 | dimensionless |
| PL1 | 1.318865 | 0.0326004 | 0.03590472 | 0.1231936 | year^-1 |
| PH1 | 0.04405497 | 0.002475541 | 0.002403316 | 0.01944416 | year^-1 |
| PrC1 | 0.6249397 | 0.004911313 | 0.001686131 | 0.152618 | year^-1 |
| b2 | 1.159492 | 1.666982 | 1.792557 | 2.39729 | dimensionless |
| b3 | 0.8495082 | 1.558647 | 1.792557 | 1.817149 | dimensionless |
| b4 | 1.544324 | 3.941654 | 1.792557 | 4.615652 | dimensionless |

Las tres CI se representaron mediante coordenadas afines en [0,1]; las otras once mediante log1p escalado heredado de F. Son transformaciones del mismo vector físico de catorce parámetros, no parámetros adicionales. Se mantuvieron estimables las tasas y factores; las tasas de F2/F1/E2 sólo fueron semillas. Los factores a2/a3/a4 y b2/b3/b4 son independientes respecto del primer bloque, nunca acumulativos.

## Datos, objetivo y error por año e indicador

Se conservaron las 31 observaciones SICAM, los cuatro indicadores, Pob_F anual y escalas 17180.125/27568.5/4144.875/3156.8571428571427 casos. Pesos 1.0 en 2016–2019, 0.3 en 2020–2021 y 1.5 en 2022–2023. J_bal=suma_j suma_y (w_y/W_j)[(pred_yj−obs_yj)/s_j]²; W_j suma pesos de años observados. No se añadieron penalizaciones ni residuos por prevalencia, ni datos masculinos sintéticos. CC 2016 es sólo predicción, sin residuo.

| Modelo | Indicador | RMSE | MAE | MAPE % | Aporte J_bal |
| --- | --- | --- | --- | --- | --- |
| F1 | HPV_f | 1827.878 | 1393.635 | 12.08576 | 0.008398284 |
| F1 | LSIL | 4992.866 | 3742.116 | 22.64659 | 0.02568338 |
| F1 | HSIL | 462.0098 | 316.7815 | 10.22346 | 0.004702973 |
| F1 | CC | 295.2334 | 196.646 | 6.794526 | 0.003756057 |
| F2 | HPV_f | 2212.298 | 1670.739 | 12.66799 | 0.01220538 |
| F2 | LSIL | 8036.419 | 7253.115 | 33.18664 | 0.08133424 |
| F2 | HSIL | 746.8262 | 652.4191 | 18.05318 | 0.02485358 |
| F2 | CC | 604.5222 | 542.0189 | 18.03041 | 0.03469514 |
| E2 | HPV_f | 1839.535 | 1456.256 | 11.75523 | 0.008393378 |
| E2 | LSIL | 11235.85 | 9544.138 | 45.1318 | 0.1053988 |
| E2 | HSIL | 1551.066 | 1186.931 | 35.79565 | 0.09029642 |
| E2 | CC | 1408.247 | 1178.821 | 36.85336 | 0.2625904 |
| G | HPV_f | 4247.352 | 3247.612 | 27.74437 | 0.04611982 |
| G | LSIL | 16593.8 | 14515.27 | 71.21657 | 0.3874827 |
| G | HSIL | 1006.345 | 876.0035 | 23.44892 | 0.05167945 |
| G | CC | 664.9656 | 544.9414 | 17.81583 | 0.04055062 |

| Año | Indicador | SICAM | F1 | F2 | E2 | G |
| --- | --- | --- | --- | --- | --- | --- |
| 2016 | HPV_f | 27319.0 | 27294.06 | 28519.9 | 27975.63 | 31311.92 |
| 2016 | LSIL | 10798.0 | 20676.54 | 20068.96 | 19087.07 | 42937.6 |
| 2016 | HSIL | 4317.0 | 4107.966 | 5236.466 | 3717.408 | 3107.202 |
| 2016 | CC | Sin observación | 2225.595 | 4240.864 | 4919.376 | 2648.24 |
| 2017 | HPV_f | 22360.0 | 24252.04 | 23668.46 | 23817.98 | 22074.54 |
| 2017 | LSIL | 35321.0 | 34140.92 | 23571 | 22367.11 | 24639.38 |
| 2017 | HSIL | 4052.0 | 3979.041 | 4155.651 | 3871.529 | 2773.587 |
| 2017 | CC | 2544.0 | 2620.141 | 3371.37 | 3905.47 | 2179.214 |
| 2018 | HPV_f | 18316.0 | 15134.24 | 14065.94 | 14883.67 | 10910.57 |
| 2018 | LSIL | 32592.0 | 30603 | 22171.08 | 23581.8 | 15147.92 |
| 2018 | HSIL | 3865.0 | 3966.92 | 3306.753 | 3743.797 | 2313.494 |
| 2018 | CC | 3043.0 | 2786.051 | 2678.054 | 3099.29 | 1805.152 |
| 2019 | HPV_f | 22393.0 | 22317.45 | 22293.31 | 22185.06 | 23010.59 |
| 2019 | LSIL | 34019.0 | 33616.88 | 31933.45 | 41480.27 | 24013.69 |
| 2019 | HSIL | 4609.0 | 4531.633 | 4409.153 | 6229.267 | 4718.345 |
| 2019 | CC | 3203.0 | 3325.016 | 3543.264 | 4406.044 | 3683.514 |
| 2020 | HPV_f | 6686.0 | 9850.602 | 8180.877 | 8832.779 | 14319.12 |
| 2020 | LSIL | 15929.0 | 23827.98 | 24743.18 | 38721.28 | 13570.17 |
| 2020 | HSIL | 2231.0 | 3201.519 | 3306.434 | 5623.267 | 3050.216 |
| 2020 | CC | 2246.0 | 2400.143 | 2625.21 | 3489.789 | 2414.508 |
| 2021 | HPV_f | 10349.0 | 8940.047 | 6469.893 | 7601.604 | 12846.27 |
| 2021 | LSIL | 26044.0 | 21537.31 | 20023.12 | 34991.19 | 10668.68 |
| 2021 | HSIL | 3745.0 | 2936.505 | 2643.421 | 4954.298 | 2506.318 |
| 2021 | CC | 2950.0 | 2245.081 | 2076.385 | 2760.462 | 2040.092 |
| 2022 | HPV_f | 14118.0 | 14956.04 | 14724.14 | 14745.48 | 16958.93 |
| 2022 | LSIL | 32140.0 | 31727.15 | 40060.87 | 31264.23 | 20738.56 |
| 2022 | HSIL | 5015.0 | 5203.556 | 5434.616 | 4292.792 | 5586.494 |
| 2022 | CC | 3979.0 | 4030.39 | 4160.212 | 2184.419 | 4559.948 |
| 2023 | HPV_f | 15900.0 | 16463.19 | 15373.32 | 15526.5 | 16608.17 |
| 2023 | LSIL | 33705.0 | 30036.34 | 31963.45 | 27681.56 | 16989.07 |
| 2023 | HSIL | 5325.0 | 5219.598 | 4483.488 | 3674.86 | 5095.427 |
| 2023 | CC | 4133.0 | 4143.966 | 3305.485 | 1729.967 | 4205.077 |

Los CSV anuales de cada candidato conservan errores con signo, absolutos y porcentuales. metrics_by_indicator_period.csv contiene RMSE, MAE, MAPE, NRMSE ponderado y contribuciones originales por indicador y periodo. Los periodos alternativos solapados no deben sumarse dos veces. paired_indicator_comparison.csv compara G por separado con cada referencia, sin reajustarla.

## Concordancia de las trayectorias y caída/recuperación

| Modelo | Indicador | Signos concordantes | Pares | Indeterminados |
| --- | --- | --- | --- | --- |
| F1 | HPV_f | 6 | 7 | 0 |
| F1 | LSIL | 5 | 7 | 0 |
| F1 | HSIL | 6 | 7 | 0 |
| F1 | CC | 5 | 6 | 0 |
| F2 | HPV_f | 6 | 7 | 0 |
| F2 | LSIL | 5 | 7 | 0 |
| F2 | HSIL | 5 | 7 | 0 |
| F2 | CC | 3 | 6 | 0 |
| E2 | HPV_f | 6 | 7 | 0 |
| E2 | LSIL | 3 | 7 | 0 |
| E2 | HSIL | 3 | 7 | 0 |
| E2 | CC | 2 | 6 | 0 |
| G | HPV_f | 5 | 7 | 0 |
| G | LSIL | 4 | 7 | 0 |
| G | HSIL | 5 | 7 | 0 |
| G | CC | 3 | 6 | 0 |

Los cambios de CC sólo empiezan en 2017→2018. Los cambios menores que 9.74017e-05 casos se clasifican indeterminados usando dos veces la máxima diferencia normal/estricta de los candidatos; esa resolución no es un umbral clínico. Se conservan magnitudes y crecimientos en interannual_changes.csv. event_comparison.csv incluye también la recuperación 2020→2021.

| Modelo | Indicador | Par | Δ SICAM | Δ modelo | Error absoluto Δ | Dirección |
| --- | --- | --- | --- | --- | --- | --- |
| G | HPV_f | 2019→2020 | -15707 | -8691.468 | 7015.532 | True |
| G | HPV_f | 2020→2021 | 3663 | -1472.851 | 5135.851 | False |
| G | HPV_f | 2021→2022 | 3769 | 4112.656 | 343.6563 | True |
| G | HPV_f | 2022→2023 | 1782 | -350.7617 | 2132.762 | False |
| G | LSIL | 2019→2020 | -18090 | -10443.52 | 7646.484 | True |
| G | LSIL | 2020→2021 | 10115 | -2901.495 | 13016.5 | False |
| G | LSIL | 2021→2022 | 6096 | 10069.88 | 3973.881 | True |
| G | LSIL | 2022→2023 | 1565 | -3749.484 | 5314.484 | False |
| G | HSIL | 2019→2020 | -2378 | -1668.129 | 709.8706 | True |
| G | HSIL | 2020→2021 | 1514 | -543.8981 | 2057.898 | False |
| G | HSIL | 2021→2022 | 1270 | 3080.177 | 1810.177 | True |
| G | HSIL | 2022→2023 | 310 | -491.0678 | 801.0678 | False |
| G | CC | 2019→2020 | -957 | -1269.007 | 312.0068 | True |
| G | CC | 2020→2021 | 704 | -374.4156 | 1078.416 | False |
| G | CC | 2021→2022 | 1029 | 2519.856 | 1490.856 | True |
| G | CC | 2022→2023 | 154 | -354.8708 | 508.8708 | False |

Un nivel más próximo no garantiza un sentido correcto del cambio siguiente. La flexibilidad por bloques puede absorber discrepancias de detección/registro sin identificar su causa. Los acumuladores comparan integrales de flujos brutos, no cambios netos de estados ni prevalencias. En sus figuras SICAM sólo aporta un total anual horizontal; no se inventaron observaciones mensuales.

## Progresiones, riesgos competitivos y plausibilidad

| Modelo | Año de bloque | beta_f | beta_m | PL | PH | PrC |
| --- | --- | --- | --- | --- | --- | --- |
| F1 | 2016 | 0.009170031 | 118.8897 | 1.318865 | 0.04405497 | 0.6249397 |
| F1 | 2019 | 0.01526065 | 197.8548 | 1.529214 | 0.05108139 | 0.7246126 |
| F1 | 2020 | 0.007889507 | 102.2877 | 1.120387 | 0.03742506 | 0.5308915 |
| F1 | 2022 | 0.01138209 | 147.5691 | 2.036755 | 0.06803514 | 0.9651092 |
| F2 | 2016 | 0.01015073 | 4.135621 | 0.0326004 | 0.002475541 | 0.004911313 |
| F2 | 2019 | 0.01835071 | 7.476467 | 0.05434429 | 0.004126683 | 0.008187072 |
| F2 | 2020 | 0.008401759 | 3.423054 | 0.05081252 | 0.003858494 | 0.007655003 |
| F2 | 2022 | 0.01645466 | 6.703977 | 0.1284995 | 0.009757727 | 0.0193587 |
| E2 | 2016 | 0.01151711 | 2.725596 | 0.03590472 | 0.002403316 | 0.001686131 |
| E2 | 2019 | 0.01898461 | 4.492826 | 0.06436124 | 0.004308081 | 0.003022485 |
| E2 | 2020 | 0.008952991 | 2.118782 | 0.06436124 | 0.004308081 | 0.003022485 |
| E2 | 2022 | 0.01490595 | 3.527588 | 0.06436124 | 0.004308081 | 0.003022485 |
| G | 2016 | 0.007603003 | 37.43281 | 0.1231936 | 0.01944416 | 0.152618 |
| G | 2019 | 0.01868737 | 92.00584 | 0.2953308 | 0.04661331 | 0.3658697 |
| G | 2020 | 0.01299416 | 63.97575 | 0.2238611 | 0.03533295 | 0.2773297 |
| G | 2022 | 0.01688578 | 83.13585 | 0.5686187 | 0.0897475 | 0.7044317 |

| Modelo | Año | Estado | Tasa | Tiempo local años | Progresión % | Recup./regresión % | Egreso % | Sin salida % |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| G | 2016 | If | 0.1231936 | 1.153893 | 8.239 | 48.154 | 1.580 | 42.028 |
| G | 2016 | L | 0.01944416 | 2.755713 | 1.631 | 26.835 | 1.982 | 69.552 |
| G | 2016 | H | 0.152618 | 2.524894 | 12.601 | 18.165 | 1.951 | 67.283 |
| G | 2019 | If | 0.2953308 | 0.9615642 | 18.358 | 44.757 | 1.554 | 35.331 |
| G | 2019 | L | 0.04661331 | 2.55588 | 3.857 | 26.479 | 2.072 | 67.592 |
| G | 2019 | H | 0.3658697 | 1.637972 | 27.380 | 16.464 | 1.873 | 54.284 |
| G | 2020 | If | 0.2238611 | 1.031617 | 14.333 | 46.099 | 1.641 | 37.927 |
| G | 2020 | L | 0.03533295 | 2.625886 | 2.938 | 26.611 | 2.132 | 68.319 |
| G | 2020 | H | 0.2773297 | 1.912702 | 21.596 | 17.132 | 1.997 | 59.275 |
| G | 2022 | If | 0.5686187 | 0.7611798 | 31.647 | 40.073 | 1.399 | 26.881 |
| G | 2022 | L | 0.0897475 | 2.299491 | 7.278 | 25.950 | 2.039 | 64.734 |
| G | 2022 | H | 0.7044317 | 1.053116 | 45.482 | 14.204 | 1.623 | 38.691 |

Las probabilidades anuales son de primera salida del estado If/L/H, con progresión, recuperación/regresión y egreso demográfico competitivos. Se integró supervivencia con el calendario lineal de mortalidad de cada año, verificando suma de probabilidades uno. No son tasas multiplicadas por 100 ni riesgos vitales de cáncer desde infección. El tiempo local 1/(progresión+competidor+df) congela los riesgos iniciales y no representa duración total hasta CC. progression_competing_risks.csv conserva los ocho años de los cuatro modelos.

La plausibilidad exige revisar conjuntamente tasas y probabilidades, no sólo If/L/H dentro de las cotas. Tasas rápidas pueden compensar reservas iniciales menores; factores distintos por año no prueban cambios de historia natural. Las referencias clínicas y las diferencias entre estados y categorías observacionales ya discutidas en [la auditoría epidemiológica](tr4_epidemiological_plausibility.md) siguen siendo limitaciones; G no valida automáticamente las progresiones ni resuelve la definición operativa de SICAM.

## Estados, fuerzas y vacunación

| Modelo | If0 | Im máximo % | Im cierre % | Vf máximo % | Vf cierre % | Bf cierre % |
| --- | --- | --- | --- | --- | --- | --- |
| F1 | 7.457372e-24 | 40.15906 | 29.40118 | 90.4715 | 85.11728 | 0.3914532 |
| F2 | 0.021 | 30.92597 | 14.91443 | 81.30018 | 77.90357 | 3.232143 |
| E2 | 0.021 | 31.49459 | 16.2748 | 75.56303 | 72.93794 | 6.925317 |
| G | 0.021 | 33.47128 | 18.67693 | 89.939 | 84.73218 | 0.3573384 |

Los extremos corresponden a la malla guardada y no son intervalos de incertidumbre. Lambda_f=beta_f Im/Nm y lambda_m=beta_m(If+L+H)/Nf son fuerzas poblacionales; la fuerza residual en vacunadas es (1−eV)lambda_f y la susceptibilidad efectiva es Sf+(1−eV)Vf. Im0=0.05 permanece condicionado y no hay una serie masculina observada que valide Im posterior. Vf describe el stock bajo el calendario agregado, no una medición de cobertura. 2024.0 cierra 2023 y no representa una reconstrucción adicional.

## Compensaciones e identificabilidad local

Jacobiano físico 31×14 completo; rango numérico 14; condición reescalada 1697.34.

| Parámetro 1 | Parámetro 2 | Coseno de columnas |
| --- | --- | --- |
| beta_f1 | beta_m1 | 0.9989186 |
| H0 | PrC1 | 0.9340171 |
| If0 | PL1 | 0.859282 |
| L0 | PH1 | 0.8543752 |
| PH1 | b4 | 0.815869 |
| L0 | PL1 | 0.7775934 |
| L0 | b4 | 0.7287144 |
| If0 | L0 | 0.7226268 |
| PL1 | b4 | 0.712963 |
| PL1 | PH1 | 0.642273 |
| beta_m1 | a4 | 0.6385721 |
| If0 | beta_f1 | 0.6112685 |

Se usaron diferencias finitas factibles: CI con paso 0.001 del ancho del dominio, dirigido hacia dentro en límites superiores; tasas con la escala física heredada. Las columnas se reescalaron por los anchos de CI y max(|tasa|,escala) para el resto. La condición depende de estas escalas y no es directamente intercambiable con la de F. Los cosenos miden alineamiento de columnas, no correlaciones posteriores. Se conserva también la dirección singular más débil. Rango numérico completo y convergencia no prueban identificación epidemiológica ni estructural. No hubo perfiles, MCMC ni nuevos experimentos de sensibilidad. multistart_parameter_spread.csv muestra las compensaciones entre candidatos ya calculados.

## Semillas, presupuesto y precisión

| Inicio | J inicial | J búsqueda | Convergencia conjunta | Integraciones | Segundos | Motivo |
| --- | --- | --- | --- | --- | --- | --- |
| central_F2_rates | 4.066324 | 0.5258326 | True | 342 | 13.49 | `ftol` termination condition is satisfied. |
| central_F1_rates | 50.24985 | 0.5258326 | True | 385 | 16.09 | `ftol` termination condition is satisfied. |
| central_E2_rates | 4.209586 | 0.5258326 | True | 349 | 13.89 | `ftol` termination condition is satisfied. |
| central_numeric_rates | 3.961531 | 0.5258326 | True | 377 | 14.42 | `ftol` termination condition is satisfied. |
| lower_quartile_F2_rates | 4.105537 | 0.5258326 | True | 360 | 14.03 | `ftol` termination condition is satisfied. |
| upper_quartile_F2_rates | 4.01278 | 0.5258326 | True | 340 | 13.45 | `ftol` termination condition is satisfied. |

Los seis inicios reproducibles quedaron congelados antes de evaluar trayectorias: CI centrales con tasas F2, F1, E2 incrustado y numéricas; dos posiciones interiores de la caja (25 % y 75 %) con tasas F2. Esas posiciones son inicializaciones numéricas y no nuevos intervalos epidemiológicos. Las tres etapas CI/tasas/conjunto mantuvieron dimensiones 3/11/14 y nfev máximos 10/15/80. TRF lineal, ftol=xtol=1e-7, gtol=1e-6. Los presupuestos no se ampliaron tras resultados.

Búsqueda: 2153/9000 integraciones, 85.553/1800 segundos; fallos=0. Comprobaciones: 26/180 integraciones y 2.814/90 segundos, incluidas las cinco trayectorias previas y el único Jacobiano local. nfev no cuenta por sí solo todas las integraciones de diferencias finitas. La selección exigió precisión/admisibilidad, prefirió convergencia conjunta y después menor J_bal estricto, con orden de semilla para empates.

LSODA: búsqueda rtol=1e-9/atol=1e-12, paso máximo 0.2 años; comprobación estricta 1e-11/1e-14 y cuadratura independiente. Balance máximo=8.88178e-16; estado mínimo=0; error de cuadratura normalizada=9.3404e-15; continuidad en 2022=0. Los 128 extremos de acumuladores de los cuatro candidatos coinciden con las predicciones archivadas, máximo error 0 casos. Sólo los cuatro acumuladores se reinician anualmente; los ocho estados permanecen continuos.

Se conservan constant_population_differentiated, quinquenio_15_19 desde 2016, eV, recuperación, regresión, mortalidades y denominadores originales. Los archivos fuente y las copias de F1/F2/E2 se verifican por SHA-256; las referencias no se recalibraron. La evidencia final está en preservation_checks.json y artifact_checks.json.

## Archivos y figuras

Informe: `G:\Mi unidad\4 - Simulación\Python_HPV\docs\tr4_joint_epidemiological_CI_experiment_G_results.md`

Resultados: `G:\Mi unidad\4 - Simulación\Python_HPV\results\tr4_joint_epidemiological_CI_experiment_G\run_20261110_G01`

Figuras: `G:\Mi unidad\4 - Simulación\Python_HPV\results\tr4_joint_epidemiological_CI_experiment_G\run_20261110_G01\figures`

| PNG generado | Contenido |
| --- | --- |
| annual_incidence_F1_F2_E2_G_SICAM.png | Incidencias anuales de F1, F2, E2 y G frente a SICAM. |
| interannual_changes_F1_F2_E2_G.png | Cambios interanuales de los cuatro candidatos y de los registros. |
| HPV_f_annual_accumulation_F1_F2_E2_G.png | HPV femenino: acumulación intranual en ocho paneles; totales SICAM sin trayectoria mensual inventada. |
| LSIL_annual_accumulation_F1_F2_E2_G.png | LSIL: acumulación intranual en ocho paneles; totales SICAM sin trayectoria mensual inventada. |
| HSIL_annual_accumulation_F1_F2_E2_G.png | HSIL: acumulación intranual en ocho paneles; totales SICAM sin trayectoria mensual inventada. |
| CC_annual_accumulation_F1_F2_E2_G.png | CC: acumulación intranual en ocho paneles; totales SICAM sin trayectoria mensual inventada. |
| eight_compartments_F1_F2_E2_G.png | Evolución de los ocho compartimentos de los cuatro candidatos. |
| forces_of_infection_F1_F2_E2_G.png | Fuerzas de infección femenina y masculina. |
| vaccination_effective_susceptibility_F1_F2_E2_G.png | Evolución de Vf y susceptibilidad efectiva femenina. |
| transmission_by_period_F1_F2_E2_G.png | Coeficientes de transmisión de ambos sexos por periodo. |
| progression_rates_by_period_F1_F2_E2_G.png | PL, PH y PrC por periodo; escalones sin reinicialización de estados. |
| competitive_progression_probabilities_F1_F2_E2_G.png | Probabilidades anuales de progresión con recuperación/regresión y salida demográfica. |
| initial_conditions_domains_F1_F2_E2_G.png | CI de los cuatro candidatos; detalle de G dentro de los dominios condicionados. |

Se generaron las trece figuras previstas y ninguna categoría quedó omitida. Para abrir un PNG en VS Code: Ctrl+P, pegar la ruta completa de la carpeta de figuras seguida del nombre exacto y Enter. Para este informe: Ctrl+P y su ruta completa; Ctrl+Shift+V para la vista previa.

### Incidencias anuales de F1, F2, E2 y G frente a SICAM.

![Incidencias anuales de F1, F2, E2 y G frente a SICAM.](../results/tr4_joint_epidemiological_CI_experiment_G/run_20261110_G01/figures/annual_incidence_F1_F2_E2_G_SICAM.png)

### Cambios interanuales de los cuatro candidatos y de los registros.

![Cambios interanuales de los cuatro candidatos y de los registros.](../results/tr4_joint_epidemiological_CI_experiment_G/run_20261110_G01/figures/interannual_changes_F1_F2_E2_G.png)

### HPV femenino: acumulación intranual en ocho paneles; totales SICAM sin trayectoria mensual inventada.

![HPV femenino: acumulación intranual en ocho paneles; totales SICAM sin trayectoria mensual inventada.](../results/tr4_joint_epidemiological_CI_experiment_G/run_20261110_G01/figures/HPV_f_annual_accumulation_F1_F2_E2_G.png)

### LSIL: acumulación intranual en ocho paneles; totales SICAM sin trayectoria mensual inventada.

![LSIL: acumulación intranual en ocho paneles; totales SICAM sin trayectoria mensual inventada.](../results/tr4_joint_epidemiological_CI_experiment_G/run_20261110_G01/figures/LSIL_annual_accumulation_F1_F2_E2_G.png)

### HSIL: acumulación intranual en ocho paneles; totales SICAM sin trayectoria mensual inventada.

![HSIL: acumulación intranual en ocho paneles; totales SICAM sin trayectoria mensual inventada.](../results/tr4_joint_epidemiological_CI_experiment_G/run_20261110_G01/figures/HSIL_annual_accumulation_F1_F2_E2_G.png)

### CC: acumulación intranual en ocho paneles; totales SICAM sin trayectoria mensual inventada.

![CC: acumulación intranual en ocho paneles; totales SICAM sin trayectoria mensual inventada.](../results/tr4_joint_epidemiological_CI_experiment_G/run_20261110_G01/figures/CC_annual_accumulation_F1_F2_E2_G.png)

### Evolución de los ocho compartimentos de los cuatro candidatos.

![Evolución de los ocho compartimentos de los cuatro candidatos.](../results/tr4_joint_epidemiological_CI_experiment_G/run_20261110_G01/figures/eight_compartments_F1_F2_E2_G.png)

### Fuerzas de infección femenina y masculina.

![Fuerzas de infección femenina y masculina.](../results/tr4_joint_epidemiological_CI_experiment_G/run_20261110_G01/figures/forces_of_infection_F1_F2_E2_G.png)

### Evolución de Vf y susceptibilidad efectiva femenina.

![Evolución de Vf y susceptibilidad efectiva femenina.](../results/tr4_joint_epidemiological_CI_experiment_G/run_20261110_G01/figures/vaccination_effective_susceptibility_F1_F2_E2_G.png)

### Coeficientes de transmisión de ambos sexos por periodo.

![Coeficientes de transmisión de ambos sexos por periodo.](../results/tr4_joint_epidemiological_CI_experiment_G/run_20261110_G01/figures/transmission_by_period_F1_F2_E2_G.png)

### PL, PH y PrC por periodo; escalones sin reinicialización de estados.

![PL, PH y PrC por periodo; escalones sin reinicialización de estados.](../results/tr4_joint_epidemiological_CI_experiment_G/run_20261110_G01/figures/progression_rates_by_period_F1_F2_E2_G.png)

### Probabilidades anuales de progresión con recuperación/regresión y salida demográfica.

![Probabilidades anuales de progresión con recuperación/regresión y salida demográfica.](../results/tr4_joint_epidemiological_CI_experiment_G/run_20261110_G01/figures/competitive_progression_probabilities_F1_F2_E2_G.png)

### CI de los cuatro candidatos; detalle de G dentro de los dominios condicionados.

![CI de los cuatro candidatos; detalle de G dentro de los dominios condicionados.](../results/tr4_joint_epidemiological_CI_experiment_G/run_20261110_G01/figures/initial_conditions_domains_F1_F2_E2_G.png)

## Detención

El trabajo termina después de G y su comparación con F1/F2/E2. No se ejecutaron otros experimentos ni reconstrucciones anteriores a 2016. La compatibilidad se interpreta sólo bajo las restricciones y condicionantes aprobados; queda para revisión de la investigadora decidir si el coste descriptivo y las progresiones resultantes son aceptables.
