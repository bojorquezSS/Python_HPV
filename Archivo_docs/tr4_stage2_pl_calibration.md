# Tr4 — Etapa 2B.1: calibración de PL mediante mínimos cuadrados

Fecha: 5 de noviembre de 2026. Alcance autorizado: estimar exclusivamente `a_L≥0` en `PL_cal(t)=a_L*PL_hist(t)` con CI y betas fijas. Referencias: [Etapa 2A](tr4_stage2_initial_conditions_identifiability.md) y [Etapa 2A.1](tr4_stage2_discrepancy_diagnosis.md). No se incorporaron nuevas fuentes epidemiológicas.

## 1. Resultado y respuestas principales

**a_L óptimo condicional = 0.046451243.** J disminuye de 546.72974 a 5.1584641 (reducción 99.056487%). RMSE de LSIL pasa de 95807.811 a 23909.226 casos. El mínimo seleccionado es interior al dominio no negativo y no está en los extremos de los intervalos locales. El factor es positivo; su reducción respecto a uno sigue siendo una calibración condicional de escala, no una validación epidemiológica de la tasa.

No reproduce uniformemente los ocho años: los errores relativos absolutos están entre 55.98% y 97.34%. El error absoluto empeora en cuatro de los ocho años. En 2016 se simulan 16889.22 casos frente a 10798; en 2023, 896.29 frente a 33705. El objetivo histórico estaba dominado por 2016, que aportaba aproximadamente 97.6% de J; corregir ese exceso explica gran parte de la reducción total, sin resolver la forma temporal de la serie.

En los demás indicadores: HPV_f: aumenta la suma descriptiva de errores relativos al cuadrado; HSIL: disminuye la suma descriptiva de errores relativos al cuadrado; CC: disminuye la suma descriptiva de errores relativos al cuadrado. Estas métricas no entraron al objetivo; la mejora de LSIL no equivale por sí sola a mejora global. El número de años con deterioro aparece en la comparación de errores.

La estabilidad numérica del factor se verifica con distintos intervalos y tolerancias, y no elimina su dependencia de If0, las otras CI, las betas de anclaje y la vacunación. La discrepancia temporal residual obliga a revisar PL y su correspondencia con los stocks/observaciones antes de convertir este factor en un valor fijo para estimar CI y betas. No se inició esa estimación posterior.

## 2. Configuración y reproducción obligatoria

Se cargaron literalmente la configuración y observaciones de 2A. PL_hist se mantiene archivada sin recálculo; solo una copia local se multiplica por a_L. Modelo completo `(Sf,Vf,If,L,H,Cf,Sm,Im)`, LSODA, `constant_population_differentiated`, 2016 hasta inicio de 2024, rtol=1e-9, atol=1e-12, paso máximo 0.05 años. Se reutilizan los cinco acumuladores anuales de incidencia y las ecuaciones existentes.

CI centrales: Vf0=0.027775596, If0=0.024, L0=0.0062832, H0=0.0007176, Cf0=0.000318, Im0=0.05. Sf0/Sm0 por balance. Betas constantes anchor2016: [0.025636122368848543, 0.06014420963108964]. Eficacia 0.93; calendario vacunal histórico. PH, PrC, recuperación, regresiones y egresos permanecen sin cambios.

PL y las otras tasas no vacunales conservan interpolación lineal histórica hasta t=7; en [7,8] se mantienen en 2023. k_f se selecciona por tramo anual y no toma cobertura 2024 en el extremo del integrador. Escalar los nodos PL por un único factor es equivalente a escalar su interpolación.

Antes de calibrar, a_L=1 reprodujo LSIL 2016 = 260219.94 casos equivalentes. La diferencia máxima frente a las 40 predicciones archivadas fue 0; la ejecución se detiene si falla esta comprobación. `effective_parameters.csv` conserva valores históricos y efectivos en inicio/mitad/final de cada año, junto con PH, PrC, vacunación, eficacia y betas.

## 3. Objetivo inalterado y método de búsqueda

`r_y=(Pob_F_SICAM_y*∫_[y,y+1) a_L*PL_hist(t)*If(t;a_L)dt−LSIL_SICAM_y)/LSIL_SICAM_y`,

`J(a_L)=Σ_(2016..2023) r_y²`.

Solo entran los ocho conteos LSIL registrados. El denominador es el SICAM femenino anual. Los errores se ponderan según los residuos relativos prescritos; no se atribuye a esas escalas una precisión estadística estimada. No se cambió el objetivo para mejorar otros indicadores o años. La trayectoria If se reintegra para cada factor; no se multiplica una incidencia histórica congelada.

Se evaluó cero explícitamente (J(0)=8), y una malla logarítmica de 97 valores positivos desde 1e-08 hasta 10000. No se impuso un límite inferior epidemiológico. Se refinaron los mínimos locales de la malla mediante `minimize_scalar(method='bounded')` y se contrastaron intervalos amplios predefinidos. No hay puntos iniciales en este método; la comprobación análoga son sus distintos intervalos y la exploración previa de cuencas.

| Intervalo/etiqueta | Límite inferior | Límite superior | a_L | J | Éxito | Evaluaciones |
|---|---|---|---|---|---|---|
| grid_basin_54 | 0.031622777 | 0.056234133 | 0.046451243 | 5.1584641 | True | 12 |
| wide_0_0p1 | 0 | 0.1 | 0.046451243 | 5.1584641 | True | 13 |
| wide_0_1 | 0 | 1 | 0.046451246 | 5.1584641 | True | 17 |
| wide_0_10 | 0 | 10 | 0.046451243 | 5.1584641 | True | 22 |
| full_scanned_range | 0 | 10000 | 0.046451242 | 5.1584641 | True | 34 |

Se compara siempre el candidato interior con cero y con los puntos de malla. El valor mínimo seleccionado no queda definido por un extremo impuesto. El barrido y la coincidencia entre intervalos son comprobaciones numéricas de búsqueda; no una prueba general de unicidad estructural.

### Exclusión de una cola superior sin techo arbitrario

En 2016, `If(t)≥If0*exp(−(a_L*PL_max+gamma_f+df_max)*t)`. Usando `PL_hist(t)≥PL_min`, resulta:

`LSIL2016 ≥ Pob_F*If0*a_L*PL_min/(a_L*PL_max+gamma_f+df_max)*(1−exp(−(a_L*PL_max+gamma_f+df_max)))`.

Los dos factores dependientes de a_L son crecientes. Para todo a_L≥1 se obtienen al menos 83250.388 casos de LSIL 2016 y, por ese año solo, J≥45.021375. Esta cota es mayor que el mínimo encontrado: True. Así se excluye toda la cola a_L≥1 bajo los supuestos fijos, independientemente del máximo de la malla.

## 4. Casos anuales y residuos antes y después

Δ = simulado − registrado; error absoluto = |Δ|; error relativo = Δ/registrado. Los CSV conservan diferencias con precisión completa y ambas variantes. CC 2016 está reconstruido, no registrado; se etiqueta como tal y no se presenta como observación independiente adicional. El indicador masculino derivado también se guarda, pero no se usa para ajustar ni para reclamar validación.

### LSIL

| Año | SICAM/referencia | Sim. histórico | Sim. calibrado | Δ histórico | Δ calibrado | Abs. calibrado | Error histórico % | Error calibrado % |
|---|---|---|---|---|---|---|---|---|
| 2016 | 10798 | 260219.94 | 16889.215 | 249421.94 | 6091.2154 | 6091.2154 | 2309.8902 | 56.410589 |
| 2017 | 35321 | 124711.11 | 15548.192 | 89390.108 | -19772.808 | 19772.808 | 253.07921 | -55.980319 |
| 2018 | 32592 | 66079.935 | 8191.1791 | 33487.935 | -24400.821 | 24400.821 | 102.74894 | -74.867516 |
| 2019 | 34019 | 59252.446 | 5294.7402 | 25233.446 | -28724.26 | 28724.26 | 74.174567 | -84.435932 |
| 2020 | 15929 | 50919.111 | 3947.734 | 34990.111 | -11981.266 | 11981.266 | 219.66295 | -75.216686 |
| 2021 | 26044 | 39989.035 | 2379.9734 | 13945.035 | -23664.027 | 23664.027 | 53.544135 | -90.861721 |
| 2022 | 32140 | 32004.95 | 1403.8559 | -135.04958 | -30736.144 | 30736.144 | -0.42019159 | -95.63206 |
| 2023 | 33705 | 26340.393 | 896.29298 | -7364.607 | -32808.707 | 32808.707 | -21.850191 | -97.340771 |

### HPV_f

| Año | SICAM/referencia | Sim. histórico | Sim. calibrado | Δ histórico | Δ calibrado | Abs. calibrado | Error histórico % | Error calibrado % |
|---|---|---|---|---|---|---|---|---|
| 2016 | 27319 | 5782.9489 | 5788.0141 | -21536.051 | -21530.986 | 21530.986 | -78.831769 | -78.813228 |
| 2017 | 22360 | 346.24054 | 346.67627 | -22013.759 | -22013.324 | 22013.324 | -98.451518 | -98.449569 |
| 2018 | 18316 | 105.81627 | 97.547595 | -18210.184 | -18218.452 | 18218.452 | -99.422274 | -99.467419 |
| 2019 | 22393 | 46.533629 | 34.159073 | -22346.466 | -22358.841 | 22358.841 | -99.792196 | -99.847456 |
| 2020 | 6686 | 31.821255 | 16.505266 | -6654.1787 | -6669.4947 | 6669.4947 | -99.524061 | -99.753137 |
| 2021 | 10349 | 29.452145 | 10.846871 | -10319.548 | -10338.153 | 10338.153 | -99.715411 | -99.895189 |
| 2022 | 14118 | 25.242173 | 7.0149525 | -14092.758 | -14110.985 | 14110.985 | -99.821206 | -99.950312 |
| 2023 | 15900 | 19.075835 | 4.1890571 | -15880.924 | -15895.811 | 15895.811 | -99.880026 | -99.973654 |

### HSIL

| Año | SICAM/referencia | Sim. histórico | Sim. calibrado | Δ histórico | Δ calibrado | Abs. calibrado | Error histórico % | Error calibrado % |
|---|---|---|---|---|---|---|---|---|
| 2016 | 4317 | 52344.834 | 30121.167 | 48027.834 | 25804.167 | 25804.167 | 1112.528 | 597.73378 |
| 2017 | 4052 | 34426.29 | 10181.088 | 30374.29 | 6129.0878 | 6129.0878 | 749.61229 | 151.2608 |
| 2018 | 3865 | 33446.981 | 8583.47 | 29581.981 | 4718.47 | 4718.47 | 765.38113 | 122.08202 |
| 2019 | 4609 | 30261.954 | 6821.382 | 25652.954 | 2212.382 | 2212.382 | 556.58394 | 48.001345 |
| 2020 | 2231 | 26465.691 | 5099.3172 | 24234.691 | 2868.3172 | 2868.3172 | 1086.2703 | 128.56644 |
| 2021 | 3745 | 23244.73 | 3831.861 | 19499.73 | 86.860968 | 86.860968 | 520.68706 | 2.319385 |
| 2022 | 5015 | 19950.731 | 2802.8202 | 14935.731 | -2212.1798 | 2212.1798 | 297.82115 | -44.111262 |
| 2023 | 5325 | 16405.091 | 1947.8222 | 11080.091 | -3377.1778 | 3377.1778 | 208.07682 | -63.42118 |

### CC

| Año | SICAM/referencia | Sim. histórico | Sim. calibrado | Δ histórico | Δ calibrado | Abs. calibrado | Error histórico % | Error calibrado % |
|---|---|---|---|---|---|---|---|---|
| 2016 | 1374 | 16918.085 | 12802.906 | 15544.085 | 11428.906 | 11428.906 | 1131.3017 | 831.79812 |
| 2017 | 2544 | 29313.823 | 15311.202 | 26769.823 | 12767.202 | 12767.202 | 1052.2729 | 501.85542 |
| 2018 | 3043 | 27676.997 | 10490.877 | 24633.997 | 7447.8767 | 7447.8767 | 809.52999 | 244.75441 |
| 2019 | 3203 | 28564.955 | 8413.8547 | 25361.955 | 5210.8547 | 5210.8547 | 791.81875 | 162.68669 |
| 2020 | 2246 | 24521.305 | 5943.5585 | 22275.305 | 3697.5585 | 3697.5585 | 991.77671 | 164.6286 |
| 2021 | 2950 | 19456.805 | 3910.7225 | 16506.805 | 960.72252 | 960.72252 | 559.55272 | 32.566865 |
| 2022 | 3979 | 17440.845 | 2977.4699 | 13461.845 | -1001.5301 | 1001.5301 | 338.32231 | -25.170397 |
| 2023 | 4133 | 14948.286 | 2178.9777 | 10815.286 | -1954.0223 | 1954.0223 | 261.68126 | -47.278547 |

## 5. Comparación de errores y suficiencia de un factor

| Indicador | Σr² histórico | Σr² calibrado | RMSE histórico | RMSE calibrado | Σ|Δ| histórico | Σ|Δ| calibrado | Años con mayor |Δ| |
|---|---|---|---|---|---|---|---|
| HPV_f | 7.5538915 | 7.5681658 | 17251.678 | 17259.62 | 131053.87 | 131136.05 | 6 |
| LSIL | 546.72974 | 5.1584641 | 95807.811 | 23909.226 | 453968.24 | 178179.25 | 4 |
| HSIL | 427.83227 | 41.98764 | 27558.669 | 9715.4079 | 203387.3 | 47408.643 | 0 |
| CC | 514.90969 | 106.11506 | 20233.512 | 7032.6151 | 155369.1 | 44468.673 | 0 |

Solo la fila LSIL representa el objetivo de optimización. Las otras sumas son descripciones por indicador. Las métricas CC en esta tabla incluyen la referencia reconstruida de 2016; sus siete conteos registrados siguen diferenciados en la tabla anual. No se mezclan indicadores en un objetivo global posterior.

Para LSIL: error total firmado = -165996.82 casos; suma de errores absolutos = 178179.25; suma de errores cuadrados en casos = 4.5732087e+09; MAE = 22272.406; error relativo absoluto medio = 78.843199%. `lsil_objective_terms.csv` muestra la contribución de cada año al J total.

No reproduce uniformemente los ocho años: el máximo error relativo absoluto es 97.340771%. La tabla anual permite distinguir qué años mejoran y cuáles siguen lejos del registro. El factor conserva la forma histórica de PL, mientras modifica también el agotamiento de If y el reservorio de lesiones. La reducción global del J no demuestra que un multiplicador constante baste para toda la serie. La evidencia relevante son los patrones de residuos por año y los compromisos de la tabla; tampoco demuestra por sí sola que PL sea el único supuesto responsable, porque CI/betas/vacunación siguen condicionando la dinámica.

![Incidencias anuales](../results/tr4_stage2_pl_calibration/calibration_20261105/annual_incidence.png)

## 6. Trayectorias del modelo completo

Las figuras comparan If, L, H, Cf, Im y `Bf=If+L+H`. **Bf es un stock poblacional normalizado, no incidencia anual.** Las CI no cambian entre escenarios. Cambiar PL redistribuye If/L y modifica sus interacciones con regresiones, recuperación e infección masculina; no es una simple reducción proporcional de los casos manteniendo los estados fijos.

| Escenario | Año | If inicio→final | L inicio→final | H inicio→final | Cf inicio→final | Im inicio→final | Bf inicio→final |
|---|---|---|---|---|---|---|---|
| historical | 2016 | 0.024 → 0.0057757396 | 0.0062832 → 0.012509921 | 0.0007176 → 0.0019160008 | 0.000318 → 0.00099209727 | 0.05 → 0.013259985 | 0.0310008 → 0.020201662 |
| historical | 2017 | 0.0057757396 → 0.0020322195 | 0.012509921 → 0.012417175 | 0.0019160008 → 0.0016968224 | 0.00099209727 → 0.002073877 | 0.013259985 → 0.0038843552 | 0.020201662 → 0.016146216 |
| historical | 2018 | 0.0020322195 → 0.0015466758 | 0.012417175 → 0.010260529 | 0.0016968224 → 0.0015524216 | 0.002073877 → 0.0029389376 | 0.0038843552 → 0.0014389743 | 0.016146216 → 0.013359626 |
| historical | 2019 | 0.0015466758 → 0.0010419002 | 0.010260529 → 0.0085826115 | 0.0015524216 → 0.0012722037 | 0.0029389376 → 0.003720179 | 0.0014389743 → 0.00074416633 | 0.013359626 → 0.010896715 |
| historical | 2020 | 0.0010419002 → 0.00075908696 | 0.0085826115 → 0.0071488697 | 0.0012722037 → 0.0010722589 | 0.003720179 → 0.0042209924 | 0.00074416633 → 0.00050015756 | 0.010896715 → 0.0089802155 |
| historical | 2021 | 0.00075908696 → 0.000646503 | 0.0071488697 → 0.0058347365 | 0.0010722589 → 0.00097817936 | 0.0042209924 → 0.0044633145 | 0.00050015756 → 0.00038633327 | 0.0089802155 → 0.0074594189 |
| historical | 2022 | 0.000646503 → 0.00055756085 | 0.0058347365 → 0.0047207818 | 0.00097817936 → 0.00085666838 | 0.0044633145 → 0.0045978711 | 0.00038633327 → 0.00031247134 | 0.0074594189 → 0.0061350111 |
| historical | 2023 | 0.00055756085 → 0.00046106978 | 0.0047207818 → 0.003832073 | 0.00085666838 → 0.00072276211 | 0.0045978711 → 0.0046142635 | 0.00031247134 → 0.00025502359 | 0.0061350111 → 0.0050159049 |
| calibrated | 2016 | 0.024 → 0.012111177 | 0.0062832 → 0.0042387372 | 0.0007176 → 0.0011976076 | 0.000318 → 0.00081623075 | 0.05 → 0.013218399 | 0.0310008 → 0.017547521 |
| calibrated | 2017 | 0.012111177 → 0.0061506607 | 0.0042387372 → 0.0033710408 | 0.0011976076 → 0.00074102014 | 0.00081623075 → 0.0013427296 | 0.013218399 → 0.0037184865 | 0.017547521 → 0.010262722 |
| calibrated | 2018 | 0.0061506607 → 0.0033338939 | 0.0033710408 → 0.002481401 | 0.00074102014 → 0.00051026846 | 0.0013427296 → 0.0016018646 | 0.0037184865 → 0.0011792323 | 0.010262722 → 0.0063255633 |
| calibrated | 2019 | 0.0033338939 → 0.001892236 | 0.002481401 → 0.0017821233 | 0.00051026846 → 0.00033797603 | 0.0016018646 → 0.0017409087 | 0.0011792323 → 0.00045146466 | 0.0063255633 → 0.0040123353 |
| calibrated | 2020 | 0.001892236 → 0.0011189038 | 0.0017821233 → 0.0012710162 | 0.00033797603 → 0.00023436748 | 0.0017409087 → 0.0017575412 | 0.00045146466 → 0.00021365168 | 0.0040123353 → 0.0026242875 |
| calibrated | 2021 | 0.0011189038 → 0.00069958233 | 0.0012710162 → 0.0008863353 | 0.00023436748 → 0.00018037948 | 0.0017575412 → 0.001694311 | 0.00021365168 → 0.00012075236 | 0.0026242875 → 0.0017662971 |
| calibrated | 2022 | 0.00069958233 → 0.00045541869 | 0.0008863353 → 0.00060794777 | 0.00018037948 → 0.00013469137 | 0.001694311 → 0.0016040246 | 0.00012075236 → 7.5793263e-05 | 0.0017662971 → 0.0011980578 |
| calibrated | 2023 | 0.00045541869 → 0.00030244853 | 0.00060794777 → 0.00041561381 | 0.00013469137 → 9.6981221e-05 | 0.0016040246 → 0.001493009 | 7.5793263e-05 → 4.9947012e-05 | 0.0011980578 → 0.00081504356 |

Los valores de mitad de año y la malla temporal completa están en `annual_states.csv` y `trajectories.csv`; no se ajustaron a datos de prevalencia.

Sumar las ecuaciones originales da `Bf' = q_f − gamma_f*If − df*Bf − PrC*H`: PL, PH y las regresiones internas se cancelan en este balance. Por tanto, reducir PL no elimina directamente Bf, sino que modifica su composición y exposición a recuperación y otros egresos. La trayectoria calibrada conserva más If al principio y genera menos lesiones; después Bf e Im quedan por debajo de la trayectoria histórica. Como la fuerza de infección masculina utiliza Bf, ese menor reservorio ayuda a explicar el empeoramiento de HPV femenino tardío. Es una interpretación de la dinámica acoplada, no una descomposición en causas independientes. En 2023 HPV femenino baja de 19.07584 a 4.189057 casos equivalentes, frente a 15900 registrados.

![Stocks del modelo](../results/tr4_stage2_pl_calibration/calibration_20261105/state_trajectories.png)

## 7. Sensibilidad, mínimo e identificabilidad condicional

El mínimo seleccionado es interior al dominio no negativo y no está en los extremos de los intervalos locales. La comparación con J(0) y el perfil local se conservan sin traducirlos a intervalos de confianza. La curvatura por diferencias centradas con h=1% de a_L es 2515.2423011795113; la pendiente secante a esa escala es -0.00026797449326750446. Son diagnósticos numéricos de la forma local, no información de Fisher ni precisiones estadísticas.

| a_L | J | J−J mínimo |
|---|---|---|
| 0 | 8 | 2.8415359 |
| 0.011612811 | 6.7382514 | 1.5797873 |
| 0.023225622 | 5.8525138 | 0.69404966 |
| 0.034838433 | 5.3299997 | 0.17153556 |
| 0.041806119 | 5.1857232 | 0.027259073 |
| 0.044128681 | 5.1652635 | 0.0067993486 |
| 0.045986731 | 5.1587356 | 0.00027148366 |
| 0.046451243 | 5.1584641 | 0 |
| 0.046915756 | 5.1587354 | 0.0002712347 |
| 0.048773806 | 5.1652328 | 0.0067686707 |
| 0.051096368 | 5.1854779 | 0.027013756 |
| 0.058064054 | 5.3261666 | 0.16770251 |
| 0.069676865 | 5.821837 | 0.66337292 |
| 0.092902487 | 7.7541712 | 2.5957071 |
| 0.18580497 | 26.620129 | 21.461665 |
| 1 | 546.72974 | 541.57128 |

El mínimo es interior y tiene curvatura local positiva; no se observa una meseta exactamente plana. Sin embargo, el valle es suave en escala relativa del objetivo: variar a_L en ±1% aumenta J aproximadamente 0.000271, y en ±10% aproximadamente 0.027, cerca de 0.53% del J mínimo. La localización numérica estable no equivale a una precisión epidemiológica estrecha. Estos contrastes no son intervalos de confianza ni umbrales de precisión estadística. En caso de mínimo cercano a cero se requiere especial cautela; el dominio matemático no lo convierte en una tasa validada.

La sensibilidad se calcula reintegrando con diferencias finitas alrededor del factor óptimo; paso central h=4.6451243e-05 y contraste con h/2 y 2h. Se conserva la sensibilidad absoluta en eventos normalizados y casos, la derivada del residuo relativo y su versión multiplicada por a_L.

| Año | d casos LSIL / da_L | d residuo relativo / da_L | a_L × d residuo relativo / da_L |
|---|---|---|---|
| 2016 | 357078.6 | 33.068957 | 1.5360942 |
| 2017 | 315155.07 | 8.9225976 | 0.41446575 |
| 2018 | 162172.1 | 4.9758253 | 0.23113327 |
| 2019 | 106730.15 | 3.1373689 | 0.14573469 |
| 2020 | 81757.583 | 5.132625 | 0.23841681 |
| 2021 | 51794.768 | 1.9887409 | 0.092379488 |
| 2022 | 32697 | 1.0173304 | 0.047256264 |
| 2023 | 22322.03 | 0.66227653 | 0.030763568 |

Norma de la columna de derivadas de los ocho residuos LSIL = 35.207146. Una columna no nula respalda sensibilidad condicional al factor; no demuestra identificabilidad conjunta o una interpretación epidemiológica definitiva.

### Dependencia PL–If0 y etapas posteriores

En el instante inicial, `q_L(0)=a_L*PL_hist(0)*If0`: las elasticidades respecto a a_L e If0 son ambas uno cuando son positivos. Aumentar uno y reducir el otro en forma inversa conserva ese flujo inicial. Durante el año la dinámica rompe esa equivalencia exacta, porque PL altera el egreso de If, la entrada a L y la retroalimentación; el diagnóstico no presupone separabilidad a partir de esa ruptura. If0 no se perturbó ni se estimó en esta calibración.

Este óptimo está condicionado a If0=0.024, las demás CI centrales y ambas betas anchor2016. Fijarlo como conocido y luego ajustar `theta=(If0,L0,H0,beta_f,beta_m)` ignoraría su dependencia e incertidumbre. Hace falta revisar esa dependencia y la forma residual de PL antes de una estimación posterior; no se ejecutó ningún ajuste de theta.

![Perfil del objetivo](../results/tr4_stage2_pl_calibration/calibration_20261105/objective_profile.png)

## 8. Estabilidad numérica y preservación

| Reoptimización con tolerancias estrictas | Intervalo | a_L | J |
|---|---|---|---|
| tight_grid_basin | [0.03162277660168379, 0.05623413251903491] | 0.046451242 | 5.1584641 |
| tight_0_1 | [0.0, 1.0] | 0.046451239 | 5.1584641 |

| Comprobación | Resultado |
|---|---|
| Repetición del óptimo: máxima diferencia normalizada | 0 |
| Cambio absoluto de a_L al reducir tolerancias | 4.7951753e-09 |
| Cambio relativo de a_L al reducir tolerancias | 1.0323028951636581e-07 |
| Cambio absoluto del J mínimo | 5.3186699e-10 |
| Máximo cambio relativo de predicción a factor fijo | 4.9966735e-09 |
| Cambio de sensibilidad con h/2 | 4.264154e-09 |
| Cambio de sensibilidad con 2h | 6.5722793e-09 |
| Archivos protegidos con huellas iguales | 315 |

Cada evaluación verifica finitud, no negatividad dentro de 20*atol y conservación de Nf=Nm=1; se integra 2023 completo. No se recortan ni renormalizan estados. Histórica y calibrada se contrastaron con la integración instrumentada de 2A.1 y sus balances de flujos. El registro de errores numéricos se guarda en `numerical_checks.json`; fallos de integración interrumpen la calibración en vez de convertirse en penalizaciones arbitrarias.

Se preservaron código científico, datos, pruebas históricas, MATLAB, informes previos y resultados 2A/2A.1 mediante huellas SHA-256; las escrituras se limitan a rutas nuevas. PL_hist permanece intacta. Las comprobaciones no convierten las referencias clínicas pendientes en evidencia validada.

## 9. Decisión antes de mínimos cuadrados de CI y betas

La calibración escalar permite cuantificar el cambio de escala requerido por LSIL con la configuración solicitada. El mínimo es condicional y la serie anual residual muestra lo que ese factor no explica. Antes de continuar con theta recomiendo revisar la parametrización de PL y su interpretación como transición desde If, incluyendo su interpolación y la correspondencia entre prevalencias HPV16 y notificaciones SICAM. También permanecen pendientes el alcance de la vacunación sobre todas las susceptibles y los supuestos poblacionales documentados en 2A.1.

No se recomienda congelar automáticamente a_L como una tasa epidemiológica conocida ni concluir que un ajuste posterior de CI/betas corregirá simultáneamente HPV, LSIL, HSIL y CC. Con los demás elementos fijos, el patrón de sobreestimación de 2016 y subestimación persistente de 2017–2023 constituye evidencia de insuficiencia del factor único para esta serie; no demuestra que PL sea el único supuesto responsable. Si se autoriza una futura exploración condicionada, debe conservar escenarios de PL y evaluar la confusión con If0 y las betas; esa exploración no forma parte de esta entrega. No se proponen aquí nuevos datos, tasas libres ni hipótesis científicas.

Las tasas históricas base ya reutilizan los conteos SICAM; calibrar su escala con esos mismos ocho años no proporciona validación independiente. Tampoco se ha cuantificado un modelo de error o covarianza que permita transformar el perfil de J en incertidumbre estadística del factor.

## 10. Artefactos y reproducción

Con el entorno del proyecto activo, desde su raíz y con rutas nuevas:

```powershell
python -m hpv.models.tr4.stage2_pl_calibration --source results/tr4_stage2_initial_conditions/diagnostic_20261105 --output results/tr4_stage2_pl_calibration/otra_ejecucion
python examples/tr4_stage2_pl_report.py --results results/tr4_stage2_pl_calibration/otra_ejecucion --report docs/otro_informe_pl.md
python -m unittest discover -s tests -p test_tr4_stage2_pl_calibration.py
python -m unittest discover -s tests -p 'test_tr4*.py'
```

`configuration.json`: configuración completa, factor óptimo y objetivo exacto; `optimum.json`: malla e intervalos/refinamientos; `objective_grid.csv`, `objective_local_profile.csv`, `evaluation_log.csv`: búsqueda y perfil; `annual_incidence.csv`, `lsil_objective_terms.csv`, `error_comparison.json`: conteos y errores; `factor_sensitivity.csv`: derivadas; `annual_states.csv`, `trajectories.csv`, `effective_parameters.csv`: stocks y tasas; `numerical_checks.json` y `preservation_manifest.json`: validación y preservación. Los procedimientos rechazan sobrescribir resultados o informes.

[Configuración de la ejecución](../results/tr4_stage2_pl_calibration/calibration_20261105/configuration.json). [Implementación](../src/hpv/models/tr4/stage2_pl_calibration.py). [Pruebas focalizadas](../tests/test_tr4_stage2_pl_calibration.py).

## Validación de pruebas

**49 pruebas Tr4 correctas**, incluidas las seis nuevas; código de salida unittest: 0. Los tres archivos Python nuevos compilan y las 23 definiciones de función tienen comentario inmediatamente anterior. Las 315 huellas protegidas coinciden. [Registro completo](../results/tr4_stage2_pl_calibration/calibration_20261105/validation_tr4.txt) y [validación estructurada](../results/tr4_stage2_pl_calibration/calibration_20261105/validation_result.json). La generación del informe no ejecuta pruebas.
