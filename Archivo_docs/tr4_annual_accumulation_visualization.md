# Tr4 — Visualización de casos nuevos acumulados por año

Fecha: 9 de noviembre de 2026. Fuente: primer experimento `run_20261109_1c0e0fe1`. Esta entrega solo reconstruye integrales y genera visualizaciones; no ejecuta simulaciones, calibraciones ni selección de parámetros.

Se crearon cuatro figuras, una por indicador, con ocho paneles anuales de 2016–2023 en cuadrícula 2 × 4. Azul identifica entrenamiento 2016–2021 y naranja validación 2022–2023. Los ocho estados originales mantienen su continuidad; únicamente los acumuladores de eventos comienzan en cero al inicio de cada año.

## Lectura de las figuras

El eje horizontal muestra meses transcurridos dentro del año (0–12). La curva continua es el número esperado de casos nuevos acumulados del modelo desde ese inicio anual. El marcador del mes 12 muestra su total anual predicho. La línea horizontal discontinua representa el **total anual registrado por SICAM**; no es una medición mensual, un acumulador observado ni una trayectoria mensual reconstruida. La posición del cruce con esa línea tampoco estima el momento real de detección de los casos SICAM.

Cada panel anota predicción final, conteo anual observado y diferencia porcentual firmada `100·(predicho−observado)/observado`. Una diferencia positiva indica sobreestimación; una negativa, subestimación. En CC 2016 se presenta exclusivamente el modelo y el rótulo **Sin observación SICAM**, sin usar el CC reconstruido como observación. Las curvas del modelo pueden tener fracciones de caso porque representan valores esperados, no historias individuales.

## Reconstrucción y comprobación

`trajectories.csv` contiene 801 estados temporales, con 101 puntos por año (paso 0.01 años, equivalente a 0.12 meses). No contiene acumuladores anuales densos guardados; se reconstruyeron a partir de esos estados y de las tasas congeladas, sin volver a integrar la EDO. Se usaron los flujos originales:

`q_f=beta_f·Im/Nm·[Sf+(1−eV)·Vf]`, `q_L=PL·If`, `q_H=PH·L`, `q_C=PrC·H`.

Para cada intervalo anual, la cuadratura acumulada de Simpson se multiplicó por `Pob_F(y)` de las tablas de observación originales. Cada integral inicia exactamente en cero; no se suman eventos de años previos. Los conteos SICAM no entran en la construcción de las curvas: solo se usan después para líneas de referencia, anotaciones y comparación.

Se conservaron los estados producidos con LSODA, `quinquenio_15_19`, demografía `constant_population_differentiated` y los cierres originales de 2021 y 2023. No se interpolaron nuevos estados ni se aplicaron correcciones o reescalamientos para hacer coincidir los totales. La comprobación compara la reconstrucción con `annual_predictions_2016_2023.csv`, no con SICAM.

Las **32 terminaciones anuales** pasaron la tolerancia `|reconstruido−referencia| ≤ 0.001 casos + 1e−8·|referencia|`. La mayor diferencia fue **0.000040968 casos**. También se verificaron finitud, acumuladores no decrecientes, inicio cero y continuidad de los ocho estados entre años (diferencia máxima 0). La comparación adicional con una malla de la mitad de puntos se guarda como diagnóstico de cuadratura; no es un intervalo de incertidumbre epidemiológica.

Se comprobaron las huellas de 1139 archivos históricos/centrales protegidos: ninguno cambió. Los nuevos archivos se guardan únicamente en el subdirectorio independiente y este informe. El script reproducible añadido en `examples` rechaza destinos que ya existan. No se importan el calibrador, un integrador de EDO ni optimizadores.

## Figuras

![HPV femenino: acumulación anual](../results/tr4_joint_calibration/run_20261109_1c0e0fe1/annual_accumulation_visualization/HPV_f_annual_accumulation.png)

[PDF](../results/tr4_joint_calibration/run_20261109_1c0e0fe1/annual_accumulation_visualization/HPV_f_annual_accumulation.pdf) · [SVG](../results/tr4_joint_calibration/run_20261109_1c0e0fe1/annual_accumulation_visualization/HPV_f_annual_accumulation.svg)

![LSIL: acumulación anual](../results/tr4_joint_calibration/run_20261109_1c0e0fe1/annual_accumulation_visualization/LSIL_annual_accumulation.png)

[PDF](../results/tr4_joint_calibration/run_20261109_1c0e0fe1/annual_accumulation_visualization/LSIL_annual_accumulation.pdf) · [SVG](../results/tr4_joint_calibration/run_20261109_1c0e0fe1/annual_accumulation_visualization/LSIL_annual_accumulation.svg)

![HSIL: acumulación anual](../results/tr4_joint_calibration/run_20261109_1c0e0fe1/annual_accumulation_visualization/HSIL_annual_accumulation.png)

[PDF](../results/tr4_joint_calibration/run_20261109_1c0e0fe1/annual_accumulation_visualization/HSIL_annual_accumulation.pdf) · [SVG](../results/tr4_joint_calibration/run_20261109_1c0e0fe1/annual_accumulation_visualization/HSIL_annual_accumulation.svg)

![CC: acumulación anual](../results/tr4_joint_calibration/run_20261109_1c0e0fe1/annual_accumulation_visualization/CC_annual_accumulation.png)

[PDF](../results/tr4_joint_calibration/run_20261109_1c0e0fe1/annual_accumulation_visualization/CC_annual_accumulation.pdf) · [SVG](../results/tr4_joint_calibration/run_20261109_1c0e0fe1/annual_accumulation_visualization/CC_annual_accumulation.svg)

## Comparación al finalizar cada año

La diferencia absoluta de la tabla es `|predicho−SICAM|`; el porcentaje conserva el signo. Los CSV incluyen también la diferencia firmada en casos y los valores con precisión completa.

| Año | Indicador | Fase | Predicho | SICAM | Diferencia absoluta | Diferencia, % |
|---|---|---|---:|---:|---:|---:|
| 2016 | HPV femenino | Entrenamiento | 28946.30 | 27319 | 1627.30 | +5.96 |
| 2016 | LSIL | Entrenamiento | 20019.53 | 10798 | 9221.53 | +85.40 |
| 2016 | HSIL | Entrenamiento | 4180.51 | 4317 | 136.49 | -3.16 |
| 2016 | CC | Entrenamiento | 1548.18 | Sin observación SICAM | — | — |
| 2017 | HPV femenino | Entrenamiento | 25841.41 | 22360 | 3481.41 | +15.57 |
| 2017 | LSIL | Entrenamiento | 33666.46 | 35321 | 1654.54 | -4.68 |
| 2017 | HSIL | Entrenamiento | 4002.74 | 4052 | 49.26 | -1.22 |
| 2017 | CC | Entrenamiento | 2565.29 | 2544 | 21.29 | +0.84 |
| 2018 | HPV femenino | Entrenamiento | 16287.16 | 18316 | 2028.84 | -11.08 |
| 2018 | LSIL | Entrenamiento | 30370.78 | 32592 | 2221.22 | -6.82 |
| 2018 | HSIL | Entrenamiento | 3973.52 | 3865 | 108.52 | +2.81 |
| 2018 | CC | Entrenamiento | 2911.77 | 3043 | 131.23 | -4.31 |
| 2019 | HPV femenino | Entrenamiento | 11624.80 | 22393 | 10768.20 | -48.09 |
| 2019 | LSIL | Entrenamiento | 26048.05 | 34019 | 7970.95 | -23.43 |
| 2019 | HSIL | Entrenamiento | 3790.33 | 4609 | 818.67 | -17.76 |
| 2019 | CC | Entrenamiento | 2972.04 | 3203 | 230.96 | -7.21 |
| 2020 | HPV femenino | Entrenamiento | 10688.36 | 6686 | 4002.36 | +59.86 |
| 2020 | LSIL | Entrenamiento | 23297.68 | 15929 | 7368.68 | +46.26 |
| 2020 | HSIL | Entrenamiento | 3526.86 | 2231 | 1295.86 | +58.08 |
| 2020 | CC | Entrenamiento | 2870.56 | 2246 | 624.56 | +27.81 |
| 2021 | HPV femenino | Entrenamiento | 11427.93 | 10349 | 1078.93 | +10.43 |
| 2021 | LSIL | Entrenamiento | 22107.87 | 26044 | 3936.13 | -15.11 |
| 2021 | HSIL | Entrenamiento | 3271.90 | 3745 | 473.10 | -12.63 |
| 2021 | CC | Entrenamiento | 2699.56 | 2950 | 250.44 | -8.49 |
| 2022 | HPV femenino | Validación | 11761.79 | 14118 | 2356.21 | -16.69 |
| 2022 | LSIL | Validación | 21363.73 | 32140 | 10776.27 | -33.53 |
| 2022 | HSIL | Validación | 3063.21 | 5015 | 1951.79 | -38.92 |
| 2022 | CC | Validación | 2525.09 | 3979 | 1453.91 | -36.54 |
| 2023 | HPV femenino | Validación | 11553.12 | 15900 | 4346.88 | -27.34 |
| 2023 | LSIL | Validación | 20522.86 | 33705 | 13182.14 | -39.11 |
| 2023 | HSIL | Validación | 2890.71 | 5325 | 2434.29 | -45.71 |
| 2023 | CC | Validación | 2370.99 | 4133 | 1762.01 | -42.63 |

## Archivos reproducibles

- [Comparación anual completa](../results/tr4_joint_calibration/run_20261109_1c0e0fe1/annual_accumulation_visualization/annual_comparison.csv).
- [Puntos de las 32 curvas y sus flujos](../results/tr4_joint_calibration/run_20261109_1c0e0fe1/annual_accumulation_visualization/annual_cumulative_curves.csv).
- [Comprobación de los valores finales y malla reducida](../results/tr4_joint_calibration/run_20261109_1c0e0fe1/annual_accumulation_visualization/endpoint_checks.csv).
- [Verificación y preservación](../results/tr4_joint_calibration/run_20261109_1c0e0fe1/annual_accumulation_visualization/verification.json).
- [Script de generación](../examples/tr4_annual_accumulation_visualization.py).

Esta visualización conserva las discrepancias del primer experimento; no constituye un ajuste nuevo ni resuelve sus limitaciones epidemiológicas. Para regenerarla, ejecutar el script con `--source` apuntando a la ejecución original y proporcionar destinos nuevos mediante `--output` y `--report`.
