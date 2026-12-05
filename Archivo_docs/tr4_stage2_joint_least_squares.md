# Tr4 — Etapa 2B.2: calibración conjunta de seis parámetros

Fecha: 5 de noviembre de 2026. Alcance exclusivo: `theta=(If0,L0,H0,beta_f,beta_m,a_L)`. Se reutilizan datos y ecuaciones del proyecto; no hay datos externos, cambios de hipótesis o calibraciones de otros modelos.

## 1. Resultado y alcance

La candidata seleccionada procede de **central_prior_PL**, con J=4.088671 frente a 1369.041 en A y 91.64052 en B; mejora respecto a A de 99.70135%. Convergencia declarada del inicio seleccionado: **True**. Es el menor error entre las candidatas admisibles obtenidas dentro del presupuesto, no una afirmación de mínimo global.

| Parámetro | Valor estimado |
|---|---|
| If0 | 1.180845e-18 |
| L0 | 0.0007668061 |
| H0 | 0.000134239 |
| beta_f | 0.07843115 |
| beta_m | 57.7515 |
| a_L | 1.040957 |

Acuerdos de sentido del cambio anual: HPV_f: 6/7; LSIL: 6/7; HSIL: 5/7; CC: 4/6. Las tablas siguientes separan magnitud, errores por indicador y cambios interanuales: una reducción de J no garantiza reproducir toda variación temporal ni identifica por sí sola seis parámetros epidemiológicos.

La solución se conserva como candidata condicional, con las limitaciones de convergencia, sensibilidad y compatibilidad epidemiológica descritas abajo. **If0 está en la frontera cero y beta_m es unas 960 veces la referencia anchor2016.** No se activan las cotas superiores numéricas de tasas; el valor masculino requiere interpretación epidemiológica independiente, que estos datos femeninos no suministran por sí solos. No se continuó con Tr6, Tr8 ni otras calibraciones.

La mejora de magnitud es clara en los cuatro indicadores, pero no se reproducen todas las fluctuaciones: HPV y LSIL quedan aproximadamente 56–66% por debajo de SICAM en 2017–2019. En 2020, los cuatro indicadores simulados aumentan respecto a 2019 mientras sus registros disminuyen. Los errores de 2020 son +44.74% (HPV), −10.30% (LSIL), +75.26% (HSIL) y +31.41% (CC). Un error de nivel relativamente pequeño, como el de LSIL 2020, puede coincidir con un sentido temporal equivocado.

## 2. Configuración y observaciones

Tr4 completo `(Sf,Vf,If,L,H,Cf,Sm,Im)`. LSODA mediante solve_ivp, rtol=1e-9, atol=1e-12, paso máximo 0.05 años, t=0..8 (inicio de 2016 hasta inicio de 2024). `constant_population_differentiated` se pasa explícitamente; Nf=Nm=1. Se mantienen calendario vacunal histórico, eficacia 0.93, PH, PrC, recuperación, regresiones y demografía. Betas constantes durante los ocho años, ahora libres en theta.

Se leen tasas y observaciones congeladas de 2A, sin reconstruir PL ni otras tasas. Solo PL se multiplica localmente por a_L. El cierre de [2023,2024] mantiene tasas no vacunales de 2023; los intervalos anteriores conservan interpolación lineal. k_f es constante por tramo anual, incluidos sus extremos de evaluación dentro de cada resolución. No se usa un nodo proyectado 2024.

CI fijas: Vf0=0.0277756, Cf0=0.000318, Im0=0.05. Los susceptibles se calculan por balance.

Observaciones del objetivo: 8 HPV femenino + 8 LSIL + 8 HSIL + 7 CC (2017–2023) = **31 residuos**. CC 2016 queda únicamente como referencia reconstruida; la incidencia masculina derivada se excluye por completo del ajuste. No se presupone independencia estadística de los registros. Las fuentes y los conteos son los mismos de las etapas anteriores.

Se reutilizan cinco acumuladores anuales de `q_f=beta_f*(Im/Nm)*(Sf+0.07Vf)`, `q_m=beta_m*((If+L+H)/Nf)*Sm`, `q_L=a_L*PL_hist*If`, `q_H=PH*L`, `q_C=PrC*H`. Los casos equivalentes femeninos son sus integrales normalizadas multiplicadas por Pob_F SICAM del año. q_m se conserva en el integrador y no se incorpora al objetivo.

El proveedor local evalúa esos mismos nodos históricos por interpolación vectorial; las pruebas lo contrastan con el interpolador anterior y la solución seleccionada vuelve a integrarse con el procedimiento instrumentado de 2A.1.

## 3. Objetivo, restricciones y escalamiento

`r_(j,y)=(casos_simulados_(j,y)−casos_SICAM_(j,y))/casos_SICAM_(j,y)`; `J=Σr²` sobre las 31 celdas registradas. Se utiliza `scipy.optimize.least_squares(method='trf',loss='linear')` con pesos relativos fijos; no se añaden penalizaciones epidemiológicas, robustificación ni objetivos de tendencia. SciPy informa cost=J/2; las cifras del informe y los CSV usan J.

### Parametrización del balance

Con `R=1−Vf0−Cf0`, `u0,u1,u2∈[0,1]`:

`If0=R*u0`, `L0=R*(1−u0)*u1`, `H0=R*(1−u0)*(1−u1)*u2`.

Así `Sf0=R*(1−u0)*(1−u1)*(1−u2)` en aritmética exacta; el procedimiento recupera los susceptibles por balance y verifica no negatividad. No se estiman susceptibles aparte, no se renormalizan trayectorias y no se recortan estados. Las tasas se parametrizan `rate=s*expm1(w)`, con escalas s=[0.1, 0.1, 0.05] para beta_f, beta_m y a_L. Se incluyen tasas cero en el dominio matemático.

Cotas científicas/matemáticas impuestas: no negatividad y simplex femenino con stocks fijos. Las referencias bibliográficas de CI de etapas previas no se convierten en límites mexicanos validados y no se imponen como cotas duras.

Cotas **numéricas exploratorias**: beta_f≤1000, beta_m≤1000 año⁻¹ y a_L≤10000. Se eligen amplias para acotar la exploración computacional; no son intervalos epidemiológicos, no validan valores extremos y pueden condicionar una solución si se activan. No se modifican tras observar resultados.

Escalas de coordenadas del optimizador: [0.01, 0.005, 0.001, 1.0, 1.0, 1.0]. Jacobiano de optimización: diferencias progresivas con h=2e-5*max(|z|,escala); paso hacia atrás en una cota superior. Son escalas de parámetros, no cambios en pesos del objetivo. La SVD se interpreta después con derivadas físicas y escalas explícitas, no con la mezcla de unidades del Jacobiano bruto.

## 4. Reproducción y estrategia con presupuesto

A (CI/betas centrales, a_L=1) y B (CI/betas centrales, a_L=0.04645124) se reprodujeron antes de optimizar. Diferencia máxima normalizada respecto a los archivos: A=4.744929e-14, B=9.681709e-14. En B se usa la precisión completa del óptimo 2B.1, cuya referencia redondeada solicitada es 0.046451243. A reproduce LSIL 2016≈260219.944 y B≈16889.215 casos.

Presupuesto fijado antes de los resultados: cinco inicios; máximo 80 evaluaciones residuales de least_squares por inicio, 600 simulaciones reales por inicio, 180 segundos por inicio y 900 segundos de búsqueda principal. Los cálculos del Jacobiano cuentan como simulaciones aunque no entren todos en nfev de SciPy. Refinamiento de tolerancia: máximo 30 evaluaciones residuales, 225 simulaciones y 120 segundos. Se interrumpe al agotar presupuesto y se conserva el mejor punto admisible encontrado, identificándolo como tal. Los errores numéricos no se convierten en penalizaciones artificiales.

Tolerancias del optimizador: ftol=xtol=1e-7, gtol=1e-6. Tiempo de búsqueda principal: 30.07222 segundos; 0 de los cinco inicios agotaron algún presupuesto.

| Inicio | Theta inicial | Theta final | J | Convergió | nfev/njev | Simulaciones | Estado/presupuesto |
|---|---|---|---|---|---|---|---|
| central_a1 | 0.024, 0.0062832, 0.0007176, 0.02563612, 0.06014421, 1 | 2.311851e-16, 0.0007668037, 0.0001342401, 0.07842929, 57.75305, 1.040978 | 4.088671 | True | 23/21 | 149 | 2; agotado=False |
| central_prior_PL | 0.024, 0.0062832, 0.0007176, 0.02563612, 0.06014421, 0.04645124 | 1.180845e-18, 0.0007668061, 0.000134239, 0.07843115, 57.7515, 1.040957 | 4.088671 | True | 22/18 | 130 | 2; agotado=False |
| small_reservoir | 0.0024, 0.00062832, 7.176e-05, 0.1, 1, 0.3 | 2.217052e-15, 0.0007668104, 0.0001342364, 0.07843411, 57.74899, 1.040924 | 4.088671 | True | 11/11 | 77 | 2; agotado=False |
| small_CI_high_male_transmission | 0.001, 0.0005, 0.0001, 0.1, 50, 1 | 1.045885e-15, 0.0007668105, 0.0001342362, 0.07843379, 57.74926, 1.040927 | 4.088671 | True | 11/11 | 77 | 2; agotado=False |
| moderate_reservoir | 0.005, 0.001, 0.0003, 0.2, 5, 0.1 | 1.921573e-13, 0.0007668184, 0.0001342322, 0.07843867, 57.74513, 1.040872 | 4.088671 | True | 14/13 | 92 | 2; agotado=False |

Los dos primeros inicios usan las referencias centrales; los otros tres son perturbaciones exploratorias admisibles predefinidas, no estimaciones epidemiológicas adicionales. Los mensajes completos, optimalidad en coordenadas y máscaras de restricciones activas están en `multistart.json`. Un estado exitoso de SciPy acredita su criterio local de terminación; no es evidencia de ajuste epidemiológico suficiente.

## 5. Comparación A/B/C de errores e incidencias

Todas las métricas principales emplean exactamente las mismas observaciones: CC 2016 se excluye también al comparar A y B, aunque informes anteriores lo incluyeran en métricas descriptivas de CC.

| Escenario | Indicador | RMSE casos | MAE casos | Σr² | Máximo |error relativo| % |
|---|---|---|---|---|---|
| A_historical | HPV_f | 17251.68 | 16381.73 | 7.553891 | 99.88003 |
| A_historical | LSIL | 95807.81 | 56746.03 | 546.7297 | 2309.89 |
| A_historical | HSIL | 27558.67 | 25423.41 | 427.8323 | 1112.528 |
| A_historical | CC | 20817.37 | 19975 | 386.9253 | 1052.273 |
| B_PL_only | HPV_f | 17259.62 | 16392.01 | 7.568166 | 99.97365 |
| B_PL_only | LSIL | 23909.23 | 22272.41 | 5.158464 | 97.34077 |
| B_PL_only | HSIL | 9715.408 | 5926.08 | 41.98764 | 597.7338 |
| B_PL_only | CC | 6153.298 | 4719.967 | 36.92625 | 501.8554 |
| C_joint | HPV_f | 8084.344 | 5838.71 | 1.373636 | 63.48195 |
| C_joint | LSIL | 15329.91 | 13235.82 | 1.747314 | 65.64484 |
| C_joint | HSIL | 920.8336 | 732.3508 | 0.7977225 | 75.26161 |
| C_joint | CC | 433.2243 | 370.2931 | 0.1699989 | 31.4123 |

La suma de las cuatro Σr² coincide con J de cada escenario. Los CSV guardan diferencias firmadas, absolutas y porcentuales para todos los escenarios. En las tablas siguientes Δ C = simulado C − registrado; CC 2016 es referencia reconstruida excluida del ajuste y de los errores principales.

### HPV_f

| Año | SICAM/referencia | A histórico | B solo PL | C conjunto | Δ C casos | |Δ C| casos | Error C % |
|---|---|---|---|---|---|---|---|
| 2016 | 27319 | 5782.949 | 5788.014 | 26061.97 | -1257.026 | 1257.026 | -4.60129 |
| 2017 | 22360 | 346.2405 | 346.6763 | 8165.435 | -14194.56 | 14194.56 | -63.48195 |
| 2018 | 18316 | 105.8163 | 97.54759 | 8061.41 | -10254.59 | 10254.59 | -55.98706 |
| 2019 | 22393 | 46.53363 | 34.15907 | 8293.017 | -14099.98 | 14099.98 | -62.96603 |
| 2020 | 6686 | 31.82126 | 16.50527 | 9677.491 | 2991.491 | 2991.491 | 44.74261 |
| 2021 | 10349 | 29.45214 | 10.84687 | 12737.4 | 2388.398 | 2388.398 | 23.07854 |
| 2022 | 14118 | 25.24217 | 7.014952 | 14821.48 | 703.4822 | 703.4822 | 4.982874 |
| 2023 | 15900 | 19.07584 | 4.189057 | 15079.85 | -820.1464 | 820.1464 | -5.158153 |

### LSIL

| Año | SICAM/referencia | A histórico | B solo PL | C conjunto | Δ C casos | |Δ C| casos | Error C % |
|---|---|---|---|---|---|---|---|
| 2016 | 10798 | 260219.9 | 16889.22 | 12537.54 | 1739.537 | 1739.537 | 16.10981 |
| 2017 | 35321 | 124711.1 | 15548.19 | 13694.08 | -21626.92 | 21626.92 | -61.22963 |
| 2018 | 32592 | 66079.93 | 8191.179 | 11197.03 | -21394.97 | 21394.97 | -65.64484 |
| 2019 | 34019 | 59252.45 | 5294.74 | 12847.02 | -21171.98 | 21171.98 | -62.23576 |
| 2020 | 15929 | 50919.11 | 3947.734 | 14287.7 | -1641.299 | 1641.299 | -10.30384 |
| 2021 | 26044 | 39989.03 | 2379.973 | 16018 | -10026 | 10026 | -38.49639 |
| 2022 | 32140 | 32004.95 | 1403.856 | 18142.28 | -13997.72 | 13997.72 | -43.55233 |
| 2023 | 33705 | 26340.39 | 896.293 | 19416.85 | -14288.15 | 14288.15 | -42.39178 |

### HSIL

| Año | SICAM/referencia | A histórico | B solo PL | C conjunto | Δ C casos | |Δ C| casos | Error C % |
|---|---|---|---|---|---|---|---|
| 2016 | 4317 | 52344.83 | 30121.17 | 4351.605 | 34.60529 | 34.60529 | 0.801605 |
| 2017 | 4052 | 34426.29 | 10181.09 | 2712.989 | -1339.011 | 1339.011 | -33.04569 |
| 2018 | 3865 | 33446.98 | 8583.47 | 3193.089 | -671.9108 | 671.9108 | -17.3845 |
| 2019 | 4609 | 30261.95 | 6821.382 | 3541.161 | -1067.839 | 1067.839 | -23.16857 |
| 2020 | 2231 | 26465.69 | 5099.317 | 3910.087 | 1679.087 | 1679.087 | 75.26161 |
| 2021 | 3745 | 23244.73 | 3831.861 | 4445.891 | 700.8907 | 700.8907 | 18.71537 |
| 2022 | 5015 | 19950.73 | 2802.82 | 5097.18 | 82.17966 | 82.17966 | 1.638677 |
| 2023 | 5325 | 16405.09 | 1947.822 | 5608.282 | 283.2823 | 283.2823 | 5.319856 |

### CC

| Año | SICAM/referencia | A histórico | B solo PL | C conjunto | Δ C casos | |Δ C| casos | Error C % |
|---|---|---|---|---|---|---|---|
| 2016 | 1374 | 16918.08 | 12802.91 | 2018.233 | 644.2327 | 644.2327 | 46.88739 |
| 2017 | 2544 | 29313.82 | 15311.2 | 2720.783 | 176.7833 | 176.7833 | 6.94903 |
| 2018 | 3043 | 27677 | 10490.88 | 2494.303 | -548.6973 | 548.6973 | -18.03146 |
| 2019 | 3203 | 28564.95 | 8413.855 | 2872.052 | -330.9476 | 330.9476 | -10.33243 |
| 2020 | 2246 | 24521.3 | 5943.558 | 2951.52 | 705.5203 | 705.5203 | 31.4123 |
| 2021 | 2950 | 19456.81 | 3910.723 | 2962.005 | 12.00488 | 12.00488 | 0.406945 |
| 2022 | 3979 | 17440.84 | 2977.47 | 3429.611 | -549.389 | 549.389 | -13.80721 |
| 2023 | 4133 | 14948.29 | 2178.978 | 3864.291 | -268.7092 | 268.7092 | -6.501554 |

![Incidencias A/B/C](../results/tr4_stage2_joint_least_squares/calibration_20261105/annual_incidence.png)

## 6. Tendencias y variaciones anuales

Se comparan cambios de casos y variaciones porcentuales entre años consecutivos con registro. Para CC se comienza en 2017→2018; CC reconstruido de 2016 no aporta un acuerdo adicional. Coincidir en el signo del cambio no garantiza reproducir su magnitud. No se añadieron objetivos de tendencia al ajuste.

| Escenario | Indicador | Cambios con sentido correcto | Cambios registrados | Media |diferencia de variación porcentual| (puntos) |
|---|---|---|---|---|
| A_historical | HPV_f | 3 | 7 | 56.28824 |
| A_historical | LSIL | 2 | 7 | 74.74259 |
| A_historical | HSIL | 3 | 7 | 35.6792 |
| A_historical | CC | 2 | 6 | 26.3955 |
| B_PL_only | HPV_f | 3 | 7 | 64.15115 |
| B_PL_only | LSIL | 2 | 7 | 78.68154 |
| B_PL_only | HSIL | 3 | 7 | 46.77666 |
| B_PL_only | CC | 1 | 6 | 38.6087 |
| C_joint | HPV_f | 6 | 7 | 32.52219 |
| C_joint | LSIL | 6 | 7 | 52.40416 |
| C_joint | HSIL | 5 | 7 | 28.77962 |
| C_joint | CC | 4 | 6 | 21.55975 |

| Indicador | Intervalo | Δ SICAM casos | Δ C casos | Cambio SICAM % | Cambio C % | Sentido correcto |
|---|---|---|---|---|---|---|
| HPV_f | 2016→2017 | -4959 | -17896.54 | -18.1522 | -68.66916 | True |
| HPV_f | 2017→2018 | -4044 | -104.0249 | -18.08587 | -1.273966 | True |
| HPV_f | 2018→2019 | 4077 | 231.6065 | 22.25923 | 2.873027 | True |
| HPV_f | 2019→2020 | -15707 | 1384.474 | -70.14246 | 16.69446 | False |
| HPV_f | 2020→2021 | 3663 | 3059.907 | 54.78612 | 31.6188 | True |
| HPV_f | 2021→2022 | 3769 | 2084.085 | 36.41898 | 16.36193 | True |
| HPV_f | 2022→2023 | 1782 | 258.3714 | 12.62218 | 1.743222 | True |
| LSIL | 2016→2017 | 24523 | 1156.546 | 227.1069 | 9.224669 | True |
| LSIL | 2017→2018 | -2729 | -2497.048 | -7.726282 | -18.2345 | True |
| LSIL | 2018→2019 | 1427 | 1649.983 | 4.378375 | 14.73589 | True |
| LSIL | 2019→2020 | -18090 | 1440.684 | -53.17617 | 11.21415 | False |
| LSIL | 2020→2021 | 10115 | 1730.299 | 63.50053 | 12.11041 | True |
| LSIL | 2021→2022 | 6096 | 2124.283 | 23.40654 | 13.26185 | True |
| LSIL | 2022→2023 | 1565 | 1274.567 | 4.869322 | 7.025397 | True |
| HSIL | 2016→2017 | -265 | -1638.617 | -6.138522 | -37.65546 | True |
| HSIL | 2017→2018 | -187 | 480.1007 | -4.615005 | 17.69638 | False |
| HSIL | 2018→2019 | 744 | 348.0715 | 19.24968 | 10.90078 | True |
| HSIL | 2019→2020 | -2378 | 368.9259 | -51.59471 | 10.41822 | False |
| HSIL | 2020→2021 | 1514 | 535.8041 | 67.86195 | 13.70313 | True |
| HSIL | 2021→2022 | 1270 | 651.289 | 33.91188 | 14.64923 | True |
| HSIL | 2022→2023 | 310 | 511.1027 | 6.181456 | 10.02717 | True |
| CC | 2017→2018 | 499 | -226.4806 | 19.61478 | -8.324095 | False |
| CC | 2018→2019 | 160 | 377.7496 | 5.257969 | 15.1445 | True |
| CC | 2019→2020 | -957 | 79.46795 | -29.87824 | 2.766939 | False |
| CC | 2020→2021 | 704 | 10.48454 | 31.34461 | 0.3552252 | True |
| CC | 2021→2022 | 1029 | 467.6061 | 34.88136 | 15.78681 | True |
| CC | 2022→2023 | 154 | 434.6797 | 3.870319 | 12.67432 | True |

Los registros incluyen variaciones abruptas; las trayectorias del modelo están condicionadas a betas constantes y al calendario/tasas archivados. El patrón residual permite evaluar limitaciones de esa configuración, sin atribuir automáticamente toda diferencia a un parámetro concreto o demostrar que una estructura alternativa sea necesaria.

![Cambios interanuales](../results/tr4_stage2_joint_least_squares/calibration_20261105/temporal_changes.png)

## 7. Stocks y normalización

`If`, `L`, `H`, `Cf`, `Im` y `Bf=If+L+H` son stocks poblacionales normalizados. **Bf no es incidencia anual** y ninguna curva de stock se compara directamente con casos nuevos SICAM. Los cinco acumuladores siguen representando eventos anuales de entrada a infección/lesiones/CC.

| Escenario | If0 | L0 | H0 | beta_f | beta_m | a_L | Sf0 | Vf0 fijo | Cf0 fijo | Im0 fijo |
|---|---|---|---|---|---|---|---|---|---|---|
| A_historical | 0.024 | 0.0062832 | 0.0007176 | 0.02563612 | 0.06014421 | 1 | 0.9409056 | 0.0277756 | 0.000318 | 0.05 |
| B_PL_only | 0.024 | 0.0062832 | 0.0007176 | 0.02563612 | 0.06014421 | 0.04645124 | 0.9409056 | 0.0277756 | 0.000318 | 0.05 |
| C_joint | 1.180845e-18 | 0.0007668061 | 0.000134239 | 0.07843115 | 57.7515 | 1.040957 | 0.9710054 | 0.0277756 | 0.000318 | 0.05 |

Los CSV conservan la trayectoria completa y sus fronteras anuales. La comparación distingue cambios causados por los parámetros estimados de condiciones iniciales masculinas/vacunales/CC que permanecieron fijas.

![Trayectorias normalizadas](../results/tr4_stage2_joint_least_squares/calibration_20261105/state_trajectories.png)

## 8. Sensibilidad e identificabilidad práctica local

Se calcula un Jacobiano físico independiente de los 31 residuos respecto a theta, con diferencias centradas h=0.001*max(|theta|,escala física) o unilaterales si una cota impide el paso. Se contrastan h/2 y 2h. No se interpreta una derivada unilateral en una frontera como una vecindad irrestricta.

Escalas físicas para SVD: [1e-06, 0.0007668060705986359, 0.00013423902659760446, 0.0784311473744464, 57.7514998139949, 1.040956703319367]; se usa `D=J_físico*diag(escalas)`. Cada escala es max(|theta_j|,0.001*escala física de referencia), para evitar una columna artificialmente nula solo por un estimador en cero. No son errores estándar ni pesos observacionales. El Jacobiano físico bruto y el de coordenadas se guardan por separado.

| Índice | Valor singular escalado |
|---|---|
| 1 | 9.962165 |
| 2 | 1.660624 |
| 3 | 0.8304487 |
| 4 | 0.5214069 |
| 5 | 0.2384887 |
| 6 | 0.0004690559 |

Rango de máquina=6; condición=21238.76; rangos con umbrales relativos descriptivos={'0.001': 5, '1e-06': 6, '1e-09': 6}. La escala del Jacobiano de coordenadas del optimizador produce condición 72.56346; el cambio de representación importa y no debe confundirse con nueva información observada. Rango completo no demuestra identificabilidad estructural, unicidad global o precisión estadística.

Cosenos de columnas seleccionadas:

| Par 1 | Par 2 | Coseno |
|---|---|---|
| If0 | a_L | 0.9556366 |
| beta_f | beta_m | 0.9860043 |
| If0 | L0 | 0.9086488 |
| L0 | H0 | 0.7760934 |

Los cosenos son dependencias de sensibilidad, no correlaciones de estimadores bajo un modelo de error validado. La dirección singular más débil en coordenadas físicas escaladas es [-0.9999994914989849, 0.00010693062135911718, 5.656744516945288e-05, 0.0005895034834614342, -0.0006538700471293581, 0.0004767675976908347] en el orden de theta.

| Parámetro | Estimación | Escala usada | Cercanía a cero | Cota superior |
|---|---|---|---|---|
| If0 | 1.180845e-18 | 1e-06 | cerca de cero a la escala diagnóstica | simplex femenino |
| L0 | 0.0007668061 | 0.0007668061 | interior en escala física | simplex femenino |
| H0 | 0.000134239 | 0.000134239 | interior en escala física | simplex femenino |
| beta_f | 0.07843115 | 0.07843115 | interior en escala física | 1000 |
| beta_m | 57.7515 | 57.7515 | interior en escala física | 1000 |
| a_L | 1.040957 | 1.040957 | interior en escala física | 10000 |

La máscara de restricciones activas del inicio elegido es [-1, 0, 0, 0, 0, 0]. Deben revisarse también Sf0 y los límites superiores numéricos: una solución limitada por ellos no demuestra precisión epidemiológica.

En t=0, `q_L=a_L*PL_hist*If0` admite compensación entre a_L e If0. La dinámica anual puede distinguir parte de sus efectos pero no garantiza separarlos con precisión. beta_f actúa junto con Im y beta_m controla la reposición de ese reservorio; sin incidencia masculina independiente pueden persistir compensaciones. Los cosenos, el espectro y las soluciones por inicio aportan evidencia local de esas dependencias.

Soluciones principales con J dentro del 1% del mejor (criterio descriptivo, no intervalo de confianza): 5.

| Inicio | J | If0 | L0 | H0 | beta_f | beta_m | a_L |
|---|---|---|---|---|---|---|---|
| central_a1 | 4.088671 | 2.311851e-16 | 0.0007668037 | 0.0001342401 | 0.07842929 | 57.75305 | 1.040978 |
| central_prior_PL | 4.088671 | 1.180845e-18 | 0.0007668061 | 0.000134239 | 0.07843115 | 57.7515 | 1.040957 |
| small_reservoir | 4.088671 | 2.217052e-15 | 0.0007668104 | 0.0001342364 | 0.07843411 | 57.74899 | 1.040924 |
| small_CI_high_male_transmission | 4.088671 | 1.045885e-15 | 0.0007668105 | 0.0001342362 | 0.07843379 | 57.74926 | 1.040927 |
| moderate_reservoir | 4.088671 | 1.921573e-13 | 0.0007668184 | 0.0001342322 | 0.07843867 | 57.74513 | 1.040872 |

Errores similares con parámetros diferentes limitan su identificación práctica; la ausencia de dispersión entre cinco inicios tampoco la demuestra. No se construyen intervalos de confianza porque no se ha validado un modelo de error/covarianza.

![Diagnóstico de sensibilidad](../results/tr4_stage2_joint_least_squares/calibration_20261105/identifiability.png)

## 9. Estabilidad y comprobaciones

La simulación repetida de C dio máxima diferencia normalizada 0. A theta fijo y rtol=1e-11/atol=1e-14, J=4.088671, diferencia 3.478995e-11; máximo cambio relativo de predicciones=1.881679e-09. Esto evalúa estabilidad numérica de la trayectoria, no unicidad de parámetros.

Refinamiento corto con tolerancias estrictas: {"label": "tight_selected_refinement", "theta_initial": [1.1808454483972548e-18, 0.0007668060705986359, 0.00013423902659760446, 0.0784311473744464, 57.7514998139949, 1.040956703319367], "theta": [8.252765484363609e-16, 0.0007668062984375962, 0.0001342387924150029, 0.07843142813269566, 57.751249979863104, 1.0409543314398153], "J": 4.08867092917794, "success": true, "status": 2, "message": "`ftol` termination condition is satisfied.", "nfev": 2, "njev": 2, "optimality_coordinate_units": 3.227734847077997e-06, "active_coordinate_mask": [-1, 0, 0, 0, 0, 0], "coordinates": [8.491317114702957e-16, 0.0007889713403248709, 0.00013822811127985868, 0.5790341853053855, 6.360460153658087, 3.082785120170241], "budget_exhausted": false, "elapsed_seconds": 0.9709162999934051, "actual_simulations": 15, "final_is_budget_checkpoint": false}

Cambios relativos de parámetros en ese refinamiento, con pisos de escala declarados: [8.240957029879638e-10, 2.9712722565433306e-07, -1.7445195148976784e-06, 3.5796779552379764e-06, -4.3260198020449345e-06, -2.278557354106444e-06]. Un cambio de parámetros mayor que el cambio de J indicaría una dirección poco determinada; si agota el presupuesto, no debe tratarse como reoptimización convergida. La candidata C corresponde al presupuesto principal, no se sustituye silenciosamente por otro ajuste posterior.

| Parámetro | Esquema diferencia física | Cambio relativo columna h/2 | Cambio relativo columna 2h |
|---|---|---|---|
| If0 | forward_at_boundary | 1.501892e-05 | 2.851365e-05 |
| L0 | central | 2.60266e-09 | 9.474742e-08 |
| H0 | central | 1.562724e-06 | 7.817216e-07 |
| beta_f | central | 2.282316e-07 | 1.030021e-06 |
| beta_m | central | 1.151741e-07 | 1.051452e-07 |
| a_L | central | 3.827204e-07 | 9.092619e-07 |

Cada evaluación verifica finitud, no negatividad hasta 20*atol y conservación poblacional, sin recorte o renormalización. A/B/C vuelven a integrarse con el procedimiento instrumentado original; máximo error de población en esas trayectorias=1.887379e-15; máximo error de balance de flujos=2.260515e-10. Todas llegan a t=8 e incluyen 2023 completo. Las comprobaciones muestreadas no son una prueba continua de positividad entre todos los tiempos.

Se preservaron 335 archivos anteriores mediante SHA-256: código científico, MATLAB, pruebas, informes y resultados de referencia 2A/2A.1/2B.1. Las huellas antes y después coinciden. Los tres archivos nuevos de esta etapa no se incluyen como antecedentes inmutables; su sintaxis, comentarios y pruebas se verifican por separado. No se recalcularon datos ni tasas históricas.

## 10. Interpretación y decisión

La comparación A/B/C debe juzgarse conjuntamente por RMSE, MAE, Σr² y cambios anuales. Una candidata que aproxima magnitudes puede seguir sin reproducir la caída de 2020, el rebote posterior u otras fluctuaciones. La evidencia de limitación dinámica corresponde a la configuración ensayada (betas constantes, cobertura aplicada a todo Sf, PH/PrC fijas, mezcla de referencias y operador de observación); no demuestra por sí sola un error de ecuaciones ni autoriza modificarlas.

Las CI estimadas deben compararse con las referencias externas como contraste de plausibilidad, no como límites mexicanos verificados. El factor a_L sigue dependiendo de If0 y de las tasas base construidas con los mismos conteos; reutilizar esos datos no es validación independiente. El indicador masculino no aporta observación independiente. La cobertura por cohorte aplicada a todo Sf y la correspondencia entre HPV16, lesiones, población y notificaciones siguen siendo supuestos pendientes.

Es razonable conservar el resultado como candidata numérica documentada, con convergencia reproducida desde los cinco inicios y estabilidad de las predicciones bajo tolerancias más estrictas. No está certificada la precisión práctica de los seis parámetros: If0 requiere una interpretación unilateral de frontera, las betas muestran dependencia local y no se ha validado un modelo estadístico de observación. Los cinco parámetros interiores sí muestran separación numérica local y resultados muy parecidos entre inicios; esto no equivale a validación epidemiológica o identificabilidad estructural.

Los residuos persistentes, especialmente la ausencia de caída de 2020, aparecen con las cinco inicializaciones y no parecen explicarse solo por una mala elección del punto inicial. Son evidencia de limitaciones de la configuración dinámica y observacional ensayada, sin demostrar una imposibilidad global de las ecuaciones o identificar cuál supuesto debe modificarse. La candidata puede conservarse para comparación de Tr4, pero no debe sustituir automáticamente las referencias centrales ni presentarse como ajuste definitivo. No se modificaron formulaciones ni se continuó con otros modelos.

## Lectura del escalamiento y de la frontera If0

La escala relativa de If0 requiere un piso porque su estimación está en cero. Por ello la dirección singular más débil dominada por If0 y la condición del Jacobiano de seis columnas dependen materialmente de ese piso. No deben usarse solas para declarar que la señal absoluta de If0 sea nula. Con las escalas físicas fijas [0.001, 0.001, 0.0001, 0.1, 1.0, 0.1], la condición es 1184.996; al normalizar cada columna a norma uno, es 39.72321 (solo geometría, descarta magnitudes). Fijando la frontera If0=0, la condición de las cinco columnas interiores con escalas relativas es 41.77207. Estos resultados están en `alternative_scaling_diagnostics.json`.

La derivada unilateral dJ/dIf0 es 190.7859 por unidad de stock inicial, con las otras cinco cantidades fijas. Se interpreta en la dirección admisible If0≥0, no como un intervalo gaussiano alrededor de cero. If0≈0 es una solución de frontera del problema restringido; no una medición de ausencia de HPV al inicio de 2016.

Las cinco inicializaciones conducen a parámetros interiores muy parecidos. Las diferencias de muchos órdenes entre valores de If0 inferiores a 1e-12 corresponden al mismo límite práctico cero, y no a familias epidemiológicamente distintas. Esto respalda reproducibilidad numérica, pero no demuestra precisión estadística ni valida la extrapolación de beta_m. El coseno beta_f–beta_m próximo a uno sigue mostrando compensación local.

La comparación con 2B.1 tampoco debe atribuirse solo a un parámetro: además de liberar seis cantidades, el objetivo ahora incluye los cuatro indicadores y excluye CC 2016. El a_L previo era un mínimo exclusivo de LSIL con If0=0.024; aquí a_L vuelve cerca de uno mientras If0 llega al borde. Se conserva esa diferencia de alcance en lugar de tratar uno de los factores como una tasa universal validada.

## 11. Reproducción y artefactos

Desde la raíz, con el entorno del proyecto activo y rutas nuevas:

```powershell
python -m hpv.models.tr4.stage2_joint_least_squares --source results/tr4_stage2_initial_conditions/diagnostic_20261105 --prior results/tr4_stage2_pl_calibration/calibration_20261105 --output results/tr4_stage2_joint_least_squares/otra_ejecucion
python examples/tr4_stage2_joint_report.py --results results/tr4_stage2_joint_least_squares/otra_ejecucion --report docs/otro_ajuste_conjunto.md
python -m unittest discover -s tests -p test_tr4_stage2_joint.py
python -m unittest discover -s tests -p 'test_tr4*.py'
```

Los límites por evaluaciones/simulaciones son reproducibles; los de tiempo pueden interrumpir en un punto distinto según el equipo y se registran. `configuration.json` conserva todos los límites y referencias; `multistart.json` y `start_*.json` registran cada inicio; `evaluations_*.csv` conserva las simulaciones reales y sus chequeos; `selected_solution.json` identifica C; `metrics.json`, `annual_incidence.csv` y `temporal_changes.csv` permiten revisar errores y tendencias; `trajectories.csv` conserva stocks; los dos Jacobianos y sus JSON guardan el diagnóstico local.

[Configuración](../results/tr4_stage2_joint_least_squares/calibration_20261105/configuration.json). [Solución seleccionada](../results/tr4_stage2_joint_least_squares/calibration_20261105/selected_solution.json). [Implementación](../src/hpv/models/tr4/stage2_joint_least_squares.py). [Pruebas focalizadas](../tests/test_tr4_stage2_joint.py).

## Validación de pruebas

**56 pruebas Tr4 correctas**, incluidas siete nuevas; código de salida unittest=0. Los tres archivos Python nuevos compilan, las 27 definiciones de función tienen comentario inmediatamente anterior y las 335 huellas de archivos previos coinciden. También se verificó que J de A, B y C sea exactamente la suma de las cuatro contribuciones por indicador, con CC 2016 excluido. [Registro completo](../results/tr4_stage2_joint_least_squares/calibration_20261105/validation_tr4.txt) y [validación estructurada](../results/tr4_stage2_joint_least_squares/calibration_20261105/validation_result.json). La generación del informe no vuelve a ejecutar pruebas.
