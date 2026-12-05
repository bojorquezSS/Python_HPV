# Tr4 — Experimento E: cuatro bloques de transmisión

## Dictamen científico

**Los cuatro bloques mejoran el ajuste agregado de HPV, pero no resuelven el problema de una infección femenina inicial epidemiológicamente defendible.** E1 reduce J_bal aproximadamente 28.39 % respecto de D y vuelve a If0≈0. E2 mantiene If0 positivo por imposición del escenario, termina en su límite inferior 0.021 y obtiene una pérdida 4.92 veces la de E1, con compensaciones muy grandes en lesiones iniciales y progresiones. Ninguno se acepta aquí como estado epidemiológico definitivo ni como enlace histórico.

| Resultado | D | E1 libre | E2 restringido |
|---|---:|---:|---:|
| J_bal | 0.132503 | 0.094888 | 0.466679 |
| If0 | ≈0 | 1.88×10⁻²⁶ | 0.021, límite inferior |
| L0 | 0.00285783 | 0.00236174 | 0.06492462 |
| H0 | 0.00010986 | 0.00010297 | 0.14545758 |
| Cambios interanuales concordantes | 21/27 | 20/27 | 14/27 |
| Im máximo | 32.93 % | 47.32 % | 31.49 % |
| Im cierre de 2023 | 32.93 % | 38.56 % | 16.27 % |
| Vf máximo | 90.58 % | 90.60 % | 75.56 % |

**Qué mejora E1.** El aporte HPV a J_bal baja de 0.053366 en D a 0.011240 y su RMSE de 4570.5 a 2399.6 casos; reproduce el signo de los siete cambios anuales de HPV. CC mejora su aporte de 0.018220 a 0.016051. En cambio, LSIL empeora de 0.034150 a 0.035468 y HSIL de 0.026766 a 0.032128; la concordancia HSIL baja de 4/7 a 2/7. La mejora global no representa una mejora conjunta de las cuatro trayectorias. Frente a D, los aportes por periodo se reducen de 0.069460 a 0.037406 en 2016–2019, de 0.048204 a 0.046480 en 2020–2021 y de 0.014839 a 0.011001 en 2022–2023. El periodo pandémico sigue siendo una discrepancia importante.

En 2020 E1 predice HPV 12 008.74 frente a 6686 (+79.61 %), LSIL 30 092.15 frente a 15 929 (+88.91 %), HSIL 4963.50 frente a 2231 (+122.48 %) y CC 3619.23 frente a 2246 (+61.14 %). Por tanto, permitir cambios de transmisión no explica por sí solo la caída simultánea de los registros. Los stocks de lesiones y sus flujos conservan memoria; no responden de forma instantánea como un conteo de detecciones. La participación de detección/registro es una hipótesis, no un mecanismo demostrado por estos ajustes.

**Transmisión y progresión en E1.** Los factores respecto al primer bloque son a2=1.52139, a3=0.91007 y a4=1.04102. El salto de 2019 al periodo 2020–2021 es distinto de comparar a3 con uno: las betas pasan de 1.52139 a 0.91007 veces su base. No son factores acumulativos ni estimaciones de una probabilidad por pareja. b2=1.02224 deja progresiones próximas entre periodos; PL pasa de 2.42257 a 2.47645 y PrC de 0.77187 a 0.78904 años⁻¹. Las probabilidades de primera progresión anual son If→L 73.29 %/73.81 % y H→CC 48.48 %/49.18 % en 2016/2019, respectivamente. El mejor ajuste de HPV no elimina las tensiones de rapidez de progresión, reservorio masculino y stock vacunal.

**Qué hace E2 para sostener If0 positivo.** En el candidato numérico seleccionado, L0=6.49246 % y H0=14.54576 %, respectivamente 10.33 y 202.70 veces las semillas centrales. Bf0=If0+L0+H0≈23.14 %. PL1 se reduce a 0.0359047, PH1 a 0.00240332 y PrC1 a 0.00168613 años⁻¹, con b2=1.79256. El ajuste compensa stocks altos con progresiones lentas: por ejemplo, la probabilidad anual inicial H→CC baja a 0.1495 %, mientras el stock H es enorme. Se conservan no negatividad y balances, pero eso no establece plausibilidad. No se impusieron límites nuevos a L0/H0 para ocultar esta compensación.

La reducción de Im o Vf en E2 tampoco demuestra mayor plausibilidad global: acompaña un estado femenino muy diferente y un ajuste de lesiones/CC peor. E2 aporta 0.262590 de error ponderado sólo en CC, frente a 0.016051 en E1; su aporte 2022–2023 es 0.252388 frente a 0.011001. Se conserva como resultado del escenario autorizado, sin recomendarlo como candidato científico aceptable con la evidencia actual.

**Mínimos locales y restricciones.** Los seis inicios de E1 convergen con pérdidas muy próximas y If0 final entre aproximadamente 4.96×10⁻³² y 7.58×10⁻²². Esa recurrencia indica una preferencia numérica de esta búsqueda, no inexistencia real de infección inicial ni una demostración de mínimo global. En E2, cinco inicios convergen cerca de J_bal=0.627060 y uno a 0.466679; todos aproximan el límite inferior de If0. La familia de mayor pérdida tiene, por ejemplo, L0≈3.75 %, H0≈0.100 %, PL1≈0.0782 y b2≈3.083, muy distintos de los del candidato seleccionado. Son mínimos locales diferentes, no necesariamente combinaciones con pérdidas indistinguibles. Se archivan los doce conjuntos de trayectorias verificadas para examinarlos sin reajustar.

**Por qué añadir bloques tardíos no garantiza un If0 positivo.** Para entradas fijas, a2/b2 no afectan los flujos antes de 2019, a3 no los afecta antes de 2020 y a4 antes de 2022. Sus estimaciones conjuntas pueden modificar las tasas base óptimas, pero no cambian retrospectivamente una trayectoria ya fijada de 2016. La tensión entre stock inicial, progresión inicial y flujos SICAM tempranos sigue presente. El experimento no prueba imposibilidad global para otros parámetros o contratos de observación.

**Limitación específica del diagnóstico E1.** Después de las seis verificaciones estrictas, la selección y los archivos del candidato, el Jacobiano local se interrumpió por una constante ARMS ausente en el módulo nuevo. Alcanzó a completar una trayectoria central adicional, pero no dejó una matriz utilizable. Se conserva como **incompleto**, sin imputarle la matriz de D ni afirmar identificación de los doce parámetros. La discusión de E1 se apoya en el anidamiento, la causalidad temporal y los seis candidatos guardados; multistart_parameter_spread.csv documenta sus rangos. No se repitió ninguna integración o calibración E1.

El tiempo exacto de esa fase de E1 no quedó persistido tras el error: se registra **≤60 s como cota conservadora**, no como 60 s medidos. La última trayectoria completada pasó los controles del presupuesto original; se conocen 19 integraciones de comprobación (12 de los dos intentos de pruebas, seis estrictas y una central). Los archivos execution_recovery_01 y execution_source_revision.json conservan el error y el cambio exclusivo de la constante diagnóstica, sin modificar objetivo, semillas, restricciones, integración o selección. La corrección se comprobó con un mapa analítico simulado por mock, sin integrar ecuaciones; luego se ejecutó E2 una sola vez con su contrato original.

En E2 sí se completó el Jacobiano local 31×12: condición reescalada≈6773 y coseno beta_f–beta_m≈0.998451. Su dirección más débil está dominada por beta_m; la restricción activa de If0 exige una lectura de frontera. Estos resultados no son intervalos ni correlaciones posteriores. La dependencia del inicio y las compensaciones CI–progresiones impiden declarar identificación epidemiológica por convergencia.

**Recomendación para la revisión:** conservar E1 como evidencia de la capacidad descriptiva adicional para HPV, y E2 como prueba condicionada del coste y las compensaciones de imponer If0 positivo. Antes de otro ajuste, verificar la definición/población de R521 y las referencias de L/H, distinguir prevalencia de infección agregada de If sin lesiones, contrastar información de prevalencia masculina y cobertura vacunal y documentar tamizaje/detección por año. Cualquier futura restricción de lesiones, información externa en el objetivo o cambio observacional requiere una autorización científica nueva. No se propone añadir más bloques como solución automática ni se implementa ninguna modificación adicional.

## Resultado y alcance

Se ejecutaron exclusivamente **E1 y E2**, dos calibraciones descriptivas independientes de doce parámetros con los cuatro bloques preespecificados. Las referencias B y D permanecen congeladas y no se reajustaron. Todos los años 2016–2023 forman parte del ajuste: **no existe validación temporal independiente**.

| Objetivo | B | D | E1 | E2 |
| --- | --- | --- | --- | --- |
| J_bal | 0.1350066 | 0.1325027 | 0.09488761 | 0.466679 |
| J_raw | 0.1281442 | 0.1257474 | 0.09002858 | 0.4414694 |
| J_uniform | 0.2201828 | 0.227715 | 0.1893953 | 0.5166038 |

E1 cambia J_bal frente a D en +28.3881 % de reducción y sitúa If0=1.87845489e-26, prácticamente en la frontera cero. E2 obtiene If0=0.021 bajo el intervalo de escenario; su diferencia J_bal(E2)−J_bal(E1) es 0.371791411. No se presupone que estas búsquedas locales acotadas alcancen mínimos globales. El coste descriptivo del escenario no es una prueba de hipótesis ni un contraste de razón de verosimilitudes.

## Autorización y significado de E2

La investigadora autorizó expresamente «Sí: autorizar E2 como escenario condicionado a esa interpretación». Se aplica **0.021≤If0≤0.028 exclusivamente como restricción de escenario para infección fuera de L/H**, manteniendo pendiente la equivalencia documental de R521. El intervalo procede de la referencia preliminar 2.4 %, IC 95 % 2.1–2.8; no se convierte en una región determinista exacta de prevalencias verdaderas ni en una distribución posterior. La aprobación previa de C asignó el punto 0.024 a If, pero no resolvió documentalmente su denominador ni la inclusión de lesiones.

Por ello, que E2 cumpla el intervalo no demuestra compatibilidad con la población original de R521. Bf=If+L+H es el reservorio femenino transmisible de Tr4; si R521 corresponde a una infección agregada que incluye lesiones, no sería intercambiable con If. No se impuso una restricción sobre Bf ni se restaron lesiones al intervalo. Las referencias centrales no se sobrescribieron.

## Doce parámetros, semillas y condiciones iniciales

| Parámetro | B | D | E1 | E2 | Unidad |
| --- | --- | --- | --- | --- | --- |
| If0 | 2.057308e-23 | 2.223231e-21 | 1.878455e-26 | 0.021 | fraction |
| L0 | 0.002327358 | 0.002857825 | 0.00236174 | 0.06492462 | fraction |
| H0 | 5.177707e-05 | 0.0001098613 | 0.0001029669 | 0.1454576 | fraction |
| beta_f1 | 0.01009827 | 0.009826668 | 0.008429798 | 0.01151711 | year^-1 |
| beta_m1 | 179.7306 | 158.6032 | 218.7266 | 2.725596 | year^-1 |
| a2 | 1.045431 | 1.096896 | 1.521389 | 1.648383 | dimensionless |
| a3 | 1.045431 | 1.096896 | 0.9100653 | 0.7773645 | dimensionless |
| a4 | 1.045431 | 1.096896 | 1.041016 | 1.294245 | dimensionless |
| PL1 | 2.451304 | 1.996611 | 2.422565 | 0.03590472 | year^-1 |
| PH1 | 0.06610679 | 0.05756106 | 0.06412238 | 0.002403316 | year^-1 |
| PrC1 | 0.8437957 | 0.716099 | 0.7718677 | 0.001686131 | year^-1 |
| b2 | 1 | 1.123173 | 1.022243 | 1.792557 | dimensionless |

B y D se expresan en coordenadas E equivalentes para comparar: a3=a4=a2; B además tiene b2=1. Estos valores repetidos son identidades de parametrización, no parámetros adicionales estimados retrospectivamente. E1/E2 sí estiman doce coordenadas. Tasas en años⁻¹; If0/L0/H0 son fracciones y a2/a3/a4/b2 son factores adimensionales.

| Modelo | CI | Semilla central | Final | Diferencia | Diferencia % |
| --- | --- | --- | --- | --- | --- |
| E1 | If | 0.024 | 1.878455e-26 | -0.024 | -100 |
| E1 | L | 0.0062832 | 0.00236174 | -0.00392146 | -62.41183 |
| E1 | H | 0.0007176 | 0.0001029669 | -0.0006146331 | -85.65121 |
| E2 | If | 0.024 | 0.021 | -0.003 | -12.5 |
| E2 | L | 0.0062832 | 0.06492462 | 0.05864142 | 933.305 |
| E2 | H | 0.0007176 | 0.1454576 | 0.14474 | 20170.01 |

| Estado | B | D | E1 | E2 |
| --- | --- | --- | --- | --- |
| Sf | 0.9973029 | 0.9967143 | 0.9972173 | 0.7682998 |
| Vf | 0 | 0 | 0 | 0 |
| If | 2.057308e-23 | 2.223231e-21 | 1.878455e-26 | 0.021 |
| L | 0.002327358 | 0.002857825 | 0.00236174 | 0.06492462 |
| H | 5.177707e-05 | 0.0001098613 | 0.0001029669 | 0.1454576 |
| Cf | 0.000318 | 0.000318 | 0.000318 | 0.000318 |
| Sm | 0.95 | 0.95 | 0.95 | 0.95 |
| Im | 0.05 | 0.05 | 0.05 | 0.05 |

La semilla principal utiliza If0=0.024, L0=0.0062832 y H0=0.0007176 leídos de calculate_initial_conditions(coverage=0.). Las otras CI mantienen Vf0=0, Cf0 central≈0.000318 e Im0=0.05; Sf0=1−If0−L0−H0−Cf0 y Sm0=1−Im0. Las prevalencias centrales sólo inicializan la búsqueda; E1 no incluye prior, penalización o residuo de prevalencia. E2 cambia únicamente el dominio físico de If0, sin añadir residuos ni límites a L0/H0.

Los seis inicios de cada variante quedaron congelados antes de las búsquedas en execution_contract.json: tres con las CI centrales exactas y tasas de D, numéricas o B; tres con CI alternativas y tasas reproducibles. Las once coordenadas distintas de If0 son idénticas en los inicios emparejados E1/E2; las semillas alternativas E2 para If0 se fijaron en 0.0215/0.025/0.0275. No se usó el óptimo de E1 como semilla de E2. El [protocolo previo](tr4_four_transmission_blocks_experiment_E_protocol.md) detalla dominios, semillas, presupuestos y selección.

## Tasas por bloque y continuidad

| Modelo | Bloque | beta_f | beta_m | PL | PH | PrC |
| --- | --- | --- | --- | --- | --- | --- |
| reference_B | 2016–2018 | 0.01009827 | 179.7306 | 2.451304 | 0.06610679 | 0.8437957 |
| reference_B | 2019 | 0.01055705 | 187.8959 | 2.451304 | 0.06610679 | 0.8437957 |
| reference_B | 2020–2021 | 0.01055705 | 187.8959 | 2.451304 | 0.06610679 | 0.8437957 |
| reference_B | 2022–2023 | 0.01055705 | 187.8959 | 2.451304 | 0.06610679 | 0.8437957 |
| reference_D | 2016–2018 | 0.009826668 | 158.6032 | 1.996611 | 0.05756106 | 0.716099 |
| reference_D | 2019 | 0.01077883 | 173.9712 | 2.242539 | 0.064651 | 0.8043027 |
| reference_D | 2020–2021 | 0.01077883 | 173.9712 | 2.242539 | 0.064651 | 0.8043027 |
| reference_D | 2022–2023 | 0.01077883 | 173.9712 | 2.242539 | 0.064651 | 0.8043027 |
| E1 | 2016–2018 | 0.008429798 | 218.7266 | 2.422565 | 0.06412238 | 0.7718677 |
| E1 | 2019 | 0.012825 | 332.7683 | 2.476451 | 0.06554866 | 0.7890364 |
| E1 | 2020–2021 | 0.007671666 | 199.0555 | 2.476451 | 0.06554866 | 0.7890364 |
| E1 | 2022–2023 | 0.008775552 | 227.6979 | 2.476451 | 0.06554866 | 0.7890364 |
| E2 | 2016–2018 | 0.01151711 | 2.725596 | 0.03590472 | 0.002403316 | 0.001686131 |
| E2 | 2019 | 0.01898461 | 4.492826 | 0.06436124 | 0.004308081 | 0.003022485 |
| E2 | 2020–2021 | 0.008952991 | 2.118782 | 0.06436124 | 0.004308081 | 0.003022485 |
| E2 | 2022–2023 | 0.01490595 | 3.527588 | 0.06436124 | 0.004308081 | 0.003022485 |

Los factores a2, a3 y a4 multiplican directamente beta_f1 y beta_m1, **no se acumulan**. Cambios al inicio de 2019, 2020 y 2022. Las tres progresiones cambian sólo en 2019 mediante b2; no se crean nuevos cambios en 2020/2022. Recuperaciones gamma_f=0.72/gamma_m=1.36, regresiones rI=0.32/rL=0.22 y eficacia eV=0.93 permanecen iguales.

Se conservaron las ocho ecuaciones, LSODA, constant_population_differentiated y quinquenio_15_19 desde 2016, con calendarios y cierres originales. El proveedor se fija al año integrado incluso en su extremo final, dando el límite izquierdo de ese bloque; el siguiente año comienza con los mismos estados y las tasas nuevas. Se reinician sólo los cuatro acumuladores anuales. El punto 2024.0 es el cierre de 2023, sin extensión a otro año epidemiológico ni historia anterior a 2016.

## Datos, función objetivo y errores

Se usan exactamente las 31 observaciones femeninas SICAM: HPV/LSIL/HSIL 2016–2023 y CC 2017–2023. CC 2016 es predicción sin observación; no se inventa su conteo. No hay datos masculinos sintéticos ni residuos adicionales. La interpretación como casos nuevos asociados a HPV16 es el supuesto científico autorizado; la definición operativa original del registro sigue pendiente.

J_bal = suma_j suma_y [w_y/W_j] [(pred_yj−obs_yj)/s_j]², con W_j=suma_y w_y de los datos existentes de ese indicador. Escalas [17180.125, 27568.5, 4144.875, 3156.8571428571427], pesos 1.0 en 2016–2019, 0.3 en 2020–2021 y 1.5 en 2022–2023. Se conserva la máscara, los denominadores anuales Pob_F y la pérdida lineal. J_raw y J_uniform se registran sin seleccionar por ellos. La normalización conserva las proporciones de pesos dentro de cada indicador.

Las predicciones son Pob_F(y) multiplicado por la integral anual de qf=beta_f Im/Nm·[Sf+0.07Vf], qL=PL·If, qH=PH·L y qC=PrC·H; las tasas temporales se aplican a ecuaciones y acumuladores. Son flujos brutos y pueden incluir reingresos; no son cambios netos de stock ni mediciones de prevalencia.

| Modelo | Indicador | RMSE casos | MAPE % | Aporte J_bal |
| --- | --- | --- | --- | --- |
| reference_B | HPV_f | 4570.38 | 30.29 | 0.05445092 |
| reference_B | LSIL | 6237.88 | 27.93 | 0.03673716 |
| reference_B | HSIL | 1031.31 | 23.55 | 0.02812677 |
| reference_B | CC | 601.51 | 15.70 | 0.01569174 |
| reference_D | HPV_f | 4570.51 | 30.54 | 0.05336601 |
| reference_D | LSIL | 6178.53 | 27.75 | 0.03415037 |
| reference_D | HSIL | 1057.00 | 24.07 | 0.02676626 |
| reference_D | CC | 644.50 | 17.27 | 0.01822002 |
| E1 | HPV_f | 2399.63 | 17.42 | 0.01123969 |
| E1 | LSIL | 6526.59 | 28.18 | 0.03546832 |
| E1 | HSIL | 1134.41 | 25.74 | 0.03212825 |
| E1 | CC | 622.90 | 15.88 | 0.01605136 |
| E2 | HPV_f | 1839.54 | 11.76 | 0.008393378 |
| E2 | LSIL | 11235.85 | 45.13 | 0.1053988 |
| E2 | HSIL | 1551.07 | 35.80 | 0.09029642 |
| E2 | CC | 1408.25 | 36.85 | 0.2625904 |

| Modelo | Periodo de ponderación | Aporte J_bal |
| --- | --- | --- |
| reference_B | 2016-2019 | 0.07677132 |
| reference_B | 2020-2021 | 0.04367478 |
| reference_B | 2022-2023 | 0.01456048 |
| reference_D | 2016-2019 | 0.06946 |
| reference_D | 2020-2021 | 0.04820396 |
| reference_D | 2022-2023 | 0.0148387 |
| E1 | 2016-2019 | 0.03740614 |
| E1 | 2020-2021 | 0.04648007 |
| E1 | 2022-2023 | 0.0110014 |
| E2 | 2016-2019 | 0.1445059 |
| E2 | 2020-2021 | 0.06978466 |
| E2 | 2022-2023 | 0.2523885 |

Las tablas annual_comparison y los annual_predictions de cada modelo incluyen predicciones, errores absolutos/con signo y porcentuales por año; metrics_by_indicator_period incluye RMSE, MAE, MAPE, NRMSE ponderado y descomposición J_bal. Los periodos de ponderación particionan el objetivo; las vistas por bloques de transmisión 2016–2018/2019/2020–2021/2022–2023 también lo particionan, pero no deben sumarse con las primeras vistas ni con la vista adicional 2019–2023.

## Forma temporal y concordancia interanual

| Modelo | Indicador | Signos concordantes | Pares | Indeterminados |
| --- | --- | --- | --- | --- |
| reference_B | HPV_f | 6 | 7 | 0 |
| reference_B | LSIL | 6 | 7 | 0 |
| reference_B | HSIL | 4 | 7 | 0 |
| reference_B | CC | 5 | 6 | 0 |
| reference_D | HPV_f | 6 | 7 | 0 |
| reference_D | LSIL | 6 | 7 | 0 |
| reference_D | HSIL | 4 | 7 | 0 |
| reference_D | CC | 5 | 6 | 0 |
| E1 | HPV_f | 7 | 7 | 0 |
| E1 | LSIL | 6 | 7 | 0 |
| E1 | HSIL | 2 | 7 | 0 |
| E1 | CC | 5 | 6 | 0 |
| E2 | HPV_f | 6 | 7 | 0 |
| E2 | LSIL | 3 | 7 | 0 |
| E2 | HSIL | 3 | 7 | 0 |
| E2 | CC | 2 | 6 | 0 |

Totales: reference_B: 21/27, reference_D: 21/27, E1: 20/27, E2: 14/27. interannual_changes.csv conserva cambios en casos y porcentajes y diferencias con SICAM. Los signos con cambio menor que 7.47001e-05 casos se consideran indeterminados por precisión, no por umbral clínico; el umbral es dos veces la mayor diferencia normal/estricta. Mejorar signos no equivale a reproducir magnitudes.

Los bloques de 2020 y 2022 se decidieron antes de estos resultados y todos sus datos se ajustan. Una recuperación mejor representada no es una validación independiente ni evidencia de que cambió la transmisión biológica. Los factores pueden absorber cambios de tamizaje, detección o registro; no se añadieron mecanismos de observación ni se corrigieron los conteos SICAM.

## Estados, fuerzas y plausibilidad

| Magnitud | B | D | E1 | E2 |
| --- | --- | --- | --- | --- |
| Im máximo % | 34.03466 | 32.92941 | 47.31826 | 31.49459 |
| Im cierre 2023 % | 34.03466 | 32.92941 | 38.55823 | 16.2748 |
| Vf máximo % | 90.61479 | 90.58278 | 90.59643 | 75.56303 |
| Vf cierre 2023 % | 85.20703 | 85.18156 | 85.2004 | 72.93794 |
| Bf cierre 2023 % | 0.3845278 | 0.3932894 | 0.384789 | 6.925317 |
| lambda_f rango | 0.0005049137–0.003593054 | 0.0004913334–0.003549405 | 0.0004214899–0.006063832 | 0.0005758554–0.005979123 |
| lambda_m rango | 0.4276034–0.722512 | 0.4706846–0.6909682 | 0.539097–1.314903 | 0.211297–0.7305858 |

Los rangos son extremos de la malla, no intervalos de confianza. Se revisan Im máximo/cierre, Vf máximo/cierre y la reserva Bf. Las fuerzas son lambda_f=beta_f Im/Nm y lambda_m=beta_m Bf/Nf; no probabilidades por pareja. La fuerza residual en vacunadas es 0.07 lambda_f y la susceptibilidad efectiva es Sf+0.07Vf. Partir de Vf0=0 no garantiza un stock posterior pequeño bajo el calendario fijo.

Mantener If0 positivo por restricción en E2 sólo demuestra cumplimiento del escenario. Deben valorarse conjuntamente las progresiones, lesiones iniciales, betas, reservorio masculino y forma temporal. No se declara epidemiológicamente aceptable un candidato por disminuir J; ninguna cota clínica nueva se añadió después de inspeccionar resultados. Los archivos candidates conservan las trayectorias estrictas finales de todos los inicios verificados, no sólo el seleccionado.

## Probabilidades con riesgos competitivos

| Modelo | Año | Estado | Tasa | Tiempo local años | Progresión % | Recup./regresión % | Egreso % | Sin salida % |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| E1 | 2016 | If | 2.422565 | 0.3158556 | 73.289 | 21.782 | 0.713 | 4.216 |
| E1 | 2016 | L | 0.06412238 | 2.453623 | 5.266 | 26.280 | 1.941 | 66.513 |
| E1 | 2016 | H | 0.7718677 | 0.9849248 | 48.478 | 13.817 | 1.483 | 36.222 |
| E1 | 2019 | If | 2.476451 | 0.3104537 | 73.810 | 21.459 | 0.741 | 3.989 |
| E1 | 2019 | L | 0.06554866 | 2.437894 | 5.376 | 26.246 | 2.054 | 66.324 |
| E1 | 2019 | H | 0.7890364 | 0.9674194 | 49.176 | 13.711 | 1.558 | 35.555 |
| E2 | 2016 | If | 0.03590472 | 1.283132 | 2.494 | 50.005 | 1.640 | 45.861 |
| E2 | 2016 | L | 0.002403316 | 2.891497 | 0.203 | 27.051 | 1.998 | 70.748 |
| E2 | 2016 | H | 0.001686131 | 4.079561 | 0.150 | 19.510 | 2.096 | 78.244 |
| E2 | 2019 | If | 0.06436124 | 1.23609 | 4.412 | 49.362 | 1.715 | 44.511 |
| E2 | 2019 | L | 0.004308081 | 2.865744 | 0.364 | 27.010 | 2.114 | 70.513 |
| E2 | 2019 | H | 0.003022485 | 4.03773 | 0.268 | 19.485 | 2.218 | 78.029 |

La tabla progression_competing_risks.csv contiene 96 filas para los cuatro modelos y ocho años. Para una persona en If/L/H al inicio del año, con progresión p, recuperación/regresión r y salida df(u)=df0+s·u, se integra p·exp[−(p+r+df0)u−s·u²/2] entre cero y uno. Se guardan también recuperación/regresión, egreso demográfico y no salida: suman uno. Son probabilidades de primera salida desde ese estado, sin regresiones/reingresos posteriores; no riesgo vital ni probabilidad acumulada de cáncer desde infección. El tiempo local 1/(p+r+df0) congela los riesgos iniciales y no representa tiempo total hasta CC.

## Identificabilidad acotada

| Variante | Condición reescalada | cos beta_f–beta_m | cos a2–b2 | cos a3–b2 | cos a4–b2 | cos If0–PL1 |
| --- | --- | --- | --- | --- | --- | --- |
| E2 | 6772.83 | 0.998451 | 0.01234402 | 0.03087097 | 0.01307002 | 0.5065786 |

Se planificó un único Jacobiano físico local de 31×12 por variante. Sólo E2 lo completó; E1 quedó incompleto por el error documentado anteriormente. En E2 se reescala por max(|theta|,escala), con pasos unilaterales 0.001×max(|theta|,escala) que respetan el intervalo físico de If0. Los cosenos son alineamiento de columnas de residuos, no correlaciones posteriores. Se conservan pasos, valores singulares, matriz y dirección más débil de E2. Se deben interpretar restricciones activas, condiciones iniciales–progresiones y combinaciones entre transmisión y factores temporales; doce parámetros y 31 datos no garantizan identificación.

La condición depende del reescalado y el diagnóstico es local. No se calcularon perfiles, intervalos de confianza, MCMC ni sensibilidad amplia. Convergencia de varios inicios y rango numérico completo no demuestran unicidad, identificación estructural o plausibilidad. Im0 permanece condicionado externamente.

## Convergencia, presupuesto y precisión

| Variante | Inicio | J_bal búsqueda | Convergencia conjunta | Estado/motivo | Integraciones | Segundos |
| --- | --- | --- | --- | --- | --- | --- |
| E1 | central_D_rates | 0.09488761 | True | `ftol` termination condition is satisfied. | 234 | 12.45 |
| E1 | central_numeric_rates | 0.09488761 | True | `ftol` termination condition is satisfied. | 525 | 27.26 |
| E1 | central_B_rates | 0.09488761 | True | `ftol` termination condition is satisfied. | 263 | 14.29 |
| E1 | alternative_small_CI | 0.09488761 | True | `ftol` termination condition is satisfied. | 442 | 25.54 |
| E1 | alternative_half_CI | 0.09488761 | True | `ftol` termination condition is satisfied. | 444 | 22.98 |
| E1 | alternative_large_CI_D_rates | 0.09488761 | True | `ftol` termination condition is satisfied. | 238 | 12.70 |
| E2 | central_D_rates | 0.6270601 | True | `ftol` termination condition is satisfied. | 408 | 21.94 |
| E2 | central_numeric_rates | 0.466679 | True | `ftol` termination condition is satisfied. | 602 | 31.60 |
| E2 | central_B_rates | 0.6270601 | True | `ftol` termination condition is satisfied. | 401 | 23.24 |
| E2 | alternative_small_CI | 0.6270601 | True | `ftol` termination condition is satisfied. | 390 | 21.53 |
| E2 | alternative_half_CI | 0.6270601 | True | `ftol` termination condition is satisfied. | 409 | 22.88 |
| E2 | alternative_large_CI_D_rates | 0.6270601 | True | `ftol` termination condition is satisfied. | 412 | 24.25 |

| Variante | Integraciones búsqueda/7800 | Segundos búsqueda/1560 | Fallos | Integraciones comprobación/140 | Segundos comprobación/60 |
| --- | --- | --- | --- | --- | --- |
| E1 | 2146 | 115.461 | 0 | 19 | ≤60, cota conservadora; tiempo exacto no persistido |
| E2 | 2622 | 145.695 | 0 | 19 | 3.007 |

Los máximos por variante fueron 7800 integraciones/1560 s, seis inicios y 1300 integraciones por inicio. Bloques CI/tasas/conjunto de dimensiones 3/9/12, límites nfev 10/15/80, least_squares/TRF, pérdida lineal, transformaciones simplex/log1p y escalas heredadas. ftol=xtol=1e-7, gtol=1e-6; diferencias finitas 2e-5×max(coordenada,escala), con pasos factibles cerca de límites. Las integraciones para diferencias finitas también consumen presupuesto y no equivalen a nfev.

Selección previamente fijada: admisibilidad, precisión estricta, preferencia por convergencia conjunta y menor J_bal estricto dentro de esa categoría; orden de semilla resuelve empates. Agotamiento o fallo queda explícito y no se presenta como convergencia. Los límites no cambiaron tras ver resultados. J_raw no influyó en la selección y no se modificaron restricciones para mejorar E2.

| Variante | Balance máximo | Estado mínimo | Cuadratura normalizada | Continuidad 2022 |
| --- | --- | --- | --- | --- |
| E1 | 9.992007e-16 | 0 | 3.20037e-14 | 0 |
| E2 | 8.881784e-16 | 0 | 1.031445e-14 | 0 |

LSODA de búsqueda rtol=1e-9/atol=1e-12 y max_step=0.2 años; comprobaciones estrictas 1e-11/1e-14, cuadratura independiente y presupuesto de 140 integraciones/60 s por variante. Los 128 extremos de acumulados coinciden con sus CSV anuales, diferencia máxima 0 casos. Cada acumulador inicia en cero cada año; SICAM sólo aporta totales anuales, sin trayectoria mensual inventada.

Las diez pruebas focalizadas pasaron: lectura central, semillas, doce coordenadas, dominio E2, mismos 31 residuos, anidamiento exacto y reproducción congelada de D, factores independientes/límites izquierdos, ecuaciones y flujos, continuidad anual, balances, no negatividad, vacunación desde 2016, acumuladores, cuadraturas y cachés separados. El primer intento de pruebas falló por usar en la prueba nueva p.d en lugar de p.J_d; no por un fallo del modelo. Se corrigió únicamente esa prueba, se conservaron ambos registros y las doce trayectorias de ambos intentos se cargaron a la reserva E1. E2 no repite ese preflight. No se modificaron pruebas históricas.

La preservación verifica por SHA-256 **2544 archivos históricos** y las copias de B/D. No se modificaron A/B/C/D/M3, SICAM, ecuaciones, prevalencias centrales, MATLAB, Tr6 o Tr8. No hubo integración anterior a 2016 ni otros experimentos.

## Archivos y figuras

Informe: `G:\Mi unidad\4 - Simulación\Python_HPV\docs\tr4_four_transmission_blocks_experiment_E_results.md`

Resultados: `G:\Mi unidad\4 - Simulación\Python_HPV\results\tr4_four_transmission_blocks_experiment_E\run_20261110_4f29c8d6`

Figuras: `G:\Mi unidad\4 - Simulación\Python_HPV\results\tr4_four_transmission_blocks_experiment_E\run_20261110_4f29c8d6\figures`

| PNG generado | Contenido |
| --- | --- |
| annual_incidence_B_D_E1_E2_SICAM.png | Incidencias anuales de B, D, E1 y E2 frente a SICAM. |
| interannual_changes_B_D_E1_E2.png | Cambios interanuales de los cuatro candidatos y de los registros. |
| HPV_f_annual_accumulation_B_D_E1_E2.png | HPV femenino: acumulación intranual en ocho paneles; totales SICAM sin trayectoria mensual inventada. |
| LSIL_annual_accumulation_B_D_E1_E2.png | LSIL: acumulación intranual en ocho paneles; totales SICAM sin trayectoria mensual inventada. |
| HSIL_annual_accumulation_B_D_E1_E2.png | HSIL: acumulación intranual en ocho paneles; totales SICAM sin trayectoria mensual inventada. |
| CC_annual_accumulation_B_D_E1_E2.png | CC: acumulación intranual en ocho paneles; totales SICAM sin trayectoria mensual inventada. |
| eight_compartments_B_D_E1_E2.png | Evolución de los ocho compartimentos de los cuatro candidatos. |
| forces_of_infection_B_D_E1_E2.png | Fuerzas de infección femenina y masculina. |
| vaccination_effective_susceptibility_B_D_E1_E2.png | Evolución de Vf y susceptibilidad efectiva femenina. |
| transmission_by_period_B_D_E1_E2.png | Coeficientes de transmisión de ambos sexos por periodo. |
| progression_rates_by_period_B_D_E1_E2.png | PL, PH y PrC por periodo; escalones sin reinicialización de estados. |
| competitive_progression_probabilities_B_D_E1_E2.png | Probabilidades anuales de progresión con recuperación/regresión y salida demográfica. |
| central_seeds_vs_estimated_CI_E1_E2.png | Semillas epidemiológicas frente a If0, L0 y H0 finales en E1/E2. |

Se generaron las trece figuras solicitadas; ninguna categoría quedó omitida. En VS Code, Ctrl+P, pegar la ruta completa del PNG y Enter. Para el informe, abrir el Markdown y usar Ctrl+Shift+V. Los fondos indican pesos 1.0/0.3/1.5; las líneas de 2019/2020/2022 indican los límites de bloques, sin reinicialización. Todos los años son ajuste descriptivo.

### Incidencias anuales de B, D, E1 y E2 frente a SICAM.

![Incidencias anuales de B, D, E1 y E2 frente a SICAM.](../results/tr4_four_transmission_blocks_experiment_E/run_20261110_4f29c8d6/figures/annual_incidence_B_D_E1_E2_SICAM.png)

### Cambios interanuales de los cuatro candidatos y de los registros.

![Cambios interanuales de los cuatro candidatos y de los registros.](../results/tr4_four_transmission_blocks_experiment_E/run_20261110_4f29c8d6/figures/interannual_changes_B_D_E1_E2.png)

### HPV femenino: acumulación intranual en ocho paneles; totales SICAM sin trayectoria mensual inventada.

![HPV femenino: acumulación intranual en ocho paneles; totales SICAM sin trayectoria mensual inventada.](../results/tr4_four_transmission_blocks_experiment_E/run_20261110_4f29c8d6/figures/HPV_f_annual_accumulation_B_D_E1_E2.png)

### LSIL: acumulación intranual en ocho paneles; totales SICAM sin trayectoria mensual inventada.

![LSIL: acumulación intranual en ocho paneles; totales SICAM sin trayectoria mensual inventada.](../results/tr4_four_transmission_blocks_experiment_E/run_20261110_4f29c8d6/figures/LSIL_annual_accumulation_B_D_E1_E2.png)

### HSIL: acumulación intranual en ocho paneles; totales SICAM sin trayectoria mensual inventada.

![HSIL: acumulación intranual en ocho paneles; totales SICAM sin trayectoria mensual inventada.](../results/tr4_four_transmission_blocks_experiment_E/run_20261110_4f29c8d6/figures/HSIL_annual_accumulation_B_D_E1_E2.png)

### CC: acumulación intranual en ocho paneles; totales SICAM sin trayectoria mensual inventada.

![CC: acumulación intranual en ocho paneles; totales SICAM sin trayectoria mensual inventada.](../results/tr4_four_transmission_blocks_experiment_E/run_20261110_4f29c8d6/figures/CC_annual_accumulation_B_D_E1_E2.png)

### Evolución de los ocho compartimentos de los cuatro candidatos.

![Evolución de los ocho compartimentos de los cuatro candidatos.](../results/tr4_four_transmission_blocks_experiment_E/run_20261110_4f29c8d6/figures/eight_compartments_B_D_E1_E2.png)

### Fuerzas de infección femenina y masculina.

![Fuerzas de infección femenina y masculina.](../results/tr4_four_transmission_blocks_experiment_E/run_20261110_4f29c8d6/figures/forces_of_infection_B_D_E1_E2.png)

### Evolución de Vf y susceptibilidad efectiva femenina.

![Evolución de Vf y susceptibilidad efectiva femenina.](../results/tr4_four_transmission_blocks_experiment_E/run_20261110_4f29c8d6/figures/vaccination_effective_susceptibility_B_D_E1_E2.png)

### Coeficientes de transmisión de ambos sexos por periodo.

![Coeficientes de transmisión de ambos sexos por periodo.](../results/tr4_four_transmission_blocks_experiment_E/run_20261110_4f29c8d6/figures/transmission_by_period_B_D_E1_E2.png)

### PL, PH y PrC por periodo; escalones sin reinicialización de estados.

![PL, PH y PrC por periodo; escalones sin reinicialización de estados.](../results/tr4_four_transmission_blocks_experiment_E/run_20261110_4f29c8d6/figures/progression_rates_by_period_B_D_E1_E2.png)

### Probabilidades anuales de progresión con recuperación/regresión y salida demográfica.

![Probabilidades anuales de progresión con recuperación/regresión y salida demográfica.](../results/tr4_four_transmission_blocks_experiment_E/run_20261110_4f29c8d6/figures/competitive_progression_probabilities_B_D_E1_E2.png)

### Semillas epidemiológicas frente a If0, L0 y H0 finales en E1/E2.

![Semillas epidemiológicas frente a If0, L0 y H0 finales en E1/E2.](../results/tr4_four_transmission_blocks_experiment_E/run_20261110_4f29c8d6/figures/central_seeds_vs_estimated_CI_E1_E2.png)

## Revisión científica

Se detiene el trabajo después de E1/E2 y la comparación con B/D. Antes de autorizar otro experimento deben revisarse las tasas, reservas iniciales, restricciones activas y definición observacional. E2 es un escenario autorizado condicionado a R521, no un estado histórico validado. No se ejecutan modificaciones adicionales ni reconstrucciones.
