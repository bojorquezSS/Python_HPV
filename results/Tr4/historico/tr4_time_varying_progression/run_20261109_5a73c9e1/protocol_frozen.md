# Tr4 — Protocolo de evaluación de progresiones variables por periodos

Fecha: 9 de noviembre de 2026. Estado: **propuesta metodológica para revisión científica**. No se implementaron modelos nuevos ni se ejecutaron calibraciones, simulaciones, perfiles, MCMC o análisis de sensibilidad. Se revisaron ecuaciones, resultados archivados y bibliografía primaria. Este documento no autoriza ejecutar M3 o M4 ni altera resultados anteriores.

## 1. Recomendación científica

Mantener **M1 como referencia** y, si se autoriza explorar progresiones temporales, comenzar con **M3 como contraste descriptivo de un solo grado de libertad adicional**. No comenzar directamente con M4. Esta preferencia por M3 es de parsimonia e interpretación del experimento, **no evidencia de que las tres progresiones compartan un cambio biológico real**.

La literatura revisada respalda heterogeneidad por persistencia, estado inicial y contexto diagnóstico; no establece un cambio conjunto de PL, PH y PrC al inicio de 2019 en la población SICAM. Como hipótesis de historia natural, conservar tasas temporales constantes sigue siendo la referencia más defendible en ausencia de información compatible. Esos valores constantes seguirían siendo **estimables**, sin fijarlos a los resultados actuales ni a referencias bibliográficas exactas.

M4 permite comprobar una restricción que M3 impone —igual cambio proporcional de tres transiciones distintas—, pero añade tres parámetros respecto a M1, en un problema donde ya persisten CI en frontera y compensaciones entre betas. Su evaluación requeriría una decisión posterior explícita, hipótesis por transición y examen de identificabilidad. Un menor error no bastará para aprobarlo epidemiológicamente.

## 2. Punto de partida comprobado en el proyecto

El [experimento A/B con ponderación temporal](tr4_temporal_weighted_calibration_results.md) conservó 31 observaciones de 2016–2023 y produjo candidatos M1 convergentes por el criterio ftol en los seis inicios de cada brazo. No alcanzó por ello una validación científica de sus parámetros. El candidato **B temporal**, con el objetivo aprobado para esta comparación, será la referencia archivada relevante:

| Cantidad del M1-B existente | Resultado archivado | Consecuencia para el protocolo |
|---|---:|---|
| J_bal temporal | 0.13505250600090407 | Referencia descriptiva con el mismo objetivo, no umbral de plausibilidad |
| If0 | ≈1.21e-21 | Frontera práctica; no evidencia de ausencia real de infección inicial |
| PL / PH / PrC | ≈2.44967 / 0.06608 / 0.84328 año⁻¹ | Deben examinarse junto a CI, estados y riesgos competitivos |
| Primera progresión If→L / H→CC en un año | ≈73.6% / 51.4% | Cálculos condicionados a tasas iniciales; no riesgos clínicos validados |
| beta_m1 / beta_m2 | ≈175.85 / 181.99 año⁻¹ | Transmisión masculina requiere apoyo externo compatible |
| Im máximo / Vf máximo | ≈33.3% / 90.77% | Reservorio no observado y vacunación agregada condicionan el ajuste |
| Coseno local beta_f1–beta_m1, con pesos propios | ≈0.999626 | Compensación local importante, sin prueba de no identificabilidad estructural |
| Cambios de dirección acertados | 21 de 27 | Mejorar niveles no garantiza corregir la forma de las curvas |

Son resultados históricos, no nuevas estimaciones o restricciones. M1-B ya reproduce el signo de aumento de los cuatro indicadores en 2022→2023, aunque subestima sus crecimientos y mantiene grandes discrepancias pandémicas. Por tanto, **no se justifica añadir progresiones variables alegando que M1 nunca puede producir recuperación**. La pregunta nueva es si mejoran conjuntamente forma, magnitudes y plausibilidad, con incertidumbre interpretable.

Los valores de PL y PrC requieren revisión, pero no se inferirá que todos son biológicamente imposibles comparándolos directamente con riesgos de CIN3+ en otra población: LSIL, HSIL, CIN2, CIN3 y cáncer invasivo no son desenlaces intercambiables.

## 3. Justificación epidemiológica: evidencia e hipótesis

### 3.1 Persistencia y composición de las cohortes

Rodríguez et al. distinguieron infecciones prevalentes de nuevas detecciones en una cohorte longitudinal y relacionaron la persistencia con los diagnósticos posteriores de CIN2+. Su análisis advierte que la oportunidad de detectar infección o lesión depende también de los métodos clínicos. Esto respalda examinar historia previa y selección de casos; **no identifica una tasa de PL, PH o PrC por año calendario para Tr4**. El estudio incluye HPV carcinogénico y sus resultados agregados no se convierten automáticamente en parámetros exclusivos de HPV16. [Estudio primario, 2010](https://pmc.ncbi.nlm.nih.gov/articles/PMC2831050/).

Demarco et al. estudiaron aclaramiento, persistencia y progresión a CIN3+ por genotipo. Encontraron diferencias de riesgo entre tipos y relevancia de la duración de persistencia. Tr4 ya mantiene HPV16 como genotipo único: **no puede invocarse un cambio de mezcla de genotipos dentro del modelo para justificar nuevas tasas**, sin otra decisión científica. Sí puede plantearse, como hipótesis no comprobada, que cambie la mezcla de duración de infección dentro de If o de severidad dentro de H. [Estudio primario, 2020](https://pubmed.ncbi.nlm.nih.gov/32510043/).

La inferencia metodológica es que una tasa agregada efectiva puede cambiar cuando cambia la composición de un compartimento homogéneo. La evidencia anterior no demuestra que eso haya ocurrido en SICAM, ni que baste un escalón en 2019. Tampoco equivale tiempo desde infección a tiempo calendario. No se añaden edad, persistencia explícita ni nuevos compartimentos en esta propuesta.

### 3.2 Progresión a cáncer y tratamiento

McCredie et al. observaron una incidencia acumulada de cáncer invasivo de 31.3% a 30 años en 143 mujeres con CIN3 manejado mediante biopsia limitada, frente a un riesgo mucho menor en mujeres tratadas adecuadamente. Es una cohorte histórica con selección y manejo específicos, no una tasa anual universal HPV16 ni una equivalencia exacta del H agregado de Tr4. Sirve para cuestionar una interpretación de historia natural que concentre mucho riesgo de invasión en un año; **no para imponer PrC=0.313/30 o convertir ese riesgo en una cota automática**. [Estudio primario, 2008](https://pubmed.ncbi.nlm.nih.gov/18407790/).

Un cambio documentado de tratamiento podría modificar resultados clínicos, pero Tr4 no tiene un estado tratado o una salida terapéutica específica de H. **Reducir PrC no equivale a introducir tratamiento**: dejaría mujeres en H o alteraría su competencia con regresión/egreso de otra forma. Si el problema exigiera representar tratamiento, se necesitaría otra propuesta de estructura u observación, fuera del alcance actual.

### 3.3 Detección y registro

Palacios Rodríguez et al. analizaron cobertura de tamizaje y detecciones positivas en México con información del programa de cáncer de la mujer de 2013–2019, distinguiendo métodos diagnósticos. Es evidencia pertinente de que actividad de pruebas y detecciones son cantidades diferentes. **No demuestra qué representan exactamente las 31 observaciones actuales ni documenta por sí sola un mecanismo de registro de 2020–2023**. [Estudio primario, 2025](https://pubmed.ncbi.nlm.nih.gov/39874004/).

Son hipótesis explicativas pendientes: interrupciones de tamizaje, retrasos de confirmación, recuperación de actividad, cambios de criterios o depuración de registros. Podrían desplazar el año de diagnóstico sin cambiar el momento de progresión biológica. Se conserva el supuesto investigador de casos nuevos asociados a HPV16; no se corrigen los conteos, no se reclasifican genotipos y no se introduce un factor de detección arbitrario.

**Distinción esencial:** un multiplicador de PL, PH o PrC cambia tanto el flujo contado como el movimiento de personas entre estados. No es un factor de detección que actúe solo sobre observaciones. Llamarlo «efectivo» no elimina esa diferencia ni convierte una mejora de ajuste en identificación del proceso de registro.

## 4. Qué tasas convendría mantener o permitir variar

| Tasa | Interpretación de Tr4 | Hipótesis que podría justificar una tasa agregada cambiante | Recomendación actual |
|---|---|---|---|
| PL | If→L, frente a recuperación y egreso | Cambio de composición por persistencia o de detección/clasificación de lesiones iniciales | Constante como referencia; no liberar por calendario solo porque hoy sea alta o If0≈0 |
| PH | L→H, frente a regresión y egreso | Cambio documentado de mezcla de grados o criterios diagnósticos dentro de L/H | Constante por defecto; sería candidata específica si existiera evidencia compatible, no porque dé más flexibilidad |
| PrC | H→Cf, frente a regresión y egreso | Cambio de composición de H, manejo clínico o oportunidad de diagnóstico de CC | Mayor cautela: mantener constante inicialmente y contrastar duración, grados y tratamiento; no usarla como sustituto automático de detección o terapia |

Ninguna de las tres está obligada a permanecer constante por principio, pero **tampoco hay evidencia disponible para elegir una como temporalmente variable de manera biológica**. La información de edad, persistencia, histología, seguimiento y tratamiento debe corresponder al estado fuente y al desenlace antes de transferir riesgos.

Entre los modelos solicitados, M3 es la primera prueba parsimoniosa posible, aunque libera también PrC mediante un factor común. Es una concesión experimental de alcance descriptivo, no una afirmación de que todas las tasas deban variar. Si después apareciera evidencia específica para una sola transición, un cambio dirigido podría ser más interpretable que imponer un factor a las tres; sería **otra variante a definir y autorizar**, no una modificación silenciosa de M3 ni una elección basada en cuál reduce más J.

## 5. Definición exacta de M1, M3 y M4

Periodos fijos: k=1 desde inicio de 2016 hasta inicio de 2019; k=2 desde inicio de 2019 hasta inicio de 2024. El segundo periodo contiene las anualidades 2019–2023. No se estima la fecha de cambio ni se crean nuevos bloques.

En las tres familias:

\[
(\beta_{f,2},\beta_{m,2})=a_2(\beta_{f,1},\beta_{m,1}).
\]

Se estiman CI solo en 2016: If0, L0, H0. Se conservan los otros condicionantes del experimento ponderado, incluido Im0=.05. No se incorporan CI de 2019 ni 2022.

| Familia | Vector y grados de libertad | Relación de progresiones entre periodos | Total |
|---|---|---|---:|
| M1 | 3 CI + 2 betas iniciales + a2 + 3 progresiones | P_L2=P_L1, P_H2=P_H1, P_rC2=P_rC1 | 9 |
| M3 | M1 + factor b2 de progresión | (P_L2,P_H2,P_rC2)=b2·(P_L1,P_H1,P_rC1) | 10 |
| M4 | 3 CI + 2 betas iniciales + a2 + 6 progresiones | P_L1,P_H1,P_rC1 y P_L2,P_H2,P_rC2 libres entre periodos | 12 |

Orden propuesto, conservando las nueve primeras coordenadas de referencia:

\[
\theta_1=(I_{f0},L_0,H_0,\beta_{f,1},\beta_{m,1},a_2,P_{L,1},P_{H,1},P_{rC,1}),
\]
\[
\theta_3=(\theta_1,b_2),\qquad
\theta_4=(\theta_1,P_{L,2},P_{H,2},P_{rC,2}).
\]

a2 y b2 son factores adimensionales distintos. En M3, el primer factor de progresión es uno por definición, no un parámetro adicional; no se estima un nivel común redundante con las tres tasas iniciales. En M4 no se añade además b2, pues eso generaría redundancia.

Dominio matemático común: CI no negativas en el simplex `If0+L0+H0≤1−Vf0−Cf0`; Sf0 y Sm0 cierran balances. Tasas y factores no negativos, sin techos arbitrarios. Las restricciones externas que se acordaran deben aplicarse coherentemente a ambos periodos y a las tres familias antes de ejecutar. No se fijarán betas después para fabricar una solución única.

M1 se recupera en M3 con b2=1 y en M4 con las dos ternas iguales. M3 se incluye en M4 con la segunda terna igual al producto por b2. Si una tasa inicial es cero, M3 no puede hacerla positiva después con un factor finito; M4 sí puede. Las razones entre periodos solo se informarán cuando el denominador sea positivo; se reportarán además valores y diferencias absolutas. Factores casi nulos o muy grandes y tasas iniciales casi cero deben examinarse por degeneración y compensación, sin excluirse mediante límites inventados después del ajuste.

## 6. Continuidad, flujos y efectos indirectos

Se conservan las ocho ecuaciones de [Tr4](../src/hpv/models/tr4/equations.py). La propuesta temporal afectaría únicamente al proveedor de coeficientes, sujeto a autorización futura. Vacunación `quinquenio_15_19`, eficacia, demografía `constant_population_differentiated` y LSODA permanecen intactos, incluidos los cierres demográficos de 2021 y 2023 del protocolo ponderado. No se añade pérdida de inmunidad, tratamiento o corrección de detección.

Los mismos valores instantáneos deben entrar en las derivadas y los acumuladores:

\[
q_f=\beta_f(t)\frac{I_m}{N_m}[S_f+(1-e_V)V_f],\quad
q_L=P_L(t)I_f,\quad q_H=P_H(t)L,\quad q_C=P_{rC}(t)H.
\]

\[
\widehat C_{j,y}=\mathrm{Pob}_F(y)\int_{t_y}^{t_y+1}q_j(t)\,dt.
\]

Los acumuladores reinician en cero cada año; los ocho estados permanecen continuos. El salto en 2019 puede producir saltos de flujos, **no de stocks**. Para M3, si el estado fuente y la tasa previa son positivos, el límite derecho/izquierdo de cada flujo de progresión en ese instante será b2; ello no exige que los totales anuales de los tres indicadores cambien en la misma proporción. LSODA debe detenerse y continuar en el nodo de cambio, usando el coeficiente izquierdo para cerrar 2018.

Una identidad útil, derivada por suma de las ecuaciones existentes, explica por qué progresión y transmisión no se separan simplemente por indicador. Con B_f=If+L+H:

\[
\frac{dB_f}{dt}=q_f-\gamma_f I_f-d_fB_f-P_{rC}H.
\]

PL y PH se cancelan como transferencias internas en esa suma, pero redistribuyen stocks y cambian después las salidas por recuperación o CC. PrC retira mujeres de B_f hacia Cf. Como la fuerza masculina depende de beta_m·B_f/N_f, las progresiones afectan indirectamente el reservorio masculino y la incidencia femenina posterior. Una mejor reproducción de LSIL/HSIL/CC puede venir acompañada de nuevas compensaciones de beta_m; no deben analizarse como tres canales de observación independientes.

El cambio de 2019 es anterior a la caída pandémica de 2020. Los coeficientes constantes en 2019–2023 pueden generar transitorios endógenos, pero **no incorporan un mecanismo explícito de interrupción y recuperación de servicios**. No se atribuirá automáticamente un b2 o una terna posterior a la pandemia.

## 7. Identificabilidad y compensaciones esperables

El primer periodo aporta 11 observaciones: tres por HPV/LSIL/HSIL y dos por CC. El segundo aporta 20: cinco por indicador. No son observaciones de los ocho estados o de tiempos individuales de transición. Tres años tempranos no justifican estimar y congelar CI/progresiones como si fueran conocidas antes de ajustar lo demás. Toda búsqueda futura sería conjunta sobre 2016–2023.

| Compensación | Mecanismo | Riesgo al añadir progresiones temporales |
|---|---|---|
| If0–PL1 | LSIL inicial depende del producto y de la entrada/regresión hacia If | Una PL1 elevada puede sostener eventos con If0 casi nulo |
| L0–PH1 y H0–PrC1 | HSIL/CC iniciales dependen de stocks no observados | Falta CC 2016; los flujos tempranos no fijan H0 por sí solos |
| Tasas del periodo 1–estado de 2019 | El segundo bloque hereda toda la historia | Los cambios posteriores pueden compensar una carga heredada distinta sin reiniciar estados |
| beta_f–beta_m–Im0 | Reservorio masculino no observado | La progresión altera B_f, ampliando compensaciones con transmisión |
| a2–b2 en M3 | Infecciones nuevas, progresión y stocks cambian desde el mismo nodo | Los efectos se distinguen por retardos, pero solo hay conteos anuales y estados latentes |
| PH2–PrC2 en M4 | q_H depende de PH2·L y q_C de PrC2·H | Se pueden obtener flujos parecidos mediante cargas y tiempos distintos |
| Todas las tasas–registro | Detección no está separada del evento biológico | Tasas efectivas pueden absorber actividad diagnóstica sin identificar su causa |

Estas son posibilidades mecanísticas y evidencia local previa, **no una demostración de equivalencias exactas o no identificabilidad estructural**. Tener 31 datos y 9, 10 o 12 parámetros no basta para declarar identificación; tampoco basta el rango numérico de un Jacobiano o la convergencia del optimizador.

Una fase autorizada debería registrar finales de todos los inicios, fronteras, discrepancias entre parámetros con trayectorias similares y escalas de diferencias finitas. Un Jacobiano focalizado podría ser útil para columnas CI/tasas/cambios y sus direcciones débiles; no se calcula en esta entrega. Si se necesita decidir si b2 difiere de uno tras reajustar todo lo demás, un perfil del objetivo sería más informativo que variar b2 con los otros parámetros congelados, pero sería otra tarea y no un intervalo de verosimilitud automático. No se exige MCMC ni sensibilidad amplia.

## 8. Criterios de plausibilidad antes de adoptar una solución

### 8.1 Admisibilidad y duración

No negatividad, balances, finitud, continuidad, precisión e integrales correctas son condiciones necesarias, no validación epidemiológica. En cada periodo y con egreso local d_f, se informarán:

\[
A_I=P_{L,k}+\gamma_f+d_f,\qquad
A_L=P_{H,k}+r_I+d_f,\qquad
A_H=P_{rC,k}+r_L+d_f.
\]

Con tasas mantenidas localmente, tiempo medio hasta primera salida =1/A_j; probabilidad de primera progresión antes de otra salida y dentro de un año:

\[
F_j(1)=\frac{P_{j,k}}{A_j}(1-e^{-A_j}).
\]

Se indicará el año/nodo de referencia. Cerca del cambio de periodo o con egreso variable, esa fórmula local no es la distribución exacta durante todo el año; la probabilidad general requiere integrar el riesgo de progresión y la supervivencia a todas las salidas. No se confundirá 1/PrC con tiempo total hasta CC. Multiplicar progresiones por b2 no multiplica linealmente esas probabilidades, pues cambian sus riesgos competidores relativos.

### 8.2 Revisión científica preespecificada

| Criterio | Evidencia que se exige o cuestión que debe quedar abierta |
|---|---|
| Estados compatibles | Precisar qué lesiones comprende L/H y si CC es invasivo; separar citología, histología y diagnóstico registrado |
| Horizonte clínico | Contrastar primera salida, persistencia y progresión con cohortes compatibles en genotipo, estado fuente, edad, seguimiento y tratamiento; sin trasladar directamente riesgos de CIN3+ a PL |
| CI | Mostrar If0,L0,H0 y sus referencias inciertas; no aceptar ausencia inicial de infección solo por una frontera numérica |
| Cambio temporal | Presentar tasas por periodo, factores y diferencias; un salto debe tener interpretación explícita y no justificarse solo por J |
| Transmisión asociada | Examinar betas, fuerzas de infección, B_f e Im; no aceptar un mejor ajuste de progresión a costa de un reservorio masculino sin apoyo externo |
| Vacunación | Mostrar Vf y susceptibles efectivos; conservar el calendario y reconocer que el Vf elevado actual no se ha verificado como cobertura real |
| Registro | Mantener los conteos y el supuesto HPV16 autorizado; contrastar primeras detecciones, personas y eventos biológicos, repetición y retrasos |
| Robustez numérica | Convergencia, optimalidad, comparación entre semillas, precisión estricta y cercanía a fronteras; sin equiparar ftol con identificación |

No hay todavía información compatible suficiente para imponer una tabla de techos clínicos universales o un máximo arbitrario de b2. Antes de ejecutar deben acordarse las restricciones externas que sí puedan sustentarse. Si no se consiguen, el contraste puede seguir siendo descriptivo, pero **no culminará automáticamente en parámetros biológicos aceptados**.

Se aplicarán los mismos criterios científicos a las familias, en todos sus periodos. Si bajar J exige tasas incompatibles con la interpretación acordada, cambios inexplicados o compensaciones extremas, se conservará el resultado como evidencia de discrepancia o candidato numérico provisional, sin aprobarlo epidemiológicamente. No se fijarán parámetros después ni se inventarán penalizaciones para seleccionar una solución que parezca conveniente.

## 9. Comparación estadística justa

Se mantiene el contrato del [protocolo de ponderación](tr4_temporal_weighted_calibration_protocol.md): 31 observaciones femeninas, CC 2016 excluido e incidencia masculina sintética excluida. **Los ocho años son ajuste descriptivo; no existe validación independiente en 2022–2023.**

Pesos científicos: w_y=1 en 2016–2019, .3 en 2020–2021 y 1.5 en 2022–2023. Son prioridades exploratorias, no probabilidades de detección o precisiones medidas. Las medias no ponderadas fijas, idénticas para las familias, serán s=(17180.125,27568.5,4144.875,22098/7) casos; n=(8,8,8,7) y W_j=Σ_(y∈O_j)w_y=(7.6,7.6,7.6,6.6).

\[
J_{bal}(\theta)=\sum_j\frac{1}{W_j}\sum_{y\in O_j}
w_y\left(\frac{\widehat C_{j,y}(\theta)-C^{SICAM}_{j,y}}{s_j}\right)^2,
\qquad
r_{j,y}=\sqrt{\frac{w_y}{W_j}}\frac{\widehat C_{j,y}-C^{SICAM}_{j,y}}{s_j}.
\]

J_raw sustituirá W_j por n_j y se guardará solo descriptivamente. También se evaluará el objetivo uniforme común, sin usarlo a posteriori para cambiar la regla de selección. No se añaden residuos de derivadas, nuevas ponderaciones de CC, penalizaciones de forma o información bibliográfica convertida en pseudoobservaciones sin autorización.

La referencia correcta es **M1-B temporal archivado** con J_bal≈0.135052506, no M1-A uniforme ni los antiguos ajustes de 23 observaciones. Se puede reutilizar el candidato y sus curvas sin recalibrarlo, comprobando entradas/precisión. Si se decide repetir M1 por equidad de búsqueda, será una ejecución nueva y predeclarada, sin sobrescribir la anterior.

Con el mismo dominio y operador, las familias están anidadas: el ínfimo matemático de J en M4 no supera al de M3, que no supera al de M1. Una reducción de la pérdida es por tanto esperable al añadir libertad y **no prueba un cambio biológico**. Una búsqueda finita puede no respetar ese orden; se revisaría suficiencia de búsqueda o implementación antes de extraer una conclusión científica.

Se registrarán, por indicador y por 2016–2019 / 2020–2021 / 2022–2023, RMSE, MAE, NRMSE, NMAE, errores anuales firmados/relativos, métricas ponderadas y contribuciones aditivas a J. Se evaluarán los mismos 27 pares interanuales, sus signos, cambios en casos y crecimientos en puntos porcentuales; las fronteras 2019→2020 y 2021→2022 se mostrarán aparte. No se ocultará el periodo de menor peso.

La valoración combinará pérdida, forma, plausibilidad e incertidumbre. No se establece un porcentaje mínimo de mejora arbitrario ni se elegirá M4 solo por menor J. Este objetivo no es una verosimilitud especificada: no se aplicarán automáticamente AIC, BIC, pruebas de razón de verosimilitud o intervalos derivados de los recuentos nominales de datos menos parámetros.

## 10. Diseño computacional futuro para revisión, sin autorización de ejecución

Se propone utilizar los mismos seis vectores base del contraste A/B, disponibles en su [configuración común](../results/tr4_temporal_weighted_calibration/run_20261109_76b69df2/common_configuration.json). Para M3 se añaden b2=1 y para M4 se duplica la terna de progresiones: cada semilla parte de una trayectoria idéntica a la de su base M1. La solución M1-B seleccionada se conserva además como referencia anidada fija, sin transformarla en una observación o prior. No se transfieren resultados nuevos entre familias a mitad de la comparación para favorecer una búsqueda.

Estos inicios anidados facilitan comprobar la implementación, pero no aseguran explorar todas las regiones de los nuevos factores. Si se quieren inicios alejados de la restricción anidada, su lista y distribución numérica deberán acordarse antes de optimizar, sin elegirlas después al ver qué modelo se beneficia.

TRF, pérdida lineal y LSODA podrán mantenerse. Todos los bloques usarían las 31 observaciones: CI; tasas/factores; conjunto completo. Con más parámetros, igualar sin más integraciones por inicio reduce oportunidades de estimar el Jacobiano y puede perjudicar M4. Propuesta explícita para aprobación futura: mantener seis inicios y máximos 10/15/80 evaluaciones por bloque y escalar el límite de integraciones aproximadamente con d+1, el coste de una diferencia finita de d parámetros:

| Familia | d | Integraciones por inicio propuestas | Máximo por búsqueda | Tiempo propuesto |
|---|---:|---:|---:|---:|
| M1, si se repite | 9 | 1000 | 6000 | 1200 s |
| M3 | 10 | 1100 | 6600 | 1320 s |
| M4, solo si se autoriza después | 12 | 1300 | 7800 | 1560 s |

Esto intenta igualar oportunidades aproximadas de iteración, no recursos idénticos ni garantía de convergencia. Se informarán ambas cantidades y cada motivo de terminación. Otra opción es un límite de recursos igual para todas las familias, reconociendo expresamente su desigual oportunidad por dimensión; **la convención se decide antes de ejecutar**. No se aumentará solo el presupuesto del modelo preferido tras observar su ajuste. Las cifras de esta tabla no son autorización vigente.

Las tolerancias iniciales propuestas son las del experimento previo: LSODA 1e-9/1e-12; comprobación estricta 1e-11/1e-14, discrepancia de casos/s_j≤1e-5 y de integral normalizada≤1e-8. Se propone una reserva separada de hasta 120 trayectorias/60 s por familia para precisión y, si se acuerda, diagnóstico local. Las trayectorias de diferencias finitas se contabilizarán; no se confundirá nfev con integraciones físicas completas de ocho años.

Pruebas necesarias si se autoriza implementar, sin ejecutarlas ahora:

1. Reproducción de M1 con b2=1 en M3 y ternas iguales en M4; reproducción de M3 en M4 con la terna posterior multiplicada por b2.
2. Mismo coeficiente de progresión en derivadas y flujos, en ambos lados del nodo exacto 2019; estados continuos y sin efectos de tasas posteriores sobre predicciones anteriores.
3. Una CI en 2016, continuidad en 2022, mismos calendarios/cierres, integrador y condicionantes; sin datos ni proyecciones de 2024.
4. Exactamente 31 residuos, mismos pesos, medias y máscara; CC 2016 ausente. Los 32 finales anuales por candidato coinciden con sus acumuladores reiniciados cada año.
5. No negatividad, balances, finitud, precisión independiente de integrales, protección contra sobrescritura y huellas de fuentes/resultados históricos.

Cada familia autorizada tendrá directorio nuevo con semillas, configuración, tasas de ambos periodos, CI, todos los finales, presupuestos, precisión y diagnósticos efectivamente realizados. Se mostrarían incidencias, cambios interanuales, acumulación 2×4 por indicador, ocho estados, betas y progresiones temporales. Las líneas SICAM intranuales serán solo totales anuales horizontales, sin inventar observaciones mensuales. Nada de ello se generó en esta entrega.

## 11. Decisiones científicas antes de la siguiente etapa

1. **Interpretación:** ¿se desea probar M3 como hipótesis descriptiva de tasas efectivas, reconociendo que no identifica detección ni cambio biológico? Esa es la recomendación entre las ampliaciones solicitadas.
2. **Alcance:** ¿limitar la próxima autorización a M1 de referencia/M3 y dejar M4 condicionado a revisión posterior? Recomiendo esa secuencia; este protocolo no autoriza ninguna de las dos ampliaciones.
3. **Restricciones externas:** ¿qué definición de L/H y de CC, información de persistencia, tratamiento y CI puede usarse para acordar plausibilidad de progresiones? Sin compatibilidad de desenlaces no se deben convertir riesgos publicados en cotas.
4. **Cambios específicos:** si existe evidencia de una transición concreta, decidir si se prefiere una variante dirigida a ella en lugar del factor común. No se elegirá la transición por el mejor ajuste de una búsqueda exploratoria no preespecificada.
5. **Equidad numérica:** confirmar referencia M1-B archivada o repetición nueva de M1, lista de inicios y presupuesto por dimensión antes de implementar y optimizar; acordar aparte cualquier diagnóstico local adicional.

**Dictamen final:** las progresiones temporales son una hipótesis experimental posible, pero su justificación actual es más fuerte como descripción de heterogeneidad/discrepancia que como variación biológica demostrada. M3 es el primer contraste parsimonioso recomendado; M4 permanece como alternativa posterior con mayores riesgos. No se ejecuta ninguna calibración o simulación y no se modifican Tr4, SICAM, vacunación, demografía, MATLAB, Tr6, Tr8 ni resultados históricos.
