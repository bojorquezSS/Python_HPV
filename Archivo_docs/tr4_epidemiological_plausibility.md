# Tr4: auditoría de plausibilidad epidemiológica de M1-B y M3

## Alcance y conclusión científica

Se auditan exclusivamente las parametrizaciones congeladas y las trayectorias de **2016–2023**. Ambas soluciones son numéricamente coherentes con las ecuaciones implementadas, pero **su plausibilidad como descripción poblacional de HPV16 todavía no está establecida**. M3 atenúa algunas tasas respecto de M1-B, sin resolver las principales tensiones compartidas: `If0` prácticamente nulo, infección masculina elevada, progresión rápida de HSIL a CC y una población vacunada que supera el 90 % al cierre de 2019.

Estas conclusiones distinguen tres preguntas: cuánto se ajustan las incidencias anuales; si los mecanismos y estados tienen interpretación epidemiológica defendible; y cuánto informan los datos sobre cada parámetro. Una respuesta favorable a la primera no demuestra las otras dos. **No se selecciona un modelo definitivo ni se propone una nueva calibración en este informe.**

La auditoría utilizó los 801 puntos de estados y los 808 puntos de acumuladores anuales guardados por modelo. No ejecutó nuevas integraciones de las ecuaciones ni optimizaciones. Las cuadraturas escalares descritas más adelante calculan probabilidades analíticas de primera salida; no generan trayectorias epidemiológicas nuevas.

Fuentes internas congeladas:

- M1-B: `results/tr4_temporal_weighted_calibration/run_20261109_76b69df2/B_temporal/`.
- M3: `results/tr4_time_varying_progression/run_20261109_5a73c9e1/M3/`.
- Entradas comunes: observaciones, escalas y calendarios del directorio padre de M1-B.
- Resultados nuevos de esta auditoría: [`audit_20261109_34f12ab0`](../results/tr4_epidemiological_plausibility/audit_20261109_34f12ab0/).
- Procedimiento reproducible: [`audit_tr4_epidemiological_plausibility.py`](../examples/audit_tr4_epidemiological_plausibility.py).

El punto `t=8`, rotulado `2024.0` en el archivo histórico, se utiliza únicamente como **cierre de 2023**. No se analiza un año 2024 ni un periodo anterior a 2016.

## 1. Interpretación de estados, escala y observaciones

Los estados son fracciones normalizadas por sexo: `Sf+Vf+If+L+H+Cf=1` y `Sm+Im=1`. `If` representa infección femenina sin pertenecer a los estados de lesión; `L` y `H` son estados distintos de lesión, también incluidos en el reservorio infeccioso femenino de las ecuaciones. Por ello, la magnitud pertinente para discutir infección femenina capaz de transmitir es **`Bf=If+L+H`**, no solamente `If`. `Cf` no contribuye a la fuerza de infección masculina.

Se conserva el supuesto científico autorizado: los conteos tratados como SICAM representan casos nuevos anuales asociados a HPV16. La definición operativa de caso, la deduplicación de personas y la especificidad por genotipo continúan pendientes de comprobación documental; esta auditoría no cambia ese supuesto ni los datos.

Las predicciones observables guardadas son:

\[
Y_{j,y}^{modelo}=Pob_F(y)\int_{y}^{y+1}q_j(t)\,dt,
\quad q=(\lambda_f[S_f+(1-e_V)V_f],\ P_LI_f,\ P_HL,\ P_{rC}H).
\]

Son **entradas brutas por transición**, no diferencias entre el tamaño final e inicial de un compartimento, ni necesariamente primeras transiciones de personas únicas. Los retornos `L→If→L` y `H→L→H` permiten entradas repetidas. Incluso si un registro contabiliza diagnósticos nuevos, su fecha puede no coincidir con la adquisición o progresión biológica. La correspondencia entre registro y flujo requiere justificación independiente.

En 2016, `Pob_F=22 604 760`, mientras el denominador demográfico femenino central `Nf_datos` es `33 866 746`. Multiplicar una fracción por `Pob_F` transporta la dinámica a la escala observacional utilizada; no demuestra que ambos universos tengan igual composición por edad, institución o acceso a pruebas. El cociente entre esos denominadores **no es una probabilidad estimada de detección**.

## 2. Condiciones iniciales

### Valores recuperados y coherencia algebraica

La tabla muestra las CI estimadas originales; diferencias de redondeo de alrededor de `1e-26` en estados densos cercanos a cero son irrelevantes epidemiológicamente.

| Estado al inicio de 2016 | M1-B, fracción | M3, fracción | Condición |
|---|---:|---:|---|
| Sf | 0.9695223281 | 0.9689270399 | Residuo del balance femenino |
| Vf | 0.02777559574 | 0.02777559574 | Condicionada |
| If | 1.21319e-21 | 1.10232e-23 | Estimada |
| L | 0.002332212910 | 0.002868774336 | Estimada |
| H | 0.000051863257 | 0.000110590064 | Estimada |
| Cf | 0.000318 | 0.000318 | Condicionada |
| Sm | 0.95 | 0.95 | Residuo del balance masculino |
| Im | 0.05 | 0.05 | Condicionada, incierta |
| Bf = If+L+H | 0.002384076167 | 0.002979364400 | Magnitud derivada |

Las ocho CI son no negativas y satisfacen ambos balances. Tener `If0≈0` y simultáneamente `L0,H0>0` no es una contradicción algebraica: los compartimentos son excluyentes y las lesiones conservan infección en las ecuaciones. Sin embargo, como fotografía poblacional implica que prácticamente toda la infección femenina inicial transmisible se encuentra en mujeres con lesiones. **Esa composición necesita evidencia; no la demuestra el optimizador.**

### Comparación con SICAM 2016 sin confundir prevalencia e incidencia

| Magnitud | M1-B | M3 | Observación anual SICAM 2016 |
|---|---:|---:|---:|
| If0, equivalentes femeninos a escala Pob_F | ≈0 | ≈0 | No es comparable directamente con casos anuales de HPV |
| L0, equivalentes femeninos | 52 719 | 64 848 | LSIL: 10 798 entradas anuales observadas |
| H0, equivalentes femeninos | 1 172 | 2 500 | HSIL: 4 317 entradas anuales observadas |
| Cf0, equivalentes femeninos | 7 188 | 7 188 | Sin observación CC 2016 |
| HPV femenino anual predicho | 25 680 | 26 343 | 27 319 |
| LSIL anual predicho | 21 824 | 21 336 | 10 798 |
| HSIL anual predicho | 3 360 | 3 499 | 4 317 |

Los equivalentes de estados no son censos comprobados ni observaciones de prevalencia. Una población inicial con LSIL puede superar las nuevas entradas de un año; una población inicial con HSIL puede ser inferior a las entradas anuales si su recambio es rápido. Estas desigualdades no invalidan por sí mismas un modelo. Los números masculinos se presentan por cada 100 000 hombres, sin multiplicarlos por el denominador femenino.

### Por qué If0 se aproxima a cero

En el instante inicial:

\[
I_f'=q_f+r_IL-(P_L+\gamma_f+d_f)I_f.
\]

| Flujo inicial, fracción femenina/año | M1-B | M3 |
|---|---:|---:|
| Nuevas infecciones qf | 0.000509192 | 0.000493782 |
| Regresión de L a If, rI·L | 0.000746308 | 0.000918008 |
| Derivada inicial If' | 0.001255500 | 0.001411790 |

`If` empieza a crecer inmediatamente aunque `If0≈0`, alimentado por infección y regresión. La regresión inicial aporta 1.47 y 1.86 veces el flujo de infección, respectivamente. Por tanto, el ajuste puede producir muchas entradas a LSIL sin una reserva inicial apreciable en `If`. Además, ambas soluciones ya sobrepredicen LSIL 2016 aproximadamente al doble. Reducir `If0` elimina una fuente directa de entradas `PL·If` durante ese año. Esta es una **explicación mecanística compatible con la solución**, no una demostración de la causa única del óptimo.

Hay una comprobación algebraica adicional, sin cambiar las CI ni simular otro escenario. Para una cohorte inicial hipotética en `If`, la probabilidad de que su primera salida durante 2016 sea a `L` es 0.735666 en M1-B y 0.680821 en M3. Como las entradas a `If` son no negativas:

\[
\int_{2016}^{2017}P_L I_f(t)\,dt\ \ge I_{f0}\,F_{If\to L}(1).
\]

Si la referencia bibliográfica preliminar `0.024` fuese literalmente una fracción de mujeres en **este estado If**, su contribución inicial por sí sola daría al menos 399 109 o 369 355 entradas a LSIL a escala `Pob_F`, frente a las 10 798 registradas. Son **cotas algebraicas condicionadas a las tasas y al operador actuales**, no predicciones de una integración alternativa, ni nuevas restricciones, ni pruebas de que aquella referencia sea incorrecta. Revelan una tensión conjunta entre interpretación de la prevalencia bibliográfica, progresión estimada y correspondencia flujo–registro.

Las referencias actuales `If=0.024`, `L=0.119×0.05280` y `H=0.312×0.00230` no son observaciones exactas. Para transportarlas hacen falta las fichas completas R521/R522, poblaciones y denominadores: prevalencia de HPV en toda mujer, positividad entre citologías normales y fracción HPV16 entre lesiones son cantidades diferentes. Tampoco se puede sumar una prevalencia total de HPV a las lesiones si aquella ya las incluye. No se encontró una ficha bibliográfica completa que resuelva estos puntos en la documentación consultada.

**Clasificación:** balances iniciales, **plausible** matemáticamente; composición con `If0≈0`, **potencialmente problemático** como prevalencia poblacional literal; magnitudes `L0,H0,Vf0,Cf0,Im0`, **requiere justificación** externa compatible.

## 3. Transmisión: coeficientes y efectos reales

### Parámetros recuperados

Las tasas siguientes se expresan en años⁻¹; `a2` y `b2` son factores adimensionales.

| Parámetro | M1-B 2016–2018 | M1-B 2019–2023 | M3 2016–2018 | M3 2019–2023 |
|---|---:|---:|---:|---:|
| beta_f | 0.01048295 | 0.01084860 | 0.01017194 | 0.01105151 |
| beta_m | 175.85499 | 181.98889 | 155.58184 | 169.03495 |
| PL | 2.449667 | 2.449667 | 1.990994 | 2.238923 |
| PH | 0.0660771 | 0.0660771 | 0.0574508 | 0.0646049 |
| PrC | 0.843277 | 0.843277 | 0.714415 | 0.803378 |
| a2 | 1.03488045 | 1.03488045 | 1.08646970 | 1.08646970 |
| b2 | 1, progresiones constantes | 1 | 1.12452541 | 1.12452541 |

Los factores se muestran como parámetros de cada modelo; se aplican únicamente desde 2019. El cambio autorizado de betas es +3.49 % en M1-B y +8.65 % en M3; el cambio común de progresiones de M3 es +12.45 %. Son cambios impuestos en una fecha común, no cambios biológicos demostrados.

Los condicionantes compartidos son `gamma_f=0.72`, `gamma_m=1.36`, `r_I=0.32`, `r_L=0.22` años⁻¹ y `eV=0.93`. `df`, `dm`, `d` y la vacunación siguen los calendarios históricos originales.

### Fuerzas de infección exactas

\[
\lambda_f=\beta_f\frac{I_m}{N_m},\qquad
\lambda_{f,V}=(1-e_V)\lambda_f=0.07\lambda_f,\qquad
\lambda_m=\beta_m\frac{I_f+L+H}{N_f}.
\]

El coeficiente no es una probabilidad por pareja ni una probabilidad anual. Su efecto depende de la fracción infecciosa del otro sexo y de la población susceptible. No corresponde comparar directamente `beta_m` con una probabilidad de transmisión por pareja de HITCH ni interpretar `175.85` como un porcentaje.

| Fuerza, años⁻¹ | M1-B al inicio | M1-B rango 2016–2023 | M3 al inicio | M3 rango 2016–2023 |
|---|---:|---:|---:|---:|
| lambda_f | 0.000524147 | 0.000524147–0.003615029 | 0.000508597 | 0.000508597–0.003570405 |
| lambda_f,V | 0.000036690 | 0.000036690–0.000253052 | 0.000035602 | 0.000035602–0.000249928 |
| lambda_m | 0.419252 | 0.419252–0.699941 | 0.463535 | 0.463535–0.672832 |

Los extremos provienen de la malla guardada, incluidos ambos lados de los cambios anuales; no son intervalos de incertidumbre. La tabla siguiente muestra la media temporal de cada fuerza dentro del año, calculada por cuadratura; como cada intervalo dura un año, coincide numéricamente con su integral anual.

| Año | lambda_f M1-B | lambda_f M3 | lambda_m M1-B | lambda_m M3 |
|---|---:|---:|---:|---:|
| 2016 | 0.00166491 | 0.00170871 | 0.479725 | 0.512932 |
| 2017 | 0.00280686 | 0.00279146 | 0.591766 | 0.597581 |
| 2018 | 0.00320516 | 0.00308768 | 0.639321 | 0.621408 |
| 2019 | 0.00347760 | 0.00351399 | 0.669112 | 0.667726 |
| 2020 | 0.00351243 | 0.00355372 | 0.663847 | 0.654942 |
| 2021 | 0.00351189 | 0.00353140 | 0.665584 | 0.649694 |
| 2022 | 0.00353953 | 0.00353365 | 0.676735 | 0.653407 |
| 2023 | 0.00358811 | 0.00355632 | 0.691917 | 0.660931 |

Estas integrales son exposiciones a la fuerza de infección, no conteos ni porcentajes de nuevas personas infectadas. Para una mujer inicialmente susceptible y sin ninguna otra salida, el riesgo de primera infección sería `1−exp(−∫lambda_f)`. En Tr4 compiten vacunación y egreso demográfico; además hay retornos a susceptibilidad. Por eso esa conversión aislada no es la incidencia observada ni la probabilidad completa del modelo.

### Plausibilidad del efecto masculino y compensaciones

El gran coeficiente masculino no genera una fuerza de cientos por año, porque multiplica un reservorio femenino pequeño. Sin embargo, **su efecto epidemiológico sigue siendo grande**: `Im` pasa del 5 % al 33.32 % en M1-B y al 32.31 % en M3 al cierre de 2023. El flujo bruto masculino de infección en 2023 equivale a 0.4631 y 0.4482 eventos por hombre-año normalizado, respectivamente; la recuperación aporta 0.4498 y 0.4376. Son eventos con posible reinfección, no porcentajes de personas únicas.

Como control de orden de magnitud, si se congelaran las fuerzas y egresos de un instante, la ecuación masculina tendría equilibrio `Im/Nm=lambda_m/(lambda_m+gamma_m+dm)`. La prevalencia elevada es, por tanto, consistente con la fuerza efectiva calculada; no es un error de interpretación exclusivo del número beta.

El metaanálisis de Bruni y colaboradores estima prevalencia genital masculina de HPV16 de 5 % (IC 95 %: 4–7 %) en poblaciones generales de hombres de 15 años o más. El 32–33 % de Tr4 merece una justificación fuerte para **HPV16**, aun reconociendo heterogeneidad geográfica, etaria y de muestreo. Ese intervalo global no es una cota dura para México ni una medición longitudinal del periodo auditado. Tampoco debe confundirse prevalencia de cualquier HPV con HPV16. [Bruni et al., estudio y metaanálisis](https://www.sciencedirect.com/science/article/pii/S2214109X23003054).

Al cierre de 2023, `Bf` es solamente 0.3846 % y 0.3935 %. La razón entre prevalencias masculina y femenina infecciosa alcanza 86.64 y 82.11, incluso incluyendo ambas lesiones en la femenina. Vacunación, recuperación, egresos y coeficientes diferentes pueden producir asimetría; los resultados disponibles no justifican por sí mismos esta magnitud. La ausencia de observaciones masculinas impide comprobarla con SICAM.

Los diagnósticos locales **ya archivados**, sin recalcular sensibilidad, muestran cosenos entre columnas del Jacobiano ponderado de `beta_f` y `beta_m` de 0.999626 y 0.999687. Sus números de condición son aproximadamente 1163 y 1385, dependientes de la escala usada. Documentan compensación práctica local, no una prueba de no identificabilidad estructural. En M3, el coseno `a2–b2≈0.408` no excluye compensaciones no lineales o con otras tasas. La dependencia de los resultados respecto de `Im0=0.05` continúa sin cuantificarse en esta auditoría.

**Clasificación:** fórmulas y efecto numérico, **plausible** internamente; betas como tasas poblacionales interpretables e inferencia sobre cambios reales, **requiere justificación**; reservorio masculino HPV16 y asimetría final, **potencialmente problemático**. La convergencia no resuelve estas objeciones.

## 4. Progresión, tiempos y riesgos competitivos

### Transiciones que realmente representan las ecuaciones

| Estado de partida | Progresión | Salidas competidoras antes de la primera transición |
|---|---|---|
| If | PL·If hacia L | gamma_f·If hacia Sf; df·If fuera del sistema |
| L | PH·L hacia H | r_I·L hacia If; df·L fuera del sistema |
| H | PrC·H hacia Cf | r_L·H hacia L; df·H fuera del sistema |

`L→If` y `H→L` son regresiones de lesión; no equivalen a eliminación de HPV. `Cf` sólo sale por `d·Cf`; no tiene una transición de curación o tratamiento separada.

Para alguien que ocupa un estado el 1 de enero, sin contar posteriores reingresos, definimos `p` como progresión y `r` como recuperación/regresión competidora. En cada año auditado `p,r` son constantes y `df(u)=df(0)+s·u`, conservando las interpolaciones y cierres del experimento. Entonces:

\[
S(u)=\exp[-(p+r+d_f(0))u-\tfrac12s u^2],\quad
F_{prog}(1)=\int_0^1pS(u)du,
\]
\[
F_{comp}(1)=\int_0^1rS(u)du,\quad
F_{demo}(1)=\int_0^1d_f(u)S(u)du,
\quad F_{prog}+F_{comp}+F_{demo}+S(1)=1.
\]

Se respetan las tasas de cada año hasta su cierre por la izquierda. La media local `tau=1/[p+r+df(0)]` es un **tiempo característico con riesgos congelados al inicio del año**; no es una media exacta bajo cambios futuros de calendario. `1/p` sería el tiempo de un reloj aislado de progresión; tampoco es el tiempo observado hasta CC en una mujer, ni la duración total de infección incluyendo lesiones y retornos.

### Probabilidades calculadas

Todas las probabilidades están en porcentaje y corresponden a la **primera salida** en un año; no al estado final después de retornos. Las filas 2016 y 2019 representan el inicio de cada bloque, pero incluyen el calendario demográfico de ese año. El CSV conserva los ocho años para ambos modelos.

| Modelo, año | Transición | Tasa p, años⁻¹ | tau local, años | Progresión, % | Recuperación/regresión, % | Egreso, % | Sin salida, % |
|---|---|---:|---:|---:|---:|---:|---:|
| M1-B, 2016 | If→L | 2.449667 | 0.3132 | 73.567 | 21.623 | 0.707 | 4.104 |
| M1-B, 2016 | L→H | 0.066077 | 2.4419 | 5.422 | 26.256 | 1.939 | 66.383 |
| M1-B, 2016 | H→Cf | 0.843277 | 0.9202 | 51.420 | 13.415 | 1.440 | 33.725 |
| M1-B, 2019 | If→L | 2.449667 | 0.3131 | 73.541 | 21.615 | 0.747 | 4.098 |
| M1-B, 2019 | L→H | 0.066077 | 2.4348 | 5.418 | 26.240 | 2.053 | 66.289 |
| M1-B, 2019 | H→Cf | 0.843277 | 0.9192 | 51.392 | 13.408 | 1.523 | 33.677 |
| M3, 2016 | If→L | 1.990994 | 0.3657 | 68.082 | 24.620 | 0.806 | 6.492 |
| M3, 2016 | L→H | 0.057451 | 2.4945 | 4.733 | 26.362 | 1.947 | 66.958 |
| M3, 2016 | H→Cf | 0.714415 | 1.0440 | 45.963 | 14.154 | 1.519 | 38.364 |
| M3, 2019 | If→L | 2.238923 | 0.3352 | 71.240 | 22.910 | 0.792 | 5.059 |
| M3, 2019 | L→H | 0.064605 | 2.4435 | 5.301 | 26.258 | 2.054 | 66.387 |
| M3, 2019 | H→Cf | 0.803378 | 0.9542 | 49.773 | 13.630 | 1.548 | 35.048 |

No existe una probabilidad del 245 % porque `PL=2.45`. La competencia produce aproximadamente 74 % de primeras salidas a L durante un año en M1-B. Tampoco corresponde dividir un riesgo acumulado de varias décadas por su duración para obtener `PrC`.

### Contraste epidemiológico, con límites de transportabilidad

**If→L: potencialmente problemático como progresión de toda infección HPV16.** El 68–74 % de primera progresión en un año es elevado y deja poca salida directa por recuperación. Podría corresponder a una población seleccionada con infección persistente o a un estado distinto de infección general, pero esa no es una interpretación demostrada para `If`. Winer y colaboradores observaron lesiones citológicas cervicales acumuladas en 47.2 % a 36 meses después de infección incidente por HPV en universitarias. Incluye diferentes genotipos y el desenlace SIL no es exactamente la transición If→LSIL de Tr4; sirve de contraste, no de límite ni de estimador intercambiable. [Winer et al., cohorte prospectiva](https://pubmed.ncbi.nlm.nih.gov/15688287/).

**L→H: requiere justificación.** El riesgo de primera progresión de aproximadamente 4.7–5.4 % en un año no es por sí solo una señal extrema, pero no puede aceptarse sin conocer edad, genotipo, persistencia, grado histológico y tratamiento de las mujeres que representa `L`. La regresión modelada a `If` es alrededor de 26 % en un año. En adolescentes con LSIL, Moscicki y colaboradores encontraron 61 % de regresión a 12 meses, definida mediante citologías normales consecutivas. La población y la definición difieren, y regresar a `If` no garantiza normalidad citológica observada. El contraste exige revisar también el condicionante `r_I`, no atribuir toda discrepancia a `PH`. [Moscicki et al., seguimiento de LSIL](https://pubmed.ncbi.nlm.nih.gov/15530628/).

**H→CC: potencialmente problemático y prioritario.** Un 46–51 % de primera progresión a CC en un año exige evidencia muy específica si `H` representa HSIL general. Como contraste, McCredie y colaboradores estimaron 31.3 % de CC acumulado a 30 años en mujeres con CIN3 manejado sólo con biopsia limitada; las tratadas adecuadamente tuvieron riesgo mucho menor. No es una cohorte exclusiva de HPV16 ni HSIL citológica, y no proporciona una cota universal anual. Aun así, el contraste hace insuficiente aceptar las tasas actuales como progresión biológica poblacional sin aclarar la composición de `H`. [McCredie et al., cohorte de CIN3](https://pubmed.ncbi.nlm.nih.gov/18407790/).

La persistencia importa: en una cohorte de mujeres HPV-positivas de 30–65 años, Demarco y colaboradores encontraron un riesgo de CIN3+ a siete años de 22 % para HPV16. CIN3+ no es CC ni LSIL y ese riesgo no debe asignarse a PL, PH o PrC; ilustra por qué genotipo, persistencia y selección clínica deben acompañar cualquier comparación. [Demarco et al., historia natural por genotipo](https://pubmed.ncbi.nlm.nih.gov/32510043/).

En M3, `b2` cambia simultáneamente tres transiciones biológicamente distintas. No existe en los resultados evidencia que explique un aumento biológico común de 12.45 % justo en 2019. Cambios de detección, composición de pacientes o manejo podrían influir en tasas efectivas, pero **no están representados ni identificados separadamente** por este ajuste.

## 5. Trayectorias de los ocho compartimentos

Valores por cada 100 000 personas del mismo sexo. Los rangos se obtuvieron de la malla guardada y el cierre incluye todo 2023.

| Estado | M1-B: rango 2016–2023 | M1-B: cierre 2023 | M3: rango 2016–2023 | M3: cierre 2023 |
|---|---:|---:|---:|---:|
| Sf | 8 809.93–96 952.23 | 14 221.17 | 8 816.43–96 892.70 | 14 237.08 |
| Vf | 2 777.56–90 767.89 | 85 313.33 | 2 777.56–90 735.51 | 85 287.56 |
| If | ≈0–61.75 | 53.71 | ≈0–75.86 | 57.80 |
| L | 218.02–312.28 | 312.28 | 263.53–320.41 | 316.36 |
| H | 5.19–18.61 | 18.61 | 11.06–19.32 | 19.32 |
| Cf | 31.80–80.89 | 80.89 | 31.80–81.88 | 81.88 |
| Sm | 66 677.45–95 000.00 | 66 677.45 | 67 693.05–95 000.00 | 67 693.05 |
| Im | 5 000.00–33 322.55 | 33 322.55 | 5 000.00–32 306.95 | 32 306.95 |

**Sf y Vf.** La caída de `Sf` y el crecimiento de `Vf` dominan la redistribución femenina. `Vf` alcanza su máximo al inicio de 2020: 90.77 % y 90.74 %, y luego disminuye hasta aproximadamente 85.3 %. La casi igualdad entre modelos indica que esta característica depende principalmente de entradas y condicionantes comunes, no del factor de progresión de M3. No se dispone aquí de prevalencia vacunal poblacional comparable que la confirme.

**If.** Crece desde casi cero, alcanza máximos cercanos a 2017.33–2017.34 y permanece pequeño. Su reducido tamaño no implica una población femenina libre de HPV: las lesiones pertenecen al reservorio transmisible. El recambio rápido por PL y el retorno desde L explican matemáticamente parte de ese tamaño pequeño.

**L.** M1-B presenta un descenso inicial y crecimiento posterior; M3 mantiene una reserva inicial mayor y alcanza un máximo interior cercano a 2019.42. Los estados del mismo orden y las diferentes combinaciones `L0–PH` pueden sostener entradas a HSIL similares. No existe medición longitudinal de prevalencia de L que confirme una trayectoria sobre la otra.

**H.** Crece hasta aproximadamente 19 por 100 000. Un stock pequeño puede generar miles de entradas anuales a CC cuando PrC es grande. La coherencia aritmética no resuelve la plausibilidad de esa progresión ni la equivalencia HSIL citológica–estado H.

**Cf.** Aumenta de 31.8 a aproximadamente 81 por 100 000 porque la entrada desde H supera la salida `d·Cf`. Por ejemplo, en 2023 M1-B tiene entrada normalizada `0.000155486` y mortalidad integrada `0.000101120`; M3 tiene `0.000154623` y `0.000102567`. Su diferencia explica el crecimiento del estado, sin confundirlo con nuevos casos. La salida `d≈0.129–0.133` años⁻¹ corresponde a un tiempo local de permanencia de aproximadamente 7.5–7.7 años bajo un reloj congelado, no a una estimación validada de supervivencia.

En las ecuaciones, Cf retiene a mujeres hasta el fallecimiento, incluso después de los 49 años, y no distingue curación, tratamiento ni supervivientes. Sigue formando parte de `Nf` en la fuerza masculina. Si Cf significa mujeres vivas con antecedente de CC, la ausencia de salida por curación tiene una interpretación distinta que si significa CC activo. Falta establecer cuál es la interpretación válida. Además, el componente `muC` procede de un cociente de muertes sobre prevalencia a cinco años; ese cociente no es automáticamente un riesgo instantáneo de muerte de una cohorte ni una inversa de supervivencia media.

**Sm e Im.** La caída de Sm y aumento de Im son complementarios y conservan el total masculino. La recuperación y las nuevas infecciones casi se compensan al final del periodo, manteniendo una infección masculina elevada. La interpretación HPV16 de esa magnitud es la principal objeción epidemiológica de estas trayectorias masculinas, aunque el balance sea correcto.

### Particularidad de la agregación vacunal

El calendario aprobado aplica una sola vez el peso del quinquenio:

\[
k_{eff}=\omega[-\log(1-c)],\qquad \omega=P15\_19_f/Nf_{datos}.
\]

No se encontró aplicación doble del peso ni de la eficacia vacunal en esa tasa. Pero existen **dos interpretaciones diferentes** que conviene distinguir. En un reloj homogéneo aislado con tasa `k_eff`, la probabilidad anual es `1−(1−c)^omega`. Si una fracción fija `omega` de una población inicial fuese elegible y recibiera una cobertura `c` una sola vez, la fracción alcanzada sería `omega·c`. La igualdad entre ambas no se cumple en general.

| Año | Cobertura de entrada c | omega | k_eff, años⁻¹ | Reloj homogéneo aislado, % | Cohorte elegible una vez, % |
|---|---:|---:|---:|---:|---:|
| 2016 | 0.9836 | 0.167323 | 0.687776 | 49.73 | 16.46 |
| 2017 | 0.9921 | 0.166025 | 0.803707 | 55.23 | 16.47 |
| 2018 | 0.9884 | 0.164555 | 0.733382 | 51.97 | 16.26 |
| 2019 | 0.9700 | 0.162792 | 0.570838 | 43.49 | 15.79 |

Esta tabla es una comparación algebraica de interpretaciones; **no sustituye el calendario, no incorpora competidores y no es una simulación alternativa**. El flujo real guardado de vacunación en 2016 es `∫k_eff Sf dt≈0.4834` en ambos modelos, equivalente al 48.34 % de la población femenina normalizada. La operación aprobada convierte la cobertura por cohorte en una tasa que actúa sobre todo Sf; sin estados etarios no se sigue explícitamente qué mujeres conservan la elegibilidad. Interpretarla como cobertura individual de una cohorte fija necesita justificación.

Además, una mujer de Vf que se infecta pasa a If y al recuperarse llega a Sf. Por ello Vf no equivale exactamente a todas las mujeres que alguna vez recibieron vacuna; hay pérdida del estado de vacunada por ese recorrido aunque no exista una transición explícita de pérdida de inmunidad. No debe compararse Vf sin más con una encuesta de antecedente de vacunación.

**Clasificación:** cálculo conforme al calendario autorizado, **plausible** internamente; transporte de cobertura por cohorte a vacunación homogénea y acumulación poblacional superior al 90 %, **potencialmente problemático**. No se atribuye causalmente la beta masculina ni el resto de las discrepancias a este mecanismo sin evidencia adicional.

## 6. Positividad, continuidad y coherencia de flujos

Se reutilizaron los proveedores originales de parámetros y las ocho derivadas. Se bloquearon las funciones de simulación, `solve_ivp` y `least_squares` de los módulos utilizados. Los estados se conservaron tal como estaban guardados.

En la demografía diferenciada, las entradas efectivas son `Af=df(Nf−Cf)+dCf` y `Am=dmNm`. Así, la conservación por sexo es una identidad de las ecuaciones, a pesar de que Cf tenga un egreso diferente. También se verificó:

\[
B_f'=q_f-\gamma_f I_f-d_fB_f-P_{rC}H.
\]

PL, PH y las regresiones internas se cancelan en esta identidad, pero afectan después la composición de Bf y sus salidas. No se deduce de esa cancelación que las progresiones sean irrelevantes para la transmisión.

| Comprobación sobre datos guardados | M1-B | M3 |
|---|---:|---:|
| Estados finitos y no negativos en malla | Sí | Sí |
| Máximo error de suma poblacional por sexo | 1.33e-15 | 2.00e-15 |
| Máximo error de suma de derivadas por sexo | 1.70e-16 | 1.90e-16 |
| Máximo error de identidad de Bf | 9.22e-19 | 8.67e-19 |
| Diferencia entre extremos de acumuladores y CSV anual, casos | 0 | 0 |
| Máxima diferencia de Simpson sobre estados guardados frente a incidencia anual, casos | 0.0000316 | 0.0000364 |
| Máximo error de integral de derivada frente a cambio de estado, fracción | 2.01e-10 | 2.32e-10 |

Las diferencias de Simpson son errores de cuadratura sobre una malla finita, no nuevos errores de LSODA. Los archivos históricos de precisión registran integraciones LSODA con `rtol=1e-11`, `atol=1e-14` y diferencias máximas de cuadratura normalizada de aproximadamente `2.3e-14`. La auditoría no repitió esas integraciones. El archivo denso contiene una sola trayectoria y los cambios de 2019 alteran tasas, no reinicializan estados; el diagnóstico histórico registra continuidad exacta en 2022. No se observa evidencia numérica de saltos artificiales de poblaciones.

Se comprobaron los mismos 31 datos observados y los ocho denominadores frente a las entradas actuales, los condicionantes comunes y los nodos demográficos y vacunales archivados. Las probabilidades de primera salida suman uno con error inferior a `1e-12`. Los SHA-256 de **260 archivos de fuentes y de los dos directorios históricos** permanecieron iguales antes y después de los cálculos. El alcance del inventario está explícito en `source_sha256.json`; no se presenta como un inventario de todo el proyecto.

**Clasificación:** positividad, conservación y coherencia de los flujos, **plausible** en sentido matemático. Estas comprobaciones no validan la interpretación biológica de las tasas ni el proceso de registro.

## 7. COVID-19, observación y ponderación temporal

Se conservan los pesos científicos 1.0 para 2016–2019, 0.3 para 2020–2021 y 1.5 para 2022–2023, con normalización por indicador. **No son probabilidades de detección ni estimaciones de subregistro.** Todos los años forman parte de ambas calibraciones: el ajuste es descriptivo y no existe validación temporal independiente.

Existe respaldo externo para considerar una alteración de la atención. Cruz-Valdez y colaboradores analizaron registros administrativos mexicanos de servicios para población sin seguridad social en 2017–2021. Documentaron interrupciones de citología y colposcopia, con reducción de citologías positivas y recuperación parcial posterior. Esa evidencia apoya la plausibilidad del mecanismo de detección; no demuestra su magnitud en estos 31 conteos, no establece especificidad HPV16 y no fundamenta numéricamente los pesos 0.3 o 1.5. [Cruz-Valdez et al., interrupción del programa de prevención de CC](https://www.frontiersin.org/journals/oncology/articles/10.3389/fonc.2023.1008560/full).

En las soluciones congeladas, las fuerzas de infección femeninas permanecen casi estables durante 2020–2021 y los estados de lesión no tienen un colapso comparable al de los registros. Por ejemplo, en 2020 se predicen 13 473 y 13 636 casos de HPV femenino, frente a 6 686 observados; para HSIL, 4 694 y 4 832 frente a 2 231. La ponderación disminuye la penalización de esas diferencias, pero **no añade un proceso de detección al modelo**. No puede interpretarse la diferencia modelo–dato como casos omitidos demostrados.

La recuperación de registros de 2022–2023 podría mezclar recuperación de servicios, diagnóstico diferido, variaciones del denominador y cambios biológicos. La evidencia consultada no permite separar esos componentes para esta serie. Tampoco identifica un cambio biológico común en 2019 ni demuestra que las progresiones deban variar.

**Clasificación:** hipótesis cualitativa de alteración de servicios, **plausible** por evidencia externa; tamaño del subregistro, recuperación de detección y vínculo exacto con SICAM, **requiere justificación**. Atribuir las tasas estimadas o los residuos exclusivamente a COVID-19 sería **potencialmente problemático**.

## 8. Evaluación comparativa y evidencia que falta

### Clasificación integrada

| Aspecto | Clasificación | Fundamento y límite |
|---|---|---|
| Integridad numérica y conservación | **Plausible** | Comprobaciones sobre estados, derivadas y acumuladores; no equivalen a validación clínica |
| CI no negativas y balances | **Plausible** | Admisibles algebraicamente |
| If0≈0 como situación poblacional literal | **Potencialmente problemático** | Prácticamente toda la infección femenina inicial queda en lesiones; compatible con compensación CI–tasas |
| L0 y H0 como prevalencias poblacionales | **Requiere justificación** | No hay prevalencias observadas compatibles que las confirmen |
| Vf0, Cf0 e Im0 condicionados | **Requiere justificación** | Referencias preliminares; incertidumbre no propagada |
| Transporte entre escala demográfica y Pob_F | **Requiere justificación** | Universos diferentes; sin comprobación de representatividad |
| Betas como parámetros poblacionales | **Requiere justificación** | No son probabilidades por pareja; fuerte compensación local |
| Prevalencia masculina final y asimetría entre sexos | **Potencialmente problemático** | 32–33 % HPV16 y razón de prevalencias >80; sin datos masculinos de contraste locales |
| If→L | **Potencialmente problemático** | 68–74 % de primera progresión anual para un estado interpretado como infección general |
| L→H y regresión condicionada de L | **Requiere justificación** | Riesgo y duración requieren población, grados y manejo comparables |
| H→CC | **Potencialmente problemático** | 46–51 % de primera progresión anual; fuerte tensión con HSIL general |
| Cambio común de progresiones b2 | **Requiere justificación** | Mejora descriptiva no demuestra cambio biológico compartido |
| Acumulación en Cf | **Requiere justificación** | Coherente con flujos; definición de CC activo/antecedente y mortalidad no resueltas |
| Agregación vacunal y Vf>90 % | **Potencialmente problemático** | Reloj homogéneo y cobertura de cohorte no son equivalentes; sin validación poblacional |
| Operador incidencia biológica–registro SICAM | **Requiere justificación** | Flujos brutos con posibles reingresos frente a definición operativa no verificada |
| Alteración de detección en COVID-19 | **Plausible** como hipótesis | Evidencia de servicios mexicanos; sin magnitud específica para esta serie |
| Unicidad o identificación de parámetros | **Requiere justificación** | Convergencia y rango local no demuestran identificación epidemiológica |

### Información necesaria para juzgar plausibilidad, por prioridad

1. **Definiciones y denominadores del registro.** Fuente de cada conteo, cobertura institucional y etaria, primeras detecciones frente a personas nuevas, repetición de pruebas, atribución HPV16 y diferencia entre citología e histología. Se necesitan volúmenes anuales de pruebas, personas examinadas, positivos, derivaciones y confirmaciones, especialmente en 2020–2023. Sin ellos no puede validarse la igualdad entre cada flujo biológico y cada conteo.
2. **Definición clínica de H y riesgo de CC.** Distribución CIN2/CIN3, HPV16, edad, persistencia y manejo. Hace falta evidencia que permita interpretar un riesgo cercano a 50 % en un año o reconocer que el estado no representa HSIL general. También deben documentarse las salidas de tratamiento implícitas, si se consideran absorbidas en regresión.
3. **Vacunación a escala poblacional.** Definición de cobertura de entrada, dosis/esquema completo, denominador elegible, edades, campañas y antecedentes de vacunación; interpretación de `quinquenio_15_19` al actuar sobre todo Sf. Esto es una revisión de significado, no autorización para cambiar el calendario.
4. **Prevalencias HPV16 por sexo y estados iniciales.** Mediciones mexicanas comparables en 2016–2023, con lesión/no lesión, edad y métodos de prueba. Recuperar R521/R522/R523 completas y establecer qué referencia mide exactamente If, Bf, L o H. El metaanálisis masculino es un contraste externo útil, no reemplaza evidencia local.
5. **Historia natural y salidas condicionadas.** Progresión y regresión con riesgos competitivos, heterogeneidad por persistencia y tratamiento; significado de recuperación molecular y de retornos a Sf. La plausibilidad de PL/PH/PrC depende también de gamma y regresiones fijadas, no sólo de las tasas libres.
6. **CC y mortalidad.** Prevalencia de CC activo frente a supervivientes con antecedente, edades incluidas, estadio y tratamiento; fundamento del cociente utilizado como mortalidad. Es necesaria para juzgar Cf y su permanencia, aunque la incidencia anual se ajuste.

### Conclusión sobre M1-B frente a M3

M3 obtiene `J_bal=0.132491`, frente a `0.135053` de M1-B: mejora descriptiva ponderada de aproximadamente 1.90 %. Su objetivo uniforme descriptivo es mayor (`0.227646` frente a `0.220052`), lo que recuerda que la comparación depende de los pesos autorizados. Estas cifras proceden de resultados congelados; no se usaron para seleccionar una nueva solución.

M3 reduce PL y PrC, principalmente en el primer bloque, y aumenta las reservas iniciales de lesión. H0 pasa de 5.19 a 11.06 por 100 000 mujeres, mientras la transmisión masculina inicial baja de 175.85 a 155.58. Es una redistribución entre CI, transmisión y tasas compatible con las compensaciones conocidas. Aunque algunas magnitudes disminuyen, permanece una progresión H→CC cercana al 50 % en un año y una prevalencia masculina final superior al 32 %.

**Los dos modelos conservan objeciones epidemiológicas importantes y comunes.** La auditoría no aporta evidencia suficiente para declarar que M3 sea biológicamente más válido, que sus factores temporales representen cambios reales o que M1-B quede validado por ser más parsimonioso. La comparación queda abierta hasta revisar el significado de los estados, los calendarios y las observaciones, con especial prioridad en H→CC, la infección masculina y la agregación vacunal. No se implementan cambios científicos ni se formula una nueva calibración.

## 9. Archivos de la auditoría

Dentro de [`audit_20261109_34f12ab0`](../results/tr4_epidemiological_plausibility/audit_20261109_34f12ab0/):

| Archivo | Contenido |
|---|---|
| `initial_conditions.csv` | CI, estado estimado/condicionado, escala por sexo y equivalentes femeninos |
| `parameters.csv` | Tasas por bloque y condicionantes, con nodos 2016, 2019 y 2023 |
| `forces.csv` | Fuerzas iniciales, extremos de malla, integrales y cierres por año |
| `first_exit_probabilities.csv` | 48 combinaciones modelo–año–estado, tiempos locales y probabilidades competidoras |
| `compartments.csv` | Rangos, estados iniciales y cierre de 2023; máximos en 2024.0 significan cierre, no análisis de 2024 |
| `annual_flows.csv` | Flujos epidemiológicos y salidas, cuadraturas y contraste con incidencias guardadas |
| `vaccination_aggregation.csv` | Diferencia algebraica entre reloj homogéneo y cobertura de cohorte |
| `initial_diagnostics.csv` | Entradas iniciales a If y cota algebraica condicionada de LSIL |
| `numerical_checks.json` | Comprobaciones, bloqueo de optimización/integración e integridad histórica |
| `summary.json` | Estimaciones y diagnósticos archivados utilizados |
| `source_sha256.json`, `provenance.json` | Inventario de archivos verificados, procedencia y huella del script |

Para reproducir sólo los diagnósticos, desde la raíz del proyecto: `.venv\Scripts\python.exe examples\audit_tr4_epidemiological_plausibility.py`. Cada ejecución crea un directorio nuevo; no ejecuta calibraciones ni una nueva solución de las ecuaciones.
