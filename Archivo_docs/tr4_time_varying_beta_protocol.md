# Tr4 — Protocolo de transmisión variable por periodos

Fecha: 9 de noviembre de 2026. Estado: **M1 autorizado por la investigadora; M2 no autorizado**. La autorización cubre implementación, pruebas focalizadas, una búsqueda exploratoria acotada y evaluación temporal posterior al congelamiento. No se autoriza modificar las ecuaciones ni los datos.

Se ejecutará exclusivamente el modelo de nueve parámetros con factor compartido: `beta_f2=a2*beta_f1`, `beta_m2=a2*beta_m1`. La familia y el cambio en 2019 quedan preespecificados. Los resultados se documentarán en [tr4_time_varying_beta_results.md](tr4_time_varying_beta_results.md). Las alternativas M2 que se describen abajo conservan únicamente carácter conceptual.

## 1. Pregunta y contrato experimental

La pregunta es si un cambio de transmisión al inicio de 2019 mejora la explicación conjunta de SICAM 2016–2021 y la prolongación de una única trayectoria, sin recurrir a nuevas CI, parámetros anuales o reajustes en 2022. Una mejora de ajuste no identificaría por sí sola un cambio real en transmisión: las notificaciones pueden variar por detección, acceso, clasificación o registro.

| Elemento | Contrato propuesto |
|---|---|
| Estructura | Las ocho ecuaciones existentes de Tr4, sin cambios |
| CI | Un solo vector inicial al comienzo de 2016; candidatas If0,L0,H0 |
| Condicionantes | Los mismos del primer experimento, incluido Im0=0.05 incierto |
| Progresiones | PL,PH,PrC constantes en el tiempo y estimables conjuntamente con los otros candidatos; no fijadas en sus estimaciones anteriores |
| Transmisión, primer periodo | Constante desde inicio de 2016 hasta inicio de 2019 |
| Transmisión, segundo periodo | Constante desde inicio de 2019 hasta inicio de 2022 |
| Evaluación temporal | Extender los coeficientes del segundo periodo durante 2022–2023 |
| Trayectoria | Continua en 2019 y 2022, sin reinicialización de estados |
| Vacunación/demografía | `quinquenio_15_19`, `constant_population_differentiated`; mismas entradas y cierres del experimento de referencia |
| Integrador posterior | LSODA, con separación de intervalos en las discontinuidades de entradas |
| Método posterior | Mínimos cuadrados escalados por indicador con las mismas 23 observaciones de entrenamiento |
| Datos reservados | Ocho celdas de 2022–2023, fuera del objetivo y de las decisiones de selección |

La propuesta cambia únicamente la parametrización temporal de dos coeficientes ya presentes. No añade transiciones ni cambia la definición de los estados. Reiniciar el integrador numérico en una discontinuidad significa continuar con el estado final anterior; no significa reiniciar la epidemia.

La fecha de cambio 2019 fue propuesta por la investigadora y queda fijada antes del ajuste. No se buscará una fecha que minimice el error ni se agregarán puntos de cambio adicionales. El segundo periodo contiene 2019, anterior a la disrupción de 2020; no debe etiquetarse automáticamente como «transmisión durante COVID».

## 2. Datos disponibles e información del primer periodo

Se conserva la interpretación provisional de incidencia asociada a HPV16 y sus limitaciones documentales. Se mantienen todos los conteos, sus denominadores y sus etiquetas operativas; no se completa CC 2016 ni se añaden varones sintéticos como observaciones. Esta propuesta no resuelve la correspondencia entre registro y transición biológica ni modifica el supuesto HPV16 autorizado.

| Periodo | HPV femenino | LSIL | HSIL | CC | Total de celdas |
|---|---:|---:|---:|---:|---:|
| 2016–2018, entrenamiento | 3 | 3 | 3 | 2 | 11 |
| 2019–2021, entrenamiento | 3 | 3 | 3 | 3 | 12 |
| 2022–2023, evaluación | 2 | 2 | 2 | 2 | 8 |

El conteo se comprobó leyendo [observations_training.csv](../results/tr4_joint_calibration/run_20261109_1c0e0fe1/observations_training.csv). Las 23 celdas no constituyen necesariamente 23 mediciones estadísticamente independientes.

### 2.1 Qué se puede afirmar sobre 2016–2018

Hay señales potencialmente útiles: HPV femenino informa adquisición, LSIL/HSIL informan flujos de progresión y las dos observaciones CC aportan información sobre la carga inicial H y su evolución. Sin embargo, las incidencias observan productos integrados de tasas y stocks, no los estados completos ni las duraciones individuales.

Los tres años no aportan una serie masculina independiente, no observan directamente If0/L0/H0 y carecen de CC 2016. Aun condicionando las demás entradas, las cantidades que influyen en ese primer bloque incluyen tres CI, dos betas y tres progresiones. Que haya 11 celdas frente a ocho candidatos relevantes no demuestra identificabilidad ni evita compensaciones. Por causalidad, los coeficientes de transmisión del segundo periodo no pueden identificarse utilizando exclusivamente los datos anteriores a 2019.

**Dictamen previo:** no hay fundamento para afirmar que 2016–2018, por sí solo, estime de manera única y plausible CI y transmisión. Tampoco se ha demostrado una imposibilidad estructural. Se recomienda usar conjuntamente los seis años para estimar los parámetros iniciales y las progresiones globales, sin convertir un ajuste separado del primer periodo en una condición científica exacta para el segundo.

## 3. Familias de parametrización y número de candidatos

Se utiliza `t=0` al comienzo de 2016. El primer intervalo es `0≤t<3`; el segundo y su continuación son `3≤t≤8`. El valor derecho rige después del cambio, pero al cerrar numéricamente el intervalo anterior se evalúa su límite izquierdo.

### 3.1 M0: referencia constante, ocho parámetros

`theta0=(If0,L0,H0,beta_f,beta_m,PL,PH,PrC)`.

Ambas betas son constantes durante 2016–2023. La referencia archivada es [run_20261109_1c0e0fe1](../results/tr4_joint_calibration/run_20261109_1c0e0fe1/configuration.json), seleccionada exclusivamente por entrenamiento. Su resultado es una estimación exploratoria condicionada, no un óptimo global ni una verdad epidemiológica.

### 3.2 M1: un factor temporal compartido, nueve parámetros — opción primaria recomendada

\[
\begin{aligned}
\beta_f(t)&=\beta_{f,1}a(t),\qquad
\beta_m(t)=\beta_{m,1}a(t),\\
a(t)&=\begin{cases}1,&0\le t<3,\\a_2,&3\le t\le8.\end{cases}
\end{aligned}
\]

`theta1=(If0,L0,H0,beta_f1,beta_m1,a2,PL,PH,PrC)`.

Se estiman dos niveles direccionales iniciales y un cambio relativo común. El factor del primer periodo se fija en uno como definición de la escala, no se estima junto con otras dos betas redundantes. El cociente direccional de betas permanece constante entre periodos cuando ambas son positivas; no se impone igualdad numérica entre beta_f y beta_m.

La motivación es una hipótesis parsimoniosa de cambio compartido de exposición/contactos, manteniendo la asimetría direccional relativa. Es una restricción científica sobre la forma temporal, **no un hecho comprobado por SICAM**. No representa de manera automática cambios diferentes por sexo, edad o composición de parejas. Tampoco elimina la compensación entre los dos niveles iniciales ni la dependencia de Im0.

`a2` no es un factor de notificación ni se multiplica directamente por los conteos observados. Al cambiar ambas fuerzas y el reservorio masculino, el efecto sobre incidencia femenina puede ser no lineal y tener memoria. No debe interpretarse como un porcentaje idéntico de cambio en los casos. Si una beta base llega a cero, los cocientes de cambio pueden no estar definidos; se mostrarán los productos beta_base·a2 y se declarará la degeneración, sin dividir por cero.

### 3.3 M2: betas independientes por periodo, diez parámetros

\[
\beta_f(t)=\begin{cases}\beta_{f,1},&0\le t<3,\\\beta_{f,2},&3\le t\le8,\end{cases}
\qquad
\beta_m(t)=\begin{cases}\beta_{m,1},&0\le t<3,\\\beta_{m,2},&3\le t\le8.\end{cases}
\]

`theta2=(If0,L0,H0,beta_f1,beta_m1,beta_f2,beta_m2,PL,PH,PrC)`.

Es la parametrización más flexible solicitada. Añade dos parámetros a M0 y uno a M1. Puede representar cambios direccionales relativos diferentes, pero requiere separar dos betas adicionales a partir de datos femeninos de solo tres años del segundo bloque. Las lesiones y el CC de esos años dependen también de la historia anterior; no son mediciones instantáneas independientes de las nuevas betas.

No se recomienda comenzar por M2 únicamente porque permite bajar más el error. Sería una ampliación razonable para explorar una pregunta direccional específica o si la evaluación de entrenamiento de M1 muestra que su restricción compartida limita el ajuste de una forma científicamente interpretable. Si se considera M2, las evidencias y las limitaciones de su comparación deben fijarse antes de consultar sus ocho resultados de evaluación temporal.

### 3.4 Comparación de dimensiones y anidamiento

| Familia | CI libres | Parámetros de transmisión | Progresiones globales | Total |
|---|---:|---:|---:|---:|
| M0 | 3 | 2 | 3 | 8 |
| M1 | 3 | 3 | 3 | 9 |
| M2 | 3 | 4 | 3 | 10 |

M0 está contenido en M1 mediante `a2=1` y en M2 mediante igualdad de las betas de ambos periodos. M1 es una subfamilia de M2. Por ello, una función objetivo menor al aumentar la flexibilidad es esperable desde el punto de vista del espacio de parámetros y no demuestra cambio real de transmisión. En una búsqueda finita, un valor mayor que la referencia anidada también puede indicar limitación de optimización, no inferioridad de la familia.

La dimensión nominal no mide información útil ni precisión. No se calcularán intervalos mediante «número de observaciones menos número de parámetros» suponiendo independencia y una varianza conocida que no tenemos.

Una alternativa de nueve parámetros que cambiara únicamente beta_f y mantuviera beta_m temporalmente constante no es equivalente a M1. Introduciría una hipótesis asimétrica adicional; no se adoptará silenciosamente para fijar el problema masculino ni se fijará beta_m en un valor arbitrario.

## 4. Una sola trayectoria y un único contrato de observación

Las incidencias siguen siendo integrales de los flujos originales:

\[
q_f(t)=\beta_f(t)\frac{I_m(t)}{N_m(t)}[S_f(t)+(1-e_V)V_f(t)],\quad
q_L(t)=P_LI_f(t),\quad q_H(t)=P_HL(t),\quad q_C(t)=P_{rC}H(t).
\]

\[
\widehat Y_{y,j}=\mathrm{Pob\_F}(y)\int_{y-2016}^{y-2015}q_j(t)dt.
\]

En cada candidato se construye el estado de 2016 una sola vez y se integra de forma continua hasta inicio de 2022 durante entrenamiento. En `t=3` se conserva exactamente el estado final de 2018 y se cambia únicamente el proveedor de betas. Las nuevas betas se aplican tanto a las ocho derivadas como a los acumuladores: no basta cambiar el flujo de casos sin modificar la fuerza de infección dentro de las ecuaciones existentes.

No se interpolan linealmente las betas entre valores de 2018 y 2019: la hipótesis es un escalón explícito. Los stocks continúan; las derivadas y el flujo HPV pueden saltar. Los acumuladores anuales pueden comenzar en cero cada año, sin alterar los ocho estados.

En `t=6`, tras congelar el candidato de entrenamiento, se continúa con el mismo estado. Las betas del segundo periodo se mantienen durante 2022 y 2023; no hay un tercer bloque estimado. Se mantienen los cierres de demografía en 2021 y 2023 y la vacunación anual del [protocolo anterior](tr4_joint_calibration_protocol.md). La información exógena posterior solo se usa conforme al mismo contrato retrospectivo ya definido, sin modificar sus valores para el nuevo ajuste.

## 5. Condiciones iniciales, restricciones y condicionantes

Se mantienen provisionalmente `Vf0=0.027775595742206824`, `Cf0=0.000318` e `Im0=0.05`, reconociendo su incertidumbre. También se mantienen las recuperaciones, regresiones, eficacia y entradas demográficas/vacunales de la referencia. No se amplía el conjunto libre para compensar simultáneamente un cambio de estos condicionantes.

Se exige:

`If0,L0,H0≥0`, `If0+L0+H0≤1−Vf0−Cf0`;
`Sf0=1−Vf0−Cf0−If0−L0−H0`, `Sm0=1−Im0`.

Todas las betas, progresiones y, en M1, `a2`, son no negativas y finitas. No se imponen cotas clínicas arbitrarias a las tasas ni al factor de cambio. Una tasa mayor que uno no es una probabilidad; su plausibilidad se examina mediante fuerzas, duraciones y riesgos competitivos. Si aparecen extremos o fronteras, se documentan y no se aceptan únicamente por reducir J.

Las referencias bibliográficas de CI siguen siendo semillas o contrastes inciertos, no observaciones exactas. No se fijan If0/L0/H0 en las estimaciones del primer experimento, ni se introducen CI nuevas en 2019 o 2022. La constancia de PL/PH/PrC significa que sus valores se estiman globalmente y se usan durante los ocho años; no obliga a conservar PL≈1.20, PH≈0.0444 o PrC≈0.803.

El factor `a2=1` de M0 sirve para comprobar el anidamiento y como una semilla del modelo temporal. Su uso no constituye un prior que favorezca ausencia de cambio. Valores de semilla diferentes de uno, si se emplean después, serán elecciones numéricas registradas, no límites clínicos del cambio admisible.

## 6. Procedimiento estadístico y comparación justa

Se conserva exactamente el objetivo del primer experimento:

\[
r_{y,j}=\frac{\widehat Y_{y,j}-Y_{y,j}}{s_j\sqrt{n_j}},\qquad
J_{train}=\sum_{(y,j)\in O_{2016:2021}}r_{y,j}^2.
\]

| Indicador | n_j | s_j: media de entrenamiento, casos |
|---|---:|---:|
| HPV femenino | 6 | 17903.833333333332 |
| LSIL | 6 | 25783.833333333332 |
| HSIL | 6 | 3803.1666666666665 |
| CC | 5 | 2797.2 |

Las escalas proceden del [archivo congelado](../results/tr4_joint_calibration/run_20261109_1c0e0fe1/training_scales.csv). No se recalculan por bloque ni con validación. Cada serie mantiene la misma importancia total que antes. La descomposición `J_train=J_2016–2018+J_2019–2021` utiliza esos mismos residuos; no repondera cada periodo para darles una importancia nueva.

La calibración posterior será conjunta: ambos periodos contribuyen al mismo objetivo, con una trayectoria por candidato. Pueden utilizarse subbloques numéricos para inicializar —CI, progresiones, niveles de transmisión y cambio temporal—, pero la comprobación final reestimará conjuntamente los candidatos elegidos. No se ajustará 2016–2018 y se fijarán sus CI/betas como si fueran exactas antes de estimar 2019–2021.

Se propone continuar con `least_squares`, pérdida lineal, parametrización factible del simplex, tasas no negativas escaladas y varios inicios predeclarados. No se añaden por ahora pérdidas robustas, residuos bibliográficos, penalizaciones de suavidad o modelos de detección: cambiarían el problema además de su parametrización temporal. Una penalización sobre `a2−1` o sobre diferencias de betas sería una restricción adicional y necesitaría motivación explícita.

### 6.1 Referencia numérica disponible

El M0 archivado tiene `J_train=0.17912876684014223`, con cuatro de seis finales convergidos y 1796 simulaciones. Sus NRMSE de entrenamiento son:

| HPV femenino | LSIL | HSIL | CC |
|---:|---:|---:|---:|
| 0.28114555 | 0.23804781 | 0.17329165 | 0.11571168 |

Fuentes: [selección](../results/tr4_joint_calibration/run_20261109_1c0e0fe1/selected_solution.json), [métricas](../results/tr4_joint_calibration/run_20261109_1c0e0fe1/metrics_training.json) y [presupuesto](../results/tr4_joint_calibration/run_20261109_1c0e0fe1/computational_budget.json). Estos valores describen una búsqueda finita y no un mínimo global certificado.

Los parámetros de ese candidato pueden usarse como una inicialización anidada porque fueron estimados y seleccionados con 2016–2021. Se incluirán además inicios independientes de ese entorno y de datos reservados. No se importarán estimaciones antiguas ajustadas con 2016–2023 como semillas o restricciones del nuevo experimento.

La comparación debe presentar J y su contribución por periodo/indicador, RMSE, MAE, NRMSE y NMAE con la misma escala de entrenamiento, errores por año, tendencias y calidad numérica. Una reducción solo en un periodo o una mejora compensada por empeoramiento de CC debe quedar visible.

No se recomendará M2 únicamente por tener el menor J. El objetivo escalado no es una verosimilitud con errores conocidos; no corresponde aplicar automáticamente pruebas de razón de verosimilitudes, umbrales chi-cuadrado o AIC/BIC como si lo fuera. Tampoco se inventará un porcentaje universal mínimo de mejora para declarar cambio biológico.

## 7. Identificabilidad: riesgos y análisis focalizado propuesto

### 7.1 Evidencia archivada y alcance

En M0, el coseno entre columnas locales de beta_f y beta_m fue aproximadamente **0.9998383**. El Jacobiano escalado tuvo rango numérico ocho y condición aproximada 788, con If0 en una frontera. Es evidencia de compensación local bajo los condicionantes de ese experimento; no demuestra identificación global ni no identificabilidad estructural exacta. [Diagnóstico guardado](../results/tr4_joint_calibration/run_20261109_1c0e0fe1/identifiability.json).

La fuerza femenina depende del producto beta_f por un reservorio masculino no observado. En el régimen aproximado de baja prevalencia y equilibrio masculino rápido, esa dependencia puede acercarse a un producto beta_f·beta_m dividido por aclaramiento masculino. Fuera de ese régimen intervienen saturación, memoria e historia de estados. No se usa esa aproximación como una equivalencia exacta de Tr4 ni como motivo para fijar una beta.

### 7.2 Riesgos al introducir periodos

- En M2 puede repetirse la compensación entre las betas dentro de cada bloque y aparecer otra entre sus cambios relativos.
- Las CI y la transmisión de 2016–2018 influyen en el estado de 2019, que es un resultado del modelo y puede compensarse parcialmente con las nuevas betas; no es un vector adicional libre.
- If0–PL, L0–PH y H0–PrC siguen relacionados. Permitir cambios en transmisión no garantiza que If0 abandone su frontera ni que PrC alcance una duración defendible.
- Tres observaciones anuales HPV en el segundo bloque contienen información limitada sobre su forma intranual y sobre una respuesta masculina latente. Las lesiones y CC tienen retardos determinados por toda la cadena, no solo por beta del mismo año.
- La vacunación ya varía por año como entrada fija. Cualquier efecto temporal atribuido a betas debe interpretarse junto a esa dinámica y a los condicionantes, sin reestimar coberturas para mejorar el resultado.

### 7.3 Qué análisis aportaría información concreta

Después de un ajuste autorizado, registrar todos los finales, fronteras y combinaciones de parámetros que producen predicciones similares. Un Jacobiano focalizado de los residuos de entrenamiento permitiría examinar columnas correspondientes a CI, ambas betas y cambios de periodo, con escalas y pasos explícitos. Las columnas de betas del segundo periodo deben ser nulas respecto a predicciones anteriores a 2019 por causalidad; sería también una prueba de implementación.

Si la interpretación depende de saber si `a2` se separa de uno, conviene un **perfil del objetivo**: fijar `a2` y reestimar los demás candidatos con entrenamiento. Sería un diagnóstico descriptivo de compensación, no un intervalo de confianza de verosimilitud automático. Para M2, perfilar cambios direccionales conjuntamente con sus niveles base sería más pertinente que barridos con los demás parámetros congelados.

M1 reduce dimensión y evita que el cambio direccional relativo varíe libremente entre bloques, pero no asegura precisión del propio factor. Un factor que cambie mucho cuando se reajustan CI o niveles de transmisión no puede presentarse como un cambio temporal bien determinado. Si M2 admite betas muy distintas con predicciones equivalentes, se informará esa limitación, sin fijarlas posteriormente por conveniencia.

No se exige un análisis amplio de sensibilidad ni MCMC. La evidencia numérica citada en este protocolo corresponde a M0. Para M1 se autoriza un Jacobiano focalizado y una comprobación local de dependencia de Im0 con parámetros congelados; no se autoriza por ello un perfil con nuevas optimizaciones.

## 8. Plausibilidad y relación con detección

La plausibilidad debe evaluarse antes de interpretar un cambio como transmisión real:

| Cantidad | Evaluación propuesta |
|---|---|
| Betas de cada periodo | Valores, cambios absolutos y relativos; razones solo cuando el denominador sea positivo |
| Fuerzas de infección | lambda_f y lambda_m, considerando los stocks que las multiplican; una beta no es una probabilidad |
| Reservorio masculino | Trayectoria Im, valores máximos y dependencia del Im0 condicionado |
| CI y cargas de lesiones | Contraste compatible con referencias bibliográficas inciertas, no exigencia de coincidencia exacta |
| Progresiones | Duraciones de primera salida y probabilidades con riesgos competitivos; no confundirlas con tiempo total hasta CC |
| Cambio en 2019 | Hipótesis de escalón, magnitud y justificación; no atribución automática a pandemia |
| Eventos registrados | Coherencia entre adquisiciones/progresiones, diagnósticos detectados y ámbito SICAM |

M0 alcanzó un error menor mediante If0 casi nulo, compensación de transmisión y progresión H→CC rápida. Un M1 o M2 de menor error que conserve o agrave estos rasgos no sería un éxito epidemiológico solo por su J. También debe mostrarse si el cambio de beta corrige forma de curvas o solamente sustituye una compensación por otra.

La caída de 2020 y la recuperación posterior pueden involucrar detección y acceso. El segundo bloque agrupa 2019–2021, por lo que una beta constante en ese intervalo no reproduce de manera específica una caída transitoria de un solo año. No puede afirmarse de antemano que el nuevo diseño eliminará esa discrepancia. Mantener luego ese bloque en 2022–2023 evalúa su extensión, no modela por sí mismo la recuperación de servicios.

Se mantiene el operador de observación actual. No se introducen factores de detección arbitrarios, ni se autoriza por este protocolo reclasificar conteos o genotipos. Una auditoría de definiciones, categorías, cobertura y actividad de tamizaje podría aportar una explicación alternativa a betas variables; cualquier cambio de esa naturaleza tendría que proponerse por separado.

## 9. Selección y evaluación temporal sin reajuste

La familia primaria y sus reglas deben decidirse antes de ejecutar el experimento. M1 es el experimento primario autorizado; M2 queda fuera del alcance de esta ejecución. No se elegirán familia, número de bloques o punto de cambio porque su predicción 2022–2023 se acerque más a SICAM.

Dentro de la familia autorizada, se conservará la regla del experimento anterior: admisibilidad y precisión numérica, menor J entre candidatos conjuntos convergidos y, si ninguno converge, menor J admisible marcado como provisional. Se distinguirá mejor convergido y menor objetivo no convergido. La evaluación científica podrá clasificar el resultado como problemático, sin fabricar límites clínicos después para justificarlo.

Antes de evaluar 2022–2023 se congelarán modelo elegido, parámetros, CI, entradas, cierres, semillas, regla de selección y diagnóstico científico. Se continuará exactamente el estado final de entrenamiento con beta_f2/beta_m2, o sus productos del factor compartido, durante ambos años. No se recalcularán escalas ni se reinicializarán compartimentos.

2022–2023 ya se inspeccionaron y motivaron esta propuesta. Por tanto, su separación computacional se conservará, pero el nuevo resultado será una **evaluación temporal retrospectiva tras desarrollo adaptativo**, no una validación ciega intacta de toda la investigación. No puede recuperarse esa independencia simplemente ocultando sus errores durante el nuevo ajuste. Para una afirmación predictiva independiente haría falta otro periodo o fuente no utilizada en el desarrollo.

Los ocho errores se reportarán sin ajustes posteriores. Se evaluarán magnitud, dirección de cambios y límites de dos años. Si la recuperación sigue ausente, la conclusión será específica de esa parametrización y sus condicionantes, no una prueba general de incapacidad de Tr4.

## 10. Implementación autorizada, comprobaciones y presupuesto

Esta sección fija el contrato antes de la búsqueda M1. Se implementará un proveedor nuevo de betas por periodos que entregue los mismos coeficientes a las derivadas y a los flujos. No se editarán las ecuaciones compartidas ni los datos o calendarios de vacunación/demografía. Se usará un directorio nuevo, separado de M0 y de las visualizaciones existentes.

Pruebas focalizadas necesarias:

1. Igualdad con M0 cuando `a2=1` o cuando las dos parejas de betas coinciden, con idénticas entradas y precisión.
2. Cambio en el nodo exacto 2019, sin interpolación y respetando límites izquierdos al cerrar 2018; continuidad del estado.
3. Una única CI en 2016 y continuidad exacta del estado al comenzar 2019 y 2022.
4. Las betas posteriores al cambio no afectan predicciones anteriores a él; no se utiliza un tercer bloque para 2022–2023.
5. Invariancia de preparación/objetivo de entrenamiento al alterar los ocho conteos reservados, y ausencia de proyecciones 2024 durante 2023.
6. Las mismas 23 celdas, escalas, pesos y entradas externas que M0; CC 2016 excluido.
7. No negatividad, balances, finitud, acumulación anual por flujos y precisión de integrales.
8. Congelamiento verificable antes de evaluación y rechazo de sobrescritura de una ejecución anterior.

Para M1 se adopta el mismo techo operativo de seis inicios, 3000 integraciones y 600 segundos para la búsqueda, más hasta 120 integraciones/60 segundos compartidos para comprobaciones estrictas y diagnósticos focalizados. Al tener otra dimensión, habrá que fijar de nuevo la distribución de evaluaciones por subbloque y las escalas antes de optimizar; no se copiará ciegamente un vector de escalas de ocho coordenadas a nueve.

El presupuesto es una propuesta computacional, no una justificación científica. M2, si se autoriza, tendrá un presupuesto declarado y una comparación explícita de oportunidades de búsqueda, convergencia y semillas. Un resultado peor de una búsqueda agotada o una mejora mínima entre búsquedas de precisión distinta no certifica una diferencia entre modelos. La referencia M0 archivada puede compararse directamente; repetirla solo tendría sentido para una comprobación justificada de implementación o equidad de búsqueda, sin sobrescribirla.

Se guardarán configuraciones, semillas físicas, estimaciones por periodo, factores o razones derivados, todos los finales, métricas globales y por bloque, perfiles/diagnósticos realmente realizados, predicciones, estados continuos, control de presupuesto, huellas y figuras. Los resultados reservados quedarán separados de los de entrenamiento. No se prometerán intervalos o pruebas no calculadas.

## 11. Decisión autorizada y concreción numérica previa a la búsqueda

La investigadora autorizó M1 y la comparación con el M0 archivado, manteniendo objetivo, condicionantes y calendario. M2 no se implementará ni ejecutará. Se conservarán las preguntas científicas de plausibilidad e identificabilidad sin resolverlas fijando betas a posteriori.

- Nueve coordenadas físicas en orden: `(If0,L0,H0,beta_f1,beta_m1,a2,PL,PH,PrC)`.
- Dominio: CI en simplex no negativo con remanente `1-Vf0-Cf0`; seis coordenadas restantes no negativas, sin techo clínico arbitrario. `a2=0` está permitido matemáticamente y se informaría como frontera.
- Codificación: fracciones sucesivas para las tres CI, `log1p(theta/escala)` para tasas/factor. Escalas de codificación `[.1,1,1,.1,.1,.05]`; escalas de coordenadas `[.01,.005,.001,1,1,1,1,1,1]`. Son escalas numéricas, no distribuciones previas ni cotas epidemiológicas.
- Seis inicios: primero la solución M0 seleccionada solo con entrenamiento embebida con a2=1; después los cinco inicios independientes numéricos de M0, con a2 generado loguniforme entre .3 y 3, RNG `20261110`. Los otros cinco usan RNG M0 `20261109` y sus rangos numéricos originales. Ningún rango de semillas es una restricción del optimizador. Se guardarán los seis vectores físicos antes de optimizar.
- En cada inicio: A, tres CI, hasta 10 nfev; B, seis tasas/factor, hasta 15 nfev; C, nueve parámetros conjuntos, hasta 35 nfev. Todos los bloques minimizan las mismas 23 celdas de 2016–2021; ningún bloque es una calibración separada del primer trienio. Se permite un máximo de 500 integraciones por inicio y 3000/600 segundos globales. Las diferencias finitas cuentan en ese presupuesto.
- TRF, pérdida lineal, ftol=xtol=1e-7, gtol=1e-6; diferencias de coordenadas 2e-5·max(|z|,escala). Búsqueda LSODA rtol=1e-9, atol=1e-12; reevaluación estricta 1e-11/1e-14, salida densa de 101 puntos por año y cuadratura independiente.
- Precisión exigida: máximo cambio absoluto de casos/media de entrenamiento ≤1e-5 y discrepancia de cuadratura normalizada ≤1e-8. Hasta 120 integraciones/60 segundos compartidos para reevaluación estricta y diagnósticos focalizados; las pruebas de candidatos fijos y la evaluación de dos años no son optimizaciones y se registran aparte.
- Jacobiano focalizado de residuos físicos: paso 1e-3·max(|theta|,escala física), escalas `[.01,.005,.001,.1,1,1,.1,.1,.05]`; no genera intervalos ni identificación estructural. Dependencia de Im0: .045 y .055 con parámetros congelados, como perturbaciones numéricas y sin presentarlas como intervalo bibliográfico. No se ejecutarán perfiles con reajuste, MCMC ni sensibilidad amplia.
- Selección: admisibilidad y precisión, convergencia conjunta y menor J de entrenamiento; si nadie converge, menor J admisible marcado provisional. Los problemas clínicos se documentan sin inventar filtros después. Se registra también el mejor no convergido. Si el presupuesto limita el resultado, se informa sin ampliarlo a partir de validación.
- Se congelan solución, diagnóstico científico, entradas, fuentes y protocolo mediante SHA-256 antes de evaluar 2022–2023. Las ocho observaciones reservadas no alteran escalas, elección de candidato o restricciones. Se reportará la evaluación como retrospectiva tras desarrollo adaptativo.
- Los acumuladores anuales se reinician en cero, pero los ocho estados continúan. Se guardarán directamente los cuatro acumuladores densos, con comprobación de sus 32 finales frente a las incidencias anuales. Las figuras mostrarán 2019 y 2022; no se inventará una trayectoria mensual SICAM.

La ejecución y sus resultados tendrán un directorio nuevo. Se conserva una copia de este contrato antes de calibrar y una copia del protocolo previo a la autorización. Las ecuaciones, fuentes de datos, calendarios, módulos M0 y resultados históricos se verificarán con huellas de preservación. Ningún cambio de familia, operador de observación o restricción científica queda autorizado por obtener un error menor.
