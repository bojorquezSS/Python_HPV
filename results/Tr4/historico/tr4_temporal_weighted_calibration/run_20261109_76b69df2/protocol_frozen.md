# Tr4 — Protocolo de calibración con ponderación temporal de SICAM

Fecha: 9 de noviembre de 2026. Estado: **implementación, pruebas y dos calibraciones A/B autorizadas por la investigadora**. Se aprueba J_bal como objetivo principal, las seis semillas comunes y todos los límites de la sección 8. J_raw es exclusivamente descriptivo. La versión metodológica anterior se conserva en la ejecución nueva. No se autorizan M2, MCMC, perfiles ni sensibilidad amplia.

## 1. Pregunta científica y alcance

Comparar dos ajustes descriptivos de Tr4 sobre **las mismas 31 observaciones femeninas de 2016–2023**: A, pesos uniformes; B, prioridades temporales 1.0, 0.3 y 1.5. Se busca concordancia razonable de magnitudes, tendencias y cambios interanuales, con interpretación epidemiológica defendible. No se exige reproducir exactamente cada conteo.

Los ocho años participarán en estimación y selección. **2022–2023 no serán datos reservados ni validación predictiva independiente.** El punto de partida y las prioridades ya se decidieron después de conocer esos registros. Un buen resultado describiría este periodo bajo las hipótesis adoptadas; no demostraría capacidad predictiva fuera de él.

Los experimentos históricos conservan su significado y sus archivos: M0 y el primer M1 se estimaron con 23 observaciones de 2016–2021 y evaluaron retrospectivamente ocho de 2022–2023. No se cambiarán sus etiquetas ni sus objetivos. El nuevo experimento tendrá nombre, protocolo, entradas y directorios propios. [Protocolo histórico de M1](tr4_time_varying_beta_protocol.md), [resultados y evaluación científica](tr4_time_varying_beta_results.md).

## 2. Pesos: decisión científica e interpretación

| Periodo de observación | Peso exploratorio acordado, w_y | Justificación proporcionada |
|---|---:|---|
| 2016–2019 | 1.0 | Referencia de ajuste anterior a la pandemia |
| 2020–2021 | 0.3 | Hipótesis de alteración de detección y registro durante la pandemia |
| 2022–2023 | 1.5 | Prioridad científica de representar la trayectoria posterior |

Estos números expresan **preferencias exploratorias sobre la pérdida**. No son varianzas conocidas, probabilidades medidas de detección, factores de subregistro ni estimaciones del efecto causal de la pandemia. En particular, 0.3 no significa que se detectó 30% de los casos, y 1.5 no significa que los registros posteriores sean 50% más precisos. La hipótesis de detección procede del encargo científico y permanece sin identificar mediante estos pesos.

Para el mismo error normalizado y el mismo indicador, un año de 2022–2023 tendrá cinco veces el peso cuadrático de uno de 2020–2021, y 1.5 veces el de uno de 2016–2019. Todas las observaciones permanecen en el ajuste; no se corrigen, interpolan, eliminan ni multiplican los conteos SICAM. Se pondera el **residuo completo**, no solo la observación o la predicción.

Los periodos de ponderación no son bloques nuevos de transmisión: 2016–2019 incluye años a ambos lados del cambio de beta de 2019. El segundo bloque de beta seguirá abarcando 2019–2023, aunque los pesos de sus observaciones cambien. Ninguna mejora de B identificaría por sí misma detección, transmisión real o superioridad científica de estos valores concretos de w_y.

## 3. Observaciones y escalas fijas

| Año | HPV femenino | LSIL | HSIL | CC | w_y |
|---|---:|---:|---:|---:|---:|
| 2016 | 27319 | 10798 | 4317 | Sin observación | 1.0 |
| 2017 | 22360 | 35321 | 4052 | 2544 | 1.0 |
| 2018 | 18316 | 32592 | 3865 | 3043 | 1.0 |
| 2019 | 22393 | 34019 | 4609 | 3203 | 1.0 |
| 2020 | 6686 | 15929 | 2231 | 2246 | 0.3 |
| 2021 | 10349 | 26044 | 3745 | 2950 | 0.3 |
| 2022 | 14118 | 32140 | 5015 | 3979 | 1.5 |
| 2023 | 15900 | 33705 | 5325 | 4133 | 1.5 |

Se mantienen los conteos del proyecto. Para esta revisión se cotejaron las columnas de observación del [CSV anual existente](../results/tr4_time_varying_beta/run_20261109_96a35f13/annual_predictions_2016_2023.csv); sus predicciones no se utilizaron para calcular escalas ni proponer pesos. En una implementación futura, la extracción se hará desde los datos centralizados y se comprobará su igualdad con esta tabla, sin ejecutar rutinas que deriven tasas a partir de SICAM.

O_j contiene 2016–2023 para HPV femenino, LSIL y HSIL, y 2017–2023 para CC: n_j=(8,8,8,7), total 31. CC 2016 permanecerá ausente y excluido del vector residual; una predicción para ese año no será una observación reconstruida. Tampoco se utilizará incidencia masculina sintética como dato adicional.

Se conserva el supuesto científico autorizado de casos nuevos asociados a HPV16, sin reclasificar genotipos. La definición operativa original —evento biológico, primera detección, prueba positiva o diagnóstico de una persona— y su especificidad por genotipo siguen pendientes de verificación documental. Este protocolo no resuelve esa incertidumbre mediante ponderación.

Se recomienda la **media aritmética no ponderada de las observaciones disponibles de cada indicador en 2016–2023**:

\[
s_j=\frac{1}{n_j}\sum_{y\in O_j}C^{SICAM}_{j,y}.
\]

| Indicador | n_j | Suma observada | s_j, casos |
|---|---:|---:|---:|
| HPV femenino | 8 | 137441 | 17180.125 |
| LSIL | 8 | 220548 | 27568.5 |
| HSIL | 8 | 33159 | 4144.875 |
| CC | 7 | 22098 | 22098/7 = 3156.857142857143 |

Las cuatro escalas se calcularán una vez, con precisión completa, y se congelarán idénticas para A y B. No se recalcularán por periodo, candidato o esquema de pesos. Estas medias sirven para comparar errores entre indicadores; no representan desviaciones estándar. Como todos los años forman parte del ajuste descriptivo, emplear sus observaciones en las escalas no constituye uso de un conjunto reservado.

## 4. Trayectoria y operador de observación

Se mantienen las ocho ecuaciones originales, vacunación `quinquenio_15_19`, eficacia y calendario actuales, demografía `constant_population_differentiated` y LSODA. No se añade pérdida de inmunidad, tratamiento, detección, edad explícita ni otro mecanismo. Los acumuladores son auxiliares de integración, no compartimentos epidemiológicos adicionales.

Con los mismos estados y parámetros usados en las derivadas:

\[
q_f=\beta_f\frac{I_m}{S_m+I_m}\,[S_f+(1-e_V)V_f],\qquad
q_L=P_LI_f,\qquad q_H=P_HL,\qquad q_C=P_{rC}H.
\]

\[
\widehat C_{j,y}(\theta)=\mathrm{Pob}_F(y)
\int_{t_y}^{t_y+1}q_j(t;\theta)\,dt.
\]

Se utilizará exactamente la serie `Pob_F` del experimento, sin denominadores nuevos. Los cuatro acumuladores comenzarán en cero al inicio de cada año; los ocho estados continuarán desde 2016 hasta inicio de 2024, sin reinicializarse en 2019, 2020 ni 2022. El inicio de 2024 será únicamente el cierre de 2023: no se incorporarán observaciones o proyecciones de 2024.

**Conservar entradas incluye conservar sus cierres.** Para aislar la ponderación, A y B usarán los mismos proveedores demográficos del M1 archivado: interpolación entre nodos de 2016–2021 con el último nodo de 2021 mantenido durante ese año, seguida del calendario de 2022–2023 y cierre en 2023. No se sustituirá silenciosamente ese cierre de 2021 por interpolación hacia 2022 al concatenar ocho años. Tampoco se ampliará la ventana 2017–2021 de los promedios de mortalidad por CC empleados como condicionantes. Las tasas de vacunación anuales se aplicarán con el peso quinquenal una sola vez y con el límite izquierdo al cerrar cada intervalo.

Esta separación técnica de proveedores de entradas no divide el conjunto estadístico: **las 31 predicciones y observaciones entrarán conjuntamente en cada evaluación del objetivo**. Los nombres heredados `training`/`validation` no deberán propagarse a los nuevos informes como si existiera validación; se necesitan vistas de ajuste descriptivo y metadatos inequívocos. No basta con reutilizar sin cambios el evaluador anterior, que admite solo entrenamiento y construye 23 residuos.

## 5. Objetivo y normalización de pesos

### 5.1 Expresión literal solicitada

Definir e_{j,y}=(\widehat C_{j,y}-C^{SICAM}_{j,y})/s_j. El objetivo propuesto por la investigadora es:

\[
J_{\mathrm{raw}}(\theta;w)=
\sum_j\frac{1}{n_j}\sum_{y\in O_j}w_y e_{j,y}(\theta)^2.
\]

Con A, w_y=1, y con B, los pesos de la sección 2. El vector que se entregaría a `scipy.optimize.least_squares` tiene **31 entradas**:

\[
r^{\mathrm{raw}}_{j,y}=\sqrt{\frac{w_y}{n_j}}\,e_{j,y}.
\]

Se multiplica por **raíz cuadrada de w_y**, no por w_y: esto último elevaría los pesos al cuadrado. Con pérdida `linear`, J=rᵀr; el campo `cost` de SciPy corresponde a J/2. Se guardará J explícitamente para evitar confundir esas convenciones. [Documentación oficial de least_squares](https://docs.scipy.org/doc/scipy/reference/generated/scipy.optimize.least_squares.html).

### 5.2 Recomendación: balance nominal por indicador

Al faltar CC 2016, la masa media de pesos no es exactamente igual:

| Indicadores | Suma W_j=Σw_y | Media de pesos W_j/n_j |
|---|---:|---:|
| HPV femenino, LSIL y HSIL | 7.6 | 0.95 |
| CC | 6.6 | 0.942857142857 |

Con residuos normalizados constantes de magnitud uno, esas medias serían las contribuciones respectivas a J_raw. CC tendría aproximadamente 0.75% menos peso nominal total que cada otro indicador. La diferencia es pequeña; no debe presentarse como un problema grave del objetivo literal.

**Recomiendo normalizar por indicador**, previa confirmación de esta elección metodológica:

\[
\widetilde w_{j,y}=\frac{n_j}{W_j}w_y,\qquad
J_{\mathrm{bal}}(\theta;w)=
\sum_j\frac{1}{n_j}\sum_{y\in O_j}\widetilde w_{j,y}e_{j,y}^2
=\sum_j\frac{\sum_{y\in O_j}w_y e_{j,y}^2}{W_j}.
\]

\[
r^{\mathrm{bal}}_{j,y}=\sqrt{\frac{w_y}{W_j}}\,e_{j,y}.
\]

La tabla de pesos acordados permanece intacta como entrada científica. La normalización conserva exactamente las proporciones **1:0.3:1.5 dentro de cada indicador**, y fija en uno su masa nominal total para errores normalizados unitarios. No iguala información estadística ni influencia real sobre parámetros: ambas dependen de datos, dinámica y Jacobiano. En A, W_j=n_j y J_bal=J_raw; en B no son idénticos, pues hay un factor diferente por indicador.

| Periodo | Peso efectivo en B para HPV/LSIL/HSIL | Peso efectivo en B para CC |
|---|---:|---:|
| 2016–2019, donde haya observación | 1.052631578947 | 1.060606060606 |
| 2020–2021 | 0.315789473684 | 0.318181818182 |
| 2022–2023 | 1.578947368421 | 1.590909090909 |

Estos son pesos efectivos \widetilde w en la fórmula con 1/n_j, no probabilidades. La masa nominal de B por periodo será 52.63%, 7.89%, 39.47% para HPV/LSIL/HSIL, y 45.45%, 9.09%, 45.45% para CC. Los dos años posteriores tendrán en conjunto menos masa que los cuatro primeros para los indicadores completos, aunque cada año posterior tenga mayor peso individual.

**Decisión aprobada:** J_bal es el objetivo primario de A y B. Se congelará antes de ajustar y no se sustituirá por J_raw para seleccionar candidatos. Las dos expresiones se registrarán para las predicciones de ambos brazos; las proporciones científicas 1:0.3:1.5 se conservan dentro de cada indicador.

Ni J_raw ni J_bal es un error porcentual anual ni una verosimilitud. No se derivarán automáticamente AIC, BIC, pruebas de razón de verosimilitud, intervalos de confianza o varianzas a partir de esta pérdida exploratoria.

## 6. Parametrización recomendada y restricciones científicas

Se recomienda **mantener M1 de nueve parámetros como primera familia candidata**, para atribuir las diferencias A/B a la ponderación, sin introducir simultáneamente más flexibilidad:

\[
\theta=(I_{f0},L_0,H_0,\beta_{f,1},\beta_{m,1},a_2,P_L,P_H,P_{rC}),
\quad
(\beta_f,\beta_m)=
\begin{cases}
(\beta_{f,1},\beta_{m,1}),&2016\le y<2019,\\
a_2(\beta_{f,1},\beta_{m,1}),&2019\le y<2024.
\end{cases}
\]

PL, PH y PrC serán constantes en el tiempo y estimables. If0, L0 y H0 se estimarán únicamente en 2016. Sus referencias bibliográficas (.024, .0062832, .0007176) serán referencias inciertas o semillas compatibles, no observaciones exactas ni restricciones obligatorias.

Se conservarán los condicionantes del M1 anterior: Im0=.05, Vf0=.027775595742206824, Cf0=.000318; eV=.93, gamma_f=.72, gamma_m=1.36, r_I=.32 y r_L=.22. Se declarará su incertidumbre sin estimarlos adicionalmente en este contraste. Sf0=1−Vf0−Cf0−If0−L0−H0 y Sm0=1−Im0; se mantendrán no negatividad y balances femeninos/masculinos. Tasas y a2 serán no negativos, sin techos clínicos inventados ni fijación posterior de beta_m para obtener unicidad. a2 es adimensional; las tasas y betas tienen unidades año⁻¹.

M1 está suficientemente definido para un **contraste exploratorio condicionado**, pero todavía no suficientemente validado como explicación biológica del periodo completo. Reducir el peso pandémico no añade mecanismos para explicar una caída transitoria de detección o la recuperación. Tampoco revierte la redistribución hacia Vf ni resuelve los retardos de las lesiones. No se garantizará que el segundo bloque constante pueda seguir 2022–2023 por el mero hecho de incluirlos en la pérdida.

La evaluación archivada aporta advertencias concretas: If0 y H0 prácticamente nulos; beta_m1≈95.89 y beta_m2≈106.83; PrC≈0.828 con probabilidad de primera progresión H→CC en un año de aproximadamente 50.8% bajo riesgos competitivos iniciales; Vf máximo≈90.61% del denominador femenino. Son resultados previos, **no estimaciones nuevas ni cotas a imponer**. [Interpretación y fuentes originales citadas en el informe histórico](tr4_time_varying_beta_results.md).

La revisión científica de cada candidato deberá mostrar:

- CI y su distancia a fronteras y referencias inciertas; posibilidad de compensación If0–PL y H0–PrC, especialmente sin CC 2016.
- Betas de ambos periodos, a2, fuerzas de infección y reservorio masculino no observado. No tratar beta_m como probabilidad por pareja ni fijarla a 0.432 de HITCH como equivalente poblacional.
- Tiempos hasta primera salida y probabilidades de progresión con regresión, recuperación y egreso competidores. Por ejemplo, para H al inicio, a_H=r_L+PrC+df y probabilidad de primera progresión a CC en un año = PrC/a_H·(1−exp(−a_H)). No confundirla con riesgo vital o tiempo total hasta cáncer.
- Trayectoria de Vf y susceptibles efectivos, conservando el esquema vacunal; su correspondencia con cobertura poblacional sigue siendo un condicionante sin comprobar.
- Definición de detecciones SICAM frente a adquisiciones/progresiones biológicas, incluido el riesgo de contar eventos repetidos de una misma persona.

No se aceptarán valores extremos solo porque disminuyan la pérdida. Como no existen todavía cotas externas compatibles acordadas para todos los estados, no se simulará esa justificación añadiendo penalizaciones, priors o límites después de ver el resultado. Se podrá conservar un mejor candidato **numérico provisional** y concluir que no hay candidato epidemiológicamente aceptado. Cualquier restricción clínica cuantitativa nueva, cambio de observación, parámetro adicional, M2 o cambio de vacunación requerirá justificación y autorización previas.

## 7. Comparación justa de A y B

| Elemento | A: M1 uniforme | B: M1 temporal |
|---|---|---|
| Observaciones | Las 31 de la sección 3 | Las mismas 31 |
| Escalas | Medias no ponderadas 2016–2023 | Idénticas |
| Pesos científicos | Todos uno | 1.0 / 0.3 / 1.5 |
| Normalización | Convención aprobada | La misma convención |
| Familia, CI, límites, entradas y solver | M1 y contrato común | Idénticos |
| Semillas físicas, bloques y tolerancias | Lista común congelada | La misma lista |
| Presupuesto y selección | Reglas predeclaradas | Las mismas reglas |
| Interpretación | Ajuste descriptivo | Ajuste descriptivo priorizado |

No se comparará directamente J_A(theta_A) con J_B(theta_B) para afirmar superioridad: son pérdidas diferentes. Se guardará una matriz de evaluación cruzada, a partir de las predicciones ya calculadas:

| Función de evaluación | Candidato A | Candidato B |
|---|---|---|
| Objetivo uniforme común sobre 31 datos | J_A(theta_A) | J_A(theta_B) |
| Objetivo temporal común sobre 31 datos | J_B(theta_A) | J_B(theta_B) |

Además se mostrarán errores en casos, cambios de dirección y compromiso entre periodos. Reducir J_B puede trasladar errores a 2020–2021; esa compensación se hará visible. Una inversión de la ordenación esperable bajo una misma función puede señalar búsqueda incompleta y no un efecto de la ponderación.

Los J históricos de M0/M1, sus escalas de seis años y sus 23 observaciones **no son comparables numéricamente con los J nuevos**. Se podrán mostrar sus curvas como contexto, identificando diseño y condicionantes; cualquier resumen recalculado sobre 31 observaciones se etiquetará como evaluación descriptiva adicional de un candidato antiguo, no como su objetivo original ni como resultado de un reajuste.

## 8. Optimización reproducible autorizada

Se propone `least_squares`, TRF con pérdida lineal y restricciones de dominio mediante coordenadas: tres fracciones sucesivas del remanente inicial femenino y seis transformaciones log1p de tasas/factor. No se añadirá una pérdida robusta que cambie de nuevo la prioridad acordada. La búsqueda será conjunta sobre los ocho años en **todos** sus bloques; no se ajustarán CI por trienio ni se dejará 2022–2023 para el final.

Lista común propuesta de seis inicios, declarada antes de ejecutar cualquiera de los brazos:

1. M0 histórico embebido con a2=1, solo como semilla numérica.
2. M1 histórico provisional, sin convertir sus estimaciones o su falta de convergencia en información epidemiológica externa.
3. CI bibliográficas preliminares y tasas numéricas `(beta_f1,beta_m1,a2,PL,PH,PrC)=(.1,1,1,.1,.1,.05)`.
4. Tres inicios independientes con RNG fijo `20261110`: multiplicadores loguniformes [.1,1.5] sobre las tres CI bibliográficas y rangos loguniformes [.03,1], [.1,30], [.3,3], [.01,.5], [.03,.5], [.01,.4] para las seis coordenadas restantes.

Los rangos anteriores son **distribuciones de semillas numéricas**, sin significado de prior o cota del optimizador. Se comprobará admisibilidad y se guardarán los seis vectores físicos idénticos para A/B. No se utilizarán betas de incidencia masculina sintética. Los finales de A no se convertirán automáticamente en semillas adicionales de B, ni viceversa; tal transferencia alteraría las oportunidades de búsqueda. El uso de candidatos históricos se registrará de forma explícita en la procedencia.

La experiencia anterior justifica revisar el límite conjunto: los seis inicios alcanzaron 35 evaluaciones sin converger, aunque sobrara presupuesto global. Propuesta concreta para revisión:

| Control | Por cada brazo A o B |
|---|---|
| Inicios | 6, emparejados |
| Bloque de preparación de CI | Hasta 10 evaluaciones de función, 3 coordenadas |
| Bloque de tasas/factor | Hasta 15 evaluaciones, 6 coordenadas |
| Bloque final conjunto | Hasta 80 evaluaciones, 9 coordenadas |
| Integraciones máximas | 1000 por inicio, 6000 por brazo |
| Tiempo de búsqueda | Hasta 1200 s por brazo |
| Comprobación numérica posterior | Hasta 120 integraciones / 60 s por brazo |
| Presupuesto total máximo A+B | 12000 integraciones / 2400 s de búsqueda, más 240 / 120 s de comprobación |

Una integración significa una evaluación física completa de 2016–2023, no una sola anualidad. Las evaluaciones fallidas y las empleadas en diferencias finitas cuentan. Se registrarán también llamadas reales al solver por año, RHS, uso de caché, nfev y motivo de terminación; nfev no sustituye al contador de integraciones. SciPy distingue el control de evaluaciones de función de las usadas para aproximar el Jacobiano. [Documentación oficial](https://docs.scipy.org/doc/scipy/reference/generated/scipy.optimize.least_squares.html).

Se proponen las mismas escalas de coordenadas del M1 previo `[.01,.005,.001,1,1,1,1,1,1]` y escalas log1p `[.1,1,1,.1,.1,.05]`, ftol=xtol=1e-7, gtol=1e-6 y diferencias finitas 2e-5·max(|z|,escala). LSODA: rtol=1e-9, atol=1e-12; comprobación estricta: 1e-11/1e-14 con integrales independientes de flujos. Las escalas de coordenadas no son las cuatro escalas s_j de datos ni límites clínicos.

El presupuesto se detendrá en el primer límite aplicable; no garantiza convergencia. No se ampliará solo el brazo que resulte desfavorable. Si las oportunidades reales o las tasas de convergencia difieren, se informará. Toda ampliación posterior se diseñará simétricamente y se archivará como otra fase; no se cambiarán límites tras ver qué ponderación parece preferible.

La selección de cada brazo usará su objetivo aprobado, admisibilidad y precisión, distinguiendo convergencia conjunta de terminación por límite o fallo. Entre candidatos que cumplan el contrato numérico se priorizará convergencia y menor objetivo, conservando los demás finales y el mejor no convergido. Si nadie converge, el mejor admisible solo podrá ser una referencia provisional. La aceptación epidemiológica será una evaluación separada y explícita según la sección 6, sin inventar filtros después ni presentar convergencia como validación científica.

## 9. Métricas y evaluación temporal descriptiva

Las métricas se calcularán para cada indicador, globalmente y por los periodos **2016–2019, 2020–2021 y 2022–2023**, con n realmente disponible. También se descompondrá J en contribuciones aditivas por año, indicador y periodo, conservando sus denominadores globales; la suma deberá recuperar el objetivo total.

Con E=predicción−observación se registrarán:

- RMSE y MAE **sin ponderar**, en casos; NRMSE=RMSE/s_j y NMAE=MAE/s_j.
- RMSE ponderado `sqrt(Σw E²/Σw)` y MAE ponderado `Σw |E|/Σw`, con sus versiones divididas por s_j. Se declararán los pesos del resumen; no se confundirá ese RMSE con J o con una contribución parcial de J.
- Error firmado anual, diferencia absoluta y error relativo `100·E/observado`; los denominadores observados disponibles son positivos. Si se informa MAPE, se etiquetará como resumen porcentual diferente del objetivo.
- Cambio anual en casos, `Delta C_y=C_y−C_(y−1)`, y error de cambio `Delta predicho−Delta observado`, tanto en casos como dividido por s_j.
- Crecimiento relativo interanual `100·(C_y/C_(y−1)−1)` y diferencia entre crecimientos en **puntos porcentuales**. Si la predicción previa fuese cero, su crecimiento relativo se marcará indefinido, sin fabricar denominadores; el cambio en casos seguirá disponible.
- Concordancia de signo de cambios: aumento, disminución o igualdad observada, con numerador y denominador de pares. Si la dirección simulada no se resuelve dentro del error numérico verificado, se marcará indeterminada, sin imponer un umbral clínico nuevo.

Habrá siete pares adyacentes para HPV, LSIL y HSIL y seis para CC: **27 comparaciones de cambio**, sin inventar CC 2016. Los pares que atraviesen fronteras de ponderación, 2019→2020 y 2021→2022, se mostrarán aparte; no se asignarán de manera ambigua a un solo periodo. Se identificará también 2018→2019 por cruzar el cambio de beta. Para 2022→2023 se presentarán signo, incremento absoluto y crecimiento de los cuatro indicadores, además del error de nivel.

Los cambios interanuales serán **diagnósticos descriptivos**, no residuos adicionales ni penalizaciones de forma. Añadirlos a la pérdida requeriría otro objetivo y autorización. No se usarán por sí solos para afirmar independencia estadística, ya que años adyacentes comparten estados y observaciones en sus diferencias.

No se ocultarán 2020–2021: permanecerán en tablas, gráficos y métricas no ponderadas. Una mejor trayectoria posterior con mayor error pandémico será un compromiso explícito, no una corrección documental de SICAM ni una validación externa.

## 10. Identificabilidad e incertidumbre

Más observaciones y más peso posterior no garantizan separar nueve parámetros. La evidencia archivada incluye coseno local beta_f1–beta_m1≈0.999894 y parámetros iniciales cerca de fronteras; pertenece al ajuste previo, no a este objetivo nuevo. No se trasladarán sus Jacobiano, condición o precisión de a2 como resultados de A/B.

Los principales riesgos son el reservorio masculino no observado y su Im0 condicionado; compensación entre ambas betas; dependencia de a2 del estado heredado de 2018 y de las progresiones; compensación de CI con PL/PH/PrC; y dificultad de distinguir transmisión de detección. Si las betas base son ambas cero, a2 no tendrá efecto y no podrá identificarse. Soluciones con a2=0 u otras fronteras exigirán interpretación propia.

Todos los pesos propuestos son positivos: a un mismo punto paramétrico, multiplicar filas del Jacobiano por esos factores no cambia su rango exacto, pero sí su condicionamiento y la información práctica atribuida a periodos. Reducir 2020–2021 puede debilitar la estimación de respuestas transitorias, aunque esos datos no se eliminen. El posterior 2022–2023 sigue aportando solo dos niveles por indicador y un cambio interanual, aun con mayor prioridad.

En una fase futura se conservarán todos los finales por inicio y sus predicciones, para detectar combinaciones distintas con trayectorias parecidas. Un diagnóstico local focalizado del Jacobiano podría justificarse para examinar estas compensaciones, sujeto a decisión explícita y presupuesto propio si se solicita. Este protocolo **no exige ni ejecuta** MCMC, perfiles con reajuste o sensibilidad amplia. No se obtendrán intervalos epidemiológicos de la mera inversa de JᵀJ bajo pesos de preferencia.

Se declararán además incertidumbre de referencias iniciales, recuperación/regresión fijas, demografía, vacunación agregada, denominadores y correspondencia SICAM–flujo. Cambiar la prioridad de errores no reduce por sí mismo esas fuentes de incertidumbre o discrepancia estructural.

## 11. Figuras, artefactos y comprobaciones previstas

Se prevén estas figuras, sin generarlas todavía:

1. Incidencias anuales SICAM con curvas A/B, cuatro indicadores y CC 2016 sin marcador observado.
2. Comparación A/B en niveles, errores anuales y cambios de dirección, con marcas del inicio de 2019 y bandas 2016–2019 / 2020–2021 / 2022–2023 que identifiquen pesos. No habrá sombreado o rótulo de validación en 2022.
3. Cuatro figuras de acumulación anual, cada una en cuadrícula 2×4, meses 0–12, curvas A/B desde cero, marcadores de cierre y línea horizontal del **total anual SICAM**, sin trayectoria mensual observada inventada. Anotaciones de predicción, observación y diferencia porcentual para cada candidato; CC 2016: «Sin observación SICAM».
4. Ocho estados continuos A/B, con escalas visibles y foco en If, H, Im, Vf y susceptibles efectivos.
5. beta_f y beta_m de ambos candidatos por periodo, con a2 y el cambio en 2019; sin escalón nuevo en 2022.

Una ejecución autorizada se guardaría, por ejemplo, en `results/tr4_temporal_weighted_calibration/run_<fecha>_<id>/`, con subdirectorios nuevos `A_uniform/` y `B_temporal/`, más entradas y comparación comunes. No se sobrescribirán M0, M1 u otras salidas. Se archivarán datos y máscara, escalas completas, pesos científicos y efectivos, n_j y W_j, convenciones del objetivo, parámetros y CI, entradas externas con sus cierres, semillas, versiones, huellas, presupuesto, todos los finales y motivos de parada, métricas, matriz cruzada, predicciones y figuras. Las etiquetas serán de **ajuste descriptivo**.

Comprobaciones necesarias antes de una futura búsqueda:

- Exactamente 31 residuos; CC 2016 ausente e incidencia masculina sintética excluida; igualdad de conteos/escalas/entradas A/B.
- Pesos unitarios recuperan el objetivo uniforme; un cambio aislado de w multiplica por raíz cuadrada el residuo y por w su cuadrado; J=2·cost con pérdida lineal.
- Para J_bal, pesos constantes dentro de un indicador se cancelan en su normalización y residuos normalizados constantes dan la misma contribución nominal por indicador. Para J_raw se recuperan las masas .95/.942857 calculadas arriba.
- M1 con a2=1 reproduce el caso de betas constantes con **idénticas entradas**, sin reutilizar como supuesto una equivalencia de trayectorias con configuraciones diferentes.
- Continuidad de estados y cambio de beta exacto en 2019, sin efecto de a2 sobre predicciones anteriores; ausencia de reinicialización en 2022 y de entradas 2024 en la anualidad 2023.
- Finitud, no negatividad dentro de tolerancia y balances; acumuladores monótonos que reinician cada año. Los 32 finales por candidato coincidirán con sus predicciones anuales, aunque solo 31 tengan observación.
- Precisión: discrepancia entre tolerancias, dividida por s_j, ≤1e-5; discrepancia de cuadratura normalizada ≤1e-8. Se conservará también la diferencia en casos.
- Igual lista de semillas y presupuesto para A/B, rechazo de sobrescritura y huellas de preservación de ecuaciones, datos, MATLAB, Tr6, Tr8 y resultados históricos.

Estas especificaciones rigen la implementación autorizada en un módulo independiente. La fase metodológica no ejecutó pruebas del modelo; la fase A/B las realizará antes de calibrar, sin modificar los calibradores históricos.

## 12. Autorización y secuencia de ejecución

| Decisión | Contrato aprobado |
|---|---|
| Normalización del objetivo temporal | J_bal por indicador; pesos científicos 1/.3/1.5; J_raw descriptivo sin selección posterior |
| Familia inicial | M1 de nueve parámetros en A y B; punto de cambio 2019 fijo; sin M2 ni nuevos bloques |
| Condicionantes y calendarios | Mantener los valores e inputs históricos, incluidos Im0 y cierres demográficos; reconocer la incertidumbre y el Vf elevado sin modificar vacunación |
| Plausibilidad | Exigir evaluación explícita de CI, betas, fuerzas de infección y riesgos competitivos; cualquier restricción cuantitativa adicional necesita fuentes compatibles y decisión previa |
| Búsqueda | Seis semillas emparejadas; 10/15/80 evaluaciones por bloque; 1000 integraciones por inicio; 6000/1200 s por brazo y 120/60 s adicionales de comprobación |
| Identificabilidad | Un Jacobiano físico local por candidato seleccionado, dentro del presupuesto de comprobación; no MCMC, perfiles, reajustes auxiliares ni sensibilidad amplia |
| Alcance | Implementación, pruebas focalizadas y dos calibraciones exploratorias A/B autorizadas; detenerse al presentar resultados científicos |

Orden autorizado: congelar contrato A/B y entradas; implementar en un módulo independiente con pruebas focalizadas; ejecutar ambos brazos con la misma lista de inicios y reglas; verificar precisión y congelar candidatos numéricos; presentar métricas comunes, plausibilidad y limitaciones. Ninguna etapa recuperará una validación independiente sobre años que participaron en el ajuste.

La ejecución nueva será `results/tr4_temporal_weighted_calibration/run_20261109_76b69df2/`, con directorios `A_uniform/` y `B_temporal/`. Sus resultados se documentarán en [tr4_temporal_weighted_calibration_results.md](tr4_temporal_weighted_calibration_results.md). Se congelan estas reglas y las fuentes antes de la búsqueda. El Jacobiano local usará el mismo paso físico 0.001·max(|theta|,escala) del M1 previo y las mismas escalas; sus 10 trayectorias se contabilizan en las 120 integraciones adicionales de cada brazo. No se interpretará como intervalos o identificación estructural.

**Esta fase termina después de los dos experimentos, sus comprobaciones y evaluación científica. No se modifican ecuaciones, SICAM, vacunación, MATLAB, Tr6, Tr8 ni resultados históricos. Todos los años 2016–2023 son parte del ajuste descriptivo.**
