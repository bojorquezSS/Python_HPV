# Tr4: M1 temporal con condiciones iniciales epidemiológicas fijas

## Resultado y alcance

Se ejecutó una sola calibración nueva de **seis parámetros**, con las ocho CI epidemiológicas fijas y Vf0=0. El candidato numérico seleccionado procede de **reference_B_rates**, con convergencia conjunta. Las referencias A y B se copiaron y reprodujeron con parámetros congelados, sin reajustarlas. No se ejecutaron M3, M4, progresiones variables ni reconstrucciones anteriores a 2016.

| Magnitud | A: CI libres/Vf positivo | B: CI libres/Vf cero | Nuevo: CI fijas |
| --- | --- | --- | --- |
| J_bal | 0.1350525 | 0.1350066 | 1.555997 |
| J_raw | 0.1281874 | 0.1281442 | 1.476053 |
| J_uniform | 0.2200524 | 0.2201828 | 1.316116 |

El J_bal nuevo equivale a 11.52 veces A y 11.53 veces B. Son pérdidas descriptivas, no verosimilitudes ni pruebas de significación. Los tres candidatos utilizan las mismas 31 observaciones, escalas, pesos y operador de incidencia. Todos los años 2016–2023 participaron: **no existe validación temporal independiente**.

**Dictamen científico:** la búsqueda exploratoria convergió, pero el candidato obtenido no reproduce razonablemente el conjunto de trayectorias SICAM, especialmente LSIL, HSIL y CC posteriores. Las tasas se ajustaron de nuevo y bajaron notablemente; eso no compensó el efecto de las reservas iniciales fijas. Se conserva el resultado sin cambiar después las CI para reducir el error. Este resultado describe el contrato y la búsqueda realizados; no demuestra que se haya encontrado un mínimo global ni que toda parametrización o hipótesis alternativa sea imposible.

## Contrato, fuentes y parámetros

Las CI se obtuvieron mediante la función central calculate_initial_conditions(coverage=0.), conservando los valores epidemiológicos originales. Se usaron sus productos de prevalencia y su balance mediante el constructor de M1; no se copiaron las CI óptimas de calibraciones. El cambio local de cobertura afecta sólo al stock inicial; no modifica el calendario de vacunación. Fuente y valores originales: central_initial_conditions_source.json.

| Estado | A | B | Nuevo, fijo |
| --- | --- | --- | --- |
| Sf | 0.9695223 | 0.9973029 | 0.9686812 |
| Vf | 0.0277756 | 0 | 0 |
| If | 1.21319e-21 | 2.057308e-23 | 0.024 |
| L | 0.002332213 | 0.002327358 | 0.0062832 |
| H | 5.186326e-05 | 5.177707e-05 | 0.0007176 |
| Cf | 0.000318 | 0.000318 | 0.000318 |
| Sm | 0.95 | 0.95 | 0.95 |
| Im | 0.05 | 0.05 | 0.05 |

El nuevo estado fijo es `(0.9686812,0,0.024,0.0062832,0.0007176,0.000318,0.95,0.05)`, con sumas uno por sexo. If0 significa infección fuera de L/H; Bf0=If0+L0+H0=0.0310008, es decir 3.10008 %. El 2.4 % se fija como If0 por el contrato autorizado de este experimento; el ajuste no verifica documentalmente esa interpretación. Las CI son condicionantes aprobados, no nuevos datos exactos medidos por SICAM.

| Parámetro | A | B | Nuevo | Unidad |
| --- | --- | --- | --- | --- |
| beta_f1 | 0.01048295 | 0.01009827 | 0.007774463 | year^-1 |
| beta_m1 | 175.855 | 179.7306 | 35.96452 | year^-1 |
| a2 | 1.03488 | 1.045431 | 2.222348 | dimensionless |
| PL | 2.449667 | 2.451304 | 0.1260789 | year^-1 |
| PH | 0.06607707 | 0.06610679 | 0.04678394 | year^-1 |
| PrC | 0.8432773 | 0.8437957 | 0.2348045 | year^-1 |

Las betas cambian por el factor compartido a2 desde 2019; PL/PH/PrC siguen constantes pero se estimaron de nuevo, sin cotas derivadas de sus óptimos anteriores. Ninguna CI forma parte de las seis coordenadas libres. Se conservan gamma_f=0.72, gamma_m=1.36, rI=0.32, rL=0.22 años⁻¹, eV=0.93, Cf0/Im0, calendarios y cierres. LSODA, quinquenio_15_19 y constant_population_differentiated reutilizan las ocho ecuaciones originales.

Respecto de B, PL disminuye **94.86 %**, PH **29.23 %** y PrC **72.17 %**. Por tanto, no se conservaron las progresiones anteriores como valores obligatorios. Beta_m,1 disminuye aproximadamente 80 %, pero a2 pasa de 1.0454 a **2.2223**: las dos betas se multiplican por 2.22 desde 2019, un aumento entre bloques de 122.23 %. El ajuste requiere un cambio temporal mucho mayor, sin demostrar que la transmisión real aumentara en esa proporción.

El [protocolo previo](tr4_fixed_epidemiological_initial_conditions_protocol.md) fija semillas y presupuesto; execution_contract.json quedó guardado antes de las pruebas. Se usaron las tasas de los óptimos A/B, la semilla numérica y tres colas de tasas independientes del common_configuration original; sus CI no se copiaron. Seis coordenadas log1p, pérdida lineal, trf y escalas de tasas M1; no se reutilizaron las coordenadas internas de CI del ajuste anterior.

## Ajuste inicial, global y por periodo

| Indicador | SICAM 2016 | A | B | Nuevo |
| --- | --- | --- | --- | --- |
| HPV_f | 27319.0 | 25680.15 | 25731.7 | 32255.17 |
| LSIL | 10798.0 | 21824.43 | 21837.69 | 49372.6 |
| HSIL | 4317.0 | 3359.7 | 3355.21 | 6695.33 |
| CC | Sin observación | 1611.116 | 1609.328 | 3704.441 |

CC 2016 es sólo predicción y no aporta residuo ni dato reconstruido. Las incidencias son Pob_F multiplicado por la integral anual de qf, PL·If, PH·L y PrC·H; no diferencias netas ni prevalencias. Los acumuladores se reinician anualmente y los estados permanecen continuos.

La principal discrepancia inicial es LSIL: **49 373 predichos frente a 10 798 observados (+357.24 %)**. Aunque PL bajó, la reserva If0=0.024 sigue generando un flujo temprano importante. Con la probabilidad de primera progresión de 2016 calculada para este candidato, la contribución directa mínima de esa reserva es `Pob_F·If0·F_If→L≈45 689` casos. Es una cota algebraica con las tasas nuevas, no otra simulación ni una restricción impuesta. La antigua cota de aproximadamente 399 200 correspondía a PL≈2.45 y no se aplica a esta PL nueva de 0.1261.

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
| fixed_CI_M1 | HPV_f | 6362.4 | 45.65 | 0.07733279 |
| fixed_CI_M1 | LSIL | 23282.1 | 98.76 | 0.8309535 |
| fixed_CI_M1 | HSIL | 2124.5 | 44.25 | 0.3475287 |
| fixed_CI_M1 | CC | 1422.5 | 31.04 | 0.3001822 |

| Modelo | Periodo | Aporte J_bal |
| --- | --- | --- |
| reference_A | 2016-2019 | 0.07681237 |
| reference_A | 2020-2021 | 0.04360686 |
| reference_A | 2022-2023 | 0.01463327 |
| reference_B | 2016-2019 | 0.07677132 |
| reference_B | 2020-2021 | 0.04367478 |
| reference_B | 2022-2023 | 0.01456048 |
| fixed_CI_M1 | 2016-2019 | 0.5582551 |
| fixed_CI_M1 | 2020-2021 | 0.06134527 |
| fixed_CI_M1 | 2022-2023 | 0.9363968 |

Las métricas detalladas se guardan por indicador y por periodos de ponderación y transmisión. Los primeros tres periodos de la tabla particionan cada objetivo; las vistas por bloques de beta en el CSV no deben sumarse de nuevo a ellos. El peso 0.3 reduce influencia de residuos pandémicos, pero no estima ni corrige subregistro. J_raw y J_uniform se registraron sin seleccionar por ellos.

LSIL aporta **0.83095** al objetivo global de 1.556, seguido de HSIL (0.34753), CC (0.30018) y HPV femenino (0.07733). La pérdida no se debe exclusivamente a los años pandémicos: hay un exceso muy grande de LSIL 2016 y subestimaciones tardías de lesiones y CC fuera de 2020–2021.

## Trayectorias y cambios interanuales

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
| fixed_CI_M1 | HPV_f | 4 | 7 | 0 |
| fixed_CI_M1 | LSIL | 2 | 7 | 0 |
| fixed_CI_M1 | HSIL | 3 | 7 | 0 |
| fixed_CI_M1 | CC | 1 | 6 | 0 |

Totales: A 21/27, B 21/27, CI fijas 10/27. El CSV conserva cambios en casos, crecimientos porcentuales y diferencias de magnitud. Un cambio menor que dos veces la mayor discrepancia de precisión normal/estricta (6.343e-05 casos) se clasifica numéricamente indeterminado; no es un criterio clínico ni un término adicional del ajuste.

Las figuras muestran las caídas y recuperaciones y permiten distinguir coincidencia de signo de coincidencia de magnitud. No se modificaron después las CI, el calendario, los pesos o el modelo para mejorar años particulares. La historia de detección sigue siendo una hipótesis separada del mecanismo biológico de Tr4.

La forma de las trayectorias resume el problema:

- **HPV femenino:** concuerda con cuatro de siete cambios. Reproduce el aumento 2018→2019 mediante el salto de betas, pero después disminuye durante 2020–2023, mientras SICAM se recupera. En 2023 predice 15 456 frente a 15 900 (−2.79 %); este extremo cercano no constituye una reproducción adecuada de toda la trayectoria. En 2020 predice 19 009 frente a 6686 (+184.31 %).
- **LSIL:** disminuye todos los años, de 49 373 a 4855, y sólo concuerda con dos de siete direcciones. SICAM pasa de 10 798 a 35 321 entre 2016 y 2017 y se recupera a 33 705 en 2023; la subestimación final es 85.59 %.
- **HSIL:** también disminuye, de 6695 a 1680. Concuerda con tres de siete direcciones y no reproduce el repunte observado en 2021–2023. En 2023 el error es −68.45 %.
- **CC:** los casos simulados disminuyen de 3539 en 2017 a 1437 en 2023, frente a 2544 y 4133 registrados. Sólo concuerda con una de seis direcciones; la subestimación final es 65.22 %. CC 2016 sigue excluido de la comparación observacional.

El nuevo candidato no representa la recuperación conjunta posterior a 2020. Esta discrepancia no se corrige multiplicando los registros por sus pesos: los pesos sólo alteran la pérdida.

## Estados, transmisión, vacunación y plausibilidad

| Magnitud | A: CI libres/Vf positivo | B: CI libres/Vf cero | Nuevo: CI fijas |
| --- | --- | --- | --- |
| Im máximo % | 33.32255 | 34.03466 | 33.47957 |
| Im cierre 2023 % | 33.32255 | 34.03466 | 16.33118 |
| Vf máximo % | 90.76789 | 90.61479 | 89.9439 |
| Vf cierre 2023 % | 85.31333 | 85.20703 | 84.73575 |
| Bf cierre 2023 % | 0.3846065 | 0.3845278 | 0.2991814 |
| lambda_f rango | 0.0005241474–0.003615029 | 0.0005049137–0.003593054 | 0.0003887232–0.005089588 |
| lambda_m rango | 0.4192517–0.6999411 | 0.4276034–0.722512 | 0.2391228–1.114929 |

Los rangos son extremos de malla, no incertidumbre. El punto 2024.0 es sólo cierre de 2023. Las fuerzas son lambda_f=beta_f·Im/Nm y lambda_m=beta_m·(If+L+H)/Nf; vacunadas tienen fuerza 0.07 lambda_f. Un coeficiente de transmisión no es probabilidad por pareja. Los CSV incluyen las fuerzas, susceptibles efectivos, Vf y stocks por sexo.

La caída de beta_m no equivale a una eliminación del reservorio masculino alto: **Im máximo=33.48 %**, prácticamente del mismo orden que A/B. Im final sí baja a **16.33 %**, frente a 34.03 % en B, pero no hay observaciones masculinas independientes en el objetivo que validen esa trayectoria. La fuerza masculina inicial es 1.1149 años⁻¹, mayor que 0.4276 en B, porque el reservorio femenino inicial fijo es mucho mayor. Coeficiente y fuerza deben interpretarse conjuntamente.

El máximo de Vf baja de 90.61 % en B a **89.94 %**, y el cierre pasa de 85.21 % a **84.74 %**. El gran crecimiento posterior de Vf persiste; no se valida así la equivalencia entre cobertura por cohorte y fracción vacunada de toda la población. Sf termina en 14.90 % y Sm en 83.67 %, conservando los balances respectivos.

En los estados de enfermedad, If cae de 2.4 % a **0.1447 %**, L de 0.62832 % a **0.13184 %** y H de 0.07176 % a **0.02261 %**. Con progresiones constantes, la disminución de esos reservorios explica las incidencias tardías bajas. Cf crece inicialmente, alcanza un máximo de aproximadamente 0.06587 % y cierra en 0.06217 %: no contradice la caída de casos nuevos, pues Cf integra entradas menos mortalidad y no es la incidencia anual.

La fijación de If0/L0/H0 altera reservas iniciales y exige que las tasas compensen bajo la misma incidencia observacional. La familia nueva es un subconjunto de la familia B de nueve parámetros: su mínimo global sería mayor o igual que el mínimo global de B; aquí se comparan búsquedas locales acotadas, sin afirmar mínimos globales. A tiene además otra condición vacunal, por lo que su comparación incluye ese cambio científico.

Un mejor o peor J no demuestra por sí solo plausibilidad. También deben revisarse el reservorio masculino, la duración de lesiones, posibles reingresos al mismo flujo, el significado clínico de H/Cf y la correspondencia entre progresión biológica y nuevos diagnósticos SICAM. La fijación de CI no demuestra que sean históricamente alcanzables o que sus referencias usen el mismo universo de observación. No se modificaron esos significados en esta ejecución.

## Progresiones: tasas y riesgos competitivos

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
| fixed_CI_M1 | 2016 | If | 0.1260789 | 1.150064 | 8.422 | 48.094 | 1.578 | 41.907 |
| fixed_CI_M1 | 2016 | L | 0.04678394 | 2.562642 | 3.873 | 26.493 | 1.957 | 67.677 |
| fixed_CI_M1 | 2016 | H | 0.2348045 | 2.090988 | 18.662 | 17.485 | 1.878 | 61.974 |
| fixed_CI_M1 | 2019 | If | 0.1260789 | 1.148474 | 8.417 | 48.067 | 1.669 | 41.847 |
| fixed_CI_M1 | 2019 | L | 0.04678394 | 2.554765 | 3.871 | 26.477 | 2.072 | 67.581 |
| fixed_CI_M1 | 2019 | H | 0.2348045 | 2.085741 | 18.651 | 17.475 | 1.988 | 61.886 |

Para un estado ocupado el 1 de enero, p es la progresión, r la recuperación/regresión y df(u)=df(0)+s·u. Se calcula S(u)=exp[−(p+r+df(0))u−s·u²/2] y F_prog=integral_0^1 p·S(u)du, más las probabilidades de salida por r, df y no salida. Suman uno; no se equipara una tasa con porcentaje anual. Los tiempos locales 1/(p+r+df(0)) congelan el riesgo inicial y no son supervivencia ni tiempo total hasta CC. La tabla completa contiene 72 filas; L→If y H→L son regresiones, no necesariamente eliminación de HPV.

Condición local reescalada: 768.5035; coseno beta_f–beta_m: 0.9989918. No son intervalos de confianza ni prueba de identificación estructural.

El Jacobiano adicional se limita a las seis tasas con CI invariantes. No hay perfiles, MCMC, intervalos ni sensibilidad amplia. La identificación de las CI no se evaluó porque están fijadas; reducir la dimensión no añade datos de prevalencia ni elimina automáticamente compensaciones entre tasas.

Con las tasas nuevas, las probabilidades de primera progresión en 2016 son **8.42 % para If→L**, **3.87 % para L→H** y **18.66 % para H→CC**, frente a aproximadamente 73.58 %, 5.42 % y 51.44 % en B. El cambio es importante, pero no basta para declarar plausibilidad de historia natural: 18.66 % de primera progresión anual a CC todavía exige una definición clínica y evidencia compatibles de H. No se aplicaron límites adicionales para aceptar o rechazar esas tasas.

## Convergencia, presupuesto y pruebas

| Inicio | J_bal búsqueda | Convergencia conjunta | Estado/motivo | Integraciones | Segundos |
| --- | --- | --- | --- | --- | --- |
| reference_A_rates | 1.555997 | True | `gtol` termination condition is satisfied. | 102 | 2.89 |
| reference_B_rates | 1.555997 | True | `ftol` termination condition is satisfied. | 83 | 2.39 |
| numeric_rates_reference | 1.555997 | True | `ftol` termination condition is satisfied. | 118 | 3.34 |
| independent_1 | 1.555997 | True | `ftol` termination condition is satisfied. | 126 | 3.50 |
| independent_2 | 1.555997 | True | `ftol` termination condition is satisfied. | 116 | 3.18 |
| independent_3 | 1.555997 | True | `ftol` termination condition is satisfied. | 115 | 3.20 |

Búsqueda: 660/6000 integraciones completas, 18.63/1200 s; fallos 0; comprobaciones del estado inicial en cada evaluación completa: 660. Hasta 1000 integraciones por inicio; bloques de 15 y 80 evaluaciones de las seis tasas. No hubo bloque de CI. Los archivos start_*.json distinguen convergencia, agotamiento, fallo, nfev/njev, optimalidad y estados; convergencia no equivale a unicidad o aceptación epidemiológica.

Reserva de comprobación: 17/120 integraciones y 1.20/60 s, incluyendo pruebas con trayectorias fijas, reproducción de ambas referencias, verificaciones estrictas y un Jacobiano local. Los óptimos A/B no se reajustaron. Se conserva el resultado peor si lo hubiera, sin repetir el experimento ni alterar CI.

Las pruebas focalizadas verificaron lectura central, productos L0/H0/Cf0, Vf0 cero, dimensión seis, estado invariante frente a tasas/cachés, balances, observaciones y residuos, vacunación desde 2016, continuidad, positividad, reinicio anual de acumuladores, precisión y reproducción. Ver focused_tests.txt y preflight_budget.json; no se modificaron pruebas históricas.

El primer intento de pruebas falló antes de integrar porque el doble de prueba del constructor ocultaba su firma a la introspección de entradas centrales. Se corrigió el test, se conservaron focused_tests_initial_attempt.txt y preflight_budget_initial_attempt.json y después pasaron los siete controles. Ese intento no ejecutó optimización ni trayectorias; su tiempo se incluyó en la reserva reportada.

Verificación estricta LSODA a rtol=1e-11/atol=1e-14: error de balance 3.22e-15; mínimo de estado 0; cuadratura independiente normalizada 1.29e-14; continuidad 2022 0. Los 96 extremos anuales de los tres candidatos coinciden con sus CSV, diferencia máxima 0 casos. Se comprobaron probabilidades dentro de 1e-12.

El manifiesto de preservación verifica 2248 archivos históricos intactos y las copias de ambas referencias. No se modificaron SICAM, ecuaciones, prevalencias centrales, MATLAB, Tr6, Tr8 o resultados anteriores. Semillas, CI, tasas, métricas, fuentes, logs, cuadraturas y diagnósticos se guardaron en el directorio nuevo.

## Ubicación de resultados y figuras

Informe: `G:\Mi unidad\4 - Simulación\Python_HPV\docs\tr4_fixed_epidemiological_initial_conditions_results.md`

Resultados: `G:\Mi unidad\4 - Simulación\Python_HPV\results\tr4_fixed_epidemiological_initial_conditions\run_20261110_8dc32f71`

Figuras: `G:\Mi unidad\4 - Simulación\Python_HPV\results\tr4_fixed_epidemiological_initial_conditions\run_20261110_8dc32f71\figures`

| PNG generado | Contenido |
| --- | --- |
| annual_incidence_A_B_fixed_CI_SICAM.png | Incidencias anuales de A, B y CI fijas frente a SICAM. |
| interannual_changes_A_B_fixed_CI.png | Cambios interanuales de los tres candidatos y de los registros. |
| HPV_f_annual_accumulation_A_B_fixed_CI.png | HPV femenino: acumulación intranual en ocho paneles; totales SICAM sin trayectoria mensual inventada. |
| LSIL_annual_accumulation_A_B_fixed_CI.png | LSIL: acumulación intranual en ocho paneles; totales SICAM sin trayectoria mensual inventada. |
| HSIL_annual_accumulation_A_B_fixed_CI.png | HSIL: acumulación intranual en ocho paneles; totales SICAM sin trayectoria mensual inventada. |
| CC_annual_accumulation_A_B_fixed_CI.png | CC: acumulación intranual en ocho paneles; totales SICAM sin trayectoria mensual inventada. |
| eight_compartments_A_B_fixed_CI.png | Evolución de los ocho compartimentos de los tres candidatos. |
| forces_of_infection_A_B_fixed_CI.png | Fuerzas de infección femenina y masculina. |
| progression_rates_probabilities_A_B_fixed_CI.png | PL, PH, PrC y probabilidades anuales de primera progresión. |
| vaccination_effective_susceptibility_A_B_fixed_CI.png | Evolución de Vf y susceptibilidad efectiva femenina. |
| transmission_by_period_A_B_fixed_CI.png | Coeficientes de transmisión de ambos sexos por periodo. |

Se generaron las once figuras; ninguna categoría solicitada quedó omitida. En Visual Studio Code, Ctrl+P y pegar la ruta completa de un PNG lo abre. Para ver este informe con las figuras incrustadas, abrir el Markdown y usar Ctrl+Shift+V. Los fondos distinguen pesos 1.0/0.3/1.5 y la línea de 2019 marca el cambio de betas, sin reinicialización. En los acumulados, SICAM sólo es el total anual horizontal; no se inventa una serie mensual y CC 2016 se indica sin observación.

### Incidencias anuales de A, B y CI fijas frente a SICAM.

![Incidencias anuales de A, B y CI fijas frente a SICAM.](../results/tr4_fixed_epidemiological_initial_conditions/run_20261110_8dc32f71/figures/annual_incidence_A_B_fixed_CI_SICAM.png)

### Cambios interanuales de los tres candidatos y de los registros.

![Cambios interanuales de los tres candidatos y de los registros.](../results/tr4_fixed_epidemiological_initial_conditions/run_20261110_8dc32f71/figures/interannual_changes_A_B_fixed_CI.png)

### HPV femenino: acumulación intranual en ocho paneles; totales SICAM sin trayectoria mensual inventada.

![HPV femenino: acumulación intranual en ocho paneles; totales SICAM sin trayectoria mensual inventada.](../results/tr4_fixed_epidemiological_initial_conditions/run_20261110_8dc32f71/figures/HPV_f_annual_accumulation_A_B_fixed_CI.png)

### LSIL: acumulación intranual en ocho paneles; totales SICAM sin trayectoria mensual inventada.

![LSIL: acumulación intranual en ocho paneles; totales SICAM sin trayectoria mensual inventada.](../results/tr4_fixed_epidemiological_initial_conditions/run_20261110_8dc32f71/figures/LSIL_annual_accumulation_A_B_fixed_CI.png)

### HSIL: acumulación intranual en ocho paneles; totales SICAM sin trayectoria mensual inventada.

![HSIL: acumulación intranual en ocho paneles; totales SICAM sin trayectoria mensual inventada.](../results/tr4_fixed_epidemiological_initial_conditions/run_20261110_8dc32f71/figures/HSIL_annual_accumulation_A_B_fixed_CI.png)

### CC: acumulación intranual en ocho paneles; totales SICAM sin trayectoria mensual inventada.

![CC: acumulación intranual en ocho paneles; totales SICAM sin trayectoria mensual inventada.](../results/tr4_fixed_epidemiological_initial_conditions/run_20261110_8dc32f71/figures/CC_annual_accumulation_A_B_fixed_CI.png)

### Evolución de los ocho compartimentos de los tres candidatos.

![Evolución de los ocho compartimentos de los tres candidatos.](../results/tr4_fixed_epidemiological_initial_conditions/run_20261110_8dc32f71/figures/eight_compartments_A_B_fixed_CI.png)

### Fuerzas de infección femenina y masculina.

![Fuerzas de infección femenina y masculina.](../results/tr4_fixed_epidemiological_initial_conditions/run_20261110_8dc32f71/figures/forces_of_infection_A_B_fixed_CI.png)

### PL, PH, PrC y probabilidades anuales de primera progresión.

![PL, PH, PrC y probabilidades anuales de primera progresión.](../results/tr4_fixed_epidemiological_initial_conditions/run_20261110_8dc32f71/figures/progression_rates_probabilities_A_B_fixed_CI.png)

### Evolución de Vf y susceptibilidad efectiva femenina.

![Evolución de Vf y susceptibilidad efectiva femenina.](../results/tr4_fixed_epidemiological_initial_conditions/run_20261110_8dc32f71/figures/vaccination_effective_susceptibility_A_B_fixed_CI.png)

### Coeficientes de transmisión de ambos sexos por periodo.

![Coeficientes de transmisión de ambos sexos por periodo.](../results/tr4_fixed_epidemiological_initial_conditions/run_20261110_8dc32f71/figures/transmission_by_period_A_B_fixed_CI.png)

## Cierre

El candidato se conserva como resultado exploratorio condicionado a las CI fijas aprobadas. En esta ejecución, imponer esas reservas y volver a estimar sólo tasas redujo PL/PrC, pero empeoró sustancialmente la concordancia con SICAM y no reprodujo la recuperación de lesiones y CC. No se altera el contrato para reducir el error ni se da por probado un estado histórico defendible. La convergencia de seis inicios hacia pérdidas parecidas refuerza el resultado numérico dentro del procedimiento empleado, sin demostrar imposibilidad global de otras tasas ni invalidar por sí sola las referencias bibliográficas. Se detiene la ejecución tras esta única calibración y su comparación, sin nuevas familias ni reconstrucciones.
