# Tr4 — Protocolo de calibración conjunta y validación temporal

Fecha: 9 de noviembre de 2026. Protocolo del primer experimento exploratorio autorizado: ocho parámetros candidatos, beta_m estimada e Im0=0.05 condicionada. Entrenamiento 2016–2021 y validación temporal 2022–2023 sin reajuste.

Este protocolo incorpora la autorización de estimar también beta_m y mantiene las condiciones iniciales (CI) bibliográficas como referencias inciertas. Se apoya en el [diagnóstico actualizado](tr4_expert_calibration_strategy.md). Se fija antes de evaluar el candidato con los ocho objetivos reservados. Los resultados reales, pruebas y limitaciones se documentarán en el [informe de resultados](tr4_joint_calibration_results.md); MCMC permanece fuera del alcance.

## 1. Pregunta científica, alcance y decisiones ya autorizadas

La pregunta es si condiciones iniciales y tasas constantes estimadas con SICAM 2016–2021 producen trayectorias razonables en 2022–2023 al continuar la misma simulación sin reajustar parámetros. No se exige reproducción exacta ni un porcentaje universal de error aceptable.

| Componente | Contrato |
|---|---|
| Modelo | Tr4, ocho compartimentos: `Sf,Vf,If,L,H,Cf,Sm,Im` |
| Ecuaciones | Reutilizar [equations.py](../src/hpv/models/tr4/equations.py); no modificarlas |
| Demografía | `constant_population_differentiated`, seleccionada explícitamente |
| Vacunación | Histórica, `quinquenio_15_19`, como entrada exógena documentada |
| Integración | LSODA, con reinicios en discontinuidades anuales |
| Hipótesis experimental de tasas | beta_f, beta_m y PL/PH/PrC constantes durante 2016–2023, según el tratamiento libre/condicionado declarado |
| Método inicial | `scipy.optimize.least_squares`, múltiples inicios reproducibles y presupuesto acotado |
| Entrenamiento | Inicio de 2016 a inicio de 2022, `t∈[0,6]`, 23 celdas |
| Validación | Continuación desde inicio de 2022 hasta inicio de 2024, `t∈[6,8]`, ocho celdas |
| Exclusiones | CC 2016 reconstruido, HPV masculino derivado, betas `tr4_calculated`, progresiones por cocientes SICAM y soluciones históricas como información independiente |

La constancia de tasas es una hipótesis de este primer experimento; no afirma estabilidad real de transmisión, historia natural o detección durante la pandemia. No se introducirán parámetros anuales para reproducir fluctuaciones. La opción `poblacion_total` permanece disponible en el proyecto; no es la configuración principal de este experimento.

## 2. Datos, partición y estado de observación

Se mantienen los conteos originales y la interpretación provisional de casos nuevos asociados a HPV16. Su definición operativa, tipificación documental, edades e instituciones cubiertas siguen teniendo las limitaciones del diagnóstico. No se aplican nuevas fracciones atribuibles a HPV16 ni se generan datos faltantes.

| Año de entrenamiento | HPV femenino | LSIL | HSIL | CC |
|---|---:|---:|---:|---:|
| 2016 | 27319 | 10798 | 4317 | Ausente; excluido |
| 2017 | 22360 | 35321 | 4052 | 2544 |
| 2018 | 18316 | 32592 | 3865 | 3043 |
| 2019 | 22393 | 34019 | 4609 | 3203 |
| 2020 | 6686 | 15929 | 2231 | 2246 |
| 2021 | 10349 | 26044 | 3745 | 2950 |

La máscara de entrenamiento contiene `6+6+6+5=23` observaciones. La máscara de validación contiene dos años por cuatro indicadores: ocho observaciones. CC 2016 debe representarse como ausente y enmascararse, no reemplazarse por cero, interpolarse o incluirse como caso reconstruido.

Las fuentes siguen siendo las constantes de [transmission.py](../src/hpv/parameters/transmission.py) y [progression.py](../src/hpv/parameters/progression.py), accesibles desde las entradas Python centralizadas. El código nuevo separará objetos de entrenamiento y validación antes de calcular escalas, generar candidatos o evaluar una función objetivo. El entrenador recibirá únicamente las 23 celdas y las entradas exógenas autorizadas.

Los datos de 2022–2023 ya fueron vistos en el diagnóstico anterior. Por ello, esta será una validación temporal retrospectiva, no un ensayo ciego ni un pronóstico prospectivo realizado en 2021. Desde la fijación de este protocolo, sus errores no participarán en decisiones de estimación, selección, pesos, semillas o configuración.

## 3. Contrato de observación y continuidad de la trayectoria

Los cuatro flujos femeninos se evaluarán con los mismos parámetros y estados que las ocho ecuaciones:

\[
q_f=\beta_f\frac{I_m}{N_m}[S_f+(1-e_V)V_f],\quad
q_L=P_LI_f,\quad q_H=P_HL,\quad q_C=P_{rC}H.
\]

Para el año `y`, `a=y−2016`:

\[
\widehat Y_{y,j}=\mathrm{Pob\_F}(y)\int_a^{a+1}q_j(t)dt.
\]

Los acumuladores auxiliares no son compartimentos epidemiológicos. Las curvas de stocks no se compararán directamente con conteos incidentes ni con diferencias netas anuales. El flujo de infección incluye el término residual de vacunadas. El flujo LSIL cuenta `PL·If`, no la regresión desde HSIL.

La identidad entre transición y caso registrado es el supuesto operativo provisional autorizado por la interpretación de incidencia; no demuestra detección completa. La menor notificación de 2020 se examinará como discrepancia posible de observación y atención, sin imponer una alteración biológica artificial ni excluir el año.

La optimización integrará solo `t=0..6`. Después de congelar el candidato se conservará su estado completo en `t=6`, incluidos sus totales normalizados. La validación continuará ese estado hasta `t=8`, sin reinicialización mediante prevalencias o casos de 2022 y sin recalcular las CI o las tasas estimadas. Los acumuladores pueden reiniciarse por año para obtener eventos anuales; los ocho estados epidemiológicos mantienen su continuidad.

## 4. Parámetros libres, condicionados y balances

### 4.1 Núcleo candidato

`theta=(If0,L0,H0,beta_f,beta_m,PL,PH,PrC)`.

Son ocho candidatos a estimación, no ocho parámetros que deban resultar identificables ni liberarse obligatoriamente en la primera llamada. La información temprana sobre If0/L0/H0 depende de progresiones y transmisión; estimarlas con tasas congeladas no prueba separación conjunta. Se estimarán ambas betas en el bloque de tasas y en el bloque conjunto, sin imponer una relación entre ellas.

| Cantidad | Tratamiento del primer diseño | Referencia/estado |
|---|---|---|
| If0,L0,H0 | Libres en el bloque de CI y candidatas al núcleo conjunto | Referencias iniciales 0.024, 0.0062832 y 0.0007176, no observaciones exactas |
| beta_f,beta_m,PL,PH,PrC | Libres en el bloque de tasas y candidatas al núcleo conjunto | No usar cocientes históricos SICAM ni betas sintéticas como valores obligatorios, rangos clínicos o semillas derivadas |
| Vf0 | Condicionada provisionalmente | 0.027775595742206824, construcción bibliográfica/cohorte 2016 |
| Cf0 | Condicionada provisionalmente | 0.000318, prevalencia bibliográfica compuesta |
| Im0 | Condicionada provisionalmente | 0.05, referencia externa mundial transportada; incierta |
| gamma_f,gamma_m | Condicionadas en este experimento | 0.72 y 1.36 año⁻¹; entradas centrales, revisables |
| r_I,r_L | Condicionadas en este experimento | 0.32 y 0.22 año⁻¹; regresiones centrales |
| eV | Condicionada | 0.93; entrada central de eficacia |
| Calendario vacunal y demografía | Exógenos, documentados y separados de theta | Contratos temporales de las secciones 5 y 6 |

Vf0, Cf0 e Im0 no quedan declaradas exactas ni excluidas permanentemente de estimación. Sus ampliaciones posteriores requerirían un experimento explícito, sin usar el error de validación para elegir su valor o rango. En la primera exploración sus referencias se usan como condicionantes, conforme a la autorización de la investigadora. No se incorporarán priors o residuos bibliográficos adicionales sin especificar incertidumbre y compatibilidad del observable.

### 4.2 Restricciones matemáticas

Para cualquier candidato:

`If0≥0`, `L0≥0`, `H0≥0`;
`If0+L0+H0≤R`, donde `R=1−Vf0−Cf0=0.9719064042577932`;
`Sf0=R−If0−L0−H0`;
`Sm0=1−Im0`;
`beta_f,beta_m,PL,PH,PrC≥0`.

No se estimarán Sf0 ni Sm0 como parámetros independientes. Una opción compatible con las cotas de `least_squares` es parametrizar tres fracciones sucesivas en `[0,1]` sobre el remanente femenino y derivar Sf0 por balance. Cerca de la frontera, habrá que distinguir degeneración de esa carta de falta de información física. Las tasas pueden tratarse en coordenadas no negativas escaladas sin una cota superior clínica inventada. Cero es admisible; no se excluirá inadvertidamente mediante logaritmos puros.

La referencia completa es:

`[0.9409056042577931,0.027775595742206824,0.024,0.0062832,0.0007176,0.000318,0.95,0.05]`.

Se comprobó por aritmética: suma femenina=1, suma masculina=1 y todos los estados no negativos. La misma comprobación será obligatoria para cada semilla y candidato, no solo para esa referencia. No se recortarán estados ni se renormalizarán trayectorias tras integrar.

### 4.3 Restricciones epidemiológicas y origen de rangos

No se dispone todavía de un conjunto de intervalos clínicos transportados y validados para todos los parámetros de este núcleo. Por ello:

- Los intervalos declarados de prevalencia en R521/R523 no se adoptan como cotas duras. Las referencias pueden tener otro país, edad, fecha o una prevalencia que incluya lesiones.
- Los cocientes SICAM PL/PH/PrC no se convierten en rangos independientes. La cota histórica `If0≤0.00110030` no aplica como restricción general al estimar otras progresiones.
- El dominio matemático de tasas no negativas no se etiquetará como rango clínico plausible. La ausencia de techo clínico no legitima aceptar tasas extremas.
- Las escalas de coordenadas, las semillas de exploración y los presupuestos son decisiones numéricas. No constituyen evidencia sobre el valor real ni cotas epidemiológicas.
- Se examinarán duraciones, probabilidades de primera salida con riesgos competitivos, cargas iniciales, fuerzas de infección y coherencia del recorrido completo. Un `PrC>1 año⁻¹` no es por sí solo una probabilidad inválida, pero sus consecuencias podrían ser poco plausibles.

Para Cf0, Vf0 y las CI de lesiones, las referencias y sus limitaciones están inventariadas en la [sección 3 del diagnóstico](tr4_expert_calibration_strategy.md). La información clínica de CIN3 y la historia prolongada de carcinogénesis sirven como contraste, no como conversión automática a una cota de HSIL agregado. [McCredie et al., 2008](https://pubmed.ncbi.nlm.nih.gov/18407790/), [OMS, HPV y cáncer](https://www.who.int/news-room/fact-sheets/detail/human-papilloma-virus-and-cancer).

Si el mejor candidato matemático es epidemiológicamente extremo, el informe lo mostrará como resultado exploratorio problemático. No se ampliarán cotas ni se seleccionará otra configuración mirando 2022–2023 para declarar éxito. La plausibilidad debe evaluarse de forma separada de la reducción de error.

## 5. Vacunación y cierre temporal explícito

El calendario histórico autorizado es una entrada externa; no se estima a partir de SICAM. Se utiliza:

`k_eff(y)=−ln(1−c_y)·P15_19_f(y)/Nf_datos(y)` para un periodo de un año.

La ponderación se aplicará una vez, sin multiplicar otra vez por eficacia ni utilizar Pob_F SICAM para el peso etario. Los años de vacunación 2022–2023 podrán utilizarse después de congelar parámetros como covariables externas de validación retrospectiva. No se modificarán sus coberturas para mejorar el ajuste.

Cada integración anual mantendrá el `k_eff` de su intervalo también al evaluar su extremo derecho. Al comenzar el siguiente año se seleccionará la nueva tasa, preservando los ocho estados. Las tasas epidemiológicas candidatas serán constantes en ambos periodos.

Las tasas demográficas no vacunales conservarán interpolación lineal donde haya nodos admitidos. Se fijarán estos cierres del experimento:

- Entrenamiento: durante 2021 completo, `t∈[5,6]`, mantener el último nodo demográfico de 2021; no interpolar hacia 2022 durante la estimación.
- Validación: utilizar los nodos demográficos exógenos de 2022 y 2023, una vez congelado el candidato. La selección de covariables puede cambiar al iniciar 2022; el estado permanece continuo.
- Durante 2023 completo, `t∈[7,8]`, mantener el nodo 2023. No se consultan proyecciones de 2024–2040.

Esto es un contrato experimental explícito de entradas temporales, no un cambio de las ecuaciones compartidas. La comparación con simulaciones históricas debe reconocer que algunas usaron otra interpolación/cierre.

## 6. Auditoría de fuga y constructor experimental

### 6.1 Rutas que no pueden reutilizarse sin adaptación

| Ruta existente | Dependencia encontrada | Medida necesaria |
|---|---|---|
| `central_inputs()` | Construye transmisión, progresiones y proyecciones con los ocho años SICAM | Constructor independiente basado en datos crudos y partición previa |
| `tr4_calculated` | Betas anuales derivadas de los objetivos SICAM y CI congeladas | Excluir de entradas, semillas y restricciones del ajuste |
| Cocientes PL/PH/PrC | Utilizan los casos de los años reservados | Tasas candidatas constantes; sin cocientes como entradas independientes |
| Semillas/soluciones archivadas | Algunas usan medianas de ocho progresiones o calibraciones sobre 2016–2023 | No utilizar esos parámetros para inicializar, acotar o regularizar el nuevo ajuste |
| Demografía central | Promedios `mC,mCAs` calculados con defunciones 2017–2023 | Ventana experimental restringida a 2017–2021, sin alterar fuentes centrales |
| Interpolación ordinaria | Puede utilizar nodos 2022 durante 2021 y proyecciones 2024 durante 2023 | Cierres explícitos de la sección 5 |
| Escalas/selección | Una tabla conjunta podría incorporar los ocho objetivos reservados | Objetos separados; funciones de estimación solo reciben entrenamiento |

Fuentes de la auditoría: [central_inputs.py](../src/hpv/models/tr4/central_inputs.py), [demography.py central](../src/hpv/parameters/demography.py), [parameters.py Tr4](../src/hpv/models/tr4/parameters.py), [calibración histórica de progresiones constantes](../src/hpv/models/tr4/constant_progression_calibration.py). La auditoría fue de lectura, sin ejecutar esas calibraciones.

### 6.2 Ventana demográfica del experimento

Para evitar que promedios posteriores a 2021 afecten entrenamiento, el adaptador experimental calculará, conservando la forma de la fórmula central:

`mC_train=sum(Def_CC_15_49[2017:2021])/sum(Nf_datos[2017:2021])`;
`mCAs_train=sum(Def_CC_15mas[2017:2021])/sum(Nf_15mas[2017:2021])`.

La notación de años indica ambos extremos incluidos. En índices Python de las series actuales, las defunciones usan `[:5]` y las poblaciones `[1:6]`; no se rellenan años posteriores con ceros ni se modifican los conteos originales.

La comprobación aritmética dio:

| Promedio | Central 2017–2023 | Experimental 2017–2021 |
|---|---:|---:|
| mC | 0.00003921779742635662 | 0.000038224568549774696 |
| mCAs | 0.00008561181029328759 | 0.0000854092544305432 |

Se mantendrán esos dos promedios experimentales también durante validación; no se reestimarán con 2022–2023. Se usarán `df=Of+mf−mC_train`, `dm=Om+mm` y `d=mfAs−mCAs_train+muC`, con los cierres especificados. Los ingresos efectivos continuarán siendo `Af=df·(Nf−Cf)+d·Cf` y `Am=dm·Nm`.

Las defunciones demográficas no son los ocho conteos SICAM reservados; conviene distinguir uso de covariables posteriores y fuga de objetivos. Esta ventana conservadora evita ambas influencias temporales en el entrenamiento sin modificar la formulación de Tr4.

La constante externa `muC=4967/40434` se conservaría como referencia condicionada de la primera exploración, con las limitaciones temporales y de prevalencia quinquenal del diagnóstico. Su año de información debe registrarse; no se presentará como un dato conocido en 2021 ni como una estimación obtenida del entrenamiento. Las referencias bibliográficas de CI también pueden ser posteriores al corte. Este diseño es una validación retrospectiva condicionada a información externa, no una reconstrucción estricta de la información históricamente disponible al terminar 2021.

### 6.3 Aislamiento verificable

El entrenamiento no integrará los años reservados. Las funciones de residuos y selección no recibirán sus conteos, métricas ni una configuración ajustada con ellos. Las escalas, semillas, decisiones de parada y desempates dependerán exclusivamente del entrenamiento y de fuentes externas declaradas.

Antes de consultar los ocho objetivos reservados para evaluar el nuevo candidato, se escribirá un registro inmutable de selección: parámetros, CI, Im0 condicionado, entradas, semilla, objetivo, configuración, tolerancias, interpretación clínica y huellas. La validación continuará después ese candidato. No se elegirá otra semilla, peso, cota, bloque o condición masculina a partir de sus errores. Un nuevo experimento motivado por esos resultados requeriría reconocer que el mismo periodo ya no es una evaluación independiente de decisiones posteriores.

## 7. Objetivo exploratorio y métricas

Para cada indicador `j`, la escala será su media de casos observados **exclusivamente en entrenamiento**, `s_j=mean(Y_train,j)`. Se dará igual peso total inicial a las cuatro series:

\[
r_{y,j}=\frac{\widehat Y_{y,j}-Y_{y,j}}{s_j\sqrt{n_j}},\qquad
J_{train}=\sum_{(y,j)\in O_{train}}r_{y,j}^{2}.
\]

| Indicador | n_j de entrenamiento | s_j, casos |
|---|---:|---:|
| HPV femenino | 6 | 17903.833333333332 |
| LSIL | 6 | 25783.833333333332 |
| HSIL | 6 | 3803.1666666666665 |
| CC | 5 | 2797.2 |

Las 23 observaciones y las cuatro escalas se verificaron mediante aritmética sobre las constantes crudas. El factor `1/sqrt(n_j)` evita dar menor importancia total a CC solo por tener un año ausente. No son errores estándar ni una verosimilitud; son una función de compromiso de ajuste. `least_squares` informa `cost=J_train/2` con pérdida lineal. [Documentación oficial de SciPy](https://docs.scipy.org/doc/scipy/reference/generated/scipy.optimize.least_squares.html).

Para cada indicador y periodo, se calcularán por separado:

- RMSE en casos y `NRMSE=RMSE/s_j`.
- MAE en casos y `NMAE=MAE/s_j`.
- Diferencia absoluta y firmada por celda; error relativo firmado `(pred−obs)/obs` y absoluto.
- Cambio anual predicho y observado; concordancia de signo y casos cercanos a cambio nulo, sin convertirlos en un criterio de selección posterior.

Las escalas de entrenamiento se conservarán para normalizar las métricas de validación; no se recalcularán con 2022–2023. La variación 2021→2022 informa del cruce al periodo reservado y 2022→2023 de su evolución interna; dos años no permiten una evaluación temporal sólida ni una prueba de tendencia con alta potencia.

No se impondrá una tolerancia universal de error del 20%, 30% u otro porcentaje. Se examinarán magnitud, forma, cada indicador, pandemia, plausibilidad e incertidumbre. No se ejecutarán binomial negativa, MCMC o un análisis amplio de sensibilidad en este primer experimento.

## 8. Secuencia de bloques y presupuesto propuesto

El primer experimento utilizará bloques del mismo objetivo:

1. Bloque A: `(If0,L0,H0)`, con contextos de tasas declarados antes de optimizar.
2. Bloque B: `(beta_f,beta_m,PL,PH,PrC)`, con CI temporalmente condicionadas al resultado del bloque A.
3. Bloque C: reestimación conjunta del núcleo de ocho candidatos, usando los resultados A/B como inicializaciones. La alternancia prepara candidatos; no prueba identificabilidad ni reemplaza esta comprobación conjunta.

Todos los pasos usarán solo entrenamiento. Si el núcleo no ofrece separación razonable, el informe distinguirá las soluciones condicionales y las familias; no se afirmará que se estimaron ocho cantidades precisas. No se fijará después beta_m ni una CI arbitrariamente para fabricar una solución única. Una alternativa reducida deberá declarar qué información se pierde o condiciona, y no se seleccionará mediante validación.

Plan numérico inicial revisable durante la implementación por motivos de coste o precisión, antes de evaluar validación:

| Elemento | Propuesta |
|---|---|
| Método | TRF de `least_squares`, pérdida `linear`, coordenadas escaladas y balances por construcción |
| Generador reproducible | Semilla entera 20261109; listado físico de todos los inicios antes de optimizar |
| Inicios | Hasta seis trayectorias de búsqueda en total; semillas nuevas, independientes de ajustes archivados |
| Límite por trayectoria de búsqueda | Hasta 60 `nfev` repartidas entre bloques A/B/C: 10/15/35; contar también simulaciones de Jacobiano y caché |
| Presupuesto conjunto | Hasta 3000 evaluaciones reales del modelo y 600 segundos para los bloques principales; prevalece el primer límite alcanzado |
| Comprobación estricta y diagnósticos focalizados | Presupuesto compartido adicional de 60 segundos y hasta 120 integraciones, sin optimización: reevaluación de entrenamiento, Jacobiano local y dependencia de Im0; llamadas interrumpibles por plazo |
| Tolerancias ODE iniciales | `rtol=1e−9`, `atol=1e−12`; contraste seleccionado con `1e−11/1e−14` |
| Tolerancias de optimización | `ftol=1e−7`, `xtol=1e−7`, `gtol=1e−6`, a documentar junto a escalas y optimalidad |
| Cortes | Años enteros; vacunación fijada por segmento; cierre demográfico en 2021 y 2023 |

El presupuesto se comparte entre bloques e inicios; no es un presupuesto adicional por parámetro. Se reservarán como máximo 450 simulaciones por inicio para dar oportunidad a los seis, con límite global de 3000 y 600 segundos. Estos números son límites de cómputo, no restricciones epidemiológicas. Las semillas de tasas y escalas numéricas quedarán registradas antes del primer LS; no procederán de medianas, máximos o ajustes sobre los ocho años. Usar una semilla bibliográfica no introduce por sí mismo un prior.

Se declarará un primer inicio con CI bibliográficas y tasas numéricas `(0.1,1,0.1,0.1,0.1)` en el orden beta_f,beta_m,PL,PH,PrC. Otros cinco inicios usarán un generador con semilla 20261109: multiplicadores loguniformes entre 0.1 y 1.5 sobre las tres referencias de CI y tasas loguniformes en cajas de inicialización `(0.03,1)`, `(0.1,30)`, `(0.01,0.5)`, `(0.03,0.5)`, `(0.01,0.4)`. Estas cajas definen exclusivamente semillas exploratorias, no límites del ajuste ni intervalos clínicos; el optimizador puede salir de ellas. Las tasas se codificarán mediante `log1p(tasa/escala)` con escalas `(0.1,1,0.1,0.1,0.05)` y sin techo finito, permitiendo cero.

Se registrarán parámetros iniciales/finales, `J`, `cost`, convergencia, mensaje, optimalidad, límites activos, `nfev`, `njev`, número real de integraciones, tiempo, tolerancias y presupuesto agotado. Si se alcanza el presupuesto, se conservará el mejor candidato admisible visto, pero marcado como no convergido cuando corresponda. No se denominará óptimo definitivo ni se ocultarán fallos.

La selección se hará con entrenamiento: primero admisibilidad y comprobaciones numéricas, después menor objetivo entre candidatos convergidos en el bloque conjunto; si ninguno converge, menor objetivo admisible como candidato provisional no convergido. Un empate numérico se resolverá por orden predeclarado de inicio. Se distinguirán mejor convergido y menor objetivo no convergido. La reevaluación estricta de candidatos para comprobar precisión no usa validación. Se conservará el candidato numérico aun si el contraste clínico revela problemas, clasificándolo como exploratorio problemático y sin declarar éxito científico. La evaluación clínica quedará congelada antes de abrir la validación; no se fabricará una alternativa plausible a partir de umbrales nuevos o del resultado reservado.

El contraste científico registrará CI, `Bf0=If0+L0+H0`, fuerzas iniciales de infección, tiempos de primera salida de If/L/H y probabilidades competitivas de progresión. La identificabilidad se estudiará mediante diferencias entre los seis resultados y, si resulta numéricamente resoluble, un Jacobiano focalizado de entrenamiento en coordenadas físicas escaladas. Su rango y condicionamiento no son prueba de identificación global ni errores estándar. La dependencia de Im0 se expondrá por su papel condicionado y una comprobación local explícita a parámetros estimados congelados, sin reinterpretarla como reestimación bajo otros Im0 ni usarla para seleccionar candidatos.

## 9. Pruebas focalizadas requeridas para la fase 2B

Las pruebas focalizadas del módulo independiente están implementadas; su registro se conserva en la carpeta nueva de ejecución. Los contratos comprobados son:

1. Partición exacta de 23/8 celdas; CC 2016 ausente, sin hombres sintéticos; escalas solo de entrenamiento.
2. Invariancia al alterar arbitrariamente los ocho conteos reservados: preparación, semillas, residuos y selección de entrenamiento deben mantenerse iguales bajo presupuesto determinista. Un límite de reloj no debe confundirse con una diferencia inferencial en esta prueba.
3. Invariancia de preparación/entrenamiento al alterar defunciones CC de 2022–2023, y de predicciones hasta inicio de 2024 al alterar proyecciones 2024–2040.
4. Condiciones iniciales factibles, balances y ceros admisibles; no recorte ni renormalización.
5. Flujos consistentes con las ecuaciones, infección residual vacunal, acumulación anual y tasas constantes por candidato.
6. Ponderación vacunal aplicada una vez y límites izquierdos en los cierres anuales; ausencia de nodos de validación en el cierre 2021.
7. Continuidad del estado entre entrenamiento y validación; ausencia de reajuste y reinicialización en 2022.
8. Precisión numérica en casos seleccionados: finitud, no negatividad dentro de tolerancias declaradas, conservación y concordancia de integrales con una comprobación independiente. Diferenciar esos errores de discrepancias de observación.
9. Preservación de resultados históricos y rechazo de un directorio de ejecución ya existente.

No hace falta ejecutar la batería de optimización histórica. Los tests del evaluador y los de aislamiento podrán usar entradas sintéticas conocidas sin calibrar SICAM.

## 10. Decisión autorizada: estimar transmisión masculina

La investigadora autorizó la opción de estimar beta_m como octavo candidato y mantener provisionalmente Im0=0.05, reconociendo su incertidumbre. La decisión pendiente quedó resuelta y permite continuar con implementación y primer experimento. No se usarán:

- El anclaje histórico `beta_m≈0.060144`: procede de la incidencia masculina sintética `1.35×HPV femenino`, no de una medición masculina independiente.
- Valores estimados en calibraciones anteriores sobre 2016–2023: incorporarían información del periodo ahora reservado.
- `beta_m=1` como supuesta normalización sin pérdida de generalidad: no hay una invariancia demostrada que lo permita.
- Una relación fija entre betas o un supuesto de equilibrio masculino introducidos sin autorización.

HITCH aporta un contraste externo de transmisión entre parejas. No se fija beta_m=0.432 ni se trasladan sus intervalos como cotas poblacionales de Tr4. Tampoco se combinan estimaciones agrupadas por sexo o genotipo para fabricar una tasa masculina HPV16. [Malagón et al., 2021, tablas 1–2](https://pmc.ncbi.nlm.nih.gov/articles/PMC8012224/).

El estudio HIM incluye hombres de México y aporta información sobre incidencia y aclaramiento genital, pero esa información no identifica automáticamente el coeficiente de exposición homogénea de Tr4. [Giuliano et al., 2011](https://pubmed.ncbi.nlm.nih.gov/21367446/). Estas fuentes permiten plantear escenarios de transporte; no fijan por sí solas un valor poblacional mexicano de beta_m.

La falta de separación de beta_m, si aparece, será un resultado que documentar. Se examinarán compensaciones beta_f–beta_m y CI–progresiones, fronteras y familias de predicciones similares. No se fijará beta_m después de ver el resultado para producir una solución aparentemente única. Im0 permanece condicionado en este experimento, por lo que cualquier estimación de transmisión debe describirse como dependiente de ese valor y de los aclaramiento/regresión externos.

## 11. Artefactos y estado de ejecución

La fase 2B deberá crear un módulo independiente y un directorio nuevo, por ejemplo `results/tr4_joint_calibration/run_<UTC>_<id>/`, sin sobrescribir calibraciones existentes. Los artefactos previstos son:

- `configuration.json`, `input_provenance.json`, presupuesto, semillas y versiones.
- `observations_training.csv`, `observations_validation.csv` y máscara explícita; particiones entregadas a funciones separadas.
- `training_scales.csv`, `initial_conditions.csv`, parámetros condicionados y estimados.
- Resultados de cada inicio/bloque, convergencia y registro de evaluaciones.
- Selección congelada y su huella antes de evaluar validación.
- `annual_predictions_2016_2023.csv`, métricas de entrenamiento y validación en archivos distintos.
- Trayectorias, comprobaciones numéricas y gráficas comparativas con el corte temporal visible.
- Registro de pruebas focalizadas y comprobación de preservación.

Las versiones instaladas comprobadas por metadatos durante la preparación son NumPy 2.5.4, SciPy 1.18.1 y Matplotlib 3.11.2; la ejecución registrará también Python y sus versiones efectivas.

El [informe de resultados](tr4_joint_calibration_results.md) se actualizará con el estado real del experimento, incluidos resultados negativos, presupuesto agotado o falta de plausibilidad. No se fabrican parámetros, métricas o pruebas ni se presenta como definitiva esta exploración.

La autorización cubre implementación, pruebas, un primer ajuste acotado y validación sin reajuste. La estructura del modelo, los datos SICAM, MATLAB, Tr6, Tr8 y los resultados históricos permanecerán intactos. Cualquier decisión científica indispensable adicional se consultará antes de introducirla.
