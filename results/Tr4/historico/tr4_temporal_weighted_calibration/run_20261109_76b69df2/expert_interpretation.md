# Evaluación científica de A/B

## Dictamen científico del experimento

**La ponderación temporal mejora el ajuste descriptivo posterior de LSIL, HSIL y CC, pero no de HPV, y no resuelve los problemas de plausibilidad.** Los seis inicios de cada brazo alcanzaron criterios del solver dentro de los límites; se seleccionaron candidatos por J_bal y se conservaron como soluciones numéricas, **sin aceptarlos como estimaciones epidemiológicas definitivas**.

B reduce la pérdida bajo pesos temporales comunes en **14.11%** respecto a A, mientras aumenta la pérdida uniforme común en **10.18%**. Ambos candidatos reproducen el signo de aumento de los cuatro indicadores entre 2022 y 2023, pero conservan la misma concordancia global de **21/27** cambios. En B empeoran los errores pandémicos de los cuatro indicadores. La ganancia principal es de nivel de lesiones/CC posteriores, con compensaciones explícitas.

| Indicador, 2022–2023 | MAPE A | MAPE B | RMSE A, casos | RMSE B, casos |
| --- | --- | --- | --- | --- |
| HPV_f | 7.30% | 14.65% | 1198.7 | 2217.3 |
| LSIL | 12.22% | 5.67% | 4040.8 | 1876.6 |
| HSIL | 14.46% | 5.17% | 757.7 | 281.6 |
| CC | 16.98% | 7.61% | 691.5 | 310.8 |

Estos años participaron en ambos ajustes; la tabla **no mide validación independiente**. No se comparan directamente J_A propio y J_B propio, ni los J antiguos de seis años.


## Evaluación experta final y límites científicos

### 1. Qué ha cambiado al ponderar

La matriz común da J_temporal(A)=0.1572406365 y J_temporal(B)=0.1350525060; la reducción de 14.11% mide el efecto descriptivo bajo **la misma pérdida temporal**. Para el criterio uniforme, J_uniforme(A)=0.1997263401 y J_uniforme(B)=0.2200523711: incremento de 10.18%. No corresponde anunciar una mejora del 32% dividiendo los dos objetivos propios, pues usan pesos distintos. J_raw(B)=0.1281874268 se conserva como descripción y no intervino en la elección.

En 2016–2019, B reduce algo el RMSE de HPV, LSIL y HSIL; CC empeora de 78.9 a 142.3 casos, aunque el error absoluto siga siendo menor que en otros periodos. LSIL 2016 se sobrestima aproximadamente 94.4% en A y 102.1% en B. Una media por periodo favorable no elimina ese desajuste inicial ni el aumento 2018→2019 de HPV/LSIL que los modelos no reproducen.

En 2020–2021 los RMSE aumentan en los cuatro indicadores al pasar de A a B: HPV 5196.5→5945.5; LSIL 7386.8→8550.8; HSIL 1534.4→1874.3; CC 783.3→1068.5 casos. En 2020, B sobrestima HPV aproximadamente 101.5%, LSIL 73.8%, HSIL 110.4% y CC 59.7%. Esta es la compensación esperable de dar menos prioridad a ese periodo, pero **no prueba que la causa de los registros menores sea detección** ni constituye una corrección de los conteos.

En 2022–2023 B mejora claramente LSIL, HSIL y CC, mientras empeora HPV: el MAPE pasa de 7.30% a 14.65% en HPV. No hay un único candidato superior en todos los indicadores. Los crecimientos finales son:

| Indicador | SICAM 2022→2023 | A | B |
| --- | --- | --- | --- |
| HPV_f | +12.62% | +4.16% | +4.71% |
| LSIL | +4.87% | +3.32% | +4.07% |
| HSIL | +6.18% | +2.16% | +3.03% |
| CC | +3.87% | +1.48% | +2.37% |

Los ocho años forman parte de la estimación: se demuestra capacidad **descriptiva condicionada** de M1 para producir recuperación posterior, sin la pretensión de predecirla fuera de muestra. Que el experimento anterior entrenado solo hasta 2021 no reprodujera esa recuperación no es una imposibilidad estructural general de toda la familia M1. La extensión de observaciones, escalas y estimaciones impide atribuir la diferencia con aquel experimento únicamente a los pesos.

### 2. Forma de las curvas frente a nivel

La concordancia es idéntica en A y B: HPV 6/7, LSIL 6/7, HSIL 4/7 y CC 5/6. Las 21 coincidencias de signo no son un porcentaje de años reproducidos exactamente ni una puntuación predictiva independiente. M1 mantiene trayectorias suaves: no sigue la magnitud de la caída de 2020 y el rebote de 2021–2022. HSIL y CC pueden tener signo de aumento correcto al final pero incrementos menores que SICAM. La figura de cambios interanuales y sus errores en casos permiten ver ese límite, que una tabla de niveles pequeños de 2022–2023 podría ocultar.

### 3. Plausibilidad: candidatas numéricas, sin aceptación epidemiológica

Ambos candidatos llevan If0 prácticamente a cero: A≈1.48e-17 y B≈1.21e-21. L0≈0.002387/0.002332 y H0≈0.0001076/0.00005186 quedan por debajo de sus referencias preliminares .0062832/.0007176; estas eran inciertas, no valores obligatorios. Tener flujo HPV o LSIL positivo durante 2016 no exige un stock If0 positivo, porque la infección desde Im y la regresión desde L abastecen If. Sin embargo, el ajuste en frontera no constituye evidencia epidemiológica de ausencia de HPV16 inicial.

La compensación combina If0 bajo con PL≈2.242 en A y ≈2.450 año⁻¹ en B. Bajo los riesgos competitivos iniciales, la primera progresión If→L antes de otra salida en un año es aproximadamente **71.3% y 73.6%**. Para H→CC resulta **49.7% y 51.4%**, con tiempos hasta primera salida de H de 0.957 y 0.920 años. Esas combinaciones siguen siendo seriamente problemáticas como historia natural del H agregado y de una infección HPV16 no seleccionada por persistencia; la correspondencia de estados, grados, tratamiento y eventos registrados debe comprobarse antes de aceptar una interpretación biológica. Los cálculos no son riesgos vitales ni tiempos completos hasta cáncer. No se impuso una cota clínica inventada para esconder el problema.

La transmisión masculina aumenta respecto a los candidatos históricos: beta_m1≈161.05 y 175.85, beta_m2≈164.52 y 181.99 año⁻¹ en A/B. Las fuerzas masculinas máximas son ≈0.606 y 0.700 año⁻¹; Im máximo≈30.3% y 33.3%. Una beta mayor que uno no es por sí sola inválida, pues es una tasa poblacional; la combinación de escala, asimetría direccional y reservorio masculino no observado necesita sustento externo compatible con HPV16. No se usaron datos masculinos sintéticos ni se declaró que los registros femeninos confirmaran esas prevalencias.

Los factores a2≈1.02153 y 1.03488 representan aumentos de coeficientes de 2.15% y 3.49%, condicionados a todos los demás valores. No prueban que la transmisión real cambiara en esos porcentajes ni que el cambio se distinga estadísticamente de uno. El punto de cambio sigue fijo en 2019; no se optimizó para reproducir la pandemia.

Vf máximo≈90.77% en ambos brazos sigue siendo un condicionante fuerte e incierto del esquema agregado, conservado exactamente. Para interpretar la recuperación sin añadir pérdida de inmunidad, conviene observar las masas guardadas:

| Brazo | Inicio del año | Vf | Sf+(1−eV)Vf | Im |
| --- | --- | --- | --- | --- |
| A_uniform | 2016 | 0.027776 | 0.971356 | 0.050000 |
| A_uniform | 2019 | 0.870330 | 0.186431 | 0.295412 |
| A_uniform | 2020 | 0.907674 | 0.151678 | 0.301095 |
| A_uniform | 2022 | 0.863645 | 0.192552 | 0.298029 |
| A_uniform | 2024 | 0.853206 | 0.202070 | 0.302837 |
| B_temporal | 2016 | 0.027776 | 0.971467 | 0.050000 |
| B_temporal | 2019 | 0.870366 | 0.186403 | 0.313669 |
| B_temporal | 2020 | 0.907679 | 0.151637 | 0.323803 |
| B_temporal | 2022 | 0.863626 | 0.192451 | 0.324423 |
| B_temporal | 2024 | 0.853133 | 0.201931 | 0.333226 |

El nodo 2024 solo representa el cierre de 2023. La evolución de susceptibles efectivos, el ingreso/egreso demográfico, el calendario vacunal y el reservorio masculino contribuyen al cambio de incidencias aun con betas constantes dentro del segundo bloque. No se identifica aquí el efecto aislado de cada mecanismo ni se valida Vf como cobertura observada.

**Conclusión de plausibilidad:** ninguna solución se adopta como conjunto epidemiológico definitivo por su convergencia o menor J_bal. Se conservan los candidatos numéricos para hacer revisables tanto la ganancia de ajuste como el coste científico. No se alteraron observaciones, condiciones o ecuaciones para hacerlos parecer aceptables.

### 4. Identificabilidad y convergencia

| Candidato/Jacobiano propio | Condición escalada | Coseno beta_f/beta_m | Coseno beta_f/a2 | Coseno beta_m/a2 |
| --- | --- | --- | --- | --- |
| A_uniform | 930.81 | 0.99975766 | 0.77067 | 0.76100 |
| B_temporal | 1162.91 | 0.99962575 | 0.80336 | 0.78885 |

La casi colinealidad direccional persiste y está condicionada a Im0=.05. El rango numérico nueve no demuestra separación práctica, incertidumbre pequeña ni identificación estructural. El Jacobiano focalizado usó solo perturbaciones físicas del candidato y dos ponderaciones de las mismas filas, sin reajustes o perfiles. En particular, no cuantifica cuánto cambiarían las estimaciones si Im0 o la definición SICAM fueran distintos.

Los seis finales de cada brazo son cercanos en parámetros y J:

| Brazo | Parámetro | Mínimo entre finales | Máximo entre finales |
| --- | --- | --- | --- |
| A_uniform | beta_f1 | 0.0108670502 | 0.0108782285 |
| A_uniform | beta_m1 | 160.908915 | 161.132039 |
| A_uniform | a2 | 1.02151233 | 1.02154249 |
| A_uniform | PL | 2.24229236 | 2.24234557 |
| A_uniform | PH | 0.0621815779 | 0.0621824405 |
| A_uniform | PrC | 0.801743969 | 0.801767795 |
| B_temporal | beta_f1 | 0.010475849 | 0.0104860446 |
| B_temporal | beta_m1 | 175.783501 | 176.01394 |
| B_temporal | a2 | 1.03485737 | 1.03491456 |
| B_temporal | PL | 2.44956272 | 2.44969748 |
| B_temporal | PH | 0.0660761632 | 0.0660773325 |
| B_temporal | PrC | 0.843258578 | 0.843284052 |

Son rangos **entre soluciones numéricas de este experimento**, no intervalos de confianza ni rangos epidemiológicos. Las diferencias finales de J muy pequeñas no justifican interpretar el orden de semillas como una distinción científica. La reproducibilidad local no demuestra que no exista otra región de soluciones.

Los motivos exactos de parada y la optimalidad informada por el solver son:

| Brazo | Inicio | Estado | Optimalidad | Motivo |
| --- | --- | --- | --- | --- |
| A_uniform | M0_embedded | 2 | 1.017e-05 | `ftol` termination condition is satisfied. |
| A_uniform | historical_M1_provisional | 2 | 0.000101 | `ftol` termination condition is satisfied. |
| A_uniform | bibliographic_CI_numeric_rates | 2 | 2.452e-05 | `ftol` termination condition is satisfied. |
| A_uniform | independent_1 | 2 | 1.068e-05 | `ftol` termination condition is satisfied. |
| A_uniform | independent_2 | 2 | 1.69e-05 | `ftol` termination condition is satisfied. |
| A_uniform | independent_3 | 2 | 0.002988 | `ftol` termination condition is satisfied. |
| B_temporal | M0_embedded | 2 | 0.002229 | `ftol` termination condition is satisfied. |
| B_temporal | historical_M1_provisional | 2 | 0.001332 | `ftol` termination condition is satisfied. |
| B_temporal | bibliographic_CI_numeric_rates | 2 | 0.0007449 | `ftol` termination condition is satisfied. |
| B_temporal | independent_1 | 2 | 0.0002076 | `ftol` termination condition is satisfied. |
| B_temporal | independent_2 | 2 | 2.088e-05 | `ftol` termination condition is satisfied. |
| B_temporal | independent_3 | 2 | 1.616e-05 | `ftol` termination condition is satisfied. |

Se distingue satisfacer ftol/xtol/gtol de agotar límites. La terminación por cambio relativo pequeño de la pérdida no exige por sí misma que se haya satisfecho gtol ni certifica un óptimo global. No se amplió el presupuesto, no se aplicaron reajustes posteriores y no se modificó ninguna selección al inspeccionar las curvas.

### 5. Comprobación final y cierre

Las 38 pruebas focalizadas pasaron. Los seis candidatos de cada brazo pasaron la comprobación estricta; la máxima discrepancia entre tolerancias dividida por escala fue 2.29296e-09 en A y 1.76602e-09 en B. Se usaron 1694 y 1789 integraciones de búsqueda, más 16 de comprobación/Jacobiano por brazo, dentro de todos los límites. No hubo integraciones fallidas en la búsqueda.

La auditoría de artefactos confirmó igualdad de semillas, escalas, condicionantes y configuración numérica: solo cambió la ponderación. Verificó **64 finales anuales**, con diferencia máxima **0 casos** frente a los CSV, continuidad de estados, balances, funciones objetivo recalculadas, selección por J_bal, ocho figuras PNG/PDF y 27 cambios por candidato. Se comprobaron **1902 archivos históricos**; solo cambió el protocolo cuya actualización estaba autorizada. Los resultados anteriores permanecen intactos.

La evidencia apoya que B aproxima mejor los niveles posteriores de lesiones/CC bajo prioridades explícitas, a costa de otros errores y con plausibilidad todavía no resuelta. No demuestra que los pesos midan detección ni que los nueve parámetros sean estimaciones epidemiológicas fiables. **La tarea se detiene tras estos dos experimentos y esta evaluación; no se propone ni ejecuta una modificación adicional en esta entrega.**
