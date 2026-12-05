# Tr4 — Etapa 2A.1: diagnóstico focalizado de discrepancias epidemiológicas

Fecha: 5 de noviembre de 2026. Continuación de [Etapa 2A](tr4_stage2_initial_conditions_identifiability.md). Se investigan exclusivamente LSIL 2016 y HPV femenino 2023 y sus mecanismos; no se repite la auditoría metodológica ni se implementa mínimos cuadrados.

## 1. Dictamen y alcance

Las discrepancias se reprodujeron exactamente. El exceso de LSIL 2016 está dominado por la aplicación de las tasas de progresión a la prevalencia inicial de infección; las infecciones nuevas de 2016 explican una fracción pequeña. El descenso de HPV femenino combina una gran caída del reservorio masculino con reducción de susceptibilidad efectiva, bajo betas constantes pequeñas y vacunación intensa sobre todas las susceptibles. Son mecanismos acoplados.

**Recomendación: resolver primero la compatibilidad stock–flujo de If0/PL/SICAM y el alcance poblacional de la vacunación; no iniciar todavía mínimos cuadrados 2B.** La cota necesaria de LSIL excluye reproducir el conteo de 2016 manteniendo If0 dentro de su referencia 0.021–0.028, con las tasas actuales, aun variando las betas no negativas. Esto es una incompatibilidad matemática de esa combinación de supuestos, no una demostración de incompatibilidad intrínseca entre las fuentes epidemiológicas. Valores mucho menores de CI pueden modificar predicciones; no se ha demostrado que dos betas constantes y esas CI reproduzcan simultáneamente todos los años e indicadores.

## 2. Configuración reproducible y preservación

Se lee literalmente `configuration.json` y `observations.csv` de la ejecución 2A `diagnostic_20261105`; **no se llama a constructores de progresión ni se recalculan PL, PH o PrC**. Tr4 completo `(Sf,Vf,If,L,H,Cf,Sm,Im)`, t=0..8, `solve_ivp(method='LSODA')`, `constant_population_differentiated` explícito; rtol=1e-9, atol=1e-12, paso máximo 0.05 años. Ocho estados epidemiológicos y los mismos cinco acumuladores auxiliares de 2A.

Vacunación histórica, eficacia 0.93, interpolación histórica de tasas no vacunales hasta t=7, y tasas no vacunales de 2023 constantes durante [7,8]. k_f se fija por segmento anual, incluido su extremo derecho durante cada resolución; al reiniciar cambia al año siguiente. No hay nodo proyectado 2024. Los ingresos efectivos son `df*(Nf-Cf)+d*Cf` y `dm*Nm`, con las tasas de salida originales; A_f/A_m archivadas se conservan como referencias.

| CI provisional | Valor |
|---|---|
| Vf0 | 0.0277756 |
| If0 | 0.024 |
| L0 | 0.0062832 |
| H0 | 0.0007176 |
| Cf0 | 0.000318 |
| Im0 | 0.05 |

Sf0 y Sm0 se recalculan por balance en cada experimento; no son grados de libertad adicionales.

| Pareja constante | beta_f (año⁻¹) | beta_m (año⁻¹) |
|---|---|---|
| anchor2016 | 0.02563612 | 0.06014421 |
| half_anchor | 0.01281806 | 0.0300721 |
| double_anchor | 0.05127224 | 0.1202884 |
| unit_exploratory | 1 | 1 |

El anclaje de 2016 está congelado: procede de incidencia instantánea de referencia dividida por la fuerza calculada con CI centrales. No es una estimación de los ocho años y no se recalcula al cambiar CI. Las otras parejas son referencias exploratorias. Se preservaron mediante SHA-256 283 archivos de src, pruebas, resultados 2A, informes de referencia y archivos .m encontrados en las carpetas MATLAB inspeccionadas. Las huellas antes y después coinciden. La verificación no pretende cubrir todos los artefactos de otros directorios históricos; todas las escrituras del diagnóstico se limitan al directorio nuevo y al informe nuevo.

## 3. Reproducción antes de interpretar

Las 40 predicciones centrales coinciden con las archivadas: máxima diferencia absoluta normalizada = 0. El procedimiento se detiene si falla esta comprobación.

| Indicador | Año | Integral anual normalizada | Denominador SICAM | Casos equivalentes simulados | Casos registrados | Simulado/registrado |
|---|---|---|---|---|---|---|
| LSIL | 2016 | 0.011511732225343956 | 22604760.0 | 260219.9 | 10798 | 24.0989 |
| HPV_f | 2023 | 7.824106221380003e-07 | 24380849.0 | 19.07584 | 15900 | 0.001199738 |

Los casos equivalentes son integral normalizada × denominador SICAM del año. No son prevalencias ni se convierten con población CONAPO. Las integrales originales se contrastaron además con cuadratura independiente de la misma trayectoria densa.

## 4. Descomposición de LSIL 2016

`q_L(t)=PL(t)*If(t)`. Los valores normalizados y tasas son:

| Magnitud | Inicio | Mitad | Final |
|---|---|---|---|
| If | 0.024 | 0.01275832 | 0.00577574 |
| PL (año⁻¹) | 0.395256 | 0.9874536 | 1.579651 |

Mínimo y máximo de If en una malla de 1001 puntos: 0.00577574 y 0.024; promedio temporal por cuadratura: 0.01350629. If desciende durante el año mientras PL sube por la interpolación hacia el nodo histórico de 2017. La media de PL es 0.9874536. La integral ∫PL·If es 0.01151173, equivalente a 260219.9 casos, frente a 10798.

### 4.1 Identidad contable de tasas y stocks

Sobre un intervalo de longitud uno:

`∫PL·If = PL0·If0 + (mediaPL−PL0)·If0 + mediaPL·(mediaIf−If0) + cov_t(PL,If)`.

| Término | Eventos normalizados | Casos equivalentes |
|---|---|---|
| initial_PL_times_initial_If | 0.009486145 | 214432 |
| PL_change_at_fixed_initial_If | 0.01421274 | 321275.6 |
| If_change_at_mean_PL | -0.01036205 | -234231.7 |
| PL_If_covariance | -0.001825103 | -41256.01 |

La covarianza temporal negativa reduce el producto de medias porque If cae mientras PL aumenta. Esta identidad es exacta sobre la trayectoria; sus términos dependen de la referencia y del orden contable y **no son efectos causales independientes**. Si solo se multiplicara PL inicial por la trayectoria real de If, se obtendrían 120674.2 casos; mantener If inicial y promediar PL daría 535707.6. Ninguna operación es una nueva simulación: congelar PL cambiaría también If.

### 4.2 Atribución pasiva de los orígenes

Se propagan cuatro etiquetas en el subsistema lineal If/L/H, usando tasas históricas y el q_f de la trayectoria central como entrada conocida. Las etiquetas no retroalimentan el modelo.

| Origen de la trayectoria | Eventos LSIL normalizados | Casos equivalentes | % de LSIL simulado |
|---|---|---|---|
| initial_If | 0.01085001 | 245261.9 | 94.25177 |
| initial_L | 0.0005459225 | 12340.45 | 4.742314 |
| initial_H | 5.084526e-06 | 114.9345 | 0.04416821 |
| new_infections_2016 | 0.000110714 | 2502.662 | 0.9617489 |

La fuente inicial If explica aproximadamente 94.25177% y las nuevas infecciones de 2016 solo 0.9617489%. El origen inicial incluye la circulación por regresiones y progresiones del subsistema, no personas únicas; esta atribución no es el efecto contrafactual de quitar una CI, porque eso cambiaría también la infección acoplada. L0 contribuye mediante regresión a If y posterior progresión; H0 contribuye mucho menos a LSIL. La reconstrucción pasiva del stock tiene error máximo 2.755435e-13 y la de eventos 1.612703e-13.

### 4.3 Cota necesaria sin optimización

Como `If' = q_f+r_I*L−(PL+gamma_f+df)*If` y las entradas son no negativas,

`If(t) ≥ If0*exp(−∫_0^t (PL+gamma_f+df) ds)`.

Por tanto `∫PL*If ≥ 0.4341438*If0`. Con If0=0.024 esta cota ya representa al menos 235529.2 casos; con If0=0.021 al menos 206088.1. Para igualar 10798 casos es necesario `If0 ≤ 0.001100297`, aproximadamente 21.8123 veces menor que la referencia central. La condición es necesaria, no suficiente: ignora aportes positivos de lesiones e infecciones nuevas.

La cota no depende de beta_f ni beta_m y sigue válida para cualquier beta no negativa, con las tasas fijas y el mismo operador de observación. Tampoco desaparece variando Vf0/Cf0/Im0: con poblaciones conservadas, las salidas de If siguen determinadas por PL, gamma_f y df. Esto demuestra un conflicto de la combinación prevalencia–tasa–objetivo, si se exige simultáneamente mantener esas referencias como comparables. No demuestra cuál fuente debe cambiar ni autoriza modificarla.

## 5. HPV femenino 2016–2023: estados, flujos y mecanismos

`q_f=q_Sf+q_Vf`, con `q_Sf=beta_f*(Im/Nm)*Sf` y `q_Vf=beta_f*(Im/Nm)*0.07*Vf`. Las infecciones residuales vacunales se mantienen.

### 5.1 Estados y tasas anuales

Cada celda de stock indica inicio → final; el CSV conserva cada valor por separado y ambas betas para cada año.

| Año | Sf | Vf | If | Im | E=Sf+0.07Vf | k_f |
|---|---|---|---|---|---|---|
| 2016 | 0.9409056 → 0.02223018 | 0.0277756 → 0.9565761 | 0.024 → 0.00577574 | 0.05 → 0.01325998 | 0.9428499 → 0.0891905 | 4.110474 |
| 2017 | 0.02223018 → 0.005491965 | 0.9565761 → 0.9762879 | 0.00577574 → 0.00203222 | 0.01325998 → 0.003884355 | 0.0891905 → 0.07383212 | 4.840893 |
| 2018 | 0.005491965 → 0.005799789 | 0.9762879 → 0.9779016 | 0.00203222 → 0.001546676 | 0.003884355 → 0.001438974 | 0.07383212 → 0.0742529 | 4.45675 |
| 2019 | 0.005799789 → 0.0074529 | 0.9779016 → 0.9779302 | 0.001546676 → 0.0010419 | 0.001438974 → 0.0007441663 | 0.0742529 → 0.07590801 | 3.506558 |
| 2020 | 0.0074529 → 0.0313207 | 0.9779302 → 0.9554781 | 0.0010419 → 0.000759087 | 0.0007441663 → 0.0005001576 | 0.07590801 → 0.09820416 | 0.1190088 |
| 2021 | 0.0313207 → 0.05643459 | 0.9554781 → 0.9316427 | 0.000759087 → 0.000646503 | 0.0005001576 → 0.0003863333 | 0.09820416 → 0.1216496 | 0.004510155 |
| 2022 | 0.05643459 → 0.04751645 | 0.9316427 → 0.9417507 | 0.000646503 → 0.0005575609 | 0.0003863333 → 0.0003124713 | 0.1216496 → 0.113439 | 0.6541188 |
| 2023 | 0.04751645 → 0.03681557 | 0.9417507 → 0.9535543 | 0.0005575609 → 0.0004610698 | 0.0003124713 → 0.0002550236 | 0.113439 → 0.1035644 | 0.8615658 |

Beta_f=0.02563612 y beta_m=0.06014421 durante los ocho años. En 2016, Sf pasa de 0.9409 a 0.02223 y Vf de 0.02778 a 0.95658: el alcance de la tasa vacunal sobre todo Sf es material. En 2020–2021 la vacunación cae y Sf se repone parcialmente; la incidencia no se recupera a los niveles observados porque el reservorio masculino sigue siendo pequeño.

### 5.2 Incidencias anuales desagregadas

| Año | ∫q_Sf | ∫q_Vf | ∫q_f | Casos desde Sf | Casos desde Vf | Casos totales | SICAM | Sim/SICAM |
|---|---|---|---|---|---|---|---|---|
| 2016 | 0.0002232942 | 3.253466e-05 | 0.0002558288 | 5047.511 | 735.4382 | 5782.949 | 27319.0 | 0.2116823 |
| 2017 | 1.99016e-06 | 1.312534e-05 | 1.51155e-05 | 45.58726 | 300.6533 | 346.2405 | 22360.0 | 0.01548482 |
| 2018 | 3.510018e-07 | 4.209427e-06 | 4.560429e-06 | 8.144343 | 97.67192 | 105.8163 | 18316.0 | 0.005777258 |
| 2019 | 1.818285e-07 | 1.799542e-06 | 1.981371e-06 | 4.270346 | 42.26328 | 46.53363 | 22393.0 | 0.002078044 |
| 2020 | 2.921738e-07 | 1.04833e-06 | 1.340504e-06 | 6.935703 | 24.88555 | 31.82126 | 6686.0 | 0.004759386 |
| 2021 | 4.877758e-07 | 7.415816e-07 | 1.229357e-06 | 11.68581 | 17.76633 | 29.45214 | 10349.0 | 0.002845893 |
| 2022 | 4.600291e-07 | 5.843902e-07 | 1.044419e-06 | 11.11827 | 14.1239 | 25.24217 | 14118.0 | 0.001787943 |
| 2023 | 3.013059e-07 | 4.811048e-07 | 7.824106e-07 | 7.346093 | 11.72974 | 19.07584 | 15900.0 | 0.001199738 |

En 2023, las infecciones desde Vf representan 61.49006% del total pequeño; no hay omisión del término residual.

### 5.3 Descomposición multiplicativa con interacción

Definiendo M=Im/Nm y E=Sf+0.07Vf, para un año de longitud uno:

`∫q_f = beta_f*media(M)*media(E)*K`, con `K=media(ME)/(media(M)*media(E))`. K conserva el alineamiento temporal/covarianza; no se atribuyen efectos independientes a M y E.

| Factor | Media o factor 2016 | Media o factor 2023 | Razón 2023/2016 |
|---|---|---|---|
| M | 0.02756531 | 0.0002827302 | 0.01025674 |
| E | 0.2823744 | 0.1077816 | 0.3816974 |
| K | 1.282061 | 1.001534 | 0.7811904 |
| beta_f | 0.02563612 | 0.02563612 | 1 |

El producto de razones es 0.003058337: la integral de 2023 es unas 326.9751 veces menor que la de 2016. La mayor reducción multiplicativa corresponde a la fracción masculina media (factor 97.4969 de caída); E cae por factor 2.619876. Esto describe la trayectoria acoplada, no una partición causal única. El denominador SICAM aumenta por factor 1.078571, así que la razón de casos equivalentes es 0.003298635.

### 5.4 Balances que explican el agotamiento

En If, las entradas son infecciones y regresión desde L; las salidas son progresión LSIL, recuperación y egreso demográfico. En Im, las salidas `gamma_m*Im+dm*Im` compiten con una entrada `beta_m*(If+L+H)*Sm/Nf` cada vez menor. Los balances anuales siguientes se verifican contra los cambios de stock:

| Año | Entrada Im: ∫q_m | Recuperación Im | Egreso Im | ΔIm | Entrada If: ∫q_f | Regresión L→If | Progresión If→L | Recuperación If | Egreso If |
|---|---|---|---|---|---|---|---|---|---|
| 2016 | 0.001438505 | 0.03748883 | 0.0006896942 | -0.03674002 | 0.0002558288 | 0.003074899 | 0.01151173 | 0.009724529 | 0.0003187276 |
| 2017 | 0.001072628 | 0.01025582 | 0.0001924402 | -0.009375629 | 1.51155e-05 | 0.004123028 | 0.005444396 | 0.002358575 | 7.869297e-05 |
| 2018 | 0.0008819752 | 0.003265579 | 6.177736e-05 | -0.002445381 | 4.560429e-06 | 0.003638837 | 0.002847888 | 0.001238992 | 4.206156e-05 |
| 2019 | 0.0007275042 | 0.001395103 | 2.720886e-05 | -0.000694808 | 1.981371e-06 | 0.002994331 | 0.002522929 | 0.0009452878 | 3.287037e-05 |
| 2020 | 0.0005940378 | 0.0008214385 | 1.660802e-05 | -0.0002440088 | 1.340504e-06 | 0.002514744 | 0.002145021 | 0.0006313891 | 2.248776e-05 |
| 2021 | 0.0004932006 | 0.0005953812 | 1.164364e-05 | -0.0001138243 | 1.229357e-06 | 0.002073911 | 0.001669176 | 0.0005008235 | 1.772441e-05 |
| 2022 | 0.0004076223 | 0.000472651 | 8.833239e-06 | -7.386194e-05 | 1.044419e-06 | 0.001682746 | 0.001324236 | 0.0004333641 | 1.513281e-05 |
| 2023 | 0.0003342209 | 0.000384513 | 7.155651e-06 | -5.744775e-05 | 7.824106e-07 | 0.00136287 | 0.001080372 | 0.0003669515 | 1.281994e-05 |

Los balances de Sf y Vf incluyen vacunación, reposición demográfica, recuperación femenina, infección y egresos; sus flujos brutos están en `annual_integrated_moments.csv`. La vacunación redistribuye Sf→Vf y no elimina población. Las betas pequeñas no reponen con suficiente fuerza los reservorios que pierden infección y progresan; la progresión y las regresiones conectan los mecanismos, y la demografía diferenciada conserva Nf=Nm=1.

## 6. Experimentos contrafactuales controlados

Se preespecificaron 37 experimentos. Ninguno fue seleccionado mediante error mínimo; no se ejecutó optimización ni se definió una función objetivo. Se conserva cada configuración completa en JSON y cada indicador/año en CSV.

### 6.1 Betas constantes

| Experimento | Contraste respecto a | LSIL 2016 | Razón LSIL/SICAM | HPV f 2023 | Razón HPV/SICAM |
|---|---|---|---|---|---|
| central | central | 260219.9 | 24.0989 | 19.07584 | 0.001199738 |
| half_anchor | central | 258963.5 | 23.98255 | 4.773644 | 0.0003002292 |
| double_anchor | central | 262763.4 | 24.33445 | 76.90204 | 0.004836606 |
| unit_exploratory | central | 369414.1 | 34.21135 | 24103.14 | 1.515921 |

Duplicar las betas próximas al anclaje apenas cambia LSIL 2016 porque su fuente dominante ya está en If0; sí aumenta HPV 2023, pero todavía queda muy por debajo del objetivo. Con `(1,1)` HPV 2023 llega a 24103.14, superando 15900, mientras LSIL 2016 sube a 369414.1. Se demuestra capacidad de cambiar predicciones y un compromiso entre indicadores, no capacidad de ajustarlos simultáneamente.

### 6.2 CI y referencias externas

| Experimento | Contraste respecto a | LSIL 2016 | Razón LSIL/SICAM | HPV f 2023 | Razón HPV/SICAM |
|---|---|---|---|---|---|
| If0_x0.5 | central | 137606.3 | 12.74368 | 12.34441 | 0.0007763777 |
| If0_x2 | central | 505447 | 46.80931 | 32.61428 | 0.002051213 |
| L0_x0.5 | central | 254055.5 | 23.52801 | 16.48685 | 0.001036909 |
| L0_x2 | central | 272548.8 | 25.24068 | 24.26752 | 0.001526259 |
| H0_x0.5 | central | 260163.2 | 24.09364 | 18.96351 | 0.001192674 |
| H0_x2 | central | 260333.5 | 24.10942 | 19.30058 | 0.001213873 |
| If0_reference_low | central | 229566.5 | 21.2601 | 17.39062 | 0.001093749 |
| If0_reference_high | central | 301091.1 | 27.88397 | 21.32525 | 0.00134121 |
| If0_extreme_0p001 | central | 25210.31 | 2.334721 | 6.196074 | 0.0003896902 |
| If0_zero_limit | central | 14992.49 | 1.388451 | 5.638185 | 0.0003546028 |
| If_L_H_zero_limit | central | 2549.812 | 0.2361375 | 0.2901644 | 1.824933e-05 |
| Im0_0.04 | central | 259723.7 | 24.05295 | 19.01827 | 0.001196118 |
| Im0_0.07 | central | 261212.3 | 24.1908 | 19.19096 | 0.001206978 |

Perturbaciones individuales If0/L0/H0 ×0.5 y ×2 son exploratorias, no intervalos de confianza. If0=0.021 y 0.028 son referencias bibliográficas declaradas cuya transferencia a México/2016 sigue sin verificar. If0=0.001, If0=0 y el escenario If0=L0=H0=0 son límites matemáticos predefinidos, sin pretensión epidemiológica. Im0=0.04/0.07 son referencias externas, no límites mexicanos validados.

Reducir If0 a la mitad todavía produce 137606.3 LSIL; llevarlo a cero manteniendo lesiones iniciales deja 14992.49, por regresión desde L y nuevas infecciones. Con las tres CI en cero se obtienen 2549.812 casos. Por continuidad existe posibilidad matemática de cruzar el objetivo LSIL a lo largo de alguna transición conjunta entre ese límite y el centro, pero no se buscaron valores ni se demuestra concordancia del resto de indicadores. Reducir reservorios femeninos también reduce el sostén de Im y empeora HPV tardío con las betas del anclaje.

Variar Im0 entre 0.04 y 0.07 no revierte la discrepancia tardía: el reservorio final depende principalmente de su reposición a lo largo de ocho años. Los escenarios Vf0/Cf0 de 2A cambiaban las predicciones anuales como máximo aproximadamente 2.39%; no se repiten aquí y no aportan una solución al factor 24 de LSIL o al déficit de HPV. La cota de LSIL permanece válida al cambiar esas referencias.

### 6.3 Vacunación

| Experimento | Contraste respecto a | LSIL 2016 | Razón LSIL/SICAM | HPV f 2023 | Razón HPV/SICAM |
|---|---|---|---|---|---|
| no_new_vaccination | central | 263588 | 24.41082 | 176.3416 | 0.01109067 |
| unit_no_new_vaccination | unit_exploratory | 555676 | 51.46102 | 2195461 | 138.0793 |

`no_new_vaccination` fija k_f=0 durante 2016–2023 y conserva Vf0=0.0277756 y eV=0.93: no elimina retrospectivamente la vacunación previa a 2016. Frente al centro aumenta HPV 2023 de 19.0758 a 176.3416 casos (factor 9.244242), todavía 90.16589 veces por debajo de SICAM. LSIL 2016 cambia poco porque la mayor parte ya procede del stock inicial.

Para medir interacción, `unit_no_new_vaccination` se compara con `unit_exploratory`, no con el centro: solo cambia k_f en ese par. HPV 2023 pasa de 24103.14 a 2195461. El efecto vacunal depende de las betas y del estado; no hay una fracción causal universal atribuible a vacunación. Ambos escenarios sin vacunación son contrafactuales y no sustituyen la historia.

### 6.4 Progresión

| Experimento | Contraste respecto a | LSIL 2016 | Razón LSIL/SICAM | HPV f 2023 | Razón HPV/SICAM |
|---|---|---|---|---|---|
| PL_x0.8_all | central | 222131.2 | 20.57152 | 17.20619 | 0.00108215 |
| PL_x0.8_2016 | central | 222131.2 | 20.57152 | 18.4206 | 0.001158528 |
| PL_x0.8_2023 | central | 260219.9 | 24.0989 | 19.06558 | 0.001199093 |
| PL_x1.2_all | central | 293410.5 | 27.17267 | 20.6235 | 0.001297076 |
| PL_x1.2_2016 | central | 293410.5 | 27.17267 | 19.6524 | 0.001236 |
| PL_x1.2_2023 | central | 260219.9 | 24.0989 | 19.08497 | 0.001200312 |
| PH_x0.8_all | central | 260637.8 | 24.1376 | 20.97916 | 0.001319444 |
| PH_x0.8_2016 | central | 260637.8 | 24.1376 | 19.3807 | 0.001218912 |
| PH_x0.8_2023 | central | 260219.9 | 24.0989 | 19.08662 | 0.001200416 |
| PH_x1.2_all | central | 259813.6 | 24.06127 | 17.38525 | 0.001093412 |
| PH_x1.2_2016 | central | 259813.6 | 24.06127 | 18.78237 | 0.001181281 |
| PH_x1.2_2023 | central | 260219.9 | 24.0989 | 19.06519 | 0.001199068 |
| PrC_x0.8_all | central | 260224.5 | 24.09932 | 20.17632 | 0.001268951 |
| PrC_x0.8_2016 | central | 260224.5 | 24.09932 | 19.1232 | 0.001202717 |
| PrC_x0.8_2023 | central | 260219.9 | 24.0989 | 19.12824 | 0.001203034 |
| PrC_x1.2_all | central | 260215.6 | 24.0985 | 18.28659 | 0.0011501 |
| PrC_x1.2_2016 | central | 260215.6 | 24.0985 | 19.03159 | 0.001196956 |
| PrC_x1.2_2023 | central | 260219.9 | 24.0989 | 19.02699 | 0.001196666 |

Se multiplica una sola tasa PL, PH o PrC por 0.8 o 1.2, únicamente en memoria. Ventanas: `all` = [0,8], `2016` = [0,1], `2023` = [7,8]; se conserva la interpolación base y se aplica el multiplicador en cada segmento seleccionado, incluidos extremos de evaluación. No se alteran nodos archivados ni se recalculan cocientes. Son pruebas de sensibilidad, no tasas propuestas para ajustar.

PL es el coeficiente con mayor efecto directo sobre LSIL 2016; reducirlo 20% deja aproximadamente 222131.2 casos, aún muy por encima de 10798. PH influye en el reservorio L/H y sus regresiones; PrC influye principalmente aguas abajo y altera muy poco LSIL inicial. Las perturbaciones de 2023 no afectan 2016, como corresponde a una integración hacia delante. Los indicadores HSIL y CC de cada experimento quedan incluidos en las tablas; no se evalúa sensibilidad solo sobre los dos extremos seleccionados.

## 7. Compatibilidad epidemiológica focalizada

| Correspondencia | Clasificación | Evidencia y cuestión pendiente |
|---|---|---|
| Prevalencia inicial HPV16 frente a casos anuales HPV SICAM | No verificada; potencialmente incompatible en la combinación actual | La referencia If0=0.024 es un stock y SICAM registra eventos; no se confirmó genotipo, fecha, edades y exclusión de lesiones. La cota de LSIL demuestra un conflicto condicional si se consideran comparables y se fijan las tasas actuales. |
| Prevalencias LSIL/HSIL frente a casos anuales de lesiones | Supuesto explícito y correspondencia no verificada | Las CI proceden de prevalencias y positividad, no de una observación anual del stock. Un conteo anual no es L0 ni H0. Su transporte entre poblaciones sigue pendiente. |
| Positividad HPV16 y categorías excluyentes If/L/H/Cf | No verificada | Los compartimentos del código son excluyentes; no se ha establecido que la prevalencia femenina de infección de la referencia excluya mujeres con lesiones ni que los productos de positividad y prevalencia sean del mismo ámbito. |
| Denominadores SICAM y población modelada | Cálculo confirmado; equivalencia epidemiológica no verificada | Se usan los denominadores SICAM anuales por sexo. Normalizar Nf=Nm=1 no confirma equivalencia con toda la población de 15–49 años ni resuelve selección por tamizaje. |
| Cobertura por cohorte aplicada a todas las susceptibles | Supuesto explícito, potencialmente incompatible | La conversión k=-log(1-c) está implementada y confirmada; aplicar esa tasa a todo Sf lleva Vf a 0.9566 al terminar 2016. Falta demostrar que el denominador y la población elegible justifican ese alcance. |
| Cocientes anuales de casos como tasas instantáneas de progresión | Supuesto explícito; potencialmente incompatible con los stocks de referencia | PL/PH/PrC archivadas se usan sin recálculo como tasas efectivas año⁻¹. Cocientes de incidencias sucesivas no validan por sí mismos el riesgo desde stocks prevalentes ni la interpolación; además reutilizan los objetivos. |
| Flujos observacionales, registros y condición masculina | Fórmulas confirmadas; correspondencia con notificaciones no verificada | Se integra PL*If, no cambio neto de L ni prevalencia. Las regresiones pueden dar eventos repetidos. El indicador masculino deriva del femenino por 1.35 y no aporta observación independiente; CC 2016 es reconstruido. |

La verificación numérica confirma fórmulas y conversiones, no la correspondencia clínica de todos los registros. La falta de documentación se clasifica como no verificada; no se convierte en una incompatibilidad demostrada. La incompatibilidad cuantificada es condicional: con If0≥0.021, los coeficientes y la definición actual de eventos fuerzan más LSIL 2016 que el conteo objetivo aun sin nuevas infecciones. La positividad HPV16 y la selección de categorías requieren especial cuidado antes de tratar todas las referencias como observaciones de una misma población.

## 8. ¿Son corregibles las diferencias ajustando CI y después betas?

- **Posibilidad matemática:** las tres CI modifican los eventos y dos betas mayores pueden sostener infección tardía. Los escenarios muestran cambios amplios y un cruce del nivel objetivo de HPV 2023, pero eso no es un ajuste.
- **Sensibilidad local:** 2A favorece If0/L0/H0 condicionalmente; aquí If0 domina LSIL inicial y reducir el reservorio inicial debilita la infección tardía. Sensibilidad alta no demuestra solución simultánea.
- **Plausibilidad epidemiológica:** con tasas fijas, el límite necesario If0≤0.001100297 queda muy lejos de 0.021–0.028. Además If0=0 no basta con L0/H0 centrales. Un optimizador podría compensar supuestos trasladándose a CI que ya no representan la referencia declarada.
- **Simultaneidad entre años/indicadores:** no se ha demostrado. Aumentar betas mejora HPV tardío y aumenta LSIL temprano; bajar CI reduce LSIL y reduce infección masculina futura. El diagnóstico no permite concluir imposibilidad global con CI arbitrarias y dos betas constantes, ni garantiza que exista una pareja compatible.
- **Vf0/Cf0/Im0 externos:** deben permanecer como escenarios o referencias inciertas; cambiar sus valores iniciales no elimina la cota necesaria de LSIL y no sustituye revisar el alcance vacunal o los coeficientes efectivos.

Como contraste algebraico, sosteniendo artificialmente fija la trayectoria central de M y E, beta_f requerida sería 0.1211066 para los casos HPV de 2016 y 21.3681 para 2023. Estas cifras son cocientes diagnósticos, **no estimaciones, ni límites de una beta calibrada**: variar beta_f o beta_m modifica la trayectoria. Sirven para mostrar que multiplicar el flujo central sin retroalimentación no corrige simultáneamente su forma temporal.

No recomiendo iniciar todavía 2B como estimación epidemiológica. Primero debe resolverse un problema concreto: si If0 representa realmente la población en riesgo de progresar usada por PL y si q_L corresponde a los registros SICAM con esa misma escala y genotipo. También debe justificarse aplicar las coberturas de cohorte sobre todo Sf, dado su efecto cuantitativo. Si se mantiene la formulación y las tasas, una futura exploración debería reconocer explícitamente que las CI se apartarían de las referencias; no presentarlas como estimaciones validadas por estas. No se autoriza ni se ejecuta aquí ese ajuste.

## 9. Comprobaciones numéricas y límites

| Comprobación | Resultado |
|---|---|
| Reproducción de las 40 predicciones | 0 |
| Repetición central: máxima diferencia normalizada | 0 |
| Máximo cambio relativo con rtol=1e-11, atol=1e-14 | 1.486437e-09 |
| Gauss 8 frente a 12 puntos, momentos de 2016 | 2.220446e-15 |
| Máximo error de población entre experimentos | 1.276756e-14 |
| Máximo error acumuladores frente a cuadratura | 2.331144e-11 |
| Máximo error de los ocho balances de flujos | 2.240463e-10 |
| Mínimo estado muestreado | 0 |
| Mínimo acumulador muestreado | -9.151404e-18 |
| Huellas protegidas sin cambios | 283 |

Las 37 trayectorias integran ocho años completos hasta t=8. Estados y acumuladores son finitos; no negatividad verificada hasta 20*atol=2e-11 y balance hasta 1e-9 en pasos internos y una malla de 1001 puntos/año. Ceros de escenarios extremos pueden presentar interpolaciones negativas del orden del redondeo, conservadas en el registro sin recorte. No es una prueba de positividad continua entre todos los puntos. No se renormaliza ninguna trayectoria.

Se distinguen fallos de integración (excepción), fallos de implementación/balance (excepción), y discrepancias epidemiológicas (comparación registrada). La descomposición numérica y la atribución pasiva reproducen los flujos originales; ninguna corrige los datos ni cambia ecuaciones. La repetición y las tolerancias contrastan el centro, no certifican toda configuración continua.

Las seis pruebas focalizadas verifican: reproducción sin recalcular progresión; barrera que detiene una configuración diferente; suma q_Sf+q_Vf y ocho balances; atribución pasiva y cota; ventanas temporales y ausencia de mutación; identidad multiplicativa con interacción. Se conservan pruebas y resultados de 2A.

**Validación ejecutada: 43 pruebas de Tr4 correctas**, incluidas las seis nuevas, con código de salida 0. Los tres archivos Python nuevos compilan; se comprobó que las 29 definiciones de función tienen un comentario inmediatamente anterior. Las 283 huellas protegidas seguían coincidiendo después de las pruebas. [Registro limpio de pruebas](../results/tr4_stage2_discrepancy/diagnostic_20261105/validation_tr4_clean.txt) y [resultado estructurado](../results/tr4_stage2_discrepancy/diagnostic_20261105/validation_result.json). La primera captura por PowerShell se conserva por separado: marcó stderr como error de shell aunque unittest informó éxito; el registro limpio verifica el código real de salida mediante subprocess.

## 10. Decisiones pendientes y reproducción

1. Confirmar genotipo, edad, ámbito poblacional y definición de eventos de SICAM; resolver prevalencia HPV16 frente a stock If excluyente de lesiones.
2. Resolver la validez conjunta de las referencias de CI y los cocientes históricos usados como coeficientes instantáneos. Se mantienen archivados; este diagnóstico no propone valores sustitutos.
3. Justificar población elegible, cohorte y cobertura aplicadas a todo Sf, conservando mientras tanto la historia como configuración principal.
4. Decidir si una futura estimación pretende transportar referencias externas o explorar CI sin ese respaldo; fijar límites defendibles y propagar escenarios externos.
5. Antes de ajustar, definir errores/pesos y el tratamiento separado del indicador masculino derivado y CC 2016 reconstruido; evaluar capacidad simultánea y confusión entre CI y las dos betas constantes. No usar los mismos cocientes de progresión como validación independiente.

No se investigó ni se modificó el backend anterior a 2016; no se añadieron condiciones de forma ni penalizaciones retrospectivas. No se hizo una revisión bibliográfica externa: la clasificación utiliza la evidencia del código y la auditoría local.

Con el entorno del proyecto activo, desde su raíz y eligiendo rutas nuevas:

```powershell
python -m hpv.models.tr4.stage2_discrepancy_diagnostics --source results/tr4_stage2_initial_conditions/diagnostic_20261105 --output results/tr4_stage2_discrepancy/otra_ejecucion
python examples/tr4_stage2_discrepancy_report.py --results results/tr4_stage2_discrepancy/otra_ejecucion --report docs/otro_diagnostico.md
python -m unittest discover -s tests -p test_tr4_stage2_discrepancy.py
python -m unittest discover -s tests -p 'test_tr4*.py'
```

La ejecución rechaza directorios existentes y detiene la interpretación si no reproduce 2A. El generador rechaza sobrescribir el informe. El JSON conserva versiones, configuración fuente completa, cada CI, beta, ventana y multiplicador.

Artefactos: `reproduction.csv`, `annual_predictions.csv`, `annual_states.csv`, `annual_hpv_decomposition.csv`, `annual_integrated_moments.csv`, `central_trajectory.csv`, `experiment_contrasts.csv`, `counterfactual_summary.csv`, descomposición LSIL en JSON/CSV, factores HPV en JSON, tabla de compatibilidad y huellas de preservación. Los CSV contienen todos los indicadores y escenarios, sin sustituir indicadores derivados por evidencia independiente.

[Configuración y resultados de esta ejecución](../results/tr4_stage2_discrepancy/diagnostic_20261105/configuration.json). [Implementación](../src/hpv/models/tr4/stage2_discrepancy_diagnostics.py). [Pruebas focalizadas](../tests/test_tr4_stage2_discrepancy.py).

![Mecanismos de las discrepancias](../results/tr4_stage2_discrepancy/diagnostic_20261105/discrepancy_mechanisms.png)
