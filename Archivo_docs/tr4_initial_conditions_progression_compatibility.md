# Tr4: compatibilidad entre condiciones iniciales, progresiones e incidencias SICAM

Fecha: 10 de noviembre de 2026. Auditoría diagnóstica de resultados congelados; sin cambios científicos.

## 1. Conclusión y alcance de la evidencia

**If0 prácticamente nulo es compatible con una circulación posterior de HPV y un flujo anual elevado a LSIL en las ecuaciones actuales.** La infección nueva y, de manera importante, la regresión L→If alimentan If después del instante inicial. Al mismo tiempo, con PL≈2.45 años⁻¹, una reserva inicial apreciable en If genera muchas entradas a LSIL durante 2016. El ajuste ya sobrepredice LSIL 2016 aproximadamente al doble con If0≈0: existe una presión matemática y numérica hacia esa frontera.

La interpretación de la referencia preliminar del 2.4 % sigue abierta. Se demuestran incompatibilidades **condicionadas a las progresiones, recuperación/regresión, demografía y operador de observación actualmente estimados/fijados**, tanto si el 2.4 % significa If0 como si significa If0+L0+H0. Esto no demuestra que la referencia sea falsa ni que cualquier calibración alternativa sea imposible. Para juzgar la conjunción de supuestos hay que verificar el significado de la prevalencia, los estados clínicos, las tasas y la correspondencia con registros.

Se distinguen explícitamente:

- **Demostrado:** identidades, cotas necesarias bajo supuestos declarados y propiedades de la trayectoria archivada.
- **Inferencia condicionada:** explicación de la solución de frontera y compensaciones mediante un Jacobiano ya archivado.
- **Hipótesis epidemiológica:** posibles diferencias entre progresiones biológicas, episodios repetidos y nuevos diagnósticos registrados; no se corrigen los datos para imponerla.
- **Pregunta abierta:** qué significa el 2.4 %, qué tasas son defendibles y qué estados de 2016 son históricamente alcanzables.

Referencia principal: [resultados M1 con Vf0=0](tr4_zero_initial_vaccination_results.md), ejecución `results/tr4_zero_initial_vaccination/run_20261110_72e9b4a6/`. Se conservan las ocho ecuaciones, M1 de nueve parámetros, 31 observaciones femeninas 2016–2023, pesos 1.0/0.3/1.5, J_bal, vacunación quinquenio_15_19, demografía constant_population_differentiated y los resultados LSODA. CC 2016 permanece sin observación. Todos los años pertenecen al ajuste descriptivo; no hay validación independiente.

**No se ejecutaron nuevas integraciones de las ocho ecuaciones, calibraciones, optimizaciones, perfiles, barridos de parámetros ni reconstrucciones. No se generaron figuras.** Se utilizaron los 801 estados guardados, riesgos escalares, cuadratura sobre fuentes archivadas y el Jacobiano local ya existente.

## 2. Condiciones iniciales y parámetros recuperados

### Estado al inicio de 2016

Las fracciones se normalizan por sexo; los seis estados femeninos y los dos masculinos suman uno por separado.

| Componente | Fracción archivada | Por cada 100 000 del mismo sexo | Condición |
|---|---:|---:|---|
| Sf0 | 0.997302864615 | 99 730.2865 | Balance |
| Vf0 | 0 | 0 | Condición científica fija |
| If0 | 2.05730775e-23 | ≈0 | Estimado |
| L0 | 0.002327358314 | 232.7358 | Estimado |
| H0 | 0.0000517770703 | 5.1777 | Estimado |
| Cf0 | 0.000318 | 31.8 | Condicionado externamente |
| Sm0 | 0.95 | 95 000 | Balance |
| Im0 | 0.05 | 5000 | Condicionado externamente |
| Bf0=If0+L0+H0 | 0.002379135385 | 237.9135 | Magnitud derivada |

If representa infección femenina fuera de L/H y de Cf. L y H son estados de lesión excluyentes de If, pero pertenecen al reservorio femenino transmisible Bf de las ecuaciones. Cf es un stock de mujeres con CC, no casos nuevos anuales; no participa en Bf. La prevalencia transmisible femenina inicial del modelo es aproximadamente **0.2379 %**, aunque If0 sea casi cero. La referencia 2.4 % es 10.09 veces ese Bf0.

Los últimos decimales de If0 no tienen una interpretación epidemiológica precisa: están muy por debajo de las tolerancias de integración y representan una solución próxima al borde. No se sustituyó el valor por cero en los archivos ni se impuso una cota inferior posterior.

### Parámetros libres y condicionantes

| Parámetro estimado | Valor | Unidad |
|---|---:|---|
| If0 | 2.05730775e-23 | Fracción femenina |
| L0 | 0.002327358314 | Fracción femenina |
| H0 | 0.0000517770703 | Fracción femenina |
| beta_f,1 | 0.01009827303 | años⁻¹ |
| beta_m,1 | 179.73059535 | años⁻¹ |
| a2 | 1.04543083423 | Adimensional |
| PL | 2.45130410290 | años⁻¹ |
| PH | 0.06610679178 | años⁻¹ |
| PrC | 0.84379566132 | años⁻¹ |

Las betas se multiplican por a2 desde 2019; las tres progresiones son constantes. Se mantienen gamma_f=0.72, gamma_m=1.36, rI=0.32, rL=0.22 años⁻¹ y eV=0.93. Para 2016, df empieza en 0.02343826178 y termina por la izquierda en 0.02385595228 años⁻¹, con interpolación lineal. `Pob_F(2016)=22 604 760`; este denominador convierte flujos normalizados en los conteos comparados, sin demostrar representatividad poblacional o equivalencia con denominadores de una encuesta de prevalencia.

## 3. Flujos instantáneos al comienzo de 2016

| Flujo o derivada | Fracción femenina/año | Equivalente instantáneo a escala Pob_F, personas/año |
|---|---:|---:|
| qf: adquisición de HPV | 0.000503551831 | 11 382.67 |
| PL·If: entrada a L | 5.04309e-23 | 1.14e-15 |
| PH·L: entrada a H | 0.000153854191 | 3477.84 |
| PrC·H: entrada a CC | 0.0000436892673 | 987.59 |
| rI·L: regresión L→If | 0.000744754661 | 16 835.00 |
| rL·H: regresión H→L | 0.0000113909555 | 257.49 |
| gamma_f·If: recuperación | 1.48126e-23 | ≈0 |
| d·Cf: mortalidad desde CC | 0.0000410474308 | 927.87 |
| If' | 0.001248306491 | 28 217.67 |
| L' | −0.000941767130 | −21 288.42 |
| H' | 0.0000975604042 | 2205.33 |
| Cf' | 0.00000264183653 | 59.72 |

Son tasas **en un instante**, no predicciones anuales. Las derivadas son cambios netos de stocks, no incidencias. Por ejemplo, la entrada instantánea a CC equivale a 987.59 personas/año, mientras la integral completa de 2016 predice 1609.33 casos. La diferencia procede de la evolución de H, no de un dato adicional de CC.

Al inicio, la regresión aporta a If más que la adquisición nueva: rI·L/qf≈1.48. If' es positivo aunque If0 sea casi nulo. L empieza disminuyendo, pero puede posteriormente recuperarse mediante las entradas PL·If; una derivada inicial negativa no implica que toda la trayectoria anual disminuya.

La vacunación comienza durante 2016: Vf0=0 y Vf'(0)=kf·Sf≈0.685921 fracciones/año. Este flujo instantáneo no es una cobertura anual aplicada de golpe. No se proyectó hacia el pasado ni se cambió su calendario.

## 4. If0–PL–LSIL: identidad exacta y diagnóstico sobre la trayectoria

Las ecuaciones relevantes son las originales:

\[
I_f'=q_f+r_IL-(P_L+\gamma_f+d_f)I_f,
\qquad
L'=P_LI_f+r_LH-(r_I+P_H+d_f)L.
\]

Con tiempo u∈[0,1] dentro de 2016, sea

\[
a_I(u)=P_L+\gamma_f+d_f(u),\qquad
G_I(t,u)=\exp\left[-\int_u^t a_I(s)ds\right].
\]

La fórmula de variación de constantes da

\[
I_f(t)=I_{f0}G_I(t,0)+\int_0^tG_I(t,u)q_f(u)du
+\int_0^tG_I(t,u)r_IL(u)du.
\]

Definiendo `K_I(u)=integral_u^1 PL·G_I(t,u)dt`, el acumulado anual se descompone como

\[
Y_{L,2016}=Pob_F\left[
I_{f0}K_I(0)+\int_0^1K_I(u)q_f(u)du
+\int_0^1K_I(u)r_IL(u)du\right].
\]

Es una identidad de la trayectoria acoplada, no una simulación de tres modelos separados. Las fuentes qf y L siguen siendo las de la misma solución archivada. Los términos identifican la última entrada al episodio de permanencia en If que alimenta el flujo PL·If; no son fracciones de pacientes únicas ni efectos causales de intervenciones independientes.

### Descomposición de LSIL 2016

| Fuente del flujo anual | Casos equivalentes | Fracción del total simulado |
|---|---:|---:|
| Permanencia directa de la reserva If0 | 3.42e-16 | ≈0 % |
| Entradas por qf durante 2016 | 13 187.47 | 60.39 % |
| Entradas por regresión L→If durante 2016 | 8650.23 | 39.61 % |
| Total de la descomposición | 21 837.69439 | 100 % |
| Predicción anual archivada | 21 837.69447 | — |
| Observación SICAM | 10 798 | — |

La diferencia de 0.000081 casos es de cuadratura sobre puntos guardados. Incluso la contribución asociada a qf durante el año, en esta trayectoria, supera el total SICAM; esto **no significa** que continuaría siendo igual si se eliminara la regresión o se cambiaran otras tasas. Al hacerlo cambiarían también qf y los estados. No se evaluó ese escenario.

La media anual de If deducida de la incidencia archivada es

\[
\overline I_{f,2016}=\frac{Y_{L,2016}}{Pob_F P_L}
=0.00039410296,
\]

aproximadamente 39.41 por 100 000 mujeres. If0 no es esa media. Usar `PL·If0·Pob_F` como incidencia anual daría prácticamente cero y perdería las entradas durante el año. Esa aproximación exigiría justificar If(t)≈If0 en todo el intervalo, lo que la trayectoria y la derivada inicial contradicen.

La regresión de lesión L→If no es eliminación de HPV. El recorrido L→If→L puede crear una nueva entrada al acumulador LSIL de la **misma persona**. Las adquisiciones qf también pueden incluir reinfecciones tras recuperación. Se conserva el operador autorizado, pero su equivalencia con personas diagnosticadas por primera vez requiere documentación.

### Qué explica la frontera If0≈0

**Demostrado:** con las tasas actuales hay entradas positivas a If desde el inicio y un flujo anual elevado a L sin reserva inicial. Las nuevas entradas a L de 2016 ya superan el registro en 102.24 %.

**Inferencia condicionada:** añadir If0 manteniendo las otras tasas incrementa su contribución directa a LSIL; la realimentación con transmisión puede modificar además las fuentes. Esto ofrece al optimizador una razón para reducir If0. No se deduce que deba ser exactamente cero en toda solución o que la única causa del óptimo sea ese año.

Se examinó el Jacobiano físico **ya archivado**, sin recalcular sensibilidades. Con los residuos de J_bal, la estimación direccional `2 J_If0ᵀr≈+64.789` es positiva; el término de LSIL 2016 aporta aproximadamente +83.238, compensado parcialmente por otros registros, como HPV 2019 (−20.453) y CC 2023 (−14.426). Es una señal local compatible con una solución en el borde no negativo. El paso archivado para If0 fue 1e-5: no es una derivada exacta infinitesimal ni permite extrapolar el efecto hasta If0=0.024.

## 5. La referencia 2.4 %: dos interpretaciones y cotas condicionadas

### Supuestos de las cotas

En esta sección se mantienen las progresiones actuales, gamma_f, rI/rL y los calendarios demográficos de 2016–2017, junto con el operador `Pob_F·integral de flujo` y estados no negativos. No se exige que qf conserve la trayectoria archivada: las cotas siguen siendo necesarias para cualquier fuente qf admisible no negativa bajo esos supuestos. No se usan como nuevas restricciones en un ajuste.

Las referencias pueden cumplir balances y, aun así, ser incompatibles con ciertas incidencias y tasas. Una cota necesaria no prueba que todas las combinaciones que la cumplen sean dinámicamente alcanzables.

### A. Si 2.4 % correspondiera exclusivamente a If0

Por no negatividad de las entradas a If:

\[
Y_{L,2016}\ge Pob_F(2016) I_{f0} F_{I,2016},
\quad F_{I,2016}=K_I(0)=0.7358323311.
\]

Para If0=0.024, la cota es **399 199.52 casos de LSIL**, 36.97 veces los 10 798 observados. Es una contribución mínima de la reserva inicial, incluso antes de las nuevas entradas por infección y regresión. **No es la predicción de una simulación alternativa.**

Para que esa contribución inicial no superara por sí sola LSIL 2016, sería necesario `F_I≤0.0199036250`, aproximadamente 1.99 %, frente al 73.58 % implícito en las tasas actuales. Equivalentemente, si se exige una predicción no mayor que el conteo observado, la condición necesaria bajo las tasas actuales sería

\[
I_{f0}\le0.00064917914\quad(64.92\text{ por }100\,000).
\]

Ese número es una **cota de compatibilidad condicionada**, no una prevalencia estimada, intervalo de confianza, límite clínico ni propuesta de cota para la próxima calibración. Tampoco fuerza If0=0: es un techo mucho mayor que el valor encontrado, y las demás entradas y observaciones intervienen en el óptimo.

Con J_bal sin modificaciones, sólo el residuo de LSIL 2016 impondría `J_bal≥26.1169` para If0=0.024 bajo estas tasas, frente a 0.1350066 del candidato archivado. Se calculó algebraicamente como `(399199.52−10798)²/(27568.5²·7.6)`, sin optimizar un modelo alternativo.

**Si PL fuera otra:** el factor debe evaluarse con esa PL, no conservar el valor 0.7358. Con df congelado a un valor d, la expresión ilustrativa es

\[
F_I(p)=\frac{p}{p+\gamma_f+d}[1-e^{-(p+\gamma_f+d)}].
\]

Para el calendario real se integra el riesgo variable. La contribución de la reserva inicial aumenta con la tasa de progresión, tiende a cero al anularla y a la reserva completa cuando el reloj de progresión domina. Una PL menor debilita esta cota; también prolonga If y cambia transmisión, regresiones y dinámica posterior. Cumplir la cota **no garantiza** ajustar los otros años o tener una tasa plausible. No se ensayó otra PL ni se buscó una tasa que haga encajar el 2.4 %.

### B. Si 2.4 % correspondiera a Bf0=If0+L0+H0

No se puede asignar entonces If0=0.024. La distribución entre los tres estados es desconocida y la condición por balance, con Vf0=0 y Cf0 conservado, sería Sf0=0.975682. Hay distribuciones algebraicamente no negativas; no se seleccionó ninguna.

Para examinar si redistribuir toda esa prevalencia hacia lesiones resolvería el problema **con las tasas actuales**, se utilizan tres cotas de cohortes iniciales y sólo observaciones disponibles:

\[
Y_{L,2016}\ge N_{16}I_{f0}F_{I,16},\qquad
Y_{H,2016}\ge N_{16}L_0F_{L,16},
\]
\[
Y_{C,2017}\ge N_{17}H_0S_{H,16}F_{H,17}.
\]

Aquí N_y=Pob_F(y), `F_L,16=0.0542398160` es la probabilidad de primera salida L→H en 2016, `S_H,16=0.3370773774` es la probabilidad de permanecer en H sin salida durante 2016, y `F_H,17=0.5143213741` es la probabilidad de primera salida H→CC durante 2017. La última desigualdad sigue de `H(2017)≥H0·S_H,16` y no utiliza un dato inventado de CC 2016. Las regresiones y otras entradas sólo pueden añadir contribuciones que no se incluyen en estas cotas conservadoras.

Si las tres predicciones no superasen sus conteos observados, necesariamente:

| Componente | Observación usada | Techo necesario bajo las tasas actuales |
|---|---|---:|
| If0 | LSIL 2016: 10 798 | 0.00064917914 |
| L0 | HSIL 2016: 4317 | 0.00352098310 |
| H0 | CC 2017: 2544 | 0.00064061557 |
| Bf0, suma | Las tres anteriores | **0.00481077781 = 0.48108 %** |

Por tanto, **Bf0=2.4 % tampoco puede reproducir simultáneamente esos tres conteos sin sobrepasar alguno, bajo estas progresiones y condicionantes**. No basta con desplazar toda la prevalencia de If a L o H conservando las tasas actuales. Este techo no es un intervalo de prevalencia: fue construido para una comparación exacta o sin sobrepredicción de esos tres conteos.

También puede formularse el resultado sin exigir ajuste exacto. Sea M el mayor cociente predicción/observación entre esos tres indicadores-año. Las mismas desigualdades implican

\[
B_{f0}\le M(0.00481077781),\qquad
M\ge\frac{0.024}{0.00481077781}=4.98880.
\]

Con Bf0=0.024, **al menos uno** de LSIL 2016, HSIL 2016 o CC 2017 tendría que ser ≥4.99 veces su registro, una sobrepredicción mínima de aproximadamente 399 %. Es una cota conservadora sobre el mayor error relativo, no una predicción dinámica ni una tolerancia científica nueva.

Se obtiene además una cota analítica para el objetivo completo. Sean `cI,cL,cH` los coeficientes fracción/caso de las tres desigualdades, de modo que `Bf0≤cI·YL16+cL·YH16+cH·YC17`. Con los residuos r de J_bal y `U=0.00481077781`:

\[
B_{f0}-U\le\mathbf a^T\mathbf r,
\quad a_j=c_js_j\sqrt{W_j/w_j},
\qquad
J_{bal}\ge\frac{(B_{f0}-U)^2}{\|\mathbf a\|^2}\quad(B_{f0}>U).
\]

La última desigualdad procede de Cauchy–Schwarz y usa sólo tres componentes del vector de 31 residuos. Para Bf0=0.024 da **J_bal≥3.29054**. No se resolvió una optimización; es una cota inferior necesaria, no el mejor ajuste que alcanzaría otra dinámica. No usa CC 2016 ni cambia los pesos.

**Límite de ambas conclusiones:** si se vuelven a estimar PL/PH/PrC, se revisan condicionantes o se justifica otro significado de la observación, los factores y cotas deben cambiar. Esta auditoría no demuestra imposibilidad de toda calibración con prevalencia 2.4 % ni prescribe tasas extremas para admitirla. Identifica una incompatibilidad de la conjunción «esa prevalencia + las tasas actuales + este operador y escala de registro».

### Qué definición falta verificar

| Aspecto de la referencia | Consecuencia |
|---|---|
| Prevalencia en mujeres sin lesión, mismo universo | Podría informar If; necesita denominador y definición compatibles |
| Positividad en todas las mujeres, incluidas lesiones | Podría informar una agregación; hay que verificar pertenencia de L/H y tratamiento de CC |
| Positividad entre citologías normales o mujeres tamizadas | Es una prevalencia condicionada; no equivale automáticamente a una fracción de toda la población de Tr4 |
| HPV16 frente a alto riesgo o cualquier HPV | No son intercambiables; se conserva HPV16 sin atribuirlo documentalmente a la referencia aún no verificada |
| Fecha, edades, prueba y selección de pacientes diferentes | Requiere transportabilidad y una incertidumbre explícita, no fijar 0.024 como verdad exacta |

**No se elige A o B.** Podría ocurrir que ninguna equivalencia simple sea apropiada por el universo de muestreo. No se convirtió la referencia en pseudoobservación, restricción o parámetro nuevo.

## 6. H0–PrC–CC y la ausencia de CC 2016

Las ecuaciones son

\[
H'=P_HL-(r_L+P_{rC}+d_f)H,\qquad
C_f'=P_{rC}H-dC_f.
\]

Con `aH=PrC+rL+df` y el correspondiente propagador G_H:

\[
Y_{C,y}=Pob_F(y)\left[
H(y)F_{H,y}+\int_0^1K_H(u)P_HL(y+u)du\right].
\]

La primera parte es el flujo directo de la reserva que ya estaba en H al inicio del año, antes de salir de ese episodio; la segunda incluye entradas a H durante ese año. Estas últimas pueden incluir retornos H→L→H y no necesariamente personas con su primera lesión de alto grado. Cambiar H0 o PrC alteraría también L y otras fuentes: esta identidad no es una comparación de intervenciones independientes.

### Descomposición anual de CC sobre estados guardados

| Año | Desde H al inicio del año | Desde entradas PH·L durante el año | Predicción CC archivada | SICAM disponible |
|---|---:|---:|---:|---:|
| 2016 | 602.07 | 1007.26 | 1609.33 | Sin observación |
| 2017 | 1277.71 | 1178.18 | 2455.89 | 2544 |
| 2018 | 1718.94 | 1351.27 | 3070.22 | 3043 |
| 2019 | 2018.43 | 1412.64 | 3431.07 | 3203 |
| 2020 | 2164.09 | 1422.38 | 3586.47 | 2246 |
| 2021 | 2216.01 | 1429.48 | 3645.49 | 2950 |
| 2022 | 2245.59 | 1458.31 | 3703.90 | 3979 |
| 2023 | 2290.70 | 1501.81 | 3792.51 | 4133 |

La reserva H0 equivale a 1170.41 mujeres a escala Pob_F(2016). Con probabilidad de primera salida a CC de 0.514409, aporta directamente 602.07 entradas; aproximadamente 37.41 % del CC simulado de 2016. Las entradas posteriores a H aportan el 62.59 % restante. Una reserva pequeña no limita la incidencia anual a `PrC·H0·Pob_F`: la reposición desde L importa.

PrC es una tasa, no una probabilidad. En 2016, la primera progresión H→CC implica aproximadamente 51.44 % en un año, con tiempo local hasta cualquier primera salida de H de 0.9198 años. Es una señal epidemiológica potencialmente problemática si H significa HSIL general; no queda validada porque CC 2017–2019 se ajuste relativamente bien. El grado clínico/histológico, persistencia, HPV16 y tratamiento de las mujeres en H requieren respaldo compatible.

Cf0 no es una reserva que produzca nuevos casos de CC: su salida es mortalidad y la incidencia entra desde H. Conservar Cf0 positivo no reemplaza H ni añade una observación CC 2016. Las diferencias de casos en 2020–2023 tampoco identifican por sí solas cambios de progresión o detección.

## 7. Tres niveles de compatibilidad y compensaciones

| Nivel | Qué puede concluirse aquí | Qué no queda demostrado |
|---|---|---|
| **A. Algebraico** | Estado archivado no negativo y balances; identidades de flujos; cotas condicionadas; referencia 2.4 % no contradice por sí sola el balance | Que una CI dentro de las cotas sea una prevalencia observada o una historia alcanzable |
| **B. Dinámico** | La trayectoria archivada muestra cómo fuentes y progresiones generan LSIL/CC pese a If0≈0; la descomposición reproduce sus integrales | Que otra distribución con 2.4 % y tasas distintas ajuste 31 datos, o que sea imposible; haría falta una prueba dinámica autorizada |
| **C. Epidemiológico** | Hay tensiones de interpretación: estado inicial dominado por lesiones, progresión rápida, eventos repetidos, universo de registro no verificado | Plausibilidad de una tasa por convergencia o error pequeño; verdad de la prevalencia por una cita incompleta; cambio biológico real por ajuste temporal |

Los diagnósticos locales archivados dan cosenos entre columnas reescaladas de aproximadamente 0.837 para If0–PL, 0.939 para If0–L0, 0.660 para H0–PrC y 0.999572 para beta_f–beta_m, con condición aproximadamente 1245. Son alineamientos de efectos locales sobre residuos, **no correlaciones posteriores ni intervalos**. Efectos parecidos pueden compensarse mediante cambios opuestos de parámetros; tampoco excluyen otras compensaciones no lineales.

La falta de CC 2016 debilita un anclaje inmediato de H0/PrC, pero no elimina su relación con CC posterior: H0 superviviente, regresiones, entradas PH·L y mortalidad enlazan los años. Del mismo modo, cambiar PL modifica la permanencia en If, la regresión efectiva y el reservorio que transmite a hombres, de modo que no se puede corregir sólo LSIL 2016 multiplicando una tasa sin consecuencias posteriores.

La explicación de If0≈0 es por tanto conjunta: no hay observación directa de prevalencia en el objetivo; la PL alta penaliza una reserva inicial de If mediante LSIL temprano; L ya repone If; y los otros registros generan compromisos. La señal local apoya esa explicación, pero no demuestra una causa única o un óptimo global.

## 8. Consecuencias para el enlace anterior a 2016

El requisito vacunal es ahora coherente: kf=0 antes de 2016 y Vf(t0)=0 mantienen Vf=0 hasta un inicio de 2016 también nulo. La vacunación positiva empieza después, sin pulso. Esto elimina la incompatibilidad vacunal exacta señalada para los archivos con Vf0 positivo.

No resuelve el blanco de infección. Para una historia con semilla If(t0)>0 y pérdida integrada finita:

\[
I_f(2016)=I_f(t_0)e^{-\int a_I}
+\int_{t_0}^{2016}(q_f+r_IL)e^{-\int_u^{2016}a_I}du>0.
\]

Un blanco exactamente cero sería incompatible bajo esos supuestos. El valor archivado es positivo y diminuto; **no se demuestra imposibilidad histórica sólo por ser pequeño**. Pero si en un intervalo final de longitud h existieran fuentes `qf+rI·L≥s_min>0` y pérdida `aI≤A_max`, entonces

\[
I_f(2016)\ge s_{min}\frac{1-e^{-A_{max}h}}{A_{max}}.
\]

Este límite puede entrar en tensión con un blanco cercano a cero. No se asignaron h, s_min o A_max ni se extrapolaron las tasas de 2016 hacia atrás. Una historia con tasas distintas, cambios de composición o fuentes diferentes requiere especificación propia; no se infiere de las incidencias anuales.

El estado de 2016 debería considerarse una **región de enlace con incertidumbre y semántica clínica**, no un vector exacto determinado hasta 1e-23. Deben distinguirse incertidumbre estadística, condicionantes externos y discrepancia estructural/observacional. Alcanzar un estado desde una población predominantemente susceptible y con infección positiva requiere una comprobación dinámica hacia adelante separada; ni las cotas de 2016 ni un ajuste de 2016–2023 la demuestran. No se realizó integración hacia atrás ni reconstrucción alguna.

## 9. Información faltante y recomendación metodológica

| Prioridad | Información necesaria | Decisión que permitiría fundamentar |
|---|---|---|
| 1 | Ficha y definición completas de la referencia 2.4 %: genotipo, edades, fecha, población, método, inclusión de lesiones y CC | Si informa If, una agregación, una prevalencia condicionada o ningún estado directamente |
| 2 | Definición operativa SICAM y denominadores: personas únicas, primeras detecciones/diagnósticos, pruebas, citología frente a histología y atribución HPV16 | Correspondencia entre flujos brutos, transiciones biológicas y casos nuevos registrados |
| 3 | Cohortes de historia natural comparables: progresión, regresión y eliminación, con riesgos competitivos, persistencia y manejo | Qué PL/PH/PrC y condicionantes representan los estados, sin inventar cotas clínicas |
| 4 | Prevalencias de lesiones y HPV16 por sexo alrededor del inicio de 2016, con universos compatibles | Anclaje externo e incertidumbre de If/L/H/Im; no inferirlos sólo de incidencia |
| 5 | Significado de Cf, prevalencia de CC activo frente a supervivientes y mortalidad adecuada | Interpretación de Cf0 y de sus egresos, sin usar CC 2016 reconstruido como dato |
| 6 | Horizonte y supuestos históricos de transmisión, progresión y demografía | Existencia de historias admisibles hacia la región de enlace de 2016 |

Para una etapa posterior recomiendo, en este orden:

1. **Resolver las definiciones antes de elegir una prevalencia.** La auditoría invalida ciertas conjunciones de supuestos, no decide cuál componente de esa conjunción debe cambiar.
2. **Contrastar tasas y estados con evidencia compatible.** Las cotas pueden servir como comprobación analítica previa de una hipótesis concreta; no deben copiarse como nuevas cotas paramétricas ni convertirse en residuos. Si se acepta información de prevalencia, habrá que definir su operador, incertidumbre y papel antes de cualquier ajuste.
3. **Diseñar, sólo con autorización, una prueba dinámica acotada de compatibilidad conjunta CI–progresiones.** Debe permitir examinar If0–PL y las reservas de L/H con sus tasas y condicionantes, sin asumir que mover sólo betas resolverá el problema. Otra calibración o prueba de factibilidad sería trabajo adicional, no una conclusión ya obtenida.
4. **Separar después la alcanzabilidad histórica.** Especificar semillas, horizonte y tasas anteriores científicamente admisibles y una región de enlace, manteniendo kf=0 y Vf(2016)=0. No iniciar la búsqueda histórica desde un óptimo tratado como prevalencia exacta.

No se recomienda MCMC, perfiles o una sensibilidad amplia como sustitutos de resolver estas definiciones. Esta tarea se detiene en el diagnóstico; cualquier cálculo dinámico adicional o cambio científico requiere autorización posterior.

## 10. Cálculo, precisión y archivos nuevos

Resultados nuevos en [`audit_20261110_bb813266`](../results/tr4_initial_conditions_progression_compatibility/audit_20261110_bb813266/), dentro de `results/tr4_initial_conditions_progression_compatibility/`:

| Archivo | Contenido |
|---|---|
| `initial_conditions.csv` | Stocks iniciales y escalas; sin cambiar las CI originales |
| `initial_flows_2016.csv` | Flujos y derivadas instantáneos, claramente separados de incidencias anuales |
| `annual_source_decomposition.csv` | LSIL y CC de cada año: contribución directa del stock inicial de ese año y fuentes intranuales |
| `competing_risks.csv` | Factores de primera progresión y permanencia con el calendario demográfico original |
| `conditional_bounds.json` | Cotas de cohortes y compatibilidad de las dos interpretaciones de 2.4 % |
| `objective_bounds_and_archived_local_diagnostics.json` | Cotas analíticas de J_bal, señal de frontera y términos del Jacobiano ya archivado; procedencia de entradas |
| `checks.json`, `provenance.json`, `source_sha256.json` | Restricciones computacionales, precisión, procedencia y preservación |

El [procedimiento principal](../examples/tr4_initial_conditions_progression_compatibility_audit.py) no importa ni ejecuta los calibradores. Bloquea solve_ivp, odeint, least_squares, minimize y búsqueda de raíces; calcula únicamente kernels escalares y cuadraturas. Los kernels usan `df(u)=df(0)+s·u` y mantienen el cierre de 2021 y 2023; las betas se aplican por año a ambos lados de 2019 sin contaminar el extremo del año anterior.

Las fuentes guardadas se integraron con Simpson sobre 101 nodos anuales y se contrastaron con 51 nodos de la misma trayectoria. El máximo error frente a las incidencias archivadas es **0.000081 casos**; la diferencia máxima de estado final en la fórmula de variación de constantes es **3.3e-12**. La comparación 101/51 no es una nueva prueba de precisión de LSODA ni un análisis de sensibilidad: sólo cuantifica resolución temporal de la cuadratura diagnóstica.

Los factores de riesgo suman uno con error menor que 1e-12. CC 2016 sigue ausente. Se verificaron sin cambios **2230 archivos históricos inventariados**, incluidos los resultados recientes; no se modificaron ecuaciones, SICAM, condiciones, parámetros, MATLAB, Tr6 o Tr8.

**Figuras nuevas: ninguna.** No se creó carpeta de PNG. Ruta completa del informe:

`G:\Mi unidad\4 - Simulación\Python_HPV\docs\tr4_initial_conditions_progression_compatibility.md`

El hallazgo central es la incompatibilidad condicionada entre una reserva inicial de 2.4 %, las progresiones actuales y los registros bajo el operador presente; no la imposibilidad universal de calibrar Tr4. Se entrega esta auditoría para revisión, sin comenzar otra calibración.
