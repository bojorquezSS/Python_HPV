# Tr4 — Resultados de M1 con transmisión por periodos

Fecha: 9 de noviembre de 2026. Experimento exploratorio autorizado **solo M1**. [Directorio de ejecución](../results/tr4_time_varying_beta/run_20261109_96a35f13/). No se ejecutó M2 ni se modificaron ecuaciones, observaciones, vacunación, demografía o resultados históricos.

## Resultado y alcance

M1 obtuvo J de entrenamiento **0.174183933**, frente a **0.1791287668** de M0: reducción de **2.760%** con un parámetro adicional. Candidato seleccionado: `embedded_M0_a2_1`; convergencia conjunta: **False**. Esto mide ajuste condicionado al operador de observación y las entradas; no demuestra que la transmisión biológica cambiara en 2019 ni que los nueve parámetros estén identificados.

## Diseño, búsqueda y congelamiento

Se estimaron If0,L0,H0,beta_f1,beta_m1,a2,PL,PH,PrC con 23 celdas de 2016–2021; CC 2016 está ausente y excluido. Se utilizaron exactamente las escalas, pesos globales y mínimos cuadrados de M0: J=sum_j mean_y[((pred-observado)/media_entrenamiento_j)^2]. La comparación usa el M0 archivado, sin recalibrarlo. Sus seis inicios tuvieron 1796 integraciones; las oportunidades de búsqueda no son idénticas por dimensión y semillas, y no se afirma un óptimo global.

LSODA, rtol=1e-9, atol=1e-12 durante búsqueda; comprobación estricta a 1e-11/1e-14 y cuadratura independiente. Se conservaron los cierres demográficos de 2021 y 2023 y la vacunación quinquenio_15_19. Im0=0.05, Vf0 y Cf0 permanecen condicionados; Sf0 y Sm0 cierran balances. No se imponen techos clínicos inventados: CI en simplex no negativo, tasas y factor no negativos.

Se ejecutaron seis inicios reproducibles: M0 de entrenamiento embebido con a2=1 y cinco independientes. Cada inicio: CI, seis coordenadas de tasas/factor y finalmente nueve coordenadas conjuntas; máximos nfev 10/15/35. Presupuesto consumido: **2129 / 3000** integraciones de entrenamiento, **44.839 / 600 s**. El presupuesto diagnóstico separado y las evaluaciones fijas de validación están archivados.

La selección privilegió candidatos conjuntos convergidos, numéricamente admisibles y precisos, y después menor J de entrenamiento. No se añadieron filtros clínicos tras observar resultados. Se congelaron solución, protocolo, reglas, fuentes, entradas y diagnóstico científico con SHA-256 antes de continuar desde el estado final de 2021. `selection_freeze_manifest.json` y `validation_freeze_check.json` verifican que no hubo reajuste. El diagnóstico clínico puede ser desfavorable aunque el candidato cumpla el contrato numérico.

| Inicio | Convergió conjunto | J | Integraciones | beta_f1 | beta_m1 | a2 |
| --- | --- | --- | --- | --- | --- | --- |
| embedded_M0_a2_1 | False | 0.1741839 | 309 | 0.01049098 | 95.88763 | 1.114104 |
| numeric_seed_1 | False | 0.1741841 | 355 | 0.01050782 | 95.66856 | 1.114098 |
| numeric_seed_2 | False | 0.1741853 | 372 | 0.01042816 | 96.62722 | 1.11416 |
| numeric_seed_3 | False | 0.25086 | 360 | 0.01494909 | 37.65286 | 1.167418 |
| numeric_seed_4 | False | 0.1741841 | 355 | 0.0104901 | 95.89067 | 1.114091 |
| numeric_seed_5 | False | 0.1741853 | 378 | 0.01042808 | 96.62857 | 1.11416 |

Los distintos finales se conservan en `candidate_parameters.csv`, `multistart.json` y cada `start_*.json`; converger varias veces a una solución no demuestra unicidad.

## Estimaciones y plausibilidad

| Parámetro | Estimación M1 |
| --- | --- |
| If0 | 2.884805e-39 |
| L0 | 0.00531955 |
| H0 | 1.270988e-09 |
| beta_f1 | 0.01049098 |
| beta_m1 | 95.88763 |
| a2 | 1.114104 |
| PL | 1.084116 |
| PH | 0.04140437 |
| PrC | 0.8284245 |

Segundo bloque: beta_f2=0.011688043, beta_m2=106.82877 año⁻¹; factor compartido=1.1141038, cambio relativo=+11.410%. El factor es adimensional. Una beta poblacional no es una probabilidad de transmisión por pareja. No se compara directamente beta_m con 0.432 de HITCH ni se utilizan betas sintéticas masculinas.

If0=2.8848051e-39 debe interpretarse junto a la entrada por infección durante 2016 y la regresión desde L. SICAM se compara con integrales de flujos, no con stocks: el optimizador puede reducir If0 para limitar LSIL inicial y compensar mediante transmisión/PL. Un If0 cercano a cero sería una solución de frontera condicionada a este operador, no evidencia de ausencia de HPV16 en 2016. Las referencias preliminares son If0=.024, L0=.0062832, H0=.0007176, inciertas y sin penalización bibliográfica en este objetivo.

Reservorio masculino en entrenamiento: Im entre 0.05 y 0.280017; no hay observaciones masculinas para confirmarlo. Fuerzas de infección de entrenamiento: lambda_f entre 0.0005245491 y 0.003253603, lambda_m entre 0.4338599 y 0.5588376 año⁻¹. Estos rangos no sustituyen una validación externa.

| Estado | Tiempo medio hasta primera salida (años) | Prob. progresar antes de otra salida en 1 año (%) |
| --- | --- | --- |
| If | 0.5471793 | 49.78147 |
| L | 2.598465 | 3.436809 |
| H | 0.9329552 | 50.82709 |

Los tiempos y probabilidades anteriores usan riesgos competitivos de 2016: PL+gamma_f+df; r_I+PH+df; r_L+PrC+df. Son primera salida manteniendo tasas locales, no duración total de enfermedad ni riesgo vital de CC. La regresión permite retornos y nuevos eventos. Una progresión H→CC rápida merece especial revisión: H agrega lesiones, mientras la evidencia clínica distingue grados, persistencia y tratamiento. No se declara plausibilidad solo porque las tasas sean positivas. La identificación de H con categorías SICAM y con cohortes clínicas continúa pendiente.

Como contexto externo, McCredie et al. observaron 31.3% de cáncer invasivo a 30 años entre 143 mujeres con CIN3 manejado solo mediante biopsia limitada; no es una tasa anual HPV16 ni una equivalencia directa con el H agregado de Tr4. Ese horizonte y la selección clínica justifican investigar una progresión que concentrase mucho riesgo en un año, sin convertir este estudio en una cota automática. [Estudio primario, 2008](https://pubmed.ncbi.nlm.nih.gov/18407790/). Kjær et al. estimaron riesgo de CIN3+ a largo plazo condicionado a persistencia de HPV16; este desenlace difiere de cáncer invasivo y de una transición aislada de Tr4. Su utilidad es orientar información externa compatible sobre persistencia/progresión, no fijar directamente PL, PH o PrC. [Cohorte primaria, 2010](https://pmc.ncbi.nlm.nih.gov/articles/PMC2950170/).

## Ajuste de entrenamiento por indicador y periodo

| Indicador | RMSE | MAE | NRMSE | MAPE (%) |
| --- | --- | --- | --- | --- |
| HPV_f | 4910.436 | 4018.268 | 0.2742673 | 29.8523 |
| LSIL | 6113.269 | 5392.232 | 0.237097 | 30.21719 |
| HSIL | 657.3583 | 479.3284 | 0.172845 | 15.59015 |
| CC | 317.3437 | 254.7682 | 0.1134505 | 9.791999 |

| Modelo | Periodo | Indicador | Contribución J (pesos globales) | RMSE |
| --- | --- | --- | --- | --- |
| M0 | 2016-2018 | HPV_f | 0.009818906 | 2508.953 |
| M0 | 2016-2018 | LSIL | 0.02324184 | 5559.013 |
| M0 | 2016-2018 | HSIL | 0.0003783079 | 104.6124 |
| M0 | 2016-2018 | CC | 0.0004517807 | 94.00639 |
| M0 | 2019-2021 | HPV_f | 0.06922391 | 6661.762 |
| M0 | 2019-2021 | LSIL | 0.03342492 | 6666.497 |
| M0 | 2019-2021 | HSIL | 0.02965169 | 926.1579 |
| M0 | 2019-2021 | CC | 0.01293741 | 410.7443 |
| M1 | 2016-2018 | HPV_f | 0.008342227 | 2312.608 |
| M1 | 2016-2018 | LSIL | 0.02254357 | 5474.87 |
| M1 | 2016-2018 | HSIL | 0.0001864836 | 73.44812 |
| M1 | 2016-2018 | CC | 0.000299762 | 76.57409 |
| M1 | 2019-2021 | HPV_f | 0.06688034 | 6548.024 |
| M1 | 2019-2021 | LSIL | 0.0336714 | 6691.032 |
| M1 | 2019-2021 | HSIL | 0.02968891 | 926.739 |
| M1 | 2019-2021 | CC | 0.01257125 | 404.89 |

Las contribuciones de ambos periodos y cuatro indicadores suman el J de cada modelo; no se recalculan pesos por bloque. `metrics_comparison.csv` contiene además las métricas globales de M0. La figura permite examinar magnitudes y direcciones, no solo el total de error. El escalón en 2019 agrupa 2019–2021 con la misma beta: carece de un mecanismo específico para una caída aislada en 2020 y una recuperación posterior. Las lesiones y CC responden con memoria de los estados previos.

![Incidencias](../results/tr4_time_varying_beta/run_20261109_96a35f13/figures/annual_incidence_M0_M1_SICAM.png)

## Identificabilidad y condicionantes

Estado del diagnóstico local: `completed`. Rango numérico del Jacobiano escalado: 9; condición: 1021.9047271917664. Diferencias físicas unilaterales de 0.001·max(|theta|,escala), residuos solo de entrenamiento; escalas, esquemas, valores singulares y dirección débil en `identifiability.json`.

| Columna | Columna | Coseno local |
| --- | --- | --- |
| beta_f1 | beta_m1 | 0.999894 |
| beta_f1 | a2 | 0.5554943 |
| beta_m1 | a2 | 0.5537798 |
| If0 | PL | 0.7881683 |
| L0 | PH | 0.7354733 |
| H0 | PrC | 0.8660265 |

Las betas intervienen a través de un reservorio Im no observado y pueden compensarse entre sí. a2 modifica ambas simultáneamente desde 2019 y se relaciona con el estado heredado de 2018, las CI y progresiones. Un rango numérico completo no garantiza identificabilidad práctica; fronteras, escala, aproximación local y presupuesto limitan la interpretación. No se calcularon perfiles con reajuste, intervalos, inferencia bayesiana ni sensibilidad amplia. No se fija después ninguna beta para fabricar una solución única.

`Im0_dependence.json` muestra perturbaciones numéricas ±10% de Im0 con los nueve parámetros congelados, sin ajustar de nuevo: detectan dependencia local, no cuantifican incertidumbre bibliográfica ni resuelven la compensación. La reproducibilidad entre inicios y el Jacobiano se interpretan junto a este condicionamiento.

## Evaluación temporal retrospectiva 2022–2023

Se abrió después del congelamiento, con beta_f2/beta_m2 y continuidad exacta del estado. Estos años ya habían motivado el desarrollo de M1; por ello es una evaluación retrospectiva tras adaptación del modelo, no una validación ciega de toda la investigación. Sus errores no se usaron para escoger candidato, bloques, semillas o restricciones.

| Indicador | MAPE M0 (%) | MAPE M1 (%) | NRMSE M0 | NRMSE M1 |
| --- | --- | --- | --- | --- |
| HPV_f | 22.01414 | 11.55694 | 0.1952777 | 0.1144114 |
| LSIL | 36.31974 | 34.31004 | 0.466938 | 0.4414055 |
| HSIL | 42.31677 | 44.08683 | 0.5801147 | 0.6039398 |
| CC | 39.5862 | 41.0177 | 0.5774792 | 0.5981378 |

| Indicador | SICAM 2022 | SICAM 2023 | M1 2022 | M1 2023 | Cambio M1 2022→2023 (%) |
| --- | --- | --- | --- | --- | --- |
| HPV_f | 14118 | 15900 | 13330 | 13112.35 | -1.632748 |
| LSIL | 32140 | 33705 | 22020.8 | 21188.53 | -3.779474 |
| HSIL | 5015 | 5325 | 2969.664 | 2801.52 | -5.662058 |
| CC | 3979 | 4133 | 2467.054 | 2312.939 | -6.246925 |

Los ocho errores y su signo están en `comparison_M0_M1_SICAM.csv`. Una mejora en esta tabla no autoriza cambiar después la configuración. Las discrepancias también son compatibles con variación en detección, cobertura o registro; no se añadieron factores correctivos. Se mantiene el supuesto investigador de casos nuevos HPV16, pendiente de verificar definición operativa, genotipo y categorías en las fuentes originales.

## Acumulación anual y estados

Cada curva integra los flujos originales qf, PL·If, PH·L y PrC·H y multiplica por Pob_F del año. Los cuatro acumuladores comienzan en cero cada enero; los ocho estados nunca se reinicializan en 2019 ni 2022. Los 101 puntos por año se guardan directamente de la solución densa del sistema aumentado. La línea horizontal SICAM es exclusivamente el total anual observado; no existe una trayectoria mensual observada inferida. CC 2016 indica ausencia de observación.

![HPV femenino](../results/tr4_time_varying_beta/run_20261109_96a35f13/figures/HPV_f_annual_accumulation.png)
![LSIL](../results/tr4_time_varying_beta/run_20261109_96a35f13/figures/LSIL_annual_accumulation.png)
![HSIL](../results/tr4_time_varying_beta/run_20261109_96a35f13/figures/HSIL_annual_accumulation.png)
![CC](../results/tr4_time_varying_beta/run_20261109_96a35f13/figures/CC_annual_accumulation.png)

![Compartimentos](../results/tr4_time_varying_beta/run_20261109_96a35f13/figures/eight_compartments.png)

![Transmisión](../results/tr4_time_varying_beta/run_20261109_96a35f13/figures/transmission_coefficients.png)

## Verificación y archivos

Los 32 finales de acumulación coinciden con las incidencias anuales guardadas; máxima diferencia=0 casos. Continuidad exacta en 2022, no negatividad dentro de tolerancia y balances poblacionales comprobados. Error máximo de balance: entrenamiento=1.3323e-15, evaluación=1.3323e-15. Precisión temporal de evaluación: True. El resultado a2=1 se prueba con igualdad de estados y conteos con M0 en las ocho anualidades, a dos tolerancias; el cierre de 2018 usa la beta izquierda.

Los artefactos incluyen parámetros y CI, entradas externas, semillas, registros por bloque, objetivos, Jacobiano, manifest de congelamiento, CSV de 801 estados y 808 acumulaciones anuales, métricas separadas y siete figuras PNG/PDF. `focused_tests.txt` registra pruebas sin optimización. `preservation_check.json` registra la comprobación final de archivos históricos. Las huellas de fuentes permiten detectar cambios posteriores a esta ejecución.

## Conclusiones para decidir el siguiente paso

Este único experimento comprueba la capacidad de M1 bajo los mismos condicionantes de M0. Debe juzgarse conjuntamente por mejora de entrenamiento, forma por indicador, recuperación retrospectiva, tasas competitivas e identificabilidad, no por J aislado. No proporciona estimaciones epidemiológicas definitivas.

Antes de otro ajuste, priorizar la verificación del operador SICAM y la información externa sobre infección/lesiones iniciales, reservorio masculino y tiempos de progresión con categorías compatibles. Si persisten fronteras o progresiones rápidas, una nueva flexibilidad de transmisión por sí sola no resolvería su interpretación. Cualquier cambio de observación, condicionamiento, restricciones bibliográficas o familia requiere un diseño y autorización nuevos. M2 no se implementó ni ejecutó en esta etapa.


## Evaluación experta final del experimento ejecutado

**Dictamen: mejora numérica modesta, candidato provisional y limitaciones epidemiológicas persistentes. No se justifica interpretar a2 como un cambio real demostrado ni adoptar estas estimaciones como definitivas.** Esta sección interpreta los archivos ya congelados; no modifica candidato, parámetros ni trayectoria.

### Convergencia y alcance de la comparación

Los seis bloques conjuntos terminaron por **alcanzar 35 evaluaciones de función**, no por satisfacer un criterio de convergencia. No se agotaron los 3000 cálculos o 600 segundos globales: el límite por bloque también estaba predeclarado. La selección empleó la alternativa provisional prevista en el protocolo: menor J admisible y preciso cuando ningún inicio convergía. Se preservó esa regla y no se extendió la búsqueda tras inspeccionar validación.

Cinco inicios terminaron cerca de J=0.174184–0.174185 y a2=1.11409–1.11416, mientras otro quedó en J=0.250860 y a2=1.16742. Es reproducibilidad local del comportamiento numérico bajo este presupuesto, sin certificar mínimos locales, óptimo global, unicidad ni intervalo para a2. La proximidad de los cinco mejores no subsana la falta de convergencia. La diferencia de J con M0 mide este experimento acotado; la mejora óptima de toda la familia sigue sin establecerse.

### Qué mejora y qué permanece mal ajustado

La disminución total de J es 0.004944834. Su distribución por indicador es:

| Indicador | Disminución de J | Porcentaje de la mejora total |
| --- | --- | --- |
| HPV_f | 0.00382026 | 77.26% |
| LSIL | 0.00045179 | 9.14% |
| HSIL | 0.00015461 | 3.13% |
| CC | 0.00051818 | 10.48% |

HPV aporta aproximadamente 77% de la mejora. Aunque los cuatro NRMSE globales de entrenamiento bajan ligeramente, el MAPE HPV **empeora de 25.16% a 29.85%** y el MAPE CC de 9.73% a 9.79%: la pérdida usada no minimiza porcentajes relativos anuales. En 2019–2021, los RMSE LSIL y HSIL empeoran marginalmente, de 6666.50 a 6691.03 y de 926.16 a 926.74 casos. Por ello la mejora global no debe presentarse como una corrección uniforme de tendencias.

M1 aún sobrestima LSIL 2016 en **82.9%**, subestima HPV 2019 en **43.2%** y sobrestima HPV, LSIL, HSIL y CC en 2020 en **80.0%, 49.9%, 53.7% y 26.1%**, respectivamente. El bloque 2019–2021 agrupa un año previo a la pandemia con la caída y recuperación del registro: un escalón permanente no introduce un mecanismo de interrupción y recuperación temporal de detección. La posible contribución de detección es una hipótesis, no una causa identificada por este ajuste.

En la evaluación retrospectiva, el MAPE cambia respecto a M0: HPV 22.01→11.56%, LSIL 36.32→34.31%, HSIL 42.32→44.09%, CC 39.59→41.02%. La mejora de HPV responde sobre todo a un nivel predicho más próximo; **ningún indicador reproduce el signo de la recuperación 2022→2023**:

| Indicador | Cambio SICAM 2022→2023 | Cambio M1 2022→2023 |
| --- | --- | --- |
| HPV_f | +12.62% | -1.63% |
| LSIL | +4.87% | -3.78% |
| HSIL | +6.18% | -5.66% |
| CC | +3.87% | -6.25% |

### CI, transmisión, progresiones y vacunación condicionada

If0=2.8848e-39 y H0=1.271e-09 son dos fronteras prácticas. No se fijaron a cero ni se impusieron desde bibliografía. La existencia de un stock L0≈0.00532 permite regresión hacia If y progresión hacia H desde el comienzo. Así, las incidencias anuales de HPV, HSIL y CC pueden ser positivas aun partiendo de If/H casi nulos. La ausencia de CC 2016 quita una restricción temprana de H0–PrC; no autoriza reconstruir esa observación. Interpretar estas CI como prevalencias reales requeriría información externa y un operador compatible.

PL≈1.084 año⁻¹ implica una probabilidad de primera progresión If→L en un año de 49.8%; PH≈0.0414, una de L→H de 3.44%; PrC≈0.828, una de H→CC de **50.8%**, antes de regresión/egreso competidores y manteniendo las tasas iniciales. El tiempo medio hasta primera salida de H es 0.933 años. Esta última combinación resulta **seriamente problemática como interpretación biológica del H agregado** y requiere contrastar categorías, duración y tratamiento, usando las fuentes primarias citadas arriba. No se descarta por una cota inventada, pero tampoco se acepta científicamente por haber reducido J.

El inicio numérico 3 terminó con PrC≈0.0907 y peor J≈0.25086; también es no convergido. Muestra que la búsqueda transitó por combinaciones de progresión distintas; no prueba una alternativa científicamente válida ni un frente óptimo de compromiso. No se eligió ese inicio después de evaluar 2022–2023.

beta_m1≈95.89 y beta_m2≈106.83 año⁻¹ siguen siendo coeficientes poblacionales difíciles de sostener sin datos masculinos. Su valoración debe considerar lambda_m≈0.434–0.559 año⁻¹ e Im hasta 28.0%, en lugar de tratarlos como probabilidades por contacto. El aumento del 11.4% se refiere a **cada coeficiente** del segundo bloque respecto al primero; el efecto sobre incidencia depende además de los estados, la vacunación y los retardos. No equivale a un incremento del 11.4% de casos en cada año.

Hay otro condicionante visible en los estados: Vf alcanza **90.61%** del denominador femenino en el año continuo 2020.00. La masa susceptible ponderada `Sf+(1-eV)Vf` pasa de 0.96853 en 2016 a 0.18654 al inicio de 2019. Estos valores proceden de la vacunación/demografía originales, aplicadas sin cambio y con el peso quinquenal una sola vez. M0 presenta un patrón parecido. La gran redistribución hacia Vf contribuye a la forma descendente y condiciona fuertemente lo que las betas deben compensar. **No se ha comprobado que esa fracción agregada corresponda a cobertura real**; es un resultado del esquema sin estructura explícita por edad y amerita revisión científica separada. No se alteró para mejorar M1.

### Identificabilidad: conclusión específica

Las columnas locales de beta_f1 y beta_m1 tienen coseno **0.99989405**. La dirección más débil del Jacobiano escalado está dominada por aumentar beta_m1 y disminuir beta_f1. La condición local es ≈1021.9, frente a ≈788 en M0 con sus escalas declaradas. Son diagnósticos locales dependientes de escalas y diferencias finitas, no intervalos ni una prueba de identificabilidad estructural.

Los cosenos beta_f1–a2 y beta_m1–a2 son ≈0.555 y 0.554: no se observa la misma casi colinealidad pareada que entre las dos betas. Esto permite distinguir la dirección temporal localmente bajo los condicionantes, **sin demostrar precisión de a2 después de reoptimizar CI, tasas o Im0**. La falta de convergencia y la ausencia de perfiles impiden cuantificarla. Las perturbaciones congeladas de Im0=.045/.055 cambian predicciones de entrenamiento hasta unos 450 casos, 2.51% de una media de entrenamiento; no estiman la incertidumbre después de reajuste.

### Recomendaciones priorizadas y decisiones futuras

1. Revisar primero la correspondencia entre observación y estados/flujos: evento biológico frente a diagnóstico nuevo/primera detección, definición de LSIL/HSIL, genotipo y cobertura anual. Se conserva el supuesto HPV16 autorizado hasta contar con evidencia y una decisión científica. Cualquier cambio del operador requiere autorización; no se propone un factor de detección arbitrario.
2. Contrastar la progresión H→CC y las CI con información externa compatible. La escasa carga H0 y el riesgo anual elevado son más relevantes científicamente que la pequeña mejora de J. No corresponde fijar beta_m o CI después para fabricar una solución única.
3. Revisar por separado la interpretación poblacional de Vf y su relación con `quinquenio_15_19`, sin modificar el calendario en esta comparación. Confirmar qué población representa el estado vacunado y cómo se interpreta el ingreso/egreso de cohortes permitiría evaluar la caída de susceptibles sin atribuirla enteramente a transmisión.
4. Si se necesita distinguir una búsqueda insuficiente de un límite de esta parametrización, diseñar una **continuación exclusivamente M1 con entrenamiento**, con nuevo presupuesto, tolerancias y criterio de convergencia predeclarados. Podría incorporar un perfil focalizado de a2 bajo autorización específica, preservando el condicionamiento científico; el perfil no es un intervalo de confianza automático con esta pérdida. No se ejecutó esa continuación ni se utilizó la validación para diseñar semillas o cotas nuevas.

Estas recomendaciones no autorizan otra búsqueda ni una ampliación de familia. La entrega se detiene en los resultados y limitaciones de M1.

### Comprobación final de entrega

Las 26 pruebas focalizadas pasaron con optimización bloqueada. Los seis candidatos pasaron la comprobación estricta; máxima diferencia de predicciones dividida por escala de entrenamiento entre tolerancias: 3.08799e-09. Hubo 2129 integraciones de búsqueda, 19 para comprobación/diagnósticos y dos continuaciones fijas de evaluación (estricta y comprobación de precisión); la auditoría final usa únicamente archivos y aritmética.

`delivery_audit.json` confirma 23 observaciones de entrenamiento y ocho de evaluación, las mismas entradas/escalas/observaciones de M0, 801 puntos de estados, 808 puntos de acumuladores y 32 finales anuales con diferencia **0 casos** respecto al CSV anual. Congelamiento, fuentes, continuidad 2019/2022 y balances pasan. Se verificaron **1834 archivos históricos**: solo cambió el protocolo cuya actualización estaba autorizada. Los resultados M0 y los archivos de MATLAB, Tr6 y Tr8 se conservaron. La copia del protocolo anterior y los dos registros de pruebas (primer intento con redondeo y pasada corregida) se mantienen en la ejecución.
