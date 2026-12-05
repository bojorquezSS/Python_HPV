# Interpretación experta de M1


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
