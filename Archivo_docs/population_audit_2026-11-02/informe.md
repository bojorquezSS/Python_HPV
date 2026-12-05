# Auditoría de conservación poblacional: Tr4, Tr6 y Tr8

Fecha: 02/11/2026. Diagnóstico matemático y numérico de HPV y CC. No se modificaron ecuaciones, parámetros, condiciones iniciales, vacunación, omega ni R0. No se ejecutó reconstrucción retrospectiva ni se implementaron las alternativas propuestas.

## 1. Hallazgo principal y alcance

Los flujos epidemiológicos internos se cancelan correctamente en los tres modelos. Las poblaciones iniciales por sexo son 1 y todos los estados simulados son finitos y no negativos. Sin embargo, la parametrización vigente no impone flujo neto demográfico nulo: se observa crecimiento sostenido seguido de descenso, con máximos de aproximadamente 1,06996 en mujeres y 1,09896 en hombres. No aparecen oscilaciones repetidas alrededor de 1. No se asigna un umbral de aceptación a estas desviaciones.

Se ejecutaron las funciones originales `simulate` entre 2016 y 2040, mediante RK4 con pasos de 0,1, 0,05 y 0,025 años. Se respetó su separación de intervalos en cambios anuales y su evaluación por la izquierda de la última etapa. Las cifras descriptivas siguientes corresponden a la malla de 0,025 años; los máximos y fechas son aproximaciones sobre esa malla.

Se reprodujo `historical_then_fixed`, caso 0, para Tr4, Tr6 y Tr8, más el caso 4 previamente documentado de Tr8 para incluir vacunación masculina activa. Las selecciones de omega se recuperaron de `docs/tr6_figures/validation.json`, `docs/tr8_figures/validation.json` y `docs/tr8_figures/case_4/validation.json`: A16, alpha=0,01, variante central, fuente group; omega=0,10302999672324445 año⁻¹. Este alpha corresponde a la selección preexistente de protección, **no** a una tolerancia poblacional. No faltaron parámetros para estos escenarios. No existe una selección universal predeterminada de omega: los resultados se limitan a las referencias registradas.

Las betas se obtuvieron con los modos existentes `tr4_calculated`, `tr6_calculated` y `tr8_calculated`, referidos a las CI fijas de 2016. Constituyen parametrización provisional de los ejemplos, no una calibración epidemiológica validada.

## 2. Tr4: derivación algebraica

Los estados femeninos son Sf, Vf, If, L, H y Cf; los masculinos son Sm e Im:

\[
N_f=S_f+V_f+I_f+L+H+C_f,\qquad N_m=S_m+I_m.
\]

La tabla enumera cada transferencia interna. Cada flujo tiene un término negativo en su origen y otro positivo en su destino, por lo que su contribución al total de su sexo es cero.

| Transferencia | Flujo |
|---|---|
| Sf → Vf | k_f Sf |
| Sf → If | λ_f Sf |
| Vf → If | λ_f(1−eV)Vf |
| If → Sf | γ_f If |
| If → L | PL If |
| L → If | r_I L |
| L → H | PH L |
| H → L | r_L H |
| H → Cf | PrC H |
| Sm → Im | λ_m Sm |
| Im → Sm | γ_m Im |

En particular, progresar a CC **no** retira a la mujer de Nf. La salida real se produce con d Cf. Las fuerzas de infección implementadas son λ_f=β_f Im/Nm_safe y λ_m=β_m(If+L+H)/Nf_safe; Cf participa en Nf pero no en el numerador infeccioso.

Ingresan Af en Sf y Am en Sm. Egresan df por cada uno de Sf,Vf,If,L,H; d por Cf; dm por cada estado masculino. Al sumar:

\[
\begin{aligned}
\dot N_f&=A_f+\underbrace{[-k_fS_f+k_fS_f]}_0
+\underbrace{[-\lambda_fS_f-\lambda_f(1-eV)V_f+
\lambda_f(S_f+(1-eV)V_f)]}_0\\
&\quad+\underbrace{[\gamma_f I_f-\gamma_f I_f]}_0
+\underbrace{[-PL I_f+PL I_f+r_I L-r_I L-PH L+PH L+r_L H-r_L H-PrC H+PrC H]}_0\\
&\quad-d_f(S_f+V_f+I_f+L+H)-dC_f\\
&=\boxed{A_f-d_fN_f-(d-d_f)C_f},\\
\dot N_m&=A_m+\underbrace{[-\lambda_mS_m+\lambda_mS_m]}_0
+\underbrace{[\gamma_m I_m-\gamma_m I_m]}_0-d_m(S_m+I_m)\\
&=\boxed{A_m-d_mN_m}.
\end{aligned}
\]

La implementación usa `J_df=df`, `J_dm=dm`, `J_d=d` directamente como tasas anuales. `src/hpv/parameters/demography.py:417–456`, reutilizado por `hpv.data`, y el original `Matlab/9 - Parametrización Revisada/main_BD_ParamRev2016_2040.m:601–605` coinciden en:

\[
d_m=O_m+m_m,\quad d_f=O_f+m_f-m_C,\quad
d=(m_f^*-m_C^*)+\mu_C.
\]

La notación de la solicitud m_fA_s y m_CA_s corresponde aquí a las claves `mfAs` y `mCAs`: mortalidades de mujeres de 15 años o más, no productos por Af. Las tasas mf y mC se refieren a 15–49 años. mC y mCAs son mortalidades poblacionales por CC; muC aproxima mortalidad entre diagnosticadas mediante muertes GLOBOCAN/prevalencia a cinco años. Se resta el componente poblacional por CC y se incorpora muC una sola vez en d. Esta construcción requiere revisión epidemiológica de denominadores y edades, pero no se altera en la auditoría.

Of representa egreso al cumplir 50 años. Cf conserva a las mujeres hasta el fallecimiento, incluso después de 49 años; no contiene Of ni df adicionales. Por ello Nf combina compartimentos de 15–49 años con un reservorio de CC que puede incluir edades mayores. No debe interpretarse automáticamente como la fracción estricta de mujeres de 15–49 años en cada fecha.

**Diferencia histórica relevante:** `Matlab/10 - Trs/mod_Tr4HPV.m:76–78` usa `abs(Jd)/Nf_safe`, `abs(Jdf)/Nf_safe` y `abs(Jdm)/Nm_safe`. Python vigente usa tasas directas, según la formulación corregida ya documentada. Esta auditoría evalúa Python; no afirma equivalencia con esas ecuaciones MATLAB antiguas. Reintroducir la división cambiaría el balance, no sería una corrección numérica.

### Conservación exacta

Am=dm Nm es suficiente para que la suma masculina sea constante. Para conservar exactamente Nf se requiere:

\[
\boxed{A_f=d_f(N_f-C_f)+dC_f=d_fN_f+(d-d_f)C_f}.
\]

Estas igualdades deben cumplirse en todo instante, no únicamente en t=0. Si las CI suman 1, garantizan poblaciones iguales a 1. En la superficie Nf=Nm=1, las condiciones son Am=dm y Af=df+(d−df)Cf. Un ingreso femenino prescrito solamente por el calendario no garantiza conservación para cualquier trayectoria de Cf. Af=df es suficiente en ausencia de CC; con Cf positivo solo lo es si d=df. Igualar esas tasas borraría diferencias epidemiológicas y de edad que aquí son deliberadas.

La representación equivalente masculina, con tasas variables, es
\(N_m(t)=e^{-D_m(t)}[N_m(0)+\int_0^t e^{D_m(s)}A_m(s)\,ds]\), con \(D_m(t)=\int_0^t d_m(s)\,ds\). Explica la independencia de Nm respecto a vacunación e infección, y permite deriva suave sin oscilaciones. Para mujeres hay además el forzamiento −(d−df)Cf.

## 3. Tr6: pérdida de protección femenina

Tiene los mismos ocho estados, totales, entradas y egresos que Tr4. Agrega +omega Vf a Sf y −omega Vf a Vf: su suma es cero. Todas las transferencias de la tabla anterior permanecen y se cancelan. Por tanto:

\[
\dot N_f=A_f-d_f(N_f-C_f)-dC_f,\qquad
\dot N_m=A_m-d_mN_m.
\]

La pérdida de protección modifica los compartimentos y puede modificar Cf; afecta indirectamente el total femenino a través del egreso diferenciado de CC. No crea ni elimina población directamente. Nm coincide con Tr4 cuando comparte sus parámetros demográficos y total inicial.

## 4. Tr8: vacunación de ambos sexos

Los estados femeninos son los mismos. Los masculinos son Sm, Vm e Im, con Nm=Sm+Vm+Im. A las cancelaciones de Tr6 se añaden las parejas masculinas −k_m Sm/+k_m Sm, +omega Vm/−omega Vm y −λ_m(1−eV)Vm/+λ_m(1−eV)Vm. La recuperación Im → Sm también se cancela. Sm,Vm,Im comparten dm:

\[
\dot N_f=A_f-d_f(N_f-C_f)-dC_f,\qquad
\dot N_m=A_m-d_m(S_m+V_m+I_m)=A_m-d_mN_m.
\]

Caso 0: Vm0=0 y k_m=0, por lo que Tr8 reproduce Tr6 para los estados compartidos. Caso 4: vacunación masculina activa según el calendario existente; cambia la distribución masculina y la transmisión, pero no la ecuación de Nm. Su pequeño efecto en Nf ocurre mediante Cf, no por una pérdida de cancelación.

### Condiciones iniciales

Los tres modelos comparten Sf=0,9409056042577931; Vf=0,027775595742206824; If=0,024; L=0,0062832; H=0,0007176; Cf=0,000318; Sm=0,95; Im=0,05. Tr8 agrega Vm=0. Las sumas efectivas son Nf(0)=Nm(0)=1 y todos los estados son no negativos y finitos. Cada sexo se normaliza por separado; la suma conjunta es 2.

Existe una inconsistencia latente documentada en Tr8: la política original `matlab_original` define Sm=N0M−Im sin descontar Vm. Con Vm0>0 produciría Nm0=1+Vm0; actualmente Vm0=0 oculta el problema. Se conserva la política original y se reporta sin corregirla. La alternativa `population_consistent` ya existe, pero no se seleccionó automáticamente.

## 5. Resultados numéricos comparativos

Δ=N−1; desviación relativa inicial=max|N(t)−N(0)|/N(0). Como N(0)=1 en estas ejecuciones, ambos indicadores máximos coinciden numéricamente. Los porcentajes siguientes son descriptivos, sin criterio de aceptación.

| Modelo/caso | Sexo | Inicial | Mínimo | Máximo | Final | max|Δ| | Máx. cambio relativo inicial |
|---|---|---:|---:|---:|---:|---:|---:|
| Tr4/0 | F | 1 | 1 | 1,069958785 | 1,050610071 | 0,069958785 | 6,9958785 % |
| Tr4/0 | M | 1 | 1 | 1,098962066 | 1,077150585 | 0,098962066 | 9,8962066 % |
| Tr6/0 | F | 1 | 1 | 1,069956862 | 1,050606666 | 0,069956862 | 6,9956862 % |
| Tr6/0 | M | 1 | 1 | 1,098962066 | 1,077150585 | 0,098962066 | 9,8962066 % |
| Tr8/0 | F | 1 | 1 | 1,069956862 | 1,050606666 | 0,069956862 | 6,9956862 % |
| Tr8/0 | M | 1 | 1 | 1,098962066 | 1,077150585 | 0,098962066 | 9,8962066 % |
| Tr8/4 | F | 1 | 1 | 1,069957086 | 1,050608187 | 0,069957086 | 6,9957086 % |
| Tr8/4 | M | 1 | 1 | 1,098962066 | 1,077150585 | 0,098962066 | 9,8962066 % |

En todos los casos Nf crece hasta aproximadamente 2031,700 y luego disminuye; Nm crece hasta aproximadamente 2032,525 y después disminuye. Hay un cambio de signo del flujo por sexo. No hay cruces repetidos de N=1 ni evidencia de oscilación periódica. El crecimiento no es sostenido durante todo el horizonte; sí existe un tramo largo de crecimiento y otro de descenso. Estos resultados no justifican forzar oscilaciones.

![Poblaciones totales y referencia N=1](totals.png)

![Desviaciones respecto a 1](deviations.png)

Las curvas masculinas se superponen porque obedecen la misma ecuación cerrada. Las femeninas son visualmente muy próximas; los CSV y metrics.json permiten resolver sus diferencias pequeñas. Se incluyen también figuras SVG exportables.

### Flujo neto y residuos

Se distinguen Bf=Af−df(Nf−Cf)−dCf y Bm=Am−dmNm, que son las derivadas reales de los totales, de los residuos algebraicos εf=Σf rhs−Bf y εm=Σm rhs−Bm. La conservación exacta exige B=0, no solamente ε≈0.

| Modelo/caso | Bf inicial | Bf mínimo/final | Bf máximo | max|εf| | max|εm| |
|---|---:|---:|---:|---:|---:|
| Tr4/0 | 0,0099937103 | −0,0041307280 | 0,0099937103 | 4,48e−16 | 1,39e−17 |
| Tr6/0 | 0,0099937103 | −0,0041308380 | 0,0099937103 | 5,03e−16 | 1,73e−17 |
| Tr8/0 | 0,0099937103 | −0,0041308380 | 0,0099937103 | 5,03e−16 | 1,73e−17 |
| Tr8/4 | 0,0099937103 | −0,0041306925 | 0,0099937103 | 5,03e−16 | 5,29e−17 |

Bm inicial/máximo=0,0113952050 y Bm mínimo/final=−0,0049893880 en los cuatro escenarios. Los flujos se expresan en población normalizada/año. Los residuos cercanos al redondeo confirman las cancelaciones; no demuestran conservación ni son cotas del error global del integrador.

Los rangos temporales compartidos son Af∈[0,02703847;0,03346457], Am∈[0,02841698;0,03615862], df∈[0,02343727;0,02953729], dm∈[0,02476342;0,03101365] y d∈[0,12907977;0,13282496]. d supera claramente a df. Af−df varía entre −0,00249882 y 0,01002730; Am−dm entre −0,00259667 y 0,01139520. Los ingresos derivados de cohortes y los egresos estimados independientemente no están sujetos a una identidad de reemplazo.

### Comprobación numérica y estados

| Modelo/caso | max diferencia estados h=0,1 vs 0,05 | h=0,05 vs 0,025 | max diferencia totales 0,05 vs 0,025 |
|---|---:|---:|---:|
| Tr4/0 | 1,09505e−4 | 5,81808e−6 | 5,46394e−11 |
| Tr6/0 | 1,19365e−4 | 6,28129e−6 | 5,40814e−11 |
| Tr8/0 | 1,19365e−4 | 6,28129e−6 | 5,40814e−11 |
| Tr8/4 | 1,19365e−4 | 6,28129e−6 | 5,40805e−11 |

La diferencia de estados disminuye aproximadamente 19 veces al reducir el paso; la estabilidad de los totales es mucho mayor que las desviaciones demográficas observadas. Esto apoya que la deriva es propia de los balances, sin constituir una cota rigurosa de error. No se detectaron valores negativos (comparación estricta con cero) ni no finitos en ningún compartimento de la malla fina. El mínimo global es cero en Vm de Tr8 y aproximadamente 1,27e−6/1,30e−6 en los estados de Tr4/Tr6. Los mínimos individuales completos están en metrics.json. No se recortaron ni renormalizaron estados. Estas comprobaciones no garantizan positividad de todo paso interno ni de cualquier otro escenario.

## 6. Alternativas, sin implementación

| Alternativa | Ecuaciones o parámetros que cambiarían | Supuesto y efecto en los compartimentos | Equilibrio libre de enfermedad (ELÉ), R0 y mínimos cuadrados |
|---|---|---|---|
| A. Mantener referencia | Ninguno | Acepta una población abierta y variable con entradas/salidas centrales y permanencia especial en CC. Conserva las trayectorias auditadas; no garantiza cercanía a 1 con una definición aún no acordada. | No introduce cambios al ELÉ ni a R0 existente. En el ajuste posterior, interpretar la escala y evitar que las CI compensen la deriva. |
| B. Compensar egresos | Sustituir ingresos por Am(t,x)=dm(t)Nm y Af(t,x)=df(t)(Nf−Cf)+d(t)Cf, manteniendo los demás términos | Reemplazo instantáneo de toda salida por ingreso susceptible del mismo sexo. Conserva cada suma inicial; el ingreso femenino responde a CC y cambia el suministro de susceptibles y la transmisión. | Puede cambiar el ELÉ y sus derivadas. Con reemplazo proporcional existe una familia de niveles poblacionales, y debe fijarse la superficie Nf=Nm=1. Revisar F,V y R0; cambiarán potencialmente las trayectorias y el ajuste retrospectivo. |
| C. Revisar parámetros demográficos mínimos | Revisar Af,Am y/o componentes Of,Om,mf,mm,mC,mfAs,mCAs,muC con evidencia y unidades consistentes; mantener vacunación y omega | Busca coherencia entre cohortes, edades, denominadores y mortalidad. Podría reducir la deriva sin imponer reemplazo total; no garantiza conservación exacta. Cambiar egresos cambia tiempos de permanencia; cambiar ingresos modifica susceptibles. | Entradas pueden cambiar el ELÉ y su susceptibilidad efectiva; egresos también alteran V y duraciones infecciosas. Pueden cambiar R0 y la solución de mínimos cuadrados. Requiere nueva validación. |

Para B, Am=dm(t) es una entrada **prescrita por calendario**, constante solo si dm es constante, que hace invariante Nm=1 cuando Nm0=1. Para otros totales iniciales produce retorno hacia 1, no conservación de ese total inicial. En mujeres Af=df(t)+(d(t)−df(t))Cf conserva la superficie Nf=1 y depende del estado salvo casos especiales. La fórmula de reemplazo completo Af=df Nf+(d−df)Cf conserva cualquier total inicial. Un Af constante solamente puede satisfacer el balance si su egreso ponderado es constante a lo largo de la trayectoria; no hay garantía de ello. Ajustar una entrada para anular únicamente la derivada inicial no resuelve el horizonte completo.

Con coeficientes congelados, en el ELÉ sin CC los totales abiertos originales son Nf*=Af/df y Nm*=Am/dm (para tasas positivas). Con vacunación, Sf/Vf dependen de k_f y, en Tr6/Tr8, de omega; Tr8 tiene el análogo masculino. Mantener k y omega no garantiza que el ELÉ permanezca igual si cambian entradas/egresos. En casos especiales puede cancelarse una escala poblacional en R0 bajo incidencia dependiente de frecuencia, pero no puede presuponerse esa invariancia.

## 7. Revisión de la implementación de R0

No se encontró una función específica de R0 ni matrices de siguiente generación en los paquetes actuales Tr4, Tr6 y Tr8. La función existente `src/hpv/models/tr0/diagnostics.py:112` es `reproduction_number_matlab`, propia de Tr0. Usa el ELÉ de ese modelo y la expresión preservada:

\[
R_{0,Tr0}=\sqrt{
\frac{\beta_f(S_f^*+(1-eV)V_f^*)}{N_m^*d_M}
\frac{\beta_m(S_m^*+(1-eV)V_m^*)}{N_f^*(prC+\gamma_f+d_F)} }.
\]

El código conserva explícitamente la ausencia de gamma_m en el primer denominador. No se corrige ni se evalúa aquí. No debe trasladarse automáticamente a Tr4/Tr6/Tr8: estos poseen las etapas If,L,H y regresiones que afectan la duración de la infectividad femenina, y los últimos incorporan pérdida de protección.

Una revisión posterior debe definir el ELÉ y el subsistema infectado correspondiente a cada modelo, construir F y V y analizar el efecto de cualquier cambio demográfico sobre sus entradas y evaluación en el ELÉ. CC no transmite directamente, pero su mortalidad puede afectar población y reclutamiento bajo compensación. Que un parámetro afecte la trayectoria no implica por sí solo que entre en la expresión lineal de R0: debe verificarse mediante la derivación. Con parámetros anuales variables tampoco existe automáticamente un único ELÉ autónomo; hay que especificar si se estudian coeficientes congelados o una formulación no autónoma. No se recalculó ningún valor de R0.

## 8. Recomendación antes de mínimos cuadrados

Conservar estos resultados como referencia y acordar primero el significado de la población normalizada: fracción de una población de referencia abierta, o suma de estados obligatoriamente constante. La deriva observada no es una fuga de vacunación ni de pérdida de protección. No se recomienda modificar omega, vacunación o añadir oscilaciones para eliminarla.

Revisar con el asesor la mezcla de edades en Nf y la coherencia entre ingresos de 15 años, egresos de 50 años y el reservorio Cf de 15 años o más. Revisar después las fuentes y denominadores de las tasas (alternativa C). Si se exige conservación exacta, considerar explícitamente B con la condición femenina ponderada correcta y justificar epidemiológicamente el reemplazo de fallecimientos por susceptibles. No añadir Of a Cf sin cambiar primero el supuesto de permanencia en CC.

Antes de retomar mínimos cuadrados, documentar la decisión demográfica y su efecto sobre ELÉ/R0 y sobre la escala de las observaciones. Un ajuste puede absorber cambios demográficos en CI u otros parámetros y producir reconstrucciones diferentes. La cercanía a 1 de A no se declara aceptable ni inaceptable sin una justificación del objetivo científico. **Las propuestas quedan pendientes de autorización; ninguna fue implementada.**

## 9. Reproducción y artefactos

Desde la raíz del proyecto, ejecutar `.venv/Scripts/python.exe -B docs/population_audit_2026-11-02/run_audit.py` en una copia de esta carpeta sin resultados previos. El script rechaza una ejecución si metrics.json ya existe para evitar sobrescritura. Depende del entorno existente con numpy y matplotlib.

- `run_audit.py`: auxiliar de diagnóstico; cada función definida lleva comentario en español inmediatamente anterior.
- `metrics.json`: estadísticas completas, condiciones iniciales, selección de referencia, convergencia, cambios de signo y residuos.
- `TR4_case_0.csv`, `TR6_case_0.csv`, `TR8_case_0.csv`, `TR8_case_4.csv`: estados, totales, desviaciones, flujos y residuos por fecha.
- `totals.png/svg`, `deviations.png/svg`: gráficas comparativas.
- `integrity.json`: SHA-256 del código Python de src y de todos los archivos preexistentes de docs fuera de esta carpeta; igualdad verificada tras las simulaciones. No se modificaron esos archivos.

Fuentes locales principales: `src/hpv/models/{tr4,tr6,tr8}/{equations,parameters,initial_conditions,simulation}.py`, `src/hpv/parameters/demography.py`, `src/hpv/data/`, `src/hpv/utils/vaccination.py`, los tres ejemplos deterministas y sus informes de validación existentes. El diagnóstico no requiere búsqueda externa ni ejecuta las fórmulas de R0.
