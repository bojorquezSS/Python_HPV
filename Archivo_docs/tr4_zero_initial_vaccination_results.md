# Tr4: calibración M1 temporal con vacunación inicial nula

## Resultado y alcance científico

Se ejecutó **una única calibración nueva**, M1 temporal de nueve parámetros con Vf0=0 al inicio de 2016. El control es M1-B temporal archivado; no se reajustó. No se ejecutaron M3, M4 ni reconstrucciones anteriores a 2016.

El candidato nuevo procede del inicio **independent_1**, con convergencia conjunta. La reducción relativa de J_bal frente al archivo es **0.034 %**: la corrección cumple el contrato inicial, pero produce una mejora descriptiva muy pequeña. Todos los años 2016–2023 participaron: es un **ajuste descriptivo, sin validación temporal independiente**. Convergencia no implica óptimo global, identificación ni plausibilidad epidemiológica.

| Magnitud | M1-B archivado | M1 nuevo Vf0=0 |
| --- | --- | --- |
| J_bal | 0.1350525 | 0.1350066 |
| J_raw | 0.1281874 | 0.1281442 |
| J_uniform | 0.2200524 | 0.2201828 |

Se conservan las 31 observaciones, CC 2016 ausente, escalas, pesos 1.0/0.3/1.5 y J_bal. Los cuatro acumuladores anuales son integrales de los flujos originales por el denominador Pob_F; no prevalencias ni incrementos netos de stocks. No se añadieron prevalencias, observaciones masculinas sintéticas o penalizaciones. J_raw y J_uniform son descriptivos y no seleccionaron el candidato.

**Dictamen científico:** no se resolvieron las principales objeciones previas. If0 continúa en el borde numérico; PL y PrC apenas varían; la infección masculina final aumenta; el máximo de Vf permanece alrededor de 90.6 %. La concordancia de signos interanuales es idéntica, 21/27. El estado nuevo es una condición inicial matemáticamente admisible con vacunación inicial nula, pero no una condición de enlace epidemiológicamente validada ni una historia alcanzable demostrada.

## Implementación y reproducibilidad

El módulo nuevo [zero_initial_vaccination_calibration.py](../src/hpv/models/tr4/zero_initial_vaccination_calibration.py) prepara entradas mediante una sustitución explícita de Conditioning.vf0 por cero y conserva las demás entradas. Las transformaciones y las rutinas de optimización son las originales de M1-B, con el nuevo balance R=0.999682. No se editaron defaults centrales ni los módulos históricos. Los evaluadores y cachés pertenecen al experimento nuevo.

Los seis vectores físicos se leyeron del common_configuration.json archivado (SHA-256 d3fee2c520f76955511e78074c7c2afc285daa9f9c41e2c74c1f6fb16b9375dc); las coordenadas internas se recalcularon. LSODA, demografía constant_population_differentiated, vacunación quinquenio_15_19, calendarios, cierres de 2021/2023 y eficacia siguen iguales. La vacunación se aplica desde el primer intervalo de 2016; no existe preintegración ni pulso inicial. Cf0=0.000318 e Im0=0.05 conservan condición externa; If0/L0/H0 fueron libres.

Directorio nuevo: `G:\Mi unidad\4 - Simulación\Python_HPV\results\tr4_zero_initial_vaccination\run_20261110_72e9b4a6`. Copia de referencia en M1_B_reference, con manifiesto verificable. Los detalles del contrato aprobado están en [la revisión científica](tr4_zero_initial_vaccination_review.md). Versiones, semillas, observaciones, escalas, pesos, nodos, fuentes y protocolo congelado se guardaron en el directorio.

## Parámetros y condiciones iniciales

| Parámetro | M1-B archivado | M1 nuevo | Unidades |
| --- | --- | --- | --- |
| If0 | 1.21319e-21 | 2.057308e-23 | fraction |
| L0 | 0.002332213 | 0.002327358 | fraction |
| H0 | 5.186326e-05 | 5.177707e-05 | fraction |
| beta_f1 | 0.01048295 | 0.01009827 | year^-1 |
| beta_m1 | 175.855 | 179.7306 | year^-1 |
| a2 | 1.03488 | 1.045431 | dimensionless |
| PL | 2.449667 | 2.451304 | year^-1 |
| PH | 0.06607707 | 0.06610679 | year^-1 |
| PrC | 0.8432773 | 0.8437957 | year^-1 |

| Estado | M1-B archivado | M1 nuevo | Condición |
| --- | --- | --- | --- |
| Sf | 0.9695223 | 0.9973029 | balance |
| Vf | 0.0277756 | 0 | conditioned |
| If | 1.21319e-21 | 2.057308e-23 | estimated |
| L | 0.002332213 | 0.002327358 | estimated |
| H | 5.186326e-05 | 5.177707e-05 | estimated |
| Cf | 0.000318 | 0.000318 | conditioned |
| Sm | 0.95 | 0.95 | balance |
| Im | 0.05 | 0.05 | conditioned |

If es infección femenina fuera de L/H; el reservorio femenino transmisible es Bf=If+L+H. La referencia preliminar 2.4 % no se fijó ni se convirtió en pseudoobservación. If0 nuevo=2.057308e-23. Si es muy inferior a las tolerancias de estado, sus últimos decimales carecen de interpretación epidemiológica; debe leerse como solución próxima al borde, sin afirmar ausencia real de infección. No se impuso un mínimo posterior para alejarlo del cero.

## Ajuste, magnitudes y cambios de dirección

| Modelo | Indicador | RMSE, casos | MAPE, % | J_bal aporte |
| --- | --- | --- | --- | --- |
| M1_B_reference | HPV_f | 4569.3 | 30.20 | 0.05459001 |
| M1_B_reference | LSIL | 6228.2 | 27.88 | 0.03661362 |
| M1_B_reference | HSIL | 1031.3 | 23.56 | 0.02810533 |
| M1_B_reference | CC | 602.0 | 15.71 | 0.01574355 |
| M1_Vf0_zero | HPV_f | 4570.4 | 30.29 | 0.05445092 |
| M1_Vf0_zero | LSIL | 6237.9 | 27.93 | 0.03673716 |
| M1_Vf0_zero | HSIL | 1031.3 | 23.55 | 0.02812677 |
| M1_Vf0_zero | CC | 601.5 | 15.70 | 0.01569174 |

Descomposición por periodos e indicador en objective_period_contributions.csv; errores y métricas en metrics_by_indicator_period.csv. Las contribuciones de los tres periodos de ponderación suman J_bal; los periodos por bloques de beta son vistas adicionales y no deben sumarse a los anteriores.

| Periodo | Aporte a J_bal, referencia | Aporte a J_bal, Vf0=0 |
|---|---:|---:|
| 2016–2019 | 0.0768123699 | 0.0767713174 |
| 2020–2021 | 0.0436068649 | 0.0436747794 |
| 2022–2023 | 0.0146332712 | 0.0145604844 |

La pequeña mejora global redistribuye errores: mejora ligeramente el primer y el último periodo y empeora ligeramente 2020–2021. J_uniform aumenta de 0.2200524 a 0.2201828, aunque no fue criterio de selección. Entre las 32 predicciones anuales —incluida CC 2016 sin observación— la mayor diferencia absoluta entre candidatos es sólo 96.66 casos, en HPV femenino de 2018. Esto explica el fuerte solapamiento de las curvas. No se realizó una prueba de significación estadística ni se atribuye precisión inferencial a diferencias tan pequeñas.

| Modelo | Indicador | Signos concordantes | Pares | Indeterminados |
| --- | --- | --- | --- | --- |
| M1_B_reference | HPV_f | 6 | 7 | 0 |
| M1_B_reference | LSIL | 6 | 7 | 0 |
| M1_B_reference | HSIL | 4 | 7 | 0 |
| M1_B_reference | CC | 5 | 6 | 0 |
| M1_Vf0_zero | HPV_f | 6 | 7 | 0 |
| M1_Vf0_zero | LSIL | 6 | 7 | 0 |
| M1_Vf0_zero | HSIL | 4 | 7 | 0 |
| M1_Vf0_zero | CC | 5 | 6 | 0 |

Concordancia total de signos: referencia 21/27, nuevo 21/27. La dirección se declara indeterminada si el cambio no supera dos veces la mayor discrepancia de precisión normal/estricta (6.343e-05 casos). Es una resolución numérica, no un criterio clínico ni un residuo adicional. La tabla de cambios incluye errores en magnitud y crecimiento porcentual; acertar el signo no implica reproducir su tamaño.

## Estados, infección y vacunación

| Magnitud | M1-B archivado | M1 nuevo Vf0=0 |
| --- | --- | --- |
| Im máximo, % | 33.32255 | 34.03466 |
| Im cierre 2023, % | 33.32255 | 34.03466 |
| Vf máximo, % | 90.76789 | 90.61479 |
| Vf cierre 2023, % | 85.31333 | 85.20703 |
| Bf cierre 2023, % | 0.3846065 | 0.3845278 |
| Razón Im/Bf al cierre | 86.64063 | 88.51026 |
| lambda_f, rango años⁻¹ | 0.0005241474–0.003615029 | 0.0005049137–0.003593054 |
| lambda_m, rango años⁻¹ | 0.4192517–0.6999411 | 0.4276034–0.722512 |

Los rangos son extremos de la malla guardada, no intervalos de incertidumbre. El punto 2024.0 es exclusivamente el cierre de 2023. Las fuerzas son lambda_f=beta_f Im/Nm y lambda_m=beta_m Bf/Nf; la fuerza residual de vacunadas es 0.07 lambda_f. Un coeficiente grande no es un porcentaje de transmisión por pareja; debe juzgarse también su fuerza efectiva y su efecto sobre Im.

El stock inicial vacunal cero elimina la incompatibilidad matemática de generar Vf(2016)>0 desde una historia con kf=0 y sin vacunadas iniciales. **No prueba alcanzabilidad histórica de los demás estados.** La vacunación agregada sigue actuando sobre Sf; cambiar Vf0 no resuelve automáticamente la diferencia entre cobertura de cohorte y una tasa homogénea ni valida un máximo elevado de Vf. Se muestran ambos stocks y susceptibles efectivos para examinarlo.

Las objeciones se conservan en los resultados obtenidos:

- **If0 sigue prácticamente en cero:** 2.0573e-23, con L0=0.00232736 y H0=0.0000517771. No se recupera una reserva apreciable de infección femenina fuera de lesiones. Su pequeñez no prueba ausencia de infección: el reservorio incluye L/H y existen entradas por transmisión y regresión.
- **PL y PrC permanecen casi iguales:** aumentan respectivamente 0.0668 % y 0.0615 % respecto de la referencia. El cambio vacunal no alivió la progresión rápida estimada.
- **La población masculina infectada no disminuye:** al cierre pasa de 33.3226 % a 34.0347 %, un aumento de 0.7121 puntos porcentuales. Beta_m,1 aumenta 2.20 %, mientras beta_f,1 disminuye 3.67 %. Esta redistribución, con fuerzas femeninas finales parecidas, es compatible con compensación; no demuestra su causa única.
- **La acumulación posterior en Vf cambia poco:** su máximo pasa de 90.7679 % a 90.6148 %, una reducción de 0.1531 puntos porcentuales. Al cierre de 2023 pasa de 85.3133 % a 85.2070 %. Aunque se parte de cero, el calendario agregado genera una redistribución posterior muy parecida. No se concluye que ese máximo represente cobertura poblacional comprobada.

La auditoría anterior explica los contrastes bibliográficos y las diferencias entre estados y registros: [plausibilidad epidemiológica](tr4_epidemiological_plausibility.md). No se declara aceptación epidemiológica definitiva del nuevo candidato.

## Progresiones y riesgos competitivos

| Modelo | Año | Estado | Tasa progresión | Tiempo local, años | Progresión, % | Recup./regresión, % | Egreso, % | Sin salida, % |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| M1_B_reference | 2016 | If | 2.449667 | 0.3131748 | 73.567 | 21.623 | 0.707 | 4.104 |
| M1_B_reference | 2016 | L | 0.06607707 | 2.441911 | 5.422 | 26.256 | 1.939 | 66.383 |
| M1_B_reference | 2016 | H | 0.8432773 | 0.920204 | 51.420 | 13.415 | 1.440 | 33.725 |
| M1_B_reference | 2019 | If | 2.449667 | 0.3130568 | 73.541 | 21.615 | 0.747 | 4.098 |
| M1_B_reference | 2019 | L | 0.06607707 | 2.434758 | 5.418 | 26.240 | 2.053 | 66.289 |
| M1_B_reference | 2019 | H | 0.8432773 | 0.9191863 | 51.392 | 13.408 | 1.523 | 33.677 |
| M1_Vf0_zero | 2016 | If | 2.451304 | 0.3130143 | 73.583 | 21.613 | 0.707 | 4.097 |
| M1_Vf0_zero | 2016 | L | 0.06610679 | 2.441734 | 5.424 | 26.256 | 1.939 | 66.381 |
| M1_Vf0_zero | 2016 | H | 0.8437957 | 0.9197653 | 51.441 | 13.412 | 1.439 | 33.708 |
| M1_Vf0_zero | 2019 | If | 2.451304 | 0.3128964 | 73.557 | 21.605 | 0.746 | 4.091 |
| M1_Vf0_zero | 2019 | L | 0.06610679 | 2.434581 | 5.421 | 26.239 | 2.053 | 66.287 |
| M1_Vf0_zero | 2019 | H | 0.8437957 | 0.9187486 | 51.413 | 13.405 | 1.523 | 33.660 |

Para una persona en If/L/H el 1 de enero se calcula la **primera salida** en ese año. Sea p la progresión, r la recuperación/regresión competidora y df(u)=df(0)+s u según el calendario. Se usa S(u)=exp[−(p+r+df(0))u−s u²/2], F_prog=integral_0^1 p S(u)du y las integrales análogas de r y df; junto con S(1) suman uno. La tabla incluye el calendario dentro del año, no sólo el congelado inicial. El tiempo local 1/(p+r+df(0)) es una referencia con riesgos congelados, no una supervivencia exacta ni tiempo total hasta CC. Las regresiones son L→If y H→L; Cf sólo sale por mortalidad.

Las 48 filas completas están en progression_competing_risks.csv. No se interpreta PL o PrC directamente como porcentaje anual. Cambios de tasas tras reestimación no se consideran evidencia de variación biológica real.

En 2016, la primera progresión If→L alcanza 73.583 % en el candidato nuevo, frente a 73.567 % en la referencia; H→CC alcanza 51.441 %, frente a 51.420 %. Estas probabilidades siguen siendo una tensión importante si los estados representan infección HPV16 general y HSIL general. Corregir la vacunación inicial no aportó evidencia que justifique esa interpretación de historia natural. La regresión condicionada y la definición clínica de los estados siguen siendo parte de la incertidumbre.

## Identificabilidad, condicionantes y límites

El Jacobiano físico local reescalado tiene condición 1244.886; el coseno entre columnas beta_f–beta_m es 0.9995717. Son diagnósticos locales dependientes del escalamiento, no intervalos ni prueba de identificación estructural.

La condición local de la referencia era aproximadamente 1163; el nuevo valor es aproximadamente 1245. El fuerte alineamiento beta_f–beta_m persiste. Los seis valores de J_bal de búsqueda abarcan aproximadamente 1.5e-9, pero converger a pérdidas parecidas no demuestra que los nueve parámetros sean epidemiológicamente únicos o precisos.

La incertidumbre de Im0, Cf0, recuperación, regresión, mortalidad, vacunación agregada y definición de casos SICAM no se propagó. La comparación deja libres CI, betas, a2 y progresiones: sus diferencias describen el cambio de condición inicial **permitiendo reestimación**, no el efecto aislado de una intervención real. Un mínimo local y la ponderación pueden redistribuir errores. Los pesos no identifican subregistro ni explican causalmente las diferencias pandémicas.

No se impusieron cotas epidemiológicas inventadas ni se fijó beta_m para obtener unicidad. Persisten posibles compensaciones If0–PL, L0–PH, H0–PrC y beta_f–beta_m. Una buena coincidencia de trayectorias puede provenir de combinaciones diferentes; no equivale a identificar nueve mecanismos.

## Convergencia, presupuesto y verificaciones

| Inicio | J_bal búsqueda | Convergencia conjunta | Estado/motivo | Integraciones | Segundos |
| --- | --- | --- | --- | --- | --- |
| M0_embedded | 0.1350066 | True | `ftol` termination condition is satisfied. | 213 | 8.13 |
| historical_M1_provisional | 0.1350066 | True | `ftol` termination condition is satisfied. | 269 | 10.15 |
| bibliographic_CI_numeric_rates | 0.1350066 | True | `ftol` termination condition is satisfied. | 391 | 14.09 |
| independent_1 | 0.1350066 | True | `ftol` termination condition is satisfied. | 319 | 12.63 |
| independent_2 | 0.1350066 | True | `ftol` termination condition is satisfied. | 289 | 10.79 |
| independent_3 | 0.1350066 | True | `ftol` termination condition is satisfied. | 254 | 9.51 |

La búsqueda utilizó 1735 integraciones completas de ocho años de un máximo de 6000 y 65.49 s de 1200; fallos registrados: 0. Los límites por inicio y bloque fueron 1000 y 10/15/80 evaluaciones. Los archivos start_*.json conservan nfev/njev, mensajes, optimalidad, estados, bloques y causas de terminación; no se interpreta agotamiento como convergencia.

Comprobaciones totales: 19/120 integraciones y 1.45/60 s, incluidas las pruebas previas, reproducción del control congelado, verificaciones estrictas y un Jacobiano local. No se hicieron perfiles, MCMC ni sensibilidad amplia. Los ajustes no se repitieron tras ver las métricas.

Las pruebas focalizadas verificaron Vf0 exactamente cero, defaults intactos, semillas físicas, balance/transformaciones, datos/objetivo/calendario, vacunación desde 2016, separación de cachés, continuidad, no negatividad, reinicio de acumuladores y reproducción de referencia. Ver focused_tests.txt y preflight_budget.json.

El candidato estricto usa rtol=1e-11 y atol=1e-14: error máximo de balance=1.33e-15; mínimo de estados/etapas del solver=0; error de cuadratura normalizada=2.27e-14; continuidad de 2022=0. Los extremos de las 64 curvas anuales de ambos modelos coinciden con sus CSV con diferencia máxima 0 casos. Las probabilidades competidoras suman uno dentro de 1e-12.

Se verificaron sin cambios 2138 archivos históricos inventariados y 26 archivos de referencia copiados. Ver preservation_before.json, reference_manifest.json y preservation_checks.json. No se modificaron MATLAB, Tr6, Tr8, SICAM, ecuaciones o resultados anteriores.

## Figuras y cómo abrirlas

Carpeta completa de Windows:

`G:\Mi unidad\4 - Simulación\Python_HPV\results\tr4_zero_initial_vaccination\run_20261110_72e9b4a6\figures`

| PNG | Contenido |
| --- | --- |
| annual_incidence_M1B_vs_Vf0_zero.png | Incidencias anuales de los dos candidatos frente a SICAM. |
| interannual_changes_M1B_vs_Vf0_zero.png | Cambios interanuales de ambos modelos y SICAM. |
| HPV_f_annual_accumulation_M1B_vs_Vf0_zero.png | HPV femenino: acumulación intranual, ocho paneles y referencia SICAM anual. |
| LSIL_annual_accumulation_M1B_vs_Vf0_zero.png | LSIL: acumulación intranual, ocho paneles y referencia SICAM anual. |
| HSIL_annual_accumulation_M1B_vs_Vf0_zero.png | HSIL: acumulación intranual, ocho paneles y referencia SICAM anual. |
| CC_annual_accumulation_M1B_vs_Vf0_zero.png | CC: acumulación intranual, ocho paneles y referencia SICAM anual. |
| eight_compartments_M1B_vs_Vf0_zero.png | Trayectorias de los ocho compartimentos normalizados por sexo. |
| forces_of_infection_M1B_vs_Vf0_zero.png | Fuerzas de infección femenina y masculina calculadas sobre los estados guardados. |
| progression_probabilities_M1B_vs_Vf0_zero.png | Probabilidades anuales de primera progresión con recuperación/regresión y egreso competidores. |
| vaccination_effective_susceptibility_M1B_vs_Vf0_zero.png | Vf y susceptibles efectivos; incluye la diferencia inicial y la acumulación posterior. |
| transmission_progression_rates_M1B_vs_Vf0_zero.png | Betas por periodo, a2 y las tres tasas de progresión constantes. |

En Visual Studio Code, abrir la raíz del proyecto y navegar a esa carpeta en el Explorador; hacer clic en un PNG para visualizarlo. También puede usarse Ctrl+P y pegar su ruta completa. Para este informe, Ctrl+Shift+V abre la vista previa Markdown con las imágenes incrustadas. No se necesita volver a ejecutar Python para verlas. Los fondos distinguen pesos 1.0, 0.3 y 1.5; la línea vertical de 2019 marca el cambio de beta, no una reinicialización. SICAM en los acumulados es sólo una línea de total anual, nunca una trayectoria mensual inventada; CC 2016 no tiene observación.

### Incidencias anuales de los dos candidatos frente a SICAM.

![Incidencias anuales de los dos candidatos frente a SICAM.](../results/tr4_zero_initial_vaccination/run_20261110_72e9b4a6/figures/annual_incidence_M1B_vs_Vf0_zero.png)

### Cambios interanuales de ambos modelos y SICAM.

![Cambios interanuales de ambos modelos y SICAM.](../results/tr4_zero_initial_vaccination/run_20261110_72e9b4a6/figures/interannual_changes_M1B_vs_Vf0_zero.png)

### HPV femenino: acumulación intranual, ocho paneles y referencia SICAM anual.

![HPV femenino: acumulación intranual, ocho paneles y referencia SICAM anual.](../results/tr4_zero_initial_vaccination/run_20261110_72e9b4a6/figures/HPV_f_annual_accumulation_M1B_vs_Vf0_zero.png)

### LSIL: acumulación intranual, ocho paneles y referencia SICAM anual.

![LSIL: acumulación intranual, ocho paneles y referencia SICAM anual.](../results/tr4_zero_initial_vaccination/run_20261110_72e9b4a6/figures/LSIL_annual_accumulation_M1B_vs_Vf0_zero.png)

### HSIL: acumulación intranual, ocho paneles y referencia SICAM anual.

![HSIL: acumulación intranual, ocho paneles y referencia SICAM anual.](../results/tr4_zero_initial_vaccination/run_20261110_72e9b4a6/figures/HSIL_annual_accumulation_M1B_vs_Vf0_zero.png)

### CC: acumulación intranual, ocho paneles y referencia SICAM anual.

![CC: acumulación intranual, ocho paneles y referencia SICAM anual.](../results/tr4_zero_initial_vaccination/run_20261110_72e9b4a6/figures/CC_annual_accumulation_M1B_vs_Vf0_zero.png)

### Trayectorias de los ocho compartimentos normalizados por sexo.

![Trayectorias de los ocho compartimentos normalizados por sexo.](../results/tr4_zero_initial_vaccination/run_20261110_72e9b4a6/figures/eight_compartments_M1B_vs_Vf0_zero.png)

### Fuerzas de infección femenina y masculina calculadas sobre los estados guardados.

![Fuerzas de infección femenina y masculina calculadas sobre los estados guardados.](../results/tr4_zero_initial_vaccination/run_20261110_72e9b4a6/figures/forces_of_infection_M1B_vs_Vf0_zero.png)

### Probabilidades anuales de primera progresión con recuperación/regresión y egreso competidores.

![Probabilidades anuales de primera progresión con recuperación/regresión y egreso competidores.](../results/tr4_zero_initial_vaccination/run_20261110_72e9b4a6/figures/progression_probabilities_M1B_vs_Vf0_zero.png)

### Vf y susceptibles efectivos; incluye la diferencia inicial y la acumulación posterior.

![Vf y susceptibles efectivos; incluye la diferencia inicial y la acumulación posterior.](../results/tr4_zero_initial_vaccination/run_20261110_72e9b4a6/figures/vaccination_effective_susceptibility_M1B_vs_Vf0_zero.png)

### Betas por periodo, a2 y las tres tasas de progresión constantes.

![Betas por periodo, a2 y las tres tasas de progresión constantes.](../results/tr4_zero_initial_vaccination/run_20261110_72e9b4a6/figures/transmission_progression_rates_M1B_vs_Vf0_zero.png)

## Cierre

El experimento queda congelado como exploratorio y descriptivo. Vf0=0 se respetó sin cambiar el calendario ni las ecuaciones. La comparación muestra que las tensiones previas **persisten**, con una ligera redistribución de transmisión y errores. La corrección elimina la incompatibilidad vacunal exacta para una historia inicial sin vacunadas, pero el resto del estado de enlace sigue pendiente de justificación y de un análisis de alcanzabilidad autorizado por separado. Se detiene aquí, sin nuevas calibraciones ni reconstrucción anterior a 2016.
