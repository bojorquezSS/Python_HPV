# Tr4 — Experimento F: progresiones en cuatro bloques

## Dictamen científico

**F mejora la capacidad descriptiva de Tr4, especialmente para HSIL y CC, pero no resuelve la compatibilidad epidemiológica del estado inicial.** F1 reduce J_bal aproximadamente 55.17 % respecto de E1 y mejora los cuatro aportes por indicador; vuelve a If0≈0. F2 reduce J_bal aproximadamente 67.20 % respecto de E2, pero sigue en If0=0.021 y necesita lesiones iniciales muy elevadas. Se conservan como resultados exploratorios, sin declarar aceptación epidemiológica ni alcanzabilidad histórica.

| Magnitud | E1 | F1 | E2 | F2 |
|---|---:|---:|---:|---:|
| J_bal | 0.094888 | 0.042541 | 0.466679 | 0.153088 |
| If0 | ≈0 | 7.46×10⁻²⁴ | 0.021 | 0.021 |
| L0, fracción femenina | 0.00236174 | 0.00458947 | 0.06492462 | 0.10564429 |
| H0, fracción femenina | 0.00010297 | 0.00012980 | 0.14545758 | 0.04301642 |
| Cambios interanuales concordantes | 20/27 | 22/27 | 14/27 | 19/27 |
| Im máximo | 47.32 % | 40.16 % | 31.49 % | 30.93 % |
| Im al cierre de 2023 | 38.56 % | 29.40 % | 16.27 % | 14.91 % |
| Vf máximo | 90.60 % | 90.47 % | 75.56 % | 81.30 % |

### Mejora conjunta, sin equivaler a reproducción de todos los años

| Aporte a J_bal | E1 | F1 | E2 | F2 |
|---|---:|---:|---:|---:|
| HPV femenino | 0.011240 | 0.008398 | 0.008393 | 0.012205 |
| LSIL | 0.035468 | 0.025683 | 0.105399 | 0.081334 |
| HSIL | 0.032128 | 0.004703 | 0.090296 | 0.024854 |
| CC | 0.016051 | 0.003756 | 0.262590 | 0.034695 |

F1 mejora simultáneamente los cuatro aportes y sus RMSE: HPV de 2399.6 a 1827.9 casos, LSIL de 6526.6 a 4992.9, HSIL de 1134.4 a 462.0 y CC de 622.9 a 295.2. La concordancia HSIL pasa de 2/7 a 6/7; HPV baja de 7/7 a 6/7 y LSIL de 6/7 a 5/7. Una mejora del objetivo y de magnitud no garantiza mejorar todos los signos. F2 mejora los tres indicadores de lesión/cáncer, pero empeora HPV tanto en J_bal como en RMSE; no hay mejora simultánea de los cuatro en esta variante.

En F1, el aporte de 2020–2021 disminuye de 0.046480 a 0.011941 y el de 2022–2023 de 0.011001 a 0.004820. En F2 disminuyen de 0.069785 a 0.017812 y de 0.252388 a 0.044035, respectivamente. La comparación es descriptiva: 2022–2023 participaron en ambos ajustes y no constituyen validación.

La caída pandémica todavía no queda reproducida completamente. En 2020 F1 predice HPV 9850.60 frente a 6686 (+47.33 %), LSIL 23 827.98 frente a 15 929 (+49.59 %), HSIL 3201.52 frente a 2231 (+43.50 %) y CC 2400.14 frente a 2246 (+6.86 %). F2 registra errores de +22.36 %, +55.33 %, +48.20 % y +16.88 %, respectivamente. Son menores que muchas discrepancias de E, pero las lesiones siguen sobreestimadas en 2020.

En 2022 F1 presenta errores entre −1.28 % y +5.94 % para los cuatro indicadores. En 2023 los errores son HPV +3.54 %, LSIL −10.88 %, HSIL −1.98 % y CC +0.27 %; LSIL disminuye en el modelo mientras SICAM aumenta. En F2, CC y HSIL también disminuyen entre 2022 y 2023, con errores finales de −20.02 % y −15.80 %. Se mejora la recuperación en magnitud sin reproducir toda su forma.

### Progresiones efectivas y reservas epidemiológicas

| Factor de progresión respecto de 2016–2018 | F1 | F2 |
|---|---:|---:|
| b2, 2019 | 1.15949 | 1.66698 |
| b3, 2020–2021 | 0.84951 | 1.55865 |
| b4, 2022–2023 | 1.54432 | 3.94165 |

Respecto al bloque inmediatamente anterior, las tasas de progresión bajan aproximadamente 26.73 % en F1 y 6.50 % en F2 al comenzar 2020. Al comenzar 2022 suben aproximadamente 81.79 % y 152.89 % respecto de 2020–2021. F2 tiene b3>1 y a la vez una reducción frente a 2019: los porcentajes deben interpretarse indicando el bloque de referencia. Los factores se aplican directamente a las tasas base; no se acumulan.

Los saltos de las tasas modifican de inmediato qL/qH/qC, aunque los ocho stocks permanezcan continuos. Ésta es una ventaja descriptiva para reproducir caídas y recuperaciones de registros. No demuestra que la historia natural de HPV haya cambiado así: las tasas efectivas pueden absorber detección/tamizaje/registro, cuya contribución no se identifica con este objetivo. No se añadieron mecanismos ni correctores de detección.

F1 estima PL1=1.31887, PH1=0.044055 y PrC1=0.624940 años⁻¹; en 2022–2023 pasan a 2.03675, 0.068035 y 0.965109. Las probabilidades de primera progresión If→L para los años representativos 2016/2019/2020/2022 son 55.82/60.33/50.75/68.68 %, y H→CC 41.76/46.39/36.92/55.97 %. Son probabilidades con riesgos competitivos, no tasas convertidas directamente en porcentajes. Las magnitudes H→CC siguen requiriendo una justificación externa y una definición clínica precisa de H. El ajuste no las valida.

### Infección inicial positiva: el escenario F2 no resuelve las lesiones desproporcionadas

F2 mantiene If0=0.021 en el límite inferior; cumplir la restricción no demuestra que el dato de R521 corresponda al compartimento If. La equivalencia documental sigue pendiente bajo el supuesto autorizado. L0=10.56443 % y H0=4.30164 % equivalen aproximadamente a 16.81 y 59.94 veces las referencias centrales. H0 disminuye frente a E2, pero L0 aumenta de 6.49 % a 10.56 %. El reservorio Bf0=If0+L0+H0 es aproximadamente 16.97 % de las mujeres.

El candidato compensa estos stocks con tasas base muy lentas: PL1=0.0326004, PH1=0.00247554 y PrC1=0.00491131 años⁻¹. Las probabilidades anuales iniciales de primera progresión son If→L 2.27 %, L→H 0.209 % y H→CC 0.435 %. En 2022 alcanzan 8.57 %, 0.821 % y 1.701 %, respectivamente. La pérdida es menor que en E2, pero no convierte en defendibles los stocks iniciales. No se introdujeron cotas nuevas para L0/H0 con el fin de forzar otro resultado.

F1 sí conserva reservas de lesión menores que las referencias centrales: L0≈0.459 % y H0≈0.0130 %, pero sitúa If0 prácticamente en cero. Los factores que empiezan en 2019/2020/2022 no modifican retroactivamente los flujos de 2016–2018 para entradas fijadas. Pueden cambiar las tasas base óptimas durante el ajuste conjunto, pero la tensión inicial entre If0, progresiones y los primeros conteos SICAM sigue presente. No se demuestra imposibilidad global bajo otros parámetros o contratos.

### Transmisión, vacunación e identificabilidad

La transmisión conservó exactamente la estructura de E y sus parámetros se reestimaron. F1 estima beta_m1=118.89 años⁻¹ y beta_f1=0.009170; F2 beta_m1=4.13562 y beta_f1=0.010151. No son probabilidades por pareja. El beta_m mucho menor de F2 acompaña un reservorio femenino mucho mayor: no debe interpretarse por sí solo como mejor plausibilidad de transmisión.

Im máximo disminuye respecto de E, pero sigue alcanzando 40.16 % en F1 y 30.93 % en F2, sin observaciones masculinas que lo validen. Vf máximo sigue en 90.47 % para F1; F2 aumenta de 75.56 % en E2 a 81.30 %. Estos extremos son resultados del calendario y la dinámica condicionados, no mediciones de cobertura o prevalencia. Persisten cuestiones sobre sus poblaciones y denominadores de referencia.

Ambos Jacobianos locales 31×14 se completaron. Las condiciones reescaladas son aproximadamente 1583 en F1 y 8540 en F2; los cosenos beta_f–beta_m son 0.999701 y 0.997918, con direcciones débiles dominadas por beta_m. Son diagnósticos geométricos locales, no correlaciones posteriores ni intervalos. La frontera de If0 y las compensaciones entre stocks y progresiones impiden afirmar identificación epidemiológica por convergencia.

Los seis inicios F1 convergieron cerca de J_bal=0.04254069. En F2, cuatro inicios convergieron cerca de 0.15308835 y dos cerca de 0.19352560. La segunda familia presenta L0≈10.2 %, H0 prácticamente cero, PrC1≈0.646 y b4≈4.994, una explicación dinámica distinta de la del candidato de menor pérdida. No son pérdidas indistinguibles ni una prueba estadística de equivalencia; documentan dependencia del mínimo local y compensaciones importantes. Todos los candidatos verificados quedan archivados.

### Recomendación y trazabilidad

Conservar F1 como referencia descriptiva más flexible para evaluar conjuntamente las cuatro incidencias, sin aprobar su estado inicial o tasas como reconstrucción epidemiológica. Conservar F2 como prueba condicionada de que exigir If0 positivo mantiene compensaciones grandes de lesiones y progresiones. Antes de otra calibración, resolver la interpretación de If frente a infección agregada y lesiones en R521/R522, contrastar información externa de lesiones, duración/progresión, prevalencia masculina y cobertura vacunal y documentar cambios de tamizaje/detección por año. No se autoriza implícitamente restringir L0/H0, añadir priors o cambiar el operador de observación.

La reproducción previa de E1/E2 tuvo diferencia exactamente cero en casos y J_bal; ambos candidatos F quedan por debajo de su referencia, sin indicio de inferioridad de la familia por búsqueda local. Las búsquedas utilizaron 2424 integraciones/142.20 s en F1 y 3809/227.65 s en F2, dentro de los presupuestos de 9000/1800 s. Los contadores y tiempos de ambas fases diagnósticas se guardaron completos. Un primer lanzamiento se detuvo por una ruta incorrecta de lectura antes de iniciar cualquier búsqueda, integración o selección; se corrigió la ruta y se conserva launch_preflight_failure.json. Las semillas, límites, ecuaciones y objetivo no cambiaron; no se repitió ninguna calibración.

## Resultados y alcance

Se ejecutaron exclusivamente **F1 y F2**, calibraciones descriptivas de catorce parámetros. La única ampliación científica respecto de E fue añadir b3 y b4 a las progresiones. La estructura de transmisión, las ocho ecuaciones y el contrato de CI se conservan. Los valores de todos los parámetros estimables se ajustaron de nuevo; las betas no se congelaron. E1/E2 se copiaron y verificaron sin reajustarlos.

| Objetivo | E1 | F1 | E2 | F2 |
| --- | --- | --- | --- | --- |
| J_bal | 0.09488761 | 0.04254069 | 0.466679 | 0.1530884 |
| J_raw | 0.09002858 | 0.04038683 | 0.4414694 | 0.1451861 |
| J_uniform | 0.1893953 | 0.0652906 | 0.5166038 | 0.1706938 |

F1 reduce J_bal frente a E1 en **55.1673 %** y estima If0=7.45737203e-24; F2 lo reduce frente a E2 en **67.1962 %** y estima If0=0.021. Son pérdidas descriptivas de búsquedas locales acotadas, no verosimilitudes ni pruebas de significación. Todos los años 2016–2023 participaron: **no hay validación temporal independiente**. J_raw y J_uniform se registran sin seleccionar por ellos.

## Equivalencia previa con E y capacidad de la familia

| Referencia | Error máximo casos | J archivado | J reproducido | Diferencia J |
| --- | --- | --- | --- | --- |
| reference_E1 | 0 | 0.09488761 | 0.09488761 | 0 |
| reference_E2 | 0 | 0.466679 | 0.466679 | 0 |

Antes de optimizar se reprodujeron los conteos anuales y objetivos archivados de E1/E2 mediante b3=b4=b2, con tolerancias de 1e-8 casos y 1e-11 en J. La comparación de precisión de búsqueda frente a estricta se evalúa por separado. La familia F contiene E; su mínimo global no puede ser peor. Indicadores de que el candidato local seleccionado quedó por encima de su E correspondiente: **{'F1': False, 'F2': False}**. Si alguno fuera verdadero, corresponde a búsqueda/selección numérica local y no a inferioridad estructural de F. No se afirman mínimos globales.

## Contrato epidemiológico y catorce parámetros

| Parámetro | E1 | F1 | E2 | F2 | Unidad |
| --- | --- | --- | --- | --- | --- |
| If0 | 1.878455e-26 | 7.457372e-24 | 0.021 | 0.021 | fraction |
| L0 | 0.00236174 | 0.004589472 | 0.06492462 | 0.1056443 | fraction |
| H0 | 0.0001029669 | 0.0001298007 | 0.1454576 | 0.04301642 | fraction |
| beta_f1 | 0.008429798 | 0.009170031 | 0.01151711 | 0.01015073 | year^-1 |
| beta_m1 | 218.7266 | 118.8897 | 2.725596 | 4.135621 | year^-1 |
| a2 | 1.521389 | 1.664188 | 1.648383 | 1.807822 | dimensionless |
| a3 | 0.9100653 | 0.8603578 | 0.7773645 | 0.8277001 | dimensionless |
| a4 | 1.041016 | 1.241227 | 1.294245 | 1.621033 | dimensionless |
| PL1 | 2.422565 | 1.318865 | 0.03590472 | 0.0326004 | year^-1 |
| PH1 | 0.06412238 | 0.04405497 | 0.002403316 | 0.002475541 | year^-1 |
| PrC1 | 0.7718677 | 0.6249397 | 0.001686131 | 0.004911313 | year^-1 |
| b2 | 1.022243 | 1.159492 | 1.792557 | 1.666982 | dimensionless |
| b3 | 1.022243 | 0.8495082 | 1.792557 | 1.558647 | dimensionless |
| b4 | 1.022243 | 1.544324 | 1.792557 | 3.941654 | dimensionless |

Las coordenadas repetidas b3=b4=b2 en las columnas E son identidades de incrustación para comparar, no parámetros adicionales estimados en E. F sí estima los catorce componentes. Las tasas y betas son años⁻¹; las CI son fracciones y a2/a3/a4/b2/b3/b4 son factores adimensionales.

La transmisión conserva E: factores 1, a2, a3 y a4 respecto a beta_f1/beta_m1 en 2016–2018, 2019, 2020–2021 y 2022–2023. Las progresiones PL/PH/PrC comparten respectivamente 1, b2, b3 y b4 en los mismos bloques. Ningún factor es acumulativo. Los saltos se aplican exactamente al inicio de 2019/2020/2022 a las ecuaciones y los flujos, sin reiniciar estados.

| Modelo | Bloque | beta_f | beta_m | PL | PH | PrC |
| --- | --- | --- | --- | --- | --- | --- |
| reference_E1 | 2016–2018 | 0.008429798 | 218.7266 | 2.422565 | 0.06412238 | 0.7718677 |
| reference_E1 | 2019 | 0.012825 | 332.7683 | 2.476451 | 0.06554866 | 0.7890364 |
| reference_E1 | 2020–2021 | 0.007671666 | 199.0555 | 2.476451 | 0.06554866 | 0.7890364 |
| reference_E1 | 2022–2023 | 0.008775552 | 227.6979 | 2.476451 | 0.06554866 | 0.7890364 |
| F1 | 2016–2018 | 0.009170031 | 118.8897 | 1.318865 | 0.04405497 | 0.6249397 |
| F1 | 2019 | 0.01526065 | 197.8548 | 1.529214 | 0.05108139 | 0.7246126 |
| F1 | 2020–2021 | 0.007889507 | 102.2877 | 1.120387 | 0.03742506 | 0.5308915 |
| F1 | 2022–2023 | 0.01138209 | 147.5691 | 2.036755 | 0.06803514 | 0.9651092 |
| reference_E2 | 2016–2018 | 0.01151711 | 2.725596 | 0.03590472 | 0.002403316 | 0.001686131 |
| reference_E2 | 2019 | 0.01898461 | 4.492826 | 0.06436124 | 0.004308081 | 0.003022485 |
| reference_E2 | 2020–2021 | 0.008952991 | 2.118782 | 0.06436124 | 0.004308081 | 0.003022485 |
| reference_E2 | 2022–2023 | 0.01490595 | 3.527588 | 0.06436124 | 0.004308081 | 0.003022485 |
| F2 | 2016–2018 | 0.01015073 | 4.135621 | 0.0326004 | 0.002475541 | 0.004911313 |
| F2 | 2019 | 0.01835071 | 7.476467 | 0.05434429 | 0.004126683 | 0.008187072 |
| F2 | 2020–2021 | 0.008401759 | 3.423054 | 0.05081252 | 0.003858494 | 0.007655003 |
| F2 | 2022–2023 | 0.01645466 | 6.703977 | 0.1284995 | 0.009757727 | 0.0193587 |

Se mantienen LSODA, quinquenio_15_19 desde 2016, constant_population_differentiated, eV=0.93, recuperaciones gamma_f=0.72/gamma_m=1.36, regresiones rI=0.32/rL=0.22, mortalidad y calendarios/cierres originales. No se añaden pérdida de inmunidad ni mecanismos de detección. Los factores son parámetros efectivos; un cambio estimado no demuestra cambio biológico de progresión durante la pandemia.

## Condiciones iniciales y semillas

| Estado | E1 | F1 | E2 | F2 |
| --- | --- | --- | --- | --- |
| Sf | 0.9972173 | 0.9949627 | 0.7682998 | 0.8300213 |
| Vf | 0 | 0 | 0 | 0 |
| If | 1.878455e-26 | 7.457372e-24 | 0.021 | 0.021 |
| L | 0.00236174 | 0.004589472 | 0.06492462 | 0.1056443 |
| H | 0.0001029669 | 0.0001298007 | 0.1454576 | 0.04301642 |
| Cf | 0.000318 | 0.000318 | 0.000318 | 0.000318 |
| Sm | 0.95 | 0.95 | 0.95 | 0.95 |
| Im | 0.05 | 0.05 | 0.05 | 0.05 |

| Modelo | CI | Referencia central | Final | Diferencia | Diferencia % |
| --- | --- | --- | --- | --- | --- |
| F1 | If | 0.024 | 7.457372e-24 | -0.024 | -100 |
| F1 | L | 0.0062832 | 0.004589472 | -0.001693728 | -26.95645 |
| F1 | H | 0.0007176 | 0.0001298007 | -0.0005877993 | -81.91184 |
| F2 | If | 0.024 | 0.021 | -0.003 | -12.5 |
| F2 | L | 0.0062832 | 0.1056443 | 0.09936109 | 1581.377 |
| F2 | H | 0.0007176 | 0.04301642 | 0.04229882 | 5894.485 |

If0/L0/H0 se estiman una sola vez al inicio de 2016. Vf0=0, Cf0 central≈0.000318 e Im0=0.05 permanecen condicionados. Sf0=1−If0−L0−H0−Cf0 y Sm0=1−Im0. F1 conserva no negatividad y balance. F2 restringe sólo 0.021≤If0≤0.028 como escenario condicionado a la interpretación autorizada de R521, **sin equivalencia documental demostrada**. El intervalo no es una región determinista exacta ni una incertidumbre posterior. No se crearon límites nuevos para L0/H0 ni residuos de prevalencia.

El primer inicio físico de F1 es el óptimo E1, y el de F2 el óptimo E2, ambos con b3=b4=b2. Además se incluyen las CI centrales leídas de calculate_initial_conditions(coverage=0.): If0=0.024, L0=0.0062832 y H0=0.0007176, con distintas tasas/factores y semillas alternativas reproducibles de E. No se usa F1 para sembrar F2. Valores completos y hashes quedaron guardados antes de las pruebas en execution_contract.json; el [protocolo](tr4_four_progression_blocks_experiment_F_protocol.md) detalla seis inicios por variante. Las prevalencias originales no se modifican ni se convierten en penalización de proximidad.

## Datos, objetivo y errores

Se conservan las mismas 31 observaciones SICAM: HPV/LSIL/HSIL 2016–2023 y CC 2017–2023, sin CC 2016 ni datos masculinos sintéticos. El supuesto de casos nuevos asociados a HPV16 es el autorizado por la investigadora; la definición operativa original del registro sigue pendiente. No se modifica el operador de incidencia.

J_bal=suma_j suma_y [w_y/W_j] [(pred_yj−obs_yj)/s_j]², con W_j=suma_y w_y para los datos existentes del indicador. Escalas [17180.125, 27568.5, 4144.875, 3156.8571428571427], pesos 1.0 para 2016–2019, 0.3 para 2020–2021 y 1.5 para 2022–2023. Se preservan las proporciones, máscara y denominadores Pob_F. Los casos anuales son Pob_F(y) por la integral de qf=beta_f Im/Nm·[Sf+0.07Vf], qL=PL(t)If, qH=PH(t)L y qC=PrC(t)H. Son flujos brutos, no diferencias netas ni prevalencias; los retornos del modelo pueden originar reingresos al flujo.

| Modelo | Indicador | RMSE casos | MAPE % | Aporte J_bal |
| --- | --- | --- | --- | --- |
| reference_E1 | HPV_f | 2399.63 | 17.42 | 0.01123969 |
| reference_E1 | LSIL | 6526.59 | 28.18 | 0.03546832 |
| reference_E1 | HSIL | 1134.41 | 25.74 | 0.03212825 |
| reference_E1 | CC | 622.90 | 15.88 | 0.01605136 |
| F1 | HPV_f | 1827.88 | 12.09 | 0.008398284 |
| F1 | LSIL | 4992.87 | 22.65 | 0.02568338 |
| F1 | HSIL | 462.01 | 10.22 | 0.004702973 |
| F1 | CC | 295.23 | 6.79 | 0.003756057 |
| reference_E2 | HPV_f | 1839.54 | 11.76 | 0.008393378 |
| reference_E2 | LSIL | 11235.85 | 45.13 | 0.1053988 |
| reference_E2 | HSIL | 1551.07 | 35.80 | 0.09029642 |
| reference_E2 | CC | 1408.25 | 36.85 | 0.2625904 |
| F2 | HPV_f | 2212.30 | 12.67 | 0.01220538 |
| F2 | LSIL | 8036.42 | 33.19 | 0.08133424 |
| F2 | HSIL | 746.83 | 18.05 | 0.02485358 |
| F2 | CC | 604.52 | 18.03 | 0.03469514 |

| Variante | Referencia | Indicador | J referencia | J nuevo | Diferencia J | RMSE referencia | RMSE nuevo |
| --- | --- | --- | --- | --- | --- | --- | --- |
| F1 | reference_E1 | HPV_f | 0.01123969 | 0.008398284 | -0.002841402 | 2399.63 | 1827.88 |
| F1 | reference_E1 | LSIL | 0.03546832 | 0.02568338 | -0.009784939 | 6526.59 | 4992.87 |
| F1 | reference_E1 | HSIL | 0.03212825 | 0.004702973 | -0.02742528 | 1134.41 | 462.01 |
| F1 | reference_E1 | CC | 0.01605136 | 0.003756057 | -0.0122953 | 622.90 | 295.23 |
| F2 | reference_E2 | HPV_f | 0.008393378 | 0.01220538 | 0.003812003 | 1839.54 | 2212.30 |
| F2 | reference_E2 | LSIL | 0.1053988 | 0.08133424 | -0.0240646 | 11235.85 | 8036.42 |
| F2 | reference_E2 | HSIL | 0.09029642 | 0.02485358 | -0.06544284 | 1551.07 | 746.83 |
| F2 | reference_E2 | CC | 0.2625904 | 0.03469514 | -0.2278952 | 1408.25 | 604.52 |

Mejora simultánea de los cuatro aportes ponderados por indicador: **{'F1': True, 'F2': False}**. Esto no requiere que todos los errores anuales o signos mejoren. Los CSV guardan RMSE, MAE, MAPE, NRMSE ponderado, pérdidas, errores con signo/absolutos/porcentuales y observaciones originales. CC 2016 es sólo predicción y no aporta residuo.

| Modelo | Periodo de ponderación | Aporte J_bal |
| --- | --- | --- |
| reference_E1 | 2016-2019 | 0.03740614 |
| reference_E1 | 2020-2021 | 0.04648007 |
| reference_E1 | 2022-2023 | 0.0110014 |
| F1 | 2016-2019 | 0.02577932 |
| F1 | 2020-2021 | 0.01194117 |
| F1 | 2022-2023 | 0.004820198 |
| reference_E2 | 2016-2019 | 0.1445059 |
| reference_E2 | 2020-2021 | 0.06978466 |
| reference_E2 | 2022-2023 | 0.2523885 |
| F2 | 2016-2019 | 0.09124146 |
| F2 | 2020-2021 | 0.01781152 |
| F2 | 2022-2023 | 0.04403537 |

Los tres periodos de ponderación particionan el objetivo. Las vistas por cuatro bloques y la vista 2019–2023 en los CSV son alternativas y no deben sumarse otra vez con esa partición. El peso pandémico 0.3 no estima ni corrige subregistro. No se cambiaron pesos después de observar resultados.

## Forma temporal y concordancia

| Modelo | Indicador | Signos concordantes | Pares | Indeterminados |
| --- | --- | --- | --- | --- |
| reference_E1 | HPV_f | 7 | 7 | 0 |
| reference_E1 | LSIL | 6 | 7 | 0 |
| reference_E1 | HSIL | 2 | 7 | 0 |
| reference_E1 | CC | 5 | 6 | 0 |
| F1 | HPV_f | 6 | 7 | 0 |
| F1 | LSIL | 5 | 7 | 0 |
| F1 | HSIL | 6 | 7 | 0 |
| F1 | CC | 5 | 6 | 0 |
| reference_E2 | HPV_f | 6 | 7 | 0 |
| reference_E2 | LSIL | 3 | 7 | 0 |
| reference_E2 | HSIL | 3 | 7 | 0 |
| reference_E2 | CC | 2 | 6 | 0 |
| F2 | HPV_f | 6 | 7 | 0 |
| F2 | LSIL | 5 | 7 | 0 |
| F2 | HSIL | 5 | 7 | 0 |
| F2 | CC | 3 | 6 | 0 |

Totales: reference_E1: 20/27, F1: 22/27, reference_E2: 14/27, F2: 19/27. interannual_changes.csv conserva magnitudes y tasas de crecimiento, además de signos. Cambios menores que 9.74017e-05 casos se clasifican indeterminados por precisión (dos veces la mayor diferencia normal/estricta), no por un criterio clínico.

Permitir cambios en las progresiones produce saltos de los flujos anuales desde 2019/2020/2022, aunque los stocks continúen. Una caída/recuperación mejor representada puede reflejar parámetros efectivos que absorben detección/registro. Estas calibraciones no separan procesos biológicos de observacionales ni justifican atribuir causalmente los factores a la pandemia.

## Estados, fuerzas y plausibilidad

| Magnitud | E1 | F1 | E2 | F2 |
| --- | --- | --- | --- | --- |
| Im máximo % | 47.31826 | 40.15906 | 31.49459 | 30.92597 |
| Im cierre 2023 % | 38.55823 | 29.40118 | 16.2748 | 14.91443 |
| Vf máximo % | 90.59643 | 90.4715 | 75.56303 | 81.30018 |
| Vf cierre 2023 % | 85.2004 | 85.11728 | 72.93794 | 77.90357 |
| Bf cierre 2023 % | 0.384789 | 0.3914532 | 6.925317 | 3.232143 |
| lambda_f rango | 0.0004214899–0.006063832 | 0.0004585015–0.006124706 | 0.0005758554–0.005979123 | 0.0005075364–0.005675135 |
| lambda_m rango | 0.539097–1.314903 | 0.4152281–0.972635 | 0.211297–0.7305858 | 0.1717474–0.7399725 |

Los rangos son extremos de malla, no intervalos. Bf=If+L+H es el reservorio transmisible femenino; If excluye L/H. Lambda_f=beta_f Im/Nm y lambda_m=beta_m Bf/Nf son fuerzas poblacionales, no probabilidades por pareja. La fuerza residual en vacunadas es 0.07 lambda_f y la susceptibilidad efectiva es Sf+0.07Vf. Vf0=0 no impide una acumulación posterior alta bajo el calendario fijo. El punto 2024.0 sólo cierra 2023.

Se deben revisar simultáneamente las CI, Im, Vf, tasas y cambios de factores. Un If0 positivo impuesto en F2 no demuestra plausibilidad; un If0 cercano a cero en F1 no demuestra ausencia real de infección. No se acepta un candidato científicamente sólo por reducir J. Los seis candidatos estrictamente verificados por variante se conservan en candidates, con sus parámetros, estados y acumulados, para examinar compensaciones sin nuevos ajustes.

## Progresión con riesgos competitivos por bloque

| Modelo | Año representativo | Estado | Tasa | Tiempo local años | Progresión % | Recup./regresión % | Egreso % | Sin salida % |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| F1 | 2016 | If | 1.318865 | 0.4848947 | 55.817 | 30.472 | 0.998 | 12.713 |
| F1 | 2016 | L | 0.04405497 | 2.58069 | 3.652 | 26.527 | 1.959 | 67.861 |
| F1 | 2016 | H | 0.6249397 | 1.151572 | 41.765 | 14.703 | 1.578 | 41.954 |
| F1 | 2019 | If | 1.529214 | 0.4397818 | 60.326 | 28.404 | 0.983 | 10.287 |
| F1 | 2019 | L | 0.05108139 | 2.527021 | 4.218 | 26.424 | 2.068 | 67.291 |
| F1 | 2019 | H | 0.7246126 | 1.031721 | 46.393 | 14.086 | 1.601 | 37.920 |
| F1 | 2020 | If | 1.120387 | 0.5359408 | 50.752 | 32.615 | 1.160 | 15.474 |
| F1 | 2020 | L | 0.03742506 | 2.611539 | 3.109 | 26.585 | 2.130 | 68.176 |
| F1 | 2020 | H | 0.5308915 | 1.288025 | 36.919 | 15.299 | 1.783 | 45.999 |
| F1 | 2022 | If | 2.036755 | 0.3594684 | 68.681 | 24.279 | 0.848 | 6.192 |
| F1 | 2022 | L | 0.06803514 | 2.420332 | 5.573 | 26.213 | 2.060 | 66.154 |
| F1 | 2022 | H | 0.9651092 | 0.826282 | 55.971 | 12.759 | 1.458 | 29.812 |
| F2 | 2016 | If | 0.0326004 | 1.288596 | 2.267 | 50.077 | 1.643 | 46.013 |
| F2 | 2016 | L | 0.002475541 | 2.890894 | 0.209 | 27.050 | 1.998 | 70.743 |
| F2 | 2016 | H | 0.004911313 | 4.026582 | 0.435 | 19.480 | 2.093 | 77.992 |
| F2 | 2019 | If | 0.05434429 | 1.251587 | 3.742 | 49.577 | 1.722 | 44.959 |
| F2 | 2019 | L | 0.004126683 | 2.867235 | 0.348 | 27.012 | 2.114 | 70.526 |
| F2 | 2019 | H | 0.008187072 | 3.95525 | 0.723 | 19.437 | 2.213 | 77.627 |
| F2 | 2020 | If | 0.05081252 | 1.255803 | 3.503 | 49.638 | 1.767 | 45.092 |
| F2 | 2020 | L | 0.003858494 | 2.862464 | 0.326 | 27.007 | 2.164 | 70.503 |
| F2 | 2020 | H | 0.007655003 | 3.950291 | 0.676 | 19.435 | 2.266 | 77.623 |
| F2 | 2022 | If | 0.1284995 | 1.144648 | 8.569 | 48.012 | 1.677 | 41.743 |
| F2 | 2022 | L | 0.009757727 | 2.817782 | 0.821 | 26.938 | 2.117 | 70.124 |
| F2 | 2022 | H | 0.0193587 | 3.780861 | 1.701 | 19.331 | 2.209 | 76.759 |

progression_competing_risks.csv incluye 96 filas: cuatro modelos, ocho años y tres estados. Para una persona en If/L/H al inicio del año, con progresión p, recuperación/regresión r y df(u)=df0+s·u, S(u)=exp[−(p+r+df0)u−s·u²/2]. Se integra p·S(u), r·S(u), df(u)·S(u) y se conserva S(1), verificando suma uno. Son probabilidades de primera salida desde ese estado, sin reingresos posteriores; no riesgo vital ni probabilidad de cáncer desde infección. El tiempo local 1/(p+r+df0) congela los riesgos iniciales y no representa duración total hasta CC.

## Identificabilidad acotada

| Variante | Condición reescalada | cos beta_f–beta_m | cos a2–b2 | cos a3–b3 | cos a4–b4 | cos If0–PL1 |
| --- | --- | --- | --- | --- | --- | --- |
| F1 | 1582.561 | 0.9997009 | 0.1454697 | 0.1925178 | 0.1750033 | 0.8031404 |
| F2 | 8539.786 | 0.9979185 | 0.007086418 | 0.01084893 | 0.02584845 | 0.5142571 |

Estado de diagnóstico local: F1=completed, F2=completed. Se planificó un Jacobiano físico 31×14 por variante, con pasos unilaterales factibles 0.001×max(|theta|,escala) y reescalado max(|theta|,escala). Los pasos de If0 en F2 respetan el intervalo. Se guardan matriz, pasos, valores singulares, cosenos y dirección más débil cuando se completa. Los cosenos son alineamientos de columnas, no correlaciones posteriores; la condición depende del reescalado.

Se examinan beta_f–beta_m, CI–progresiones y a_k–b_k. Convergencia, repetición entre seis inicios o rango numérico completo no prueban unicidad o identificación estructural. No se calcularon perfiles, intervalos, MCMC ni sensibilidad amplia. Si una fase diagnóstica no completa, su error y presupuesto se conservan sin inferir información ausente.

## Convergencia, presupuesto y comprobaciones

| Variante | Inicio | J_bal inicial | J_bal final búsqueda | Convergencia conjunta | Motivo | Integraciones | Segundos |
| --- | --- | --- | --- | --- | --- | --- | --- |
| F1 | nested_archived_E1 | 0.09488761 | 0.04254069 | True | `ftol` termination condition is satisfied. | 306 | 17.94 |
| F1 | central_E_rates | 120.6381 | 0.04254069 | True | `ftol` termination condition is satisfied. | 342 | 20.36 |
| F1 | central_numeric_rates | 3.961531 | 0.04254069 | True | `ftol` termination condition is satisfied. | 595 | 33.09 |
| F1 | central_transient_progressions | 144.8256 | 0.04254069 | True | `ftol` termination condition is satisfied. | 372 | 22.30 |
| F1 | alternative_small_CI | 5.505869 | 0.04254069 | True | `ftol` termination condition is satisfied. | 477 | 28.54 |
| F1 | alternative_large_CI | 214.7886 | 0.04254069 | True | `ftol` termination condition is satisfied. | 332 | 19.69 |
| F2 | nested_archived_E2 | 0.466679 | 0.1530884 | True | `ftol` termination condition is satisfied. | 617 | 34.35 |
| F2 | central_E_rates | 4.209586 | 0.1530884 | True | `ftol` termination condition is satisfied. | 645 | 38.26 |
| F2 | central_numeric_rates | 3.961531 | 0.1530884 | True | `ftol` termination condition is satisfied. | 593 | 40.20 |
| F2 | central_transient_progressions | 4.184902 | 0.1530884 | True | `ftol` termination condition is satisfied. | 651 | 36.76 |
| F2 | alternative_small_CI | 20.87103 | 0.1935256 | True | `ftol` termination condition is satisfied. | 664 | 39.62 |
| F2 | alternative_large_CI | 144.7093 | 0.1935256 | True | `ftol` termination condition is satisfied. | 639 | 38.13 |

| Variante | Integraciones búsqueda/9000 | Segundos búsqueda/1800 | Fallos | Integraciones comprobación/180 | Segundos comprobación/90 |
| --- | --- | --- | --- | --- | --- |
| F1 | 2424 | 142.199 | 0 | 27 | 7.620 |
| F2 | 3809 | 227.650 | 0 | 21 | 3.147 |

Los límites por variante fueron seis inicios, 1500 integraciones por inicio, 9000/1800 s de búsqueda y 180/90 s de comprobación. Bloques CI/tasas/conjunto 3/11/14 y nfev 10/15/80; simplex/log1p, TRF, pérdida lineal, escalas heredadas ampliadas a b3/b4, ftol=xtol=1e-7 y gtol=1e-6. Los pasos del Jacobiano numérico consumen integraciones y no equivalen a nfev. Los registros distinguen convergencia, agotamiento y fallos sin ampliar presupuestos.

La selección fue admisibilidad/precisión, preferencia por convergencia conjunta y menor J_bal estricto en esa categoría, con orden de semilla como desempate. No se seleccionó por cercanía a prevalencias ni por J_raw. Las reglas y semillas no cambiaron después de resultados.

| Variante | Balance máximo | Estado mínimo | Cuadratura normalizada | Continuidad 2022 |
| --- | --- | --- | --- | --- |
| F1 | 1.554312e-15 | 0 | 2.354106e-14 | 0 |
| F2 | 1.554312e-15 | 0 | 1.164802e-14 | 0 |

LSODA de búsqueda 1e-9/1e-12 y paso máximo 0.2 años; verificación estricta 1e-11/1e-14 y cuadratura independiente. Los 128 extremos de acumulados coinciden con las incidencias archivadas, diferencia máxima 0 casos; cada acumulador empieza en cero cada año. Los ocho estados continúan en cada cierre y al comenzar el bloque siguiente, con poblaciones conservadas. No se integra antes de 2016.

Las once pruebas focalizadas verifican catorce coordenadas, dominios F1/F2, semillas centrales/principales E, beta idéntica a E, progresiones independientes por bloque, equivalencia E1/E2 previa, flujos/derivadas, continuidad, balances, no negatividad, Vf0 cero y vacunación activa, acumuladores, precisión, 31 residuos, reproducibilidad/cachés y Jacobianos analíticos mock de 14 columnas para ambos escenarios. Los mocks no integran ODE. Las comprobaciones reales de preflight se cargan a F1; F2 no las repite.

La preservación SHA-256 verifica **2812 archivos históricos** y copias de E1/E2. No se modificaron E1/E2/D/B, ecuaciones, SICAM, referencias centrales, calendarios, recuperación/regresión, mortalidad, MATLAB, Tr6 o Tr8. No se realizaron experimentos adicionales.

## Archivos y figuras

Informe: `G:\Mi unidad\4 - Simulación\Python_HPV\docs\tr4_four_progression_blocks_experiment_F_results.md`

Resultados: `G:\Mi unidad\4 - Simulación\Python_HPV\results\tr4_four_progression_blocks_experiment_F\run_20261110_9d6a31f4`

Figuras: `G:\Mi unidad\4 - Simulación\Python_HPV\results\tr4_four_progression_blocks_experiment_F\run_20261110_9d6a31f4\figures`

| PNG generado | Contenido |
| --- | --- |
| annual_incidence_E1_F1_E2_F2_SICAM.png | Incidencias anuales de E1, F1, E2 y F2 frente a SICAM. |
| interannual_changes_E1_F1_E2_F2.png | Cambios interanuales de los cuatro candidatos y de los registros. |
| HPV_f_annual_accumulation_E1_F1_E2_F2.png | HPV femenino: acumulación intranual en ocho paneles; totales SICAM sin trayectoria mensual inventada. |
| LSIL_annual_accumulation_E1_F1_E2_F2.png | LSIL: acumulación intranual en ocho paneles; totales SICAM sin trayectoria mensual inventada. |
| HSIL_annual_accumulation_E1_F1_E2_F2.png | HSIL: acumulación intranual en ocho paneles; totales SICAM sin trayectoria mensual inventada. |
| CC_annual_accumulation_E1_F1_E2_F2.png | CC: acumulación intranual en ocho paneles; totales SICAM sin trayectoria mensual inventada. |
| eight_compartments_E1_F1_E2_F2.png | Evolución de los ocho compartimentos de los cuatro candidatos. |
| forces_of_infection_E1_F1_E2_F2.png | Fuerzas de infección femenina y masculina. |
| vaccination_effective_susceptibility_E1_F1_E2_F2.png | Evolución de Vf y susceptibilidad efectiva femenina. |
| transmission_by_period_E1_F1_E2_F2.png | Coeficientes de transmisión de ambos sexos por periodo. |
| progression_rates_by_period_E1_F1_E2_F2.png | PL, PH y PrC por periodo; escalones sin reinicialización de estados. |
| competitive_progression_probabilities_E1_F1_E2_F2.png | Probabilidades anuales de progresión con recuperación/regresión y salida demográfica. |
| central_seeds_vs_estimated_CI_F1_F2.png | Referencias centrales frente a If0, L0 y H0 finales de F1/F2. |

Se generaron las trece figuras; ninguna categoría quedó omitida. En VS Code, Ctrl+P, pegar la ruta completa del PNG y Enter. Para el informe, abrir el Markdown y pulsar Ctrl+Shift+V. Las líneas de 2019/2020/2022 marcan cambios sin reinicialización y los fondos indican pesos 1/0.3/1.5. En acumuladores SICAM sólo es el total anual horizontal, nunca una trayectoria mensual inventada; CC 2016 dice sin observación.

### Incidencias anuales de E1, F1, E2 y F2 frente a SICAM.

![Incidencias anuales de E1, F1, E2 y F2 frente a SICAM.](../results/tr4_four_progression_blocks_experiment_F/run_20261110_9d6a31f4/figures/annual_incidence_E1_F1_E2_F2_SICAM.png)

### Cambios interanuales de los cuatro candidatos y de los registros.

![Cambios interanuales de los cuatro candidatos y de los registros.](../results/tr4_four_progression_blocks_experiment_F/run_20261110_9d6a31f4/figures/interannual_changes_E1_F1_E2_F2.png)

### HPV femenino: acumulación intranual en ocho paneles; totales SICAM sin trayectoria mensual inventada.

![HPV femenino: acumulación intranual en ocho paneles; totales SICAM sin trayectoria mensual inventada.](../results/tr4_four_progression_blocks_experiment_F/run_20261110_9d6a31f4/figures/HPV_f_annual_accumulation_E1_F1_E2_F2.png)

### LSIL: acumulación intranual en ocho paneles; totales SICAM sin trayectoria mensual inventada.

![LSIL: acumulación intranual en ocho paneles; totales SICAM sin trayectoria mensual inventada.](../results/tr4_four_progression_blocks_experiment_F/run_20261110_9d6a31f4/figures/LSIL_annual_accumulation_E1_F1_E2_F2.png)

### HSIL: acumulación intranual en ocho paneles; totales SICAM sin trayectoria mensual inventada.

![HSIL: acumulación intranual en ocho paneles; totales SICAM sin trayectoria mensual inventada.](../results/tr4_four_progression_blocks_experiment_F/run_20261110_9d6a31f4/figures/HSIL_annual_accumulation_E1_F1_E2_F2.png)

### CC: acumulación intranual en ocho paneles; totales SICAM sin trayectoria mensual inventada.

![CC: acumulación intranual en ocho paneles; totales SICAM sin trayectoria mensual inventada.](../results/tr4_four_progression_blocks_experiment_F/run_20261110_9d6a31f4/figures/CC_annual_accumulation_E1_F1_E2_F2.png)

### Evolución de los ocho compartimentos de los cuatro candidatos.

![Evolución de los ocho compartimentos de los cuatro candidatos.](../results/tr4_four_progression_blocks_experiment_F/run_20261110_9d6a31f4/figures/eight_compartments_E1_F1_E2_F2.png)

### Fuerzas de infección femenina y masculina.

![Fuerzas de infección femenina y masculina.](../results/tr4_four_progression_blocks_experiment_F/run_20261110_9d6a31f4/figures/forces_of_infection_E1_F1_E2_F2.png)

### Evolución de Vf y susceptibilidad efectiva femenina.

![Evolución de Vf y susceptibilidad efectiva femenina.](../results/tr4_four_progression_blocks_experiment_F/run_20261110_9d6a31f4/figures/vaccination_effective_susceptibility_E1_F1_E2_F2.png)

### Coeficientes de transmisión de ambos sexos por periodo.

![Coeficientes de transmisión de ambos sexos por periodo.](../results/tr4_four_progression_blocks_experiment_F/run_20261110_9d6a31f4/figures/transmission_by_period_E1_F1_E2_F2.png)

### PL, PH y PrC por periodo; escalones sin reinicialización de estados.

![PL, PH y PrC por periodo; escalones sin reinicialización de estados.](../results/tr4_four_progression_blocks_experiment_F/run_20261110_9d6a31f4/figures/progression_rates_by_period_E1_F1_E2_F2.png)

### Probabilidades anuales de progresión con recuperación/regresión y salida demográfica.

![Probabilidades anuales de progresión con recuperación/regresión y salida demográfica.](../results/tr4_four_progression_blocks_experiment_F/run_20261110_9d6a31f4/figures/competitive_progression_probabilities_E1_F1_E2_F2.png)

### Referencias centrales frente a If0, L0 y H0 finales de F1/F2.

![Referencias centrales frente a If0, L0 y H0 finales de F1/F2.](../results/tr4_four_progression_blocks_experiment_F/run_20261110_9d6a31f4/figures/central_seeds_vs_estimated_CI_F1_F2.png)

## Detención para revisión científica

F1/F2 se conservan como experimentos descriptivos condicionados al contrato autorizado. Corresponde revisar plausibilidad e identificación antes de decidir otra modificación. No constituyen automáticamente estados de enlace históricos. Se detiene el trabajo después de la comparación, sin nuevas calibraciones o reconstrucciones anteriores a 2016.
