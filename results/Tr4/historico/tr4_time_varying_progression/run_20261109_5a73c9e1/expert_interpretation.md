# Evaluación científica M3 frente a M1-B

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
