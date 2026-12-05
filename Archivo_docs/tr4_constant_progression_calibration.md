# Tr4 — Calibración con tasas de progresión constantes

Fecha: 5 de noviembre de 2026. Contrato técnico: [auditoría previa](tr4_constant_progression_calibration_audit.md). Se implementó una variante independiente con seis CI libres, dos betas y tres progresiones constantes. No se introdujeron factores multiplicativos ni se modificaron las ocho ecuaciones, datos o etapas anteriores.

## 1. Resultado y alcance de la interpretación

Candidata seleccionada: **strict_vaccinated_seed**, J=3.3111151 frente a 4.0886709 de 2B.2; cambio porcentual del objetivo=19.017325% de reducción. Convergencia de la seleccionada: **False**. Se selecciona el menor J entre candidatas admisibles, reevaluadas con las tolerancias de referencia; no se afirma mínimo global ni unicidad.

| Parámetro | Estimación seleccionada |
|---|---|
| Vf0 | 0.99559717 |
| If0 | 1.1020978e-35 |
| L0 | 0.0025847978 |
| H0 | 3.9022978e-10 |
| Cf0 | 0.0018180333 |
| Im0 | 0.0097985896 |
| beta_f | 1.5500979 |
| beta_m | 1.6927758 |
| PL | 1.8773146 |
| PH | 0.068309669 |
| PrC | 1.1623166 |

Sf0=4.7961635e-14 y Sm0=0.99020141, derivados por balance. Las seis CI fueron estimadas: ninguna se fijó por referencias provisionales. Los valores iniciales anteriores se utilizaron solo como parte de las semillas.

Indicadores con menor Σr² que 2B.2: ['HPV_f', 'LSIL', 'HSIL']; con mayor Σr²: ['CC']. La comparación por RMSE/MAE y las variaciones temporales se presenta más abajo, porque diferentes escalas de error pueden dar conclusiones distintas. Cambios anuales con sentido correcto: 19/27 frente a 21/27 en 2B.2. No se han agregado objetivos de tendencia.

Hay 7 candidatas dentro del 1% de J y 11 dentro del 5%. Sus valores y stocks se conservan, separando convergidas y puntos de presupuesto. Los refinamientos son descendientes de semillas previas, no réplicas independientes ni una muestra probabilística. Una solución de bajo error no se interpreta como validada epidemiológicamente.

### Lectura científica de esta ejecución

La reducción de J se concentra en LSIL (ΔΣr²=−0.6440), seguida de HSIL (−0.2062); HPV mejora apenas (−0.00948) y CC empeora (+0.08215). Por escala de casos, RMSE mejora en HPV y LSIL, pero empeora en HSIL y CC; MAE mejora únicamente en LSIL. Esto es compatible con el objetivo relativo elegido y evita interpretar su reducción como una mejora uniforme.

El menor J=3.311115 corresponde a una candidata **no convergida**, con If0 prácticamente cero, Sf0≈0 y Vf0≈0.9956. La mejor candidata declarada convergida tiene J=3.471486; sus criterios ftol/xtol y los valores de optimalidad se conservan y no acreditan un mínimo preciso. El presupuesto no autoriza afirmar un óptimo definitivo.

La unicidad práctica de los once parámetros no queda sustentada. Las cuatro candidatas convergidas tienen errores próximos entre sí y diferentes estados vacunales y de transmisión; las once candidatas dentro del 5% del menor J amplían además la dispersión de Cf. La carta admisible del simplex recupera rango numérico 11, pero presenta condición ≈159525: el rango completo no resuelve las dependencias débiles. Las diferencias entre soluciones convergidas aportan evidencia adicional a la incertidumbre causada por los siete puntos que agotaron el presupuesto.

Las curvas constantes suavizan variaciones observadas, especialmente la caída de 2020 y la recuperación posterior. La concordancia de sentidos baja de 21/27 a 19/27, aunque el error medio absoluto de variación porcentual mejora en los cuatro indicadores: HPV 32.52→29.49, LSIL 52.40→48.51, HSIL 28.78→26.24 y CC 21.56→18.21 puntos porcentuales. La evaluación temporal es, por tanto, mixta. Estas limitaciones corresponden a esta combinación de modelo, entradas fijas, operador anual y datos; los resultados no permiten atribuirlas exclusivamente a una tasa ni justificar cambios científicos sin análisis adicional.

La configuración queda como referencia exploratoria con sus alternativas. Antes de interpretar sus parámetros epidemiológicamente, conviene contrastar las CI reconstruidas y la cobertura vacunal con información independiente y estudiar las direcciones débiles documentadas. No se ejecutaron otras calibraciones.

## 2. Modelo, entradas y objetivo

Theta=`(Vf0,If0,L0,H0,Cf0,Im0,beta_f,beta_m,PL,PH,PrC)`. Las cinco tasas son constantes durante todo 2016–2023. PL/PH/PrC se suministran directamente al mismo objeto `p` utilizado por derivadas y flujos. Las series históricas de progresión solo aparecen en el archivo de trazabilidad y en algunas semillas numéricas: no intervienen en la simulación de un candidato.

Se reutilizan Tr4 completo, LSODA y cinco acumuladores de incidencia, con demografía `constant_population_differentiated` explícita. t=0..8 incluye 2023 completo; rtol=1e-9, atol=1e-12, paso máximo 0.05 años. El calendario vacunal es el histórico, eV=0.93. gamma_f=0.72, gamma_m=1.36, r_I=0.32, r_L=0.22 año⁻¹ permanecen fijas, junto con los egresos históricos y su cierre en valores de 2023 durante [7,8]. k_f se fija por segmento anual, incluido su extremo de evaluación; no se introduce vacunación o proyección 2024.

Los ingresos demográficos efectivos conservan `Af=df*(Nf−Cf)+d*Cf`, `Am=dm*Nm`; no son números fijos cuando cambia Cf. A_f/A_m centrales son referencias archivadas, no tasas libres ni sustitutos de estos balances.

Eventos: `q_f=beta_f*(Im/Nm)*(Sf+(1−eV)*Vf)`, `q_m=beta_m*((If+L+H)/Nf)*Sm`, `q_L=PL*If`, `q_H=PH*L`, `q_C=PrC*H`. Se acumulan sobre la misma trayectoria. Los casos femeninos equivalentes usan el denominador SICAM de cada año.

El objetivo conserva exactamente los 31 residuos `r=(simulado−registrado)/registrado`: HPV femenino/LSIL/HSIL de 2016–2023 y CC de 2017–2023. `J=Σr²`; SciPy informa cost=J/2, pero aquí se reporta J. CC 2016 es referencia reconstruida fuera del objetivo y las métricas principales; la incidencia masculina derivada no es observación independiente y se excluye. No se agregan penalizaciones, datos de prevalencia, pérdidas robustas o pesos modificados durante la optimización.

## 3. Parametrización, cotas y semillas

Cinco proporciones sucesivas en [0,1] distribuyen Vf0/If0/L0/H0/Cf0 sobre el remanente de una población femenina unitaria; Sf0 es el residuo. Im0∈[0,1] determina Sm0=1−Im0. Las cinco tasas se optimizan directamente con límite inferior cero y **sin cotas superiores finitas**. No se heredan los techos 1000/10000 ni intervalos de CI de etapas anteriores. Tasas en año⁻¹ pueden ser mayores que uno: no son probabilidades anuales.

Escalas de coordenadas: [0.2, 0.01, 0.003, 0.001, 0.1, 0.1, 0.1, 10.0, 0.5, 0.3, 0.5]. El escalamiento no modifica los pesos del objetivo. Se calculan derivadas progresivas con h=2e-5*max(|z|,escala), hacia atrás cerca de un límite superior de CI. La transformación puede degenerar en vértices del simplex; la sensibilidad física se contrasta separadamente. No se recortan ni renormalizan las trayectorias.

| Semilla | Vf0 | If0 | L0 | H0 | Cf0 | Im0 | beta_f | beta_m | PL | PH | PrC |
|---|---|---|---|---|---|---|---|---|---|---|---|
| previous_central | 0.027775596 | 0.024 | 0.0062832 | 0.0007176 | 0.000318 | 0.05 | 0.025636122 | 0.06014421 | 0.39525605 | 0.39979626 | 0.31827658 |
| previous_joint | 0.027775596 | 1.1808454e-18 | 0.00076680607 | 0.00013423903 | 0.000318 | 0.05 | 0.078431147 | 57.7515 | 1.9496196 | 0.14192706 | 0.78173618 |
| small_reservoir | 0.01 | 0.001 | 0.0005 | 0.0001 | 5e-05 | 0.005 | 0.1 | 1 | 0.2 | 0.2 | 0.3 |
| vaccinated_seed | 0.4 | 0.003 | 0.001 | 0.0002 | 0.005 | 0.02 | 0.5 | 10 | 0.1 | 0.1 | 0.5 |
| cancer_stock_seed | 0.05 | 0.001 | 0.0005 | 0.0001 | 0.4 | 0.1 | 0.1 | 5 | 0.5 | 0.2 | 1 |
| male_reservoir_seed | 0.1 | 0.01 | 0.002 | 0.0002 | 0.01 | 0.5 | 0.1 | 0.5 | 0.05 | 0.2 | 0.5 |
| fast_progression_seed | 0.02 | 0.0005 | 0.0003 | 5e-05 | 0.0001 | 0.02 | 0.2 | 50 | 1 | 0.3 | 0.8 |
| simplex_seed_20261105 | 0.054795681 | 0.00016535456 | 3.0969777e-09 | 3.1656457e-08 | 0.094253846 | 0.25689071 | 0.35051257 | 0.48855226 | 0.16843777 | 0.14895299 | 0.18420541 |

Las tasas iniciales de nodos históricos o medianas son solo semillas. Los otros inicios contrastan stocks vacunales, masculinos y de CC; la semilla aleatoria usa estado 20261105. Ningún valor de esa tabla es dato adicional o restricción de plausibilidad impuesta al resultado.

## 4. Presupuesto y candidatas obtenidas

Se respetó el presupuesto de la auditoría: ocho inicios; máximo 100 evaluaciones residuales, 1300 simulaciones reales y 180 segundos por inicio; 1200 segundos globales de búsqueda principal. Los pasos del Jacobiano cuentan como simulaciones aunque no se incluyan todos en nfev. Luego hasta tres refinamientos: 30 evaluaciones residuales, 400 simulaciones y 120 segundos cada uno, con rtol=1e-11/atol=1e-14. Los límites de tiempo pueden producir puntos finales diferentes en otro equipo.

La búsqueda principal tomó 534.49775 segundos y 6853 simulaciones. Convergieron 4/8 inicios principales y 0/3 refinamientos. Un agotamiento conserva el punto final o mejor punto admisible, marcado como no convergido; un fallo numérico también se registra y no se convierte en penalización. Un criterio xtol/ftol satisfecho no acredita precisión clínica ni necesariamente gradiente pequeño.

| Candidata | J con tolerancia de referencia | Convergió | Estado | nfev/njev | Simulaciones | Presupuesto agotado | Fallo numérico | Optimalidad |
|---|---|---|---|---|---|---|---|---|
| previous_central | 3.3176721 | False | 0 | 100/76 | 936 | True | False | 2.5288028 |
| previous_joint | 3.471919 | True | 3 | 47/43 | 520 | False | False | 0.060114379 |
| small_reservoir | 3.4733512 | True | 3 | 78/69 | 837 | False | False | 0.93152342 |
| vaccinated_seed | 3.3119102 | False | 0 | 100/83 | 1013 | True | False | 4.8754212 |
| cancer_stock_seed | 3.471486 | True | 2 | 85/75 | 910 | False | False | 0.013207108 |
| male_reservoir_seed | 3.3120613 | False | 0 | 100/83 | 1013 | True | False | 2.0437869 |
| fast_progression_seed | 3.4727959 | True | 3 | 61/57 | 688 | False | False | 1.7244956 |
| simplex_seed_20261105 | 3.3126943 | False | 0 | 100/76 | 936 | True | False | 1.9563706 |
| strict_male_reservoir_seed | 3.3112954 | False | 0 | 30/19 | 239 | True | False | 1.9583446 |
| strict_simplex_seed_20261105 | 3.3115914 | False | 0 | 30/21 | 261 | True | False | 1.5699642 |
| strict_vaccinated_seed | 3.3111151 | False | 0 | 30/19 | 239 | True | False | 0.49805062 |

Los refinamientos se reevaluaron con rtol=1e-9/atol=1e-12 para seleccionar entre candidatas con la misma precisión numérica y objetivo. Sus J de optimización estricta se conservan en `multistart.json`. La mejor candidata convergida es cancer_stock_seed; se distingue de la seleccionada si el menor J pertenece a un punto no convergido.

Parámetros finales de todas las candidatas admisibles:

| Candidata | Convergió | Vf0 | If0 | L0 | H0 | Cf0 | Im0 | beta_f | beta_m | PL | PH | PrC | J |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| previous_central | False | 0.99062911 | 1.7164805e-36 | 0.0025735971 | 1.7288467e-06 | 0.0059671784 | 0.038311786 | 0.3938665 | 6.7377457 | 1.8916014 | 0.068510744 | 1.1608861 | 3.3176721 |
| previous_joint | True | 0.30815268 | 1.2995003e-35 | 0.0026892885 | 2.4627267e-37 | 3.6186478e-33 | 2.167962e-33 | 0.011459643 | 423.24073 | 2.2426243 | 0.067562629 | 1.1808838 | 3.471919 |
| small_reservoir | True | 0.22284066 | 7.3599937e-36 | 0.0026793527 | 1.4300314e-38 | 2.587465e-34 | 4.2138959e-33 | 0.012243823 | 376.40848 | 2.2104802 | 0.067840056 | 1.177043 | 3.4733512 |
| vaccinated_seed | False | 0.99430779 | 7.725184e-36 | 0.0025835439 | 1.318138e-08 | 0.0031086501 | 0.012353285 | 1.2301529 | 2.1325521 | 1.877379 | 0.068324934 | 1.1619505 | 3.3119102 |
| cancer_stock_seed | True | 0.37795741 | 7.7508575e-36 | 0.0026714079 | 2.1764337e-37 | 1.396307e-36 | 2.4124288e-34 | 0.010657711 | 485.37049 | 2.2941349 | 0.067655442 | 1.191134 | 3.471486 |
| male_reservoir_seed | False | 0.99449119 | 7.7297911e-37 | 0.0025828233 | 2.6487248e-08 | 0.0029259576 | 0.014499619 | 1.0478621 | 2.5079426 | 1.8792578 | 0.068339009 | 1.1625551 | 3.3120613 |
| fast_progression_seed | True | 0.25845948 | 1.004351e-34 | 0.0027059549 | 4.1007874e-36 | 4.5433915e-35 | 1.3774658e-32 | 0.012162512 | 378.04476 | 2.2221565 | 0.067484184 | 1.1762562 | 3.4727959 |
| simplex_seed_20261105 | False | 0.99365989 | 1.4389363e-35 | 0.0025817876 | 9.1505323e-08 | 0.0037581268 | 0.017388787 | 0.87421235 | 3.0093872 | 1.8804362 | 0.068359211 | 1.1625735 | 3.3126943 |
| strict_male_reservoir_seed | False | 0.99551841 | 1.0035902e-35 | 0.0025841036 | 1.6301171e-09 | 0.0018974871 | 0.011030545 | 1.3765311 | 1.9067021 | 1.8778838 | 0.068315297 | 1.1624231 | 3.3112954 |
| strict_simplex_seed_20261105 | False | 0.99508881 | 2.146107e-36 | 0.0025838663 | 5.093423e-09 | 0.0023273171 | 0.012312331 | 1.2339634 | 2.128049 | 1.8781383 | 0.068322496 | 1.1623576 | 3.3115914 |
| strict_vaccinated_seed | False | 0.99559717 | 1.1020978e-35 | 0.0025847978 | 3.9022978e-10 | 0.0018180333 | 0.0097985896 | 1.5500979 | 1.6927758 | 1.8773146 | 0.068309669 | 1.1623166 | 3.3111151 |

## 5. Comparación descriptiva con 2B.2

La comparación usa exactamente los mismos 31 registros y sus denominadores. Se recuperan las predicciones archivadas de 2B.2; no se exige que las tasas constantes reproduzcan un modelo anterior con progresiones variables. Los modelos no están necesariamente anidados: más parámetros no garantizan un menor J. No hay validación fuera de muestra por comparar dos ajustes a la misma serie.

| Indicador | RMSE 2B.2 | RMSE constantes | MAE 2B.2 | MAE constantes | Σr² 2B.2 | Σr² constantes | ΔΣr² |
|---|---|---|---|---|---|---|---|
| HPV_f | 8084.3437 | 7655.3892 | 5838.7102 | 6379.7709 | 1.3736358 | 1.3641519 | -0.0094838434 |
| LSIL | 15329.909 | 10524.433 | 13235.821 | 9720.5148 | 1.7473137 | 1.1033322 | -0.64398151 |
| HSIL | 920.8336 | 1014.0029 | 732.35077 | 862.81571 | 0.79772255 | 0.5914771 | -0.20624545 |
| CC | 433.22434 | 653.59239 | 370.29309 | 479.48132 | 0.16999892 | 0.2521539 | 0.082154972 |

Los signos de ΔΣr² identifican mejoras o deterioros dentro del objetivo; RMSE y MAE se interpretan por separado en casos. `indicator_metrics.csv` incluye cada candidata y cada indicador.

### HPV_f

| Año | SICAM/referencia | 2B.2 | Tasas constantes | Δ casos | |Δ| casos | Error % |
|---|---|---|---|---|---|---|
| 2016 | 27319 | 26061.974 | 17682.133 | -9636.8667 | 9636.8667 | -35.275327 |
| 2017 | 22360 | 8165.4353 | 11619.333 | -10740.667 | 10740.667 | -48.035185 |
| 2018 | 18316 | 8061.4104 | 10077.527 | -8238.4732 | 8238.4732 | -44.979653 |
| 2019 | 22393 | 8293.0169 | 9690.3156 | -12702.684 | 12702.684 | -56.72614 |
| 2020 | 6686 | 9677.4911 | 10799.386 | 4113.3863 | 4113.3863 | 61.52238 |
| 2021 | 10349 | 12737.398 | 13369.434 | 3020.4341 | 3020.4341 | 29.185758 |
| 2022 | 14118 | 14821.482 | 14412.746 | 294.74637 | 294.74637 | 2.0877346 |
| 2023 | 15900 | 15079.854 | 13609.091 | -2290.9087 | 2290.9087 | -14.408231 |

### LSIL

| Año | SICAM/referencia | 2B.2 | Tasas constantes | Δ casos | |Δ| casos | Error % |
|---|---|---|---|---|---|---|
| 2016 | 10798 | 12537.537 | 16753.744 | 5955.7441 | 5955.7441 | 55.155992 |
| 2017 | 35321 | 13694.083 | 21302.627 | -14018.373 | 14018.373 | -39.688494 |
| 2018 | 32592 | 11197.035 | 19947.254 | -12644.746 | 12644.746 | -38.797085 |
| 2019 | 34019 | 12847.017 | 19214.406 | -14804.594 | 14804.594 | -43.518603 |
| 2020 | 15929 | 14287.701 | 19216.829 | 3287.8287 | 3287.8287 | 20.640522 |
| 2021 | 26044 | 16018 | 20604.893 | -5439.1074 | 5439.1074 | -20.884301 |
| 2022 | 32140 | 18142.283 | 22070.689 | -10069.311 | 10069.311 | -31.329531 |
| 2023 | 33705 | 19416.85 | 22160.586 | -11544.414 | 11544.414 | -34.25134 |

### HSIL

| Año | SICAM/referencia | 2B.2 | Tasas constantes | Δ casos | |Δ| casos | Error % |
|---|---|---|---|---|---|---|
| 2016 | 4317 | 4351.6053 | 3695.5305 | -621.46951 | 621.46951 | -14.395866 |
| 2017 | 4052 | 2712.9885 | 3676.1382 | -375.86179 | 375.86179 | -9.2759572 |
| 2018 | 3865 | 3193.0892 | 3651.4214 | -213.5786 | 213.5786 | -5.5259663 |
| 2019 | 4609 | 3541.1607 | 3575.3346 | -1033.6654 | 1033.6654 | -22.427108 |
| 2020 | 2231 | 3910.0866 | 3494.7109 | 1263.7109 | 1263.7109 | 56.643251 |
| 2021 | 3745 | 4445.8907 | 3478.9618 | -266.03816 | 266.03816 | -7.1038226 |
| 2022 | 5015 | 5097.1797 | 3559.2393 | -1455.7607 | 1455.7607 | -29.028129 |
| 2023 | 5325 | 5608.2823 | 3652.5594 | -1672.4406 | 1672.4406 | -31.407335 |

### CC

| Año | SICAM/referencia | 2B.2 | Tasas constantes | Δ casos | |Δ| casos | Error % |
|---|---|---|---|---|---|---|
| 2016 | 1374 | 2018.2327 | 1427.2118 | 53.211753 | 53.211753 | 3.8727623 |
| 2017 | 2544 | 2720.7833 | 2653.7387 | 109.7387 | 109.7387 | 4.313628 |
| 2018 | 3043 | 2494.3027 | 2958.0338 | -84.96619 | 84.96619 | -2.792185 |
| 2019 | 3203 | 2872.0524 | 2993.2381 | -209.76189 | 209.76189 | -6.5489194 |
| 2020 | 2246 | 2951.5203 | 2946.666 | 700.66599 | 700.66599 | 31.196171 |
| 2021 | 2950 | 2962.0049 | 2903.2733 | -46.726733 | 46.726733 | -1.583957 |
| 2022 | 3979 | 3429.611 | 2921.3063 | -1057.6937 | 1057.6937 | -26.581897 |
| 2023 | 4133 | 3864.2908 | 2986.1839 | -1146.8161 | 1146.8161 | -27.747788 |

![Incidencias y comparación con SICAM](../results/tr4_constant_progression_calibration/run_20261105/annual_incidence.png)

![Errores relativos anuales](../results/tr4_constant_progression_calibration/run_20261105/annual_relative_errors.png)

## 6. Tendencias temporales

Se comparan signos, diferencias de casos y porcentajes entre años consecutivos registrados. CC comienza en 2017→2018. La coincidencia de signos no implica reproducir amplitudes.

| Candidata | Indicador | Sentidos correctos | Comparaciones | Media |diferencia de variación| (puntos porcentuales) |
|---|---|---|---|---|
| reference_2B2 | HPV_f | 6 | 7 | 32.522185 |
| reference_2B2 | LSIL | 6 | 7 | 52.404164 |
| reference_2B2 | HSIL | 5 | 7 | 28.779617 |
| reference_2B2 | CC | 4 | 6 | 21.559752 |
| strict_vaccinated_seed | HPV_f | 4 | 7 | 29.491815 |
| strict_vaccinated_seed | LSIL | 5 | 7 | 48.513201 |
| strict_vaccinated_seed | HSIL | 5 | 7 | 26.243726 |
| strict_vaccinated_seed | CC | 5 | 6 | 18.210869 |

| Indicador | Intervalo | Δ SICAM casos | Δ simulado casos | SICAM % | Simulado % | Sentido correcto |
|---|---|---|---|---|---|---|
| HPV_f | 2016→2017 | -4959 | -6062.8007 | -18.152202 | -34.287722 | True |
| HPV_f | 2017→2018 | -4044 | -1541.8058 | -18.085868 | -13.269315 | True |
| HPV_f | 2018→2019 | 4077 | -387.21125 | 22.259227 | -3.8423242 | False |
| HPV_f | 2019→2020 | -15707 | 1109.0708 | -70.142455 | 11.445146 | False |
| HPV_f | 2020→2021 | 3663 | 2570.0478 | 54.78612 | 23.798091 | True |
| HPV_f | 2021→2022 | 3769 | 1043.3123 | 36.418978 | 7.803713 | True |
| HPV_f | 2022→2023 | 1782 | -803.65503 | 12.622184 | -5.576002 | False |
| LSIL | 2016→2017 | 24523 | 4548.8829 | 227.10687 | 27.151441 | True |
| LSIL | 2017→2018 | -2729 | -1355.3731 | -7.7262818 | -6.3624692 | True |
| LSIL | 2018→2019 | 1427 | -732.84755 | 4.3783751 | -3.673927 | False |
| LSIL | 2019→2020 | -18090 | 2.4223625 | -53.176166 | 0.012607012 | False |
| LSIL | 2020→2021 | 10115 | 1388.0639 | 63.500534 | 7.2231682 | True |
| LSIL | 2021→2022 | 6096 | 1465.7962 | 23.406543 | 7.1138258 | True |
| LSIL | 2022→2023 | 1565 | 89.896974 | 4.8693217 | 0.40731386 | True |
| HSIL | 2016→2017 | -265 | -19.392272 | -6.1385221 | -0.52474935 | True |
| HSIL | 2017→2018 | -187 | -24.716811 | -4.6150049 | -0.67235804 | True |
| HSIL | 2018→2019 | 744 | -76.086822 | 19.249677 | -2.083759 | False |
| HSIL | 2019→2020 | -2378 | -80.623645 | -51.594706 | -2.2549958 | True |
| HSIL | 2020→2021 | 1514 | -15.749092 | 67.861945 | -0.45065506 | False |
| HSIL | 2021→2022 | 1270 | 80.277494 | 33.911883 | 2.3075129 | True |
| HSIL | 2022→2023 | 310 | 93.320071 | 6.1814556 | 2.6219105 | True |
| CC | 2017→2018 | 499 | 304.29511 | 19.61478 | 11.466657 | True |
| CC | 2018→2019 | 160 | 35.204301 | 5.2579691 | 1.190125 | True |
| CC | 2019→2020 | -957 | -46.57212 | -29.878239 | -1.555911 | True |
| CC | 2020→2021 | 704 | -43.392724 | 31.344613 | -1.4726041 | False |
| CC | 2021→2022 | 1029 | 18.033058 | 34.881356 | 0.62112852 | True |
| CC | 2022→2023 | 154 | 64.877608 | 3.8703192 | 2.2208424 | True |

Las diferencias temporales se evalúan sin cambiar el objetivo. La hipótesis de progresiones y betas constantes puede limitar las fluctuaciones reproducibles; los residuos por año permiten identificarlo sin atribuir automáticamente una causa clínica o cambiar ecuaciones.

## 7. Familias de parámetros y trayectorias reconstruidas

Se predeclararon márgenes de J de 1% y 5% para describir candidatas próximas. No son intervalos de confianza ni una muestra probabilística. Se separan `all_admissible`, `converged_only` y `budget_or_failure_only`; los puntos de presupuesto no se presentan como óptimos. La dispersión observada es solo la encontrada con estas semillas y límites computacionales.

| Margen de J | Candidatas | Parámetro | Mínimo | Máximo | Rango |
|---|---|---|---|---|---|
| 0.01 | 7 | Vf0 | 0.99062911 | 0.99559717 | 0.0049680597 |
| 0.01 | 7 | If0 | 7.7297911e-37 | 1.4389363e-35 | 1.3616384e-35 |
| 0.01 | 7 | L0 | 0.0025735971 | 0.0025847978 | 1.1200771e-05 |
| 0.01 | 7 | H0 | 3.9022978e-10 | 1.7288467e-06 | 1.7284565e-06 |
| 0.01 | 7 | Cf0 | 0.0018180333 | 0.0059671784 | 0.0041491451 |
| 0.01 | 7 | Im0 | 0.0097985896 | 0.038311786 | 0.028513197 |
| 0.01 | 7 | beta_f | 0.3938665 | 1.5500979 | 1.1562314 |
| 0.01 | 7 | beta_m | 1.6927758 | 6.7377457 | 5.0449699 |
| 0.01 | 7 | PL | 1.8773146 | 1.8916014 | 0.014286841 |
| 0.01 | 7 | PH | 0.068309669 | 0.068510744 | 0.00020107475 |
| 0.01 | 7 | PrC | 1.1608861 | 1.1625735 | 0.001687401 |
| 0.05 | 11 | Vf0 | 0.22284066 | 0.99559717 | 0.77275651 |
| 0.05 | 11 | If0 | 7.7297911e-37 | 1.004351e-34 | 9.9662123e-35 |
| 0.05 | 11 | L0 | 0.0025735971 | 0.0027059549 | 0.00013235787 |
| 0.05 | 11 | H0 | 1.4300314e-38 | 1.7288467e-06 | 1.7288467e-06 |
| 0.05 | 11 | Cf0 | 1.396307e-36 | 0.0059671784 | 0.0059671784 |
| 0.05 | 11 | Im0 | 2.4124288e-34 | 0.038311786 | 0.038311786 |
| 0.05 | 11 | beta_f | 0.010657711 | 1.5500979 | 1.5394402 |
| 0.05 | 11 | beta_m | 1.6927758 | 485.37049 | 483.67771 |
| 0.05 | 11 | PL | 1.8773146 | 2.2941349 | 0.41682028 |
| 0.05 | 11 | PH | 0.067484184 | 0.068510744 | 0.0010265596 |
| 0.05 | 11 | PrC | 1.1608861 | 1.191134 | 0.030247886 |

Rangos temporales máximos de stocks entre candidatas próximas:

| Margen | Grupo | Stock | Candidatas | Máximo rango | t del máximo | Mínimo allí | Máximo allí |
|---|---|---|---|---|---|---|---|
| 0.01 | all_admissible | If | 7 | 5.9978658e-06 | 1.31 | 0.00049858665 | 0.00050458452 |
| 0.01 | all_admissible | L | 7 | 1.1200771e-05 | 0 | 0.0025735971 | 0.0025847978 |
| 0.01 | all_admissible | H | 7 | 1.7284565e-06 | 0 | 3.9022978e-10 | 1.7288467e-06 |
| 0.01 | all_admissible | Cf | 7 | 0.0041491451 | 0 | 0.0018180333 | 0.0059671784 |
| 0.01 | budget_or_failure_only | If | 7 | 5.9978658e-06 | 1.31 | 0.00049858665 | 0.00050458452 |
| 0.01 | budget_or_failure_only | L | 7 | 1.1200771e-05 | 0 | 0.0025735971 | 0.0025847978 |
| 0.01 | budget_or_failure_only | H | 7 | 1.7284565e-06 | 0 | 3.9022978e-10 | 1.7288467e-06 |
| 0.01 | budget_or_failure_only | Cf | 7 | 0.0041491451 | 0 | 0.0018180333 | 0.0059671784 |
| 0.05 | all_admissible | If | 11 | 0.00012057639 | 1.11 | 0.00039112617 | 0.00051170256 |
| 0.05 | all_admissible | L | 11 | 0.00015316666 | 8 | 0.0021999915 | 0.0023531581 |
| 0.05 | all_admissible | H | 11 | 4.0697052e-06 | 3.13 | 0.00010631865 | 0.00011038835 |
| 0.05 | all_admissible | Cf | 11 | 0.0059671784 | 0 | 1.3165537e-36 | 0.0059671784 |
| 0.05 | converged_only | If | 4 | 2.1113919e-05 | 0.61 | 0.00038218676 | 0.00040330068 |
| 0.05 | converged_only | L | 4 | 3.4547006e-05 | 0 | 0.0026714079 | 0.0027059549 |
| 0.05 | converged_only | H | 4 | 1.8221212e-06 | 2.12 | 0.00010523403 | 0.00010705615 |
| 0.05 | converged_only | Cf | 4 | 1.6949116e-06 | 8 | 0.00059440449 | 0.00059609941 |
| 0.05 | budget_or_failure_only | If | 7 | 5.9978658e-06 | 1.31 | 0.00049858665 | 0.00050458452 |
| 0.05 | budget_or_failure_only | L | 7 | 1.1200771e-05 | 0 | 0.0025735971 | 0.0025847978 |
| 0.05 | budget_or_failure_only | H | 7 | 1.7284565e-06 | 0 | 3.9022978e-10 | 1.7288467e-06 |
| 0.05 | budget_or_failure_only | Cf | 7 | 0.0041491451 | 0 | 0.0018180333 | 0.0059671784 |

If/L/H/Cf y Bf=If+L+H son stocks normalizados, no casos nuevos anuales; no se comparan directamente con SICAM. Una buena reproducción de incidencias puede coexistir con trayectorias de prevalencia distintas. Si una envolvente solo tiene una candidata, su ancho cero no demuestra certeza; si no hay candidatas convergidas en un margen, se informa como ausencia de esa envolvente. Los refinamientos comparten linaje con sus semillas y no proporcionan independencia estadística.

![Stocks y envolventes descriptivas](../results/tr4_constant_progression_calibration/run_20261105/prevalence_trajectories.png)

## Diagnóstico local admisible en el borde

Para evitar diferencias individuales bloqueadas por Sf0≈0 se calcula además un Jacobiano 31×11 en una carta local del simplex. El compartimento dependiente es Vf0; se deriva por balance y no se fija a su estimación. Las coordenadas son ['Sf0', 'If0', 'L0', 'H0', 'Cf0', 'Im0', 'beta_f', 'beta_m', 'PL', 'PH', 'PrC']. Este cambio permite perturbar If0 intercambiando masa con el compartimento dependiente.

Diagnóstico completo, pasos y estabilidad h/2 y 2h: [tangent_identifiability.json](../results/tr4_constant_progression_calibration/run_20261105/tangent_identifiability.json).

Rango de máquina=11; condición escalada=159524.58; rangos con umbrales relativos={'0.001': 6, '1e-06': 11, '1e-09': 11}. Un rango numérico completo con condición elevada no demuestra identificabilidad práctica. El paso nominal es 0.001*max(|coordenada|, escala física de referencia); se contrasta con la mitad y el doble.

| Coordenada | Esquema | Cambio h/2 | Cambio 2h |
|---|---|---|---|
| Sf0 | forward_tangent | 6.5664567e-06 | 1.3168089e-05 |
| If0 | forward_tangent | 2.2535547e-06 | 4.5070561e-06 |
| L0 | central_tangent | 3.0364331e-11 | 4.1280242e-11 |
| H0 | forward_tangent | 7.7270451e-08 | 1.5450976e-07 |
| Cf0 | central_tangent | 2.3781113e-08 | 1.3990296e-08 |
| Im0 | central_tangent | 2.2259687e-11 | 5.887763e-11 |
| beta_f | central_tangent | 9.0173331e-08 | 3.6070081e-07 |
| beta_m | central_tangent | 2.0598144e-06 | 8.2392644e-06 |
| PL | central_tangent | 1.4509549e-07 | 5.8044489e-07 |
| PH | central_tangent | 3.6844854e-07 | 1.4738041e-06 |
| PrC | central_tangent | 5.3035281e-07 | 2.1213532e-06 |

## Comparación por pares de soluciones convergidas

Además de las bandas alrededor del mejor J, se comparan pares convergidos cuya diferencia relativa de J sea ≤1% entre sí. No necesariamente pertenecen al margen del 1% de la mejor candidata global explorada. Es otro contraste descriptivo, no una prueba estadística. `pairwise_solution_comparison.csv` conserva todos los pares y las diferencias de los ocho stocks en una malla común.

| Candidata 1 | Candidata 2 | J 1 | J 2 | Diferencia J % | Máx |ΔVf| | Máx |ΔIf| | Máx |ΔL| | Máx |ΔH| | Máx |ΔCf| | Máx |ΔIm| |
|---|---|---|---|---|---|---|---|---|---|---|
| small_reservoir | cancer_stock_seed | 3.4733512 | 3.471486 | 0.053727669 | 0.15511675 | 2.1113919e-05 | 2.7840793e-05 | 1.6359154e-06 | 1.6949116e-06 | 0.067141978 |
| cancer_stock_seed | fast_progression_seed | 3.471486 | 3.4727959 | 0.037730853 | 0.11949793 | 1.7464022e-05 | 3.4547006e-05 | 1.8221212e-06 | 1.4450297e-06 | 0.064297576 |
| previous_joint | small_reservoir | 3.471919 | 3.4733512 | 0.041251459 | 0.085312023 | 9.6645418e-06 | 1.6479806e-05 | 5.4325683e-07 | 3.859148e-07 | 0.031483293 |
| previous_joint | cancer_stock_seed | 3.471919 | 3.471486 | 0.012471065 | 0.069804725 | 1.1575555e-05 | 1.7880548e-05 | 1.0931948e-06 | 1.3697769e-06 | 0.03569068 |
| previous_joint | fast_progression_seed | 3.471919 | 3.4727959 | 0.025256638 | 0.049693205 | 5.8978094e-06 | 1.6666458e-05 | 7.3192682e-07 | 8.4384889e-07 | 0.028667702 |
| small_reservoir | fast_progression_seed | 3.4733512 | 3.4727959 | 0.015990783 | 0.035618819 | 3.8826821e-06 | 2.6602218e-05 | 2.9655247e-07 | 4.5870212e-07 | 0.0029136817 |

Una gran diferencia de Vf o Im puede coexistir con diferencias menores de If/L/H; no se afirma que todas las trayectorias estén igualmente indeterminadas. Las diferencias de Cf también deben distinguirse de la precisión del flujo de entrada a CC. La ausencia de pares en esta tabla no demuestra identificabilidad: puede reflejar falta de convergencia o el presupuesto finito.

## 8. Sensibilidad e identificabilidad práctica

Se calcula el Jacobiano físico 31×11 por diferencias centradas o unilaterales admisibles, contrastando h/2 y 2h. Si una dirección individual queda bloqueada por una cara del simplex se marca como tal; una columna cero en ese caso no significa que el parámetro carezca de efecto en todas las direcciones tangentes. Los pasos por debajo de 1e-12 se señalan como limitados por resolución.

Escalas físicas de SVD: [0.9955971684926825, 1e-05, 0.002584797845349481, 1e-06, 0.0018180332716903145, 0.009798589625116892, 1.5500978950787117, 1.6927757573112743, 1.8773145820436992, 0.06830966894071398, 1.162316555256802]. Se usa `D=J_físico*diag(escalas)` con escalas=max(|theta|,0.001*escala de referencia); también se guarda el análisis con escalas físicas fijas [0.03, 0.01, 0.003, 0.001, 0.001, 0.05, 0.1, 10.0, 0.5, 0.3, 0.5]. No son errores estándar ni nuevos pesos.

| Índice | Valor singular escalado |
|---|---|
| 1 | 9.0787697 |
| 2 | 4.1390728 |
| 3 | 3.2059487 |
| 4 | 1.0401344 |
| 5 | 0.61671248 |
| 6 | 0.43623392 |
| 7 | 0.23403348 |
| 8 | 0.0012901665 |
| 9 | 0.0007553663 |
| 10 | 9.118921e-05 |
| 11 | 1.6191275e-17 |

Rango de máquina=10; condición=5.6071987e+17; rangos por umbrales relativos={'0.001': 7, '1e-06': 10, '1e-09': 10}. Condición con escalas físicas fijas=5.553428e+16; en coordenadas escaladas del optimizador=66514172. Las diferencias entre representaciones y los pisos cerca de cero deben considerarse antes de atribuir una dirección débil a la información epidemiológica.

| Parámetro | Esquema | Paso real | Cambio columna h/2 | Cambio columna 2h |
|---|---|---|---|---|
| Vf0 | backward_boundary | 0.00099559717 | 2.1771234e-05 | 4.3597395e-05 |
| If0 | unresolved_single_axis_at_simplex_boundary | 2.3980817e-14 | 0 | 0 |
| L0 | backward_boundary | 3e-06 | 1.5441884e-06 | 3.088365e-06 |
| H0 | backward_boundary | 1.9511489e-10 | 0 | 0 |
| Cf0 | backward_boundary | 1.8180333e-06 | 1.3654907e-07 | 2.6941262e-07 |
| Im0 | central | 5e-05 | 1.8711983e-11 | 5.9535805e-11 |
| beta_f | central | 0.0015500979 | 9.0171644e-08 | 3.60702e-07 |
| beta_m | central | 0.01 | 2.0598148e-06 | 8.2392644e-06 |
| PL | central | 0.0018773146 | 1.4513246e-07 | 5.804453e-07 |
| PH | central | 0.0003 | 3.6844686e-07 | 1.4738028e-06 |
| PrC | central | 0.0011623166 | 5.3036289e-07 | 2.121357e-06 |

Dependencias de columnas seleccionadas:

| Parámetro 1 | Parámetro 2 | Coseno |
|---|---|---|
| If0 | PL | 0 |
| L0 | PH | 0.63339213 |
| H0 | PrC | 0.74924717 |
| Im0 | beta_f | 0.77677086 |
| beta_f | beta_m | 0.98142756 |
| Vf0 | Cf0 | 0.98748303 |

Los cosenos no son correlaciones de estimadores bajo un modelo de ruido validado. La dirección singular más débil es [-9.851789123967962e-17, -1.0, 5.2172417922586564e-17, -1.0104664685969205e-14, 1.219257178571198e-13, 1.782176026598427e-14, -1.6610683692588435e-14, 1.666575853480956e-14, 7.63469761516288e-17, 8.8673773052739e-17, -3.934200930183441e-17] en el orden de theta. Parámetros próximos a cero respecto a 1e-6 de sus escalas de referencia: ['If0', 'H0']. La máscara de coordenadas activas de la seleccionada es [0, -1, 0, 0, 1, 0, 0, 0, 0, 0, 0]; no hay cotas superiores de tasas.

En el instante inicial se observan productos PL*If0, PH*L0, PrC*H0 y beta_f*Im0 multiplicado por susceptibilidad efectiva; los datos disponibles son integrales anuales, no esas cantidades instantáneas. La dinámica puede separar parte de sus efectos, pero no se deduce identificabilidad de que 31 sea mayor que 11. Cf0 no aparece directamente en el flujo CC, y Vf0/Cf0 pueden compensar balance, demografía y transmisión. No se fija ninguna CI para mejorar el rango.

Rango numérico completo, convergencia o bajo J no demuestran identificabilidad estructural, unicidad global ni precisión práctica de los once parámetros. Las familias multiinicio, singularidades y trayectorias alternativas deben acompañar cualquier interpretación epidemiológica; no se construyen intervalos de confianza sin un modelo de error defendible.

![Espectro y dependencias](../results/tr4_constant_progression_calibration/run_20261105/identifiability.png)

## 9. Validación numérica y preservación

La implementación pasó las pruebas focalizadas de transformación de todas las CI, dominio no negativo sin techos heredados, constancia de progresiones en fronteras, envenenamiento de las tasas históricas, mismo objeto p para derivadas/acumuladores, 31 residuos, transferencias y presupuesto. `constant_rate_verification.csv` confirma rango temporal cero para las cinco tasas de cada candidata.

Repetición de la candidata: máxima diferencia normalizada=0. Con tolerancias estrictas a theta fijo, J=3.3111151; cambio J=1.9374724e-11 y máximo cambio relativo de predicción=2.2123963e-10. Cada trayectoria de candidata se integró además con el procedimiento instrumentado original: máximo error de población=2.8865799e-15 y máximo error de balance de flujos=2.4182878e-12.

Se verifican finitud, no negatividad hasta 20*atol y conservación hasta 1e-9 en pasos internos y mallas; los pequeños redondeos se conservan, sin recorte o renormalización. Las verificaciones muestreadas no son una prueba continua de positividad. Se distingue fallo numérico de falta de convergencia y de incompatibilidad entre objetivos/hipótesis. Se mantuvieron 434 huellas de archivos anteriores iguales. No se modificaron MATLAB, Tr6, Tr8 ni otras formulaciones.

## 10. Interpretación científica y límites

El resultado evalúa si liberar todas las CI y reemplazar las progresiones históricas por constantes mejora la explicación de los eventos SICAM bajo los demás supuestos conservados. Las CI estimadas son reconstrucciones condicionales, no observaciones. Una CI de frontera o una tasa grande debe reportarse, no eliminarse mediante una cota epidemiológica no justificada.

La vacunación sobre todo Sf, eficacia fija y equivalencia de genotipo/población/evento continúan siendo supuestos; permitir Vf0 libre no valida la traducción de cobertura por cohorte a una tasa poblacional. Liberar progresiones evita imponer los cocientes históricos de casos como riesgos desde stocks prevalentes, pero otras entradas mantienen su construcción original y no aparece validación independiente. La mortalidad de Cf y su tratamiento etario permanecen sin cambios.

Si varios conjuntos de parámetros tienen J próximo y reconstrucciones diferentes, la información disponible no autoriza elegir uno como explicación única. Si faltara convergencia dentro del presupuesto, esa incertidumbre computacional debe distinguirse de no identificabilidad del modelo. La candidata puede conservarse como referencia exploratoria, con todas sus alternativas y condiciones de validez; no se continúa automáticamente con otras calibraciones ni se altera una estructura epidemiológica para reducir errores.

## 11. Reproducción

Desde la raíz, con el entorno activo y rutas nuevas:

```powershell
python -m hpv.models.tr4.constant_progression_calibration --source results/tr4_stage2_initial_conditions/diagnostic_20261105 --prior results/tr4_stage2_joint_least_squares/calibration_20261105 --output results/tr4_constant_progression_calibration/otra_ejecucion
python examples/tr4_constant_progression_report.py --results results/tr4_constant_progression_calibration/otra_ejecucion --report docs/otro_informe_constantes.md
python -m unittest discover -s tests -p test_tr4_constant_progression.py
python -m unittest discover -s tests -p 'test_tr4*.py'
```

`configuration.json` guarda contrato, semillas y presupuesto; `candidate_*.json` y `multistart.json` distinguen convergencia y puntos de presupuesto; los CSV de evaluaciones conservan parámetros y chequeos; `annual_incidence.csv`, `metrics.json` y `temporal_changes.csv` contienen todas las candidatas; `physical_jacobian.csv`, `coordinate_jacobian.csv` e `identifiability.json` conservan el diagnóstico; `trajectories.csv`, `trajectory_envelopes.csv` y `parameter_family_ranges.csv` describen dispersión; `effective_parameters.csv` verifica tasas constantes. Se rechazan sobrescrituras.

[Configuración](../results/tr4_constant_progression_calibration/run_20261105/configuration.json). [Candidata y familias](../results/tr4_constant_progression_calibration/run_20261105/selected_solution.json). [Comparación 2B.2](../results/tr4_constant_progression_calibration/run_20261105/comparison_2B2.csv). [Módulo](../src/hpv/models/tr4/constant_progression_calibration.py). [Pruebas](../tests/test_tr4_constant_progression.py).

## Recuperación del análisis posterior

La optimización de ocho inicios y tres refinamientos se completó antes de un fallo en la comprobación instrumentada adicional de trayectorias. Las once candidatas pasan los umbrales originales al integrar esta comprobación con rtol=1e-11 y atol=1e-14. No se relajaron umbrales ni se repitió la optimización. Las incidencias y J de comparación conservan la tolerancia de referencia. El diagnóstico está en `postprocessing_integration_diagnosis.json`.

La recuperación conserva los once puntos finales, sus estados de convergencia y contadores. No se recuperaron las trazas internas de las tres optimizaciones estrictas; sí se conservaron sus parámetros finales, J, nfev/njev y simulaciones totales. Esta limitación de trazabilidad queda registrada en `postprocessing_recovery.json`.

## Pruebas ejecutadas

Código de salida unittest=0. [Registro completo](../results/tr4_constant_progression_calibration/run_20261105/validation_tr4.txt). La generación de este informe no vuelve a ejecutar pruebas.
