# Tr4 — Etapa 2B.3: análisis de calibración con restricciones

Fecha: 5 de noviembre de 2026. Se conserva el modelo, datos y objetivo de [2B.2](tr4_stage2_joint_least_squares.md). No se modifican ecuaciones, entradas, tasas históricas ni resultados anteriores. Todos los perfiles y multiplicadores son exploratorios; no se buscaron fuentes nuevas.

**Resultado:** en los escenarios ensayados no se encontró una candidata convergida que evite simultáneamente If0≈0 y beta_m alta conservando un error próximo al de 2B.2. La referencia se reprodujo exactamente (J=4.08867). If0=0.001 aumenta J solo 7%, pero beta_m sube a 96.01/año; en If0=0.021–0.028, J alcanza 8.40–8.74 y beta_m llega al techo numérico de 1000. Limitar beta_m a 1×/10×/100×anchor da J≈13.70/10.97/10.13, respectivamente; el caso 10× no converge dentro del presupuesto.

El menor J entre las ramas convergidas seleccionadas con If0≥0.001 y beta_m≤100×anchor es 10.50175 (2.57 veces la referencia). No es su mínimo global: la auditoría de dominios anidados identifica otra rama factible no convergida con J=10.19056 e If0≈0.97. Ambos hechos se conservan, sin optimizaciones adicionales ni reinterpretar los puntos de presupuesto como óptimos.

## 1. Reproducción y diseño preespecificado

La solución 2B.2 se reprodujo antes de optimizar: J=4.088671; diferencia máxima normalizada respecto a sus predicciones=0. La ejecución se detiene si falla esta condición.

| Parámetro | Referencia 2B.2 |
|---|---|
| If0 | 1.180845e-18 |
| L0 | 0.0007668061 |
| H0 | 0.000134239 |
| beta_f | 0.07843115 |
| beta_m | 57.7515 |
| a_L | 1.040957 |

Se conserva Tr4 de ocho estados, LSODA rtol=1e-9/atol=1e-12 y paso máximo 0.05 años, integración t=0..8, demografía `constant_population_differentiated`, calendario vacunal histórico y eficacia 0.93. Vf0/Cf0/Im0 permanecen fijos. PL_hist, PH, PrC y demás tasas se leen de los archivos congelados, sin recálculo. Solo PL recibe el factor local a_L. Se conserva interpolación histórica y cierre no vacunal en valores de 2023 durante [7,8].

Objetivo **inalterado**: suma de los 31 residuos relativos cuadrados de HPV femenino/LSIL/HSIL 2016–2023 y CC 2017–2023. CC 2016 permanece como referencia reconstruida fuera del objetivo y de las métricas principales. No se incorpora incidencia masculina derivada. Cinco acumuladores anuales originales; las integrales femeninas se convierten a casos con el denominador SICAM de cada año. No hay penalizaciones ni cambios de pesos.

Los 25 dominios se fijaron antes de observar resultados: 11 valores If0 fijos, cinco límites inferiores, tres cotas beta_m y seis combinaciones. El perfil fijo libera cinco parámetros; una cota inferior libera seis dentro del dominio restringido. No se confunden ambos problemas. If0 en 0.021–0.028 reutiliza referencias previamente documentadas, **no un intervalo mexicano de 2016 validado**. Los multiplicadores beta_m tampoco son intervalos clínicos.

Se reutiliza la transformación de simplex de 2B.2 para respetar Sf0≥0, Nf=Nm=1 y los estados no negativos. Las cotas beta_m se aplican en las coordenadas log1p; If0 fijo se elimina del vector libre. Se conservan los techos numéricos exploratorios de 2B.2 para beta_f/beta_m/a_L cuando no se estrechan explícitamente. No se recortan ni renormalizan trayectorias.

## 2. Presupuesto, inicios y convergencia

Dos inicios por escenario: (i) candidata 2B.2 adaptada al dominio y (ii) CI/betas centrales con a_L previo de 2B.1. Solo las semillas se adaptan: se fija/eleva If0 cuando lo exige el dominio y se limita la semilla beta_m al 95% del techo si lo supera. Esto no recorta estados simulados ni cambia límites durante el ajuste.

Por inicio: `least_squares(method='trf',loss='linear')`, ftol=xtol=1e-7, gtol=1e-6, máximo 70 evaluaciones residuales, 520 simulaciones reales y 90 segundos. Presupuesto global principal: 900 segundos. Los pasos del Jacobiano cuentan como simulaciones aunque no figuren en nfev. Los límites de tiempo pueden interrumpir en puntos distintos según el equipo. Se selecciona la candidata admisible con menor J entre los dos inicios, sin declarar mínimo global.

Escenarios terminados=25/25; inicios con presupuesto agotado=5; candidatas seleccionadas no convergidas=['B_cap_10', 'C_lower_0p001_cap_10', 'C_lower_0p021_cap_10', 'C_lower_0p021_cap_100']. Tiempo principal=345.3893 segundos. Los mensajes, evaluaciones, restricciones activas y ambas soluciones están en `multistart.json` y archivos por escenario; `evaluation_log.csv` conserva cada simulación y sus verificaciones.

La estabilidad de todos los escenarios se contrasta repitiendo la integración y usando rtol=1e-11/atol=1e-14 a parámetros fijos. Cuatro casos predefinidos reciben además un refinamiento corto (máximo 20 evaluaciones residuales, 150 simulaciones y 60 segundos por caso), desde la candidata original sin proyectar su semilla de nuevo al 95% del techo. No sustituyen silenciosamente las candidatas principales.

## 3. Experimento A: If0 fijo y cotas inferiores

### Perfil fijo

| ID | Restricción | If0 | L0 | H0 | beta_f | beta_m | a_L | J | ΔJ | Convergió |
|---|---|---|---|---|---|---|---|---|---|---|
| A_fixed_00 | If0=0 fijo | 0 | 0.0007668061 | 0.000134239 | 0.07843115 | 57.7515 | 1.040957 | 4.088671 | -7.002399e-12 | True |
| A_fixed_01 | If0=1e-05 fijo | 1e-05 | 0.000766198 | 0.0001340808 | 0.07805783 | 58.05706 | 1.034867 | 4.090594 | 0.001922692 | True |
| A_fixed_02 | If0=0.0001 fijo | 0.0001 | 0.0007608611 | 0.0001326469 | 0.07477973 | 60.87194 | 0.9825224 | 4.109175 | 0.02050457 | True |
| A_fixed_03 | If0=0.001 fijo | 0.001 | 0.0007207783 | 0.0001174965 | 0.04920426 | 96.00838 | 0.6312842 | 4.374601 | 0.2859302 | True |
| A_fixed_04 | If0=0.003 fijo | 0.003 | 0.0006746623 | 8.672017e-05 | 0.0278073 | 176.1822 | 0.3315326 | 5.092676 | 1.004005 | True |
| A_fixed_05 | If0=0.006 fijo | 0.006 | 0.000664679 | 5.986978e-05 | 0.02588645 | 167.6671 | 0.1928923 | 6.083119 | 1.994448 | True |
| A_fixed_06 | If0=0.01 fijo | 0.01 | 0.0006824101 | 4.264924e-05 | 0.02179287 | 176.8204 | 0.1258085 | 7.094309 | 3.005638 | True |
| A_fixed_07 | If0=0.015 fijo | 0.015 | 0.000714748 | 3.662708e-05 | 0.009048702 | 725.8047 | 0.08885401 | 7.927904 | 3.839233 | True |
| A_fixed_08 | If0=0.021 fijo | 0.021 | 0.0007257608 | 3.543394e-05 | 0.00764659 | 1000 | 0.06518875 | 8.403348 | 4.314677 | True |
| A_fixed_09 | If0=0.024 fijo | 0.024 | 0.0007285177 | 3.520959e-05 | 0.007489212 | 1000 | 0.05744973 | 8.56591 | 4.477239 | True |
| A_fixed_10 | If0=0.028 fijo | 0.028 | 0.0007312039 | 3.516348e-05 | 0.007311399 | 1000 | 0.04958517 | 8.735571 | 4.646901 | True |

Cada fila reoptimiza L0,H0,beta_f,beta_m,a_L manteniendo exactamente If0. La curva es un perfil numérico local multiinicio, no un intervalo de confianza ni una prueba de mínimo global. Se conserva el valor de J sin recortar diferencias negativas diminutas debidas a precisión numérica.

### Límites inferiores

| ID | Restricción | If0 | L0 | H0 | beta_f | beta_m | a_L | J | ΔJ | Convergió |
|---|---|---|---|---|---|---|---|---|---|---|
| A_lower_00 | If0≥0.001 | 0.001 | 0.0007207814 | 0.0001174945 | 0.04920875 | 95.99802 | 0.6312693 | 4.374601 | 0.2859302 | True |
| A_lower_01 | If0≥0.01 | 0.01 | 0.0006824139 | 4.264464e-05 | 0.02180943 | 176.6276 | 0.1258075 | 7.094309 | 3.005638 | True |
| A_lower_02 | If0≥0.021 | 0.021 | 0.0007257608 | 3.543427e-05 | 0.00764659 | 1000 | 0.06518875 | 8.403348 | 4.314677 | True |
| A_lower_03 | If0≥0.024 | 0.024 | 0.0007285169 | 3.521017e-05 | 0.007489213 | 1000 | 0.05744974 | 8.56591 | 4.477239 | True |
| A_lower_04 | If0≥0.028 | 0.028 | 0.0007312041 | 3.516344e-05 | 0.007311399 | 1000 | 0.04958517 | 8.735571 | 4.646901 | True |

En estas filas If0 puede superar el mínimo impuesto; el indicador de actividad se guarda por separado. No se deduce la solución de una cota inferior únicamente mirando el perfil fijo. Dentro de If0 fijo 0.021–0.028, las J obtenidas abarcan 8.403348 a 8.735571, frente a 4.088671 libre. Si se activa el techo beta_m=1000, la conclusión también queda condicionada a ese límite puramente numérico, no a una cota epidemiológica.

![Perfil If0 y compensación beta_m](../results/tr4_stage2_constrained_calibration/analysis_20261105/If0_profile.png)

![Incidencias del experimento A](../results/tr4_stage2_constrained_calibration/analysis_20261105/incidence_A.png)

## 4. Experimento B: beta_m acotada, If0 libre

Referencia anchor2016 beta_m=0.06014421 año⁻¹; cotas 1×,10×,100× = 0.06014421, 0.6014421, 6.014421. No se convierten en intervalos epidemiológicos validados.

| ID | Restricción | If0 | L0 | H0 | beta_f | beta_m | a_L | J | ΔJ | Convergió |
|---|---|---|---|---|---|---|---|---|---|---|
| B_cap_1 | If0≥0, beta_m≤1×anchor | 1.691938e-19 | 0.001230593 | 1.179487e-15 | 0.1295221 | 0.06014421 | 1.289412 | 13.70141 | 9.612735 | True |
| B_cap_10 | If0≥0, beta_m≤10×anchor | 0.9704033 | 0.0007416522 | 3.953811e-05 | 0.07906734 | 0.6014421 | 0.001466905 | 10.96561 | 6.87694 | False |
| B_cap_100 | If0≥0, beta_m≤100×anchor | 6.134331e-16 | 0.001052027 | 6.913875e-13 | 0.228148 | 6.014421 | 0.6702502 | 10.13468 | 6.046012 | True |

Restricciones activas:

| Escenario | If0 en mínimo | beta_m en techo | Sf0 | Otros en cero | Otros techos numéricos |
|---|---|---|---|---|---|
| B_cap_1 | True | True | 0.9706758 | ['H0'] | [] |
| B_cap_10 | False | True | 0.0007219097 | [] | [] |
| B_cap_100 | True | True | 0.9708544 | ['H0'] | [] |

Actividad del techo beta_m: distancia ≤ max(1e-8,0.0001×techo); actividad del piso If0: distancia ≤ max(1e-8,0.0001×piso). Son tolerancias numéricas para etiquetar restricciones, no errores epidemiológicos.

![Contribuciones al objetivo con beta_m limitada](../results/tr4_stage2_constrained_calibration/analysis_20261105/beta_caps.png)

![Incidencias del experimento B](../results/tr4_stage2_constrained_calibration/analysis_20261105/incidence_B.png)

## 5. Experimento C: restricciones simultáneas

Se cruzan If0≥0.001 y If0≥0.021 con las tres cotas beta_m; las seis combinaciones se definieron antes de optimizar. No se amplía a toda una malla de pares para limitar el costo.

| ID | Restricción | If0 | L0 | H0 | beta_f | beta_m | a_L | J | ΔJ | Convergió |
|---|---|---|---|---|---|---|---|---|---|---|
| C_lower_0p001_cap_1 | If0≥0.001, beta_m≤1×anchor | 0.001 | 0.001123203 | 1.881988e-13 | 0.138378 | 0.06014421 | 0.6591469 | 14.08065 | 9.991975 | True |
| C_lower_0p001_cap_10 | If0≥0.001, beta_m≤10×anchor | 0.9703395 | 0.0007439363 | 3.981026e-05 | 0.07907095 | 0.6014421 | 0.001467005 | 10.96562 | 6.876947 | False |
| C_lower_0p001_cap_100 | If0≥0.001, beta_m≤100×anchor | 0.001 | 0.001008196 | 3.603295e-15 | 0.2273279 | 6.014421 | 0.4593648 | 10.50175 | 6.413079 | True |
| C_lower_0p021_cap_1 | If0≥0.021, beta_m≤1×anchor | 0.021 | 0.0008229125 | 2.340916e-05 | 0.1377149 | 0.06014421 | 0.0648262 | 15.00144 | 10.91277 | True |
| C_lower_0p021_cap_10 | If0≥0.021, beta_m≤10×anchor | 0.9703291 | 0.0007455041 | 4.002797e-05 | 0.07907166 | 0.6014421 | 0.001467016 | 10.96561 | 6.876941 | False |
| C_lower_0p021_cap_100 | If0≥0.021, beta_m≤100×anchor | 0.9696204 | 0.0007421858 | 4.013734e-05 | 0.01750346 | 6.014421 | 0.001468821 | 10.19056 | 6.10189 | False |

| Escenario | If0 en mínimo | beta_m en techo | Sf0 | Convergió |
|---|---|---|---|---|
| C_lower_0p001_cap_1 | True | True | 0.9697832 | True |
| C_lower_0p001_cap_10 | False | True | 0.0007831995 | False |
| C_lower_0p001_cap_100 | True | True | 0.9698982 | True |
| C_lower_0p021_cap_1 | True | True | 0.9500601 | True |
| C_lower_0p021_cap_10 | False | True | 0.000791781 | False |
| C_lower_0p021_cap_100 | False | True | 0.001503681 | False |

![Incidencias del experimento C](../results/tr4_stage2_constrained_calibration/analysis_20261105/incidence_C.png)

## 6. Errores y tendencias por indicador

Se guardan RMSE, MAE y Σr² para **cada escenario y cada indicador** en `indicator_metrics.csv` y `metrics.json`; los errores relativos de cada año están en `annual_incidence.csv`. Las cuatro contribuciones suman la misma J. El registro de CC 2016 no se cuenta como observación independiente.

Resumen de casos representativos:

| Escenario | Indicador | RMSE casos | MAE casos | Σr² | Máximo |error relativo| % |
|---|---|---|---|---|---|
| reference_2B2 | HPV_f | 8084.344 | 5838.71 | 1.373636 | 63.48195 |
| reference_2B2 | LSIL | 15329.91 | 13235.82 | 1.747314 | 65.64484 |
| reference_2B2 | HSIL | 920.8336 | 732.3508 | 0.7977225 | 75.26161 |
| reference_2B2 | CC | 433.2243 | 370.2931 | 0.1699989 | 31.4123 |
| A_fixed_03 | HPV_f | 7459.302 | 5884.794 | 1.337862 | 58.10299 |
| A_fixed_03 | LSIL | 16362.62 | 14708.11 | 2.135873 | 65.98017 |
| A_fixed_03 | HSIL | 852.453 | 709.5047 | 0.7018555 | 72.47907 |
| A_fixed_03 | CC | 508.9622 | 435.201 | 0.1990102 | 32.50606 |
| A_fixed_08 | HPV_f | 8256.709 | 7113.465 | 1.417853 | 55.55795 |
| A_fixed_08 | LSIL | 22618.15 | 21316.8 | 5.122013 | 94.65388 |
| A_fixed_08 | HSIL | 1764.173 | 1333.634 | 1.096379 | 67.50288 |
| A_fixed_08 | CC | 1278.799 | 881.7468 | 0.767103 | 60.87795 |
| A_fixed_10 | HPV_f | 8324.787 | 7201.581 | 1.436311 | 55.86997 |
| A_fixed_10 | LSIL | 22988.27 | 21667.54 | 5.297572 | 94.93763 |
| A_fixed_10 | HSIL | 1845.145 | 1384.029 | 1.175917 | 70.58591 |
| A_fixed_10 | CC | 1331.798 | 915.2812 | 0.8257718 | 63.48427 |
| B_cap_1 | HPV_f | 15231.39 | 13783.1 | 6.795479 | 99.92995 |
| B_cap_1 | LSIL | 22959.8 | 21543.31 | 4.768121 | 90.64511 |
| B_cap_1 | HSIL | 1935.99 | 1579.402 | 1.368135 | 64.82823 |
| B_cap_1 | CC | 1269.518 | 928.3151 | 0.7696702 | 59.24381 |
| B_cap_10 | HPV_f | 9471.712 | 8113.935 | 2.575318 | 94.23992 |
| B_cap_10 | LSIL | 24196.64 | 22792.25 | 5.84345 | 99.09255 |
| B_cap_10 | HSIL | 2121.649 | 1553.194 | 1.495541 | 80.65504 |
| B_cap_10 | CC | 1515 | 1034.481 | 1.051302 | 72.21079 |
| B_cap_100 | HPV_f | 15762.14 | 13943.89 | 4.836627 | 106.0212 |
| B_cap_100 | LSIL | 20218.85 | 18914.03 | 3.851257 | 82.03938 |
| B_cap_100 | HSIL | 1382.221 | 1118.161 | 0.9563634 | 63.54437 |
| B_cap_100 | CC | 929.0398 | 695.6031 | 0.4904357 | 42.34593 |
| C_lower_0p001_cap_100 | HPV_f | 15863.98 | 13889.03 | 4.800318 | 110.5043 |
| C_lower_0p001_cap_100 | LSIL | 20793.93 | 19489.57 | 4.168596 | 85.41439 |
| C_lower_0p001_cap_100 | HSIL | 1470.312 | 1186.892 | 0.9886716 | 59.31534 |
| C_lower_0p001_cap_100 | CC | 1002.679 | 741.9769 | 0.544165 | 46.56332 |
| C_lower_0p021_cap_10 | HPV_f | 9471.841 | 8114.154 | 2.575338 | 94.23976 |
| C_lower_0p021_cap_10 | LSIL | 24196.61 | 22792.23 | 5.843438 | 99.09251 |
| C_lower_0p021_cap_10 | HSIL | 2121.677 | 1553.9 | 1.495932 | 80.64492 |
| C_lower_0p021_cap_10 | CC | 1514.522 | 1034.32 | 1.050905 | 72.19448 |
| C_lower_0p021_cap_100 | HPV_f | 7709.44 | 6305.709 | 1.804605 | 88.34299 |
| C_lower_0p021_cap_100 | LSIL | 24191.89 | 22788.57 | 5.842193 | 99.06936 |
| C_lower_0p021_cap_100 | HSIL | 2120.215 | 1552.389 | 1.493696 | 80.60057 |
| C_lower_0p021_cap_100 | CC | 1513.998 | 1034.045 | 1.050067 | 72.16256 |

La concordancia de tendencias se calcula con el mismo conjunto de observaciones: siete cambios para HPV/LSIL/HSIL y seis para CC. Coincidir en signo no implica reproducir amplitud. Los cambios de casos y porcentuales están en `temporal_changes.csv`; el resumen completo por escenario se conserva en `trend_summary.csv`. No entran al objetivo de mínimos cuadrados.

| Escenario | HPV sentido correcto | LSIL | HSIL | CC |
|---|---|---|---|---|
| reference_2B2 | 6/7 | 6/7 | 5/7 | 4/6 |
| A_fixed_00 | 6/7 | 6/7 | 5/7 | 4/6 |
| A_fixed_01 | 6/7 | 6/7 | 5/7 | 4/6 |
| A_fixed_02 | 6/7 | 6/7 | 5/7 | 4/6 |
| A_fixed_03 | 4/7 | 6/7 | 5/7 | 3/6 |
| A_fixed_04 | 4/7 | 1/7 | 4/7 | 5/6 |
| A_fixed_05 | 4/7 | 2/7 | 2/7 | 3/6 |
| A_fixed_06 | 4/7 | 2/7 | 2/7 | 3/6 |
| A_fixed_07 | 3/7 | 2/7 | 2/7 | 3/6 |
| A_fixed_08 | 3/7 | 2/7 | 2/7 | 3/6 |
| A_fixed_09 | 3/7 | 2/7 | 2/7 | 3/6 |
| A_fixed_10 | 3/7 | 2/7 | 2/7 | 3/6 |
| A_lower_00 | 4/7 | 6/7 | 5/7 | 3/6 |
| A_lower_01 | 4/7 | 2/7 | 2/7 | 3/6 |
| A_lower_02 | 3/7 | 2/7 | 2/7 | 3/6 |
| A_lower_03 | 3/7 | 2/7 | 2/7 | 3/6 |
| A_lower_04 | 3/7 | 2/7 | 2/7 | 3/6 |
| B_cap_1 | 3/7 | 2/7 | 3/7 | 2/6 |
| B_cap_10 | 3/7 | 2/7 | 2/7 | 3/6 |
| B_cap_100 | 4/7 | 2/7 | 2/7 | 3/6 |
| C_lower_0p001_cap_1 | 3/7 | 2/7 | 3/7 | 2/6 |
| C_lower_0p001_cap_10 | 3/7 | 2/7 | 2/7 | 3/6 |
| C_lower_0p001_cap_100 | 4/7 | 2/7 | 2/7 | 3/6 |
| C_lower_0p021_cap_1 | 3/7 | 2/7 | 2/7 | 3/6 |
| C_lower_0p021_cap_10 | 3/7 | 2/7 | 2/7 | 3/6 |
| C_lower_0p021_cap_100 | 3/7 | 2/7 | 2/7 | 3/6 |

## 7. Estabilidad numérica y preservación

| Escenario | Máxima diferencia al repetir | J estricto−J principal | Máximo cambio relativo de predicción |
|---|---|---|---|
| reference_2B2 | 0 | 3.478995e-11 | 1.881679e-09 |
| A_fixed_00 | 0 | 4.401812e-11 | 1.881678e-09 |
| A_fixed_01 | 0 | -3.380585e-11 | 1.486306e-09 |
| A_fixed_02 | 0 | -5.515766e-11 | 1.410939e-09 |
| A_fixed_03 | 0 | -5.234506e-10 | 4.107575e-10 |
| A_fixed_04 | 0 | 4.204805e-10 | 1.990862e-09 |
| A_fixed_05 | 0 | 1.243691e-09 | 1.913534e-09 |
| A_fixed_06 | 0 | 2.893979e-09 | 2.141998e-09 |
| A_fixed_07 | 0 | -9.219292e-12 | 2.677995e-10 |
| A_fixed_08 | 0 | -3.637055e-10 | 2.541175e-10 |
| A_fixed_09 | 0 | -2.48864e-10 | 2.395992e-10 |
| A_fixed_10 | 0 | -2.700933e-10 | 2.455689e-10 |
| A_lower_00 | 0 | -4.118403e-10 | 3.72772e-10 |
| A_lower_01 | 0 | 2.757849e-09 | 1.981002e-09 |
| A_lower_02 | 0 | -3.598792e-10 | 2.479419e-10 |
| A_lower_03 | 0 | -2.524132e-10 | 2.449914e-10 |
| A_lower_04 | 0 | -3.299778e-10 | 2.465074e-10 |
| B_cap_1 | 0 | -2.228486e-09 | 3.656301e-09 |
| B_cap_10 | 0 | -5.564385e-10 | 1.482935e-09 |
| B_cap_100 | 0 | -5.66359e-09 | 1.454721e-09 |
| C_lower_0p001_cap_1 | 0 | -1.663997e-09 | 5.486492e-09 |
| C_lower_0p001_cap_10 | 0 | -4.610339e-10 | 1.371067e-09 |
| C_lower_0p001_cap_100 | 0 | -5.60231e-09 | 1.339988e-09 |
| C_lower_0p021_cap_1 | 0 | -1.938162e-09 | 6.500033e-09 |
| C_lower_0p021_cap_10 | 0 | -5.545058e-10 | 1.482812e-09 |
| C_lower_0p021_cap_100 | 0 | 4.542429e-10 | 1.630725e-09 |

Refinamientos cortos predefinidos:

| Escenario | J estricto refinado | Cambio J respecto al principal | Convergió | Agotó presupuesto | Simulaciones |
|---|---|---|---|---|---|
| A_fixed_03 | 4.374601 | -1.353213e-09 | True | False | 12 |
| A_lower_02 | 8.403348 | -3.598828e-10 | True | False | 14 |
| B_cap_10 | 10.96503 | -0.000578351 | False | True | 128 |
| C_lower_0p021_cap_10 | 10.96508 | -0.0005277926 | False | True | 116 |

Cada evaluación verifica finitud, no negatividad dentro de 20×atol y conservación poblacional hasta 1e-9, usando los pasos internos y la malla del integrador validado. Los acumuladores no se recortan y las trayectorias no se renormalizan. Todas las integraciones completas llegan a t=8. Un fallo numérico interrumpe en lugar de producir una penalización artificial. Las verificaciones muestreadas no constituyen una prueba continua de positividad.

Se conservan las huellas SHA-256 de los antecedentes, incluidas las cuatro etapas previas, código científico, MATLAB y resultados originales. Los tres archivos nuevos de 2B.3 se verifican separadamente. Los datos y ecuaciones no se modificaron. Los límites activos numéricos, la convergencia local o la reproducibilidad no convierten un conjunto en epidemiológicamente validado.

## 8. Compromisos científicos y configuración recomendada

Para describir «error similar» se utiliza un margen explícito J≤1.10×J_2B2. Este 10% es **solo un comparador descriptivo**, no un intervalo de confianza, criterio de equivalencia estadística o validación epidemiológica. Casos en ese margen: ['A_fixed_00', 'A_fixed_01', 'A_fixed_02', 'A_fixed_03', 'A_lower_00'].

La menor J entre las candidatas convergidas con If0≥0.001 y beta_m≤100×anchor corresponde a **C_lower_0p001_cap_100**, J=10.50175, incremento 6.413079 y razón 2.5685 respecto a 2B.2. Theta=[0.001000000000099873, 0.0010081962238433786, 3.603294996679111e-15, 0.22732794559777125, 6.014420963108962, 0.45936482043024623]. Este criterio de selección es descriptivo entre experimentos ya terminados; no modifica el objetivo ni constituye validación epidemiológica. No se encontró una candidata con ambas condiciones dentro del 10% de J libre; no es una prueba de imposibilidad global.

La condición If0≥0.001 evita el límite cero en esta comparación pero es exploratoria y queda muy por debajo de 0.021–0.028. Un beta_m≤100×anchor es menor que el estimado libre, pero sigue sin tener validación externa. «Menos extremo» se refiere exclusivamente a la comparación numérica con 2B.2.

El mayor J de los escenarios ensayados se obtiene en C_lower_0p021_cap_1 (J=15.00144). El deterioro debe interpretarse por indicador y frente a las restricciones activas, no solo por su suma. Restringir If0 y beta_m puede trasladar la compensación hacia a_L, L0, H0 o beta_f: la tabla conserva los seis valores para no presentar una restricción aislada como solución clínica.

La referencia de 2B.2 ya presentaba déficit de HPV/LSIL en 2017–2019 y ausencia de caída simulada en 2020. Si una restricción empeora magnitudes o cambia signos de tendencia, eso debe distinguirse de eliminar valores incómodos de parámetros. Perfiles y límites evalúan la configuración actual (transmisión constante, cobertura aplicada a todo Sf, tasas históricas y operador de observación); no demuestran que las ecuaciones sean erróneas ni autorizan modificarlas.

Recomiendo estudiar a continuación la configuración indicada como compromiso, conservando también la solución libre como referencia y revisando sus residuos temporales y las correspondencias epidemiológicas pendientes. No recomiendo imponerla como calibración definitiva solo por ser menos extrema. Si no hay error similar con ambas restricciones, se debe resolver explícitamente ese conflicto de configuración antes de atribuir validez a las referencias. Esta entrega no ejecuta otra calibración ni modifica Tr6/Tr8.

## 8.1. Compensaciones extremas y siguiente configuración

Una cota inferior positiva de If0 no lo confina al intervalo de referencia 0.021–0.028. Se obtuvieron puntos materialmente mayores que la mayor referencia examinada en ['B_cap_10', 'C_lower_0p001_cap_10', 'C_lower_0p021_cap_10', 'C_lower_0p021_cap_100']. Se excluye de esta clasificación el redondeo de 0.028000000000000004 en A_lower_04.

| Escenario | If0 | beta_m | a_L | J | Convergió |
|---|---|---|---|---|---|
| A_lower_04 | 0.028 | 1000 | 0.04958517 | 8.735571 | True |
| B_cap_10 | 0.9704033 | 0.6014421 | 0.001466905 | 10.96561 | False |
| C_lower_0p001_cap_10 | 0.9703395 | 0.6014421 | 0.001467005 | 10.96562 | False |
| C_lower_0p021_cap_10 | 0.9703291 | 0.6014421 | 0.001467016 | 10.96561 | False |
| C_lower_0p021_cap_100 | 0.9696204 | 6.014421 | 0.001468821 | 10.19056 | False |

Estos resultados no son soluciones de parámetros menos extremos: desplazan la compensación a un If0 cercano a 0.97 y a_L cercano a 0.00147. Satisfacen el dominio matemático, pero quedan muy alejados de las referencias examinadas y agotan el presupuesto. Tampoco una trayectoria estable a parámetros fijos significa que el optimizador haya convergido. Los refinamientos de los casos beta_m≤10×anchor siguen agotando sus 20 evaluaciones y desplazan If0 todavía hacia el extremo del simplex. No se siguió optimizando ni se ocultaron esos puntos.

El caso convergido de compromiso debe conservarse solo como comparador del costo de evitar simultáneamente If0≈0 y beta_m muy grande; una mejor apariencia de sus parámetros no compensa automáticamente el aumento de errores ni un H0 próximo a cero. Para una siguiente exploración controlada recomiendo confinar If0 al intervalo **exploratorio** 0.021–0.028, usando por ejemplo valores fijos 0.021 y 0.024 junto con beta_m≤100×anchor, y compararlos con ese compromiso y la referencia libre. Esto impediría el escape a If0≈0.97 y mediría explícitamente el conflicto pendiente; no se predice que mejore el ajuste ni se presentan esas cotas como epidemiológicamente validadas. Esa nueva exploración **no se ejecutó** en esta etapa. Antes de interpretar sus resultados como estimación epidemiológica seguirá siendo necesario resolver correspondencia de stocks/eventos, población y alcance vacunal.

## 8.2. Auditoría de dominios anidados

Estrechar un dominio no puede reducir su mínimo global. La candidata C_lower_0p021_cap_100, con If0=0.96962 y J=10.19056, también es factible para C_lower_0p001_cap_100 y mejora en 0.31119 el J=10.50175 obtenido en su rama convergida. Esta comprobación no requiere simulaciones ni optimizaciones nuevas: utiliza los mismos parámetros y objetivo ya calculados.

Por tanto, 10.50175 no puede presentarse como mínimo global o costo inevitable de la restricción. La candidata transferible es solo una cota superior factible, sigue sin converger y presenta un If0 mucho más extremo que las referencias estudiadas. Los resultados originales no se sustituyen. [Auditoría numérica](../results/tr4_stage2_constrained_calibration/analysis_20261105/nested_domain_audit.json).

Las curvas B_cap_10, C_lower_0p021_cap_10 y C_lower_0p021_cap_100 corresponden a puntos no convergidos dentro del presupuesto, no a óptimos certificados. Las figuras los identifican mediante líneas discontinuas y etiquetas explícitas.

## 8.3. Qué empeora y qué puede concluirse

Al exigir If0 fijo=0.021, la contribución LSIL a J aumenta de 1.7473 a 5.1220 y explica la mayor parte del deterioro. Al limitar beta_m a 100×anchor, HPV pasa de 1.3736 a 4.8366 y LSIL de 1.7473 a 3.8513: son los indicadores que más elevan el error conjunto. Para el compromiso convergido If0≥0.001/beta_m≤100×anchor, los RMSE aumentan respecto a 2B.2 de 8084 a 15864 casos en HPV, 15330 a 20794 en LSIL, 921 a 1470 en HSIL y 433 a 1003 en CC.

La concordancia total de signos de cambio cae de 21/27 en 2B.2 a 11/27 en ese compromiso; con If0 fijo=0.021 es 10/27. Por tanto, quitar extremos numéricos no mejora aquí la reproducción temporal. Un If0 pequeño positivo puede conservar J próximo, pero requiere una beta_m aún mayor; imponer referencias de If0 junto con transmisión masculina baja genera más conflicto y puede trasladar la compensación a otros parámetros o a If0≈0.97.

Las predicciones a parámetros fijos son numéricamente estables: máximo cambio relativo al endurecer tolerancias 6.50e-9 y máximo cambio absoluto de J 5.67e-9. Esto no acredita convergencia de los cuatro escenarios seleccionados que agotaron evaluaciones, ni identifica un mínimo global. La configuración actual muestra un compromiso difícil entre magnitud, persistencia de transmisión y forma temporal; no se ha demostrado cuál supuesto debe cambiar ni una incompatibilidad estructural de las ecuaciones.

## 9. Comparación anual de la candidata de compromiso

Candidata mostrada: C_lower_0p001_cap_100. Las observaciones son incidencias/eventos anuales; no se comparan con stocks poblacionales. El CSV incluye todos los experimentos, no solo esta selección.

| Indicador | Año | SICAM/referencia | Simulado 2B.2 | Simulado restringido | Error restringido % |
|---|---|---|---|---|---|
| HPV_f | 2016 | 27319 | 26061.97 | 57507.67 | 110.5043 |
| HPV_f | 2017 | 22360 | 8165.435 | 7135.747 | -68.087 |
| HPV_f | 2018 | 18316 | 8061.41 | 4692.388 | -74.38093 |
| HPV_f | 2019 | 22393 | 8293.017 | 3733.04 | -83.32943 |
| HPV_f | 2020 | 6686 | 9677.491 | 3522.819 | -47.31051 |
| HPV_f | 2021 | 10349 | 12737.4 | 3759.913 | -63.66883 |
| HPV_f | 2022 | 14118 | 14821.48 | 3509.677 | -75.14041 |
| HPV_f | 2023 | 15900 | 15079.85 | 2844.814 | -82.10809 |
| LSIL | 2016 | 10798 | 12537.54 | 20021.05 | 85.41439 |
| LSIL | 2017 | 35321 | 13694.08 | 18392.11 | -47.92869 |
| LSIL | 2018 | 32592 | 11197.03 | 10309.98 | -68.36653 |
| LSIL | 2019 | 34019 | 12847.02 | 8764.651 | -74.23601 |
| LSIL | 2020 | 15929 | 14287.7 | 8063.73 | -49.37705 |
| LSIL | 2021 | 26044 | 16018 | 6747.349 | -74.0925 |
| LSIL | 2022 | 32140 | 18142.28 | 5791.055 | -81.98178 |
| LSIL | 2023 | 33705 | 19416.85 | 4987.609 | -85.20217 |
| HSIL | 2016 | 4317 | 4351.605 | 6003.016 | 39.05526 |
| HSIL | 2017 | 4052 | 2712.989 | 3823.037 | -5.650611 |
| HSIL | 2018 | 3865 | 3193.089 | 4115.92 | 6.492104 |
| HSIL | 2019 | 4609 | 3541.161 | 3888.761 | -15.62679 |
| HSIL | 2020 | 2231 | 3910.087 | 3554.325 | 59.31534 |
| HSIL | 2021 | 3745 | 4445.891 | 3275.523 | -12.5361 |
| HSIL | 2022 | 5015 | 5097.18 | 2959.238 | -40.99225 |
| HSIL | 2023 | 5325 | 5608.282 | 2564.563 | -51.83919 |
| CC | 2016 | 1374 | 2018.233 | 1378.237 | 0.3083379 |
| CC | 2017 | 2544 | 2720.783 | 2847.082 | 11.9136 |
| CC | 2018 | 3043 | 2494.303 | 3027.666 | -0.5039257 |
| CC | 2019 | 3203 | 2872.052 | 3418.312 | 6.722199 |
| CC | 2020 | 2246 | 2951.52 | 3108.953 | 38.42179 |
| CC | 2021 | 2950 | 2962.005 | 2604.148 | -11.7238 |
| CC | 2022 | 3979 | 3429.611 | 2452.158 | -38.37251 |
| CC | 2023 | 4133 | 3864.291 | 2208.538 | -46.56332 |

CC 2016 se muestra únicamente como referencia reconstruida y no contribuye a J, RMSE/MAE principales ni tendencias de CC.

## 10. Reproducción y artefactos

Desde la raíz y con el entorno del proyecto activo; elegir rutas nuevas:

```powershell
python -m hpv.models.tr4.stage2_constrained_calibration --source results/tr4_stage2_initial_conditions/diagnostic_20261105 --prior results/tr4_stage2_joint_least_squares/calibration_20261105 --output results/tr4_stage2_constrained_calibration/otra_ejecucion
python examples/tr4_stage2_constrained_report.py --results results/tr4_stage2_constrained_calibration/otra_ejecucion --report docs/otro_informe_restringido.md
python -m unittest discover -s tests -p test_tr4_stage2_constrained.py
python -m unittest discover -s tests -p 'test_tr4*.py'
```

`configuration.json` guarda los 25 dominios y presupuesto; `reference_reproduction.json` registra la reproducción; `scenario_summary.csv`, `selected_scenarios.json`, `multistart.json` y cada archivo de escenario guardan parámetros, convergencia y límites; `evaluation_log.csv` conserva simulaciones; `annual_incidence.csv`, `indicator_metrics.csv` y `metrics.json` guardan errores; `temporal_changes.csv` y `trend_summary.csv` guardan tendencias; `numerical_stability.json/csv`, `tight_refinements.json` y `preservation_manifest.json` guardan verificaciones. `interpretation_summary.json` conserva el criterio descriptivo de comparación. Se rechazan sobrescrituras.

[Configuración](../results/tr4_stage2_constrained_calibration/analysis_20261105/configuration.json). [Resumen de escenarios](../results/tr4_stage2_constrained_calibration/analysis_20261105/scenario_summary.csv). [Implementación](../src/hpv/models/tr4/stage2_constrained_calibration.py). [Pruebas focalizadas](../tests/test_tr4_stage2_constrained.py).

## Validación de pruebas

**62 pruebas Tr4 correctas**, incluidas seis nuevas; código de salida unittest=0. Los tres archivos Python nuevos compilan, sus 25 funciones tienen comentario inmediatamente anterior y las 371 huellas de antecedentes coinciden. Se verificó el mismo objetivo por indicador y la admisibilidad de las 25 candidatas. [Registro completo](../results/tr4_stage2_constrained_calibration/analysis_20261105/validation_tr4.txt) y [validación estructurada](../results/tr4_stage2_constrained_calibration/analysis_20261105/validation_result.json). Generar el informe no vuelve a ejecutar pruebas.
