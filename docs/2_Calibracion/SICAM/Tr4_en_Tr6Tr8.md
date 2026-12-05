# Evaluación de las calibraciones F1 y G de Tr4 en los modelos Tr6 y Tr8

Creación: 12/11/2026
Actualización: 12/11/2026

## 1. Objetivo

Evaluar el comportamiento de las calibraciones F1 y G, desarrolladas originalmente para Tr4, al transferir sus parámetros a Tr6 y Tr8 e incorporar la pérdida de protección inducida por la vacunación.

El análisis se realizó mediante simulaciones con parámetros conservados, sin efectuar nuevas calibraciones. Se compararon las incidencias anuales de HPV femenino, LSIL, HSIL y CC durante 2016–2023 frente a las observaciones SICAM.

## 2. Metodología

Se utilizaron las configuraciones científicas F1 y G previamente calibradas en Tr4, conservando los parámetros estimados, los parámetros no calibrados, las condiciones iniciales, los proveedores temporales y el calendario de vacunación femenina.

Se mantuvieron el modo demográfico `constant_population_differentiated` y los mismos procedimientos de cálculo de incidencias anuales.

En Tr6 se incorporó el retorno de mujeres vacunadas a susceptibles, \(V_f\rightarrow S_f\), mediante la tasa de pérdida de protección \(\omega\).

En Tr8 se establecieron vacunación masculina nula, \(k_m=0\), y población masculina vacunada inicial nula, \(V_{m0}=0\).

Se evaluaron los grupos de anticuerpos A16 y B16, correspondientes a HPV16, utilizando una tasa \(\omega\) constante para cada grupo.

### 2.1. Justificación de la selección de \(\alpha=1\%\)

Para estimar la pérdida de protección se consideraron inicialmente dos candidatos de umbral relativo de anticuerpos: \(\alpha=0.01\) y \(\alpha=0.05\), tomando como referencia criterios de decaimiento utilizados en estudios de otras enfermedades.

La elección se complementó mediante un criterio de comparación biológica: identificar qué candidato presentaba concordancia con el límite superior de la banda de concentraciones de anticuerpos asociadas con infección natural, aproximadamente 65 EU/ml.

En la curva analizada para A16, el umbral del 1% presentó concordancia aproximada con dicho límite, mientras que el umbral del 5% se alcanzaba a concentraciones superiores.

Por esta razón se seleccionó \(\alpha=0.01\) para evaluar A16 y B16, manteniendo un criterio común para ambos grupos.

La tasa efectiva se calculó mediante:

\[
A(t)=A_0e^{-Kt}
\]

\[
t^*=\frac{\ln(1/\alpha)}{K}
\]

\[
\omega=\frac{12K}{\ln(1/\alpha)}
\]

donde \(K\) está expresada en meses\(^{-1}\) y \(\omega\) en años\(^{-1}\).

Los valores seleccionados, correspondientes a la variante central, fueron:

| Grupo | \(\alpha\) | \(\omega\) (año\(^{-1}\)) | \(t^*\) (años) |
|---|---:|---:|---:|
| A16 | 0.01 | 0.103030 | 9.706 |
| B16 | 0.01 | 0.196747 | 5.083 |

Este procedimiento representa una hipótesis operacional de pérdida de protección. La coincidencia de concentraciones de anticuerpos con la banda de infección natural no demuestra por sí misma la desaparición de la protección clínica.

Además, la concordancia visual que sustenta la selección se ha mostrado para A16; debe documentarse por separado su correspondencia en B16.

## 3. Resultados

### 3.1. Equivalencia entre Tr6 y Tr8

Para las cuatro combinaciones F1-A16, F1-B16, G-A16 y G-B16, los resultados de Tr6 y Tr8 coincidieron numéricamente.

Las verificaciones mostraron:

- Diferencia máxima entre los ocho estados compartidos: **0.0**.
- Diferencia máxima entre las 32 predicciones anuales: **0.0 casos**.
- Población masculina vacunada en Tr8: \(V_m(t)=0\).

Por tanto, bajo vacunación masculina nula y \(V_{m0}=0\), Tr8 reprodujo exactamente las predicciones obtenidas con Tr6 en las ejecuciones evaluadas.

### 3.2. Comparación del ajuste frente a SICAM

Se calcularon los errores MAE, RMSE y MAPE sobre las 31 observaciones disponibles: ocho años de HPV femenino, LSIL y HSIL, y siete años de CC, excluyendo la observación inexistente de 2016.

El MAPE global obtenido fue:

| Calibración | Tr4 | Tr6/Tr8 A16 | Tr6/Tr8 B16 |
|---|---:|---:|---:|
| **F1** | 13.14% | 43.37% | 71.62% |
| **G** | 35.61% | 57.71% | 78.27% |

La calibración F1 presentó menor MAPE global que G en los tres casos evaluados.

Al incorporar pérdida de protección sin recalibrar, el error aumentó respecto a Tr4. Este incremento fue mayor utilizando B16 que A16.

En F1, el MAPE aumentó de 13.14% en Tr4 a 43.37% con A16 y 71.62% con B16. En G aumentó de 35.61% a 57.71% y 78.27%, respectivamente.

El deterioro del ajuste se concentró especialmente en HPV femenino. Los MAPE de este indicador fueron:

| Calibración | Tr4 | Tr6/Tr8 A16 | Tr6/Tr8 B16 |
|---|---:|---:|---:|
| F1 | 12.09% | 91.99% | 162.30% |
| G | 27.74% | 119.60% | 191.24% |

### 3.3. Diferencias entre predicciones

La incorporación de \(\omega\) produjo diferencias crecientes respecto a las predicciones originales de Tr4. Las mayores diferencias absolutas se registraron en 2023 para los cuatro indicadores y ambas calibraciones.

La siguiente tabla presenta las diferencias máximas absolutas entre Tr6 y Tr4, expresadas en casos nuevos anuales. Los resultados de Tr8 fueron idénticos a los de Tr6.

| Grupo | Calibración | HPV | LSIL | HSIL | CC |
|---|---|---:|---:|---:|---:|
| A16 | F1 | 30,809 | 27,747 | 2,298 | 1,298 |
| A16 | G | 29,316 | 12,730 | 1,316 | 581 |
| B16 | F1 | 54,836 | 49,674 | 4,145 | 2,348 |
| B16 | G | 52,155 | 22,576 | 2,335 | 1,032 |

En todos los casos, las diferencias fueron mayores con B16, que presenta una tasa de pérdida de protección superior a A16.

Las curvas mostraron un incremento de las incidencias predichas al incorporar \(\omega\), particularmente durante los últimos años del periodo. Este comportamiento es consistente con el retorno de mujeres vacunadas al compartimento susceptible, que incrementa la población susceptible a nuevas infecciones.

## 4. Interpretación

Los resultados permiten establecer tres observaciones principales.

**Primera:** Tr6 y Tr8 son equivalentes numéricamente bajo las condiciones evaluadas de vacunación masculina nula. Esto confirma la consistencia de la reducción entre ambas formulaciones para los escenarios estudiados.

**Segunda:** incorporar pérdida de protección modifica considerablemente las predicciones cuando se conservan los parámetros calibrados originalmente en Tr4. El aumento del MAPE no significa necesariamente que Tr6 o Tr8 sean formulaciones inferiores, sino que las estimaciones de F1/G fueron obtenidas sin considerar el efecto de \(\omega\).

**Tercera:** B16 produce cambios mayores que A16 debido a su tasa de pérdida de protección más elevada. Sin embargo, los dos valores se derivaron de grupos de medición de anticuerpos distintos y su aplicación constante no modela explícitamente un evento de refuerzo vacunal.

## 5. Decisiones y conclusión

Se seleccionó \(\alpha=0.01\), variante central, como criterio de trabajo para estimar \(\omega\) a partir de A16 y B16. La selección combina los umbrales relativos considerados bibliográficamente con el criterio de concordancia respecto a la banda de infección natural.

Se conservaron los parámetros F1/G originales para aislar el efecto de la pérdida de protección. No se realizaron nuevas estimaciones durante esta etapa.

Los resultados mostraron coincidencia exacta entre Tr6 y Tr8, mientras que ambos se separaron progresivamente de Tr4. La diferencia fue especialmente notable para HPV femenino y para el grupo B16.

**La conclusión principal es que las calibraciones obtenidas con Tr4 no conservan su capacidad de ajuste al incorporar \(\omega\) sin volver a estimar sus parámetros.** Esto justifica realizar calibraciones propias de Tr6 con \(\omega_{A16}\) y \(\omega_{B16}\) fijadas, conservando las restricciones y la función objetivo de F1 y G.

La comparación posterior permitirá determinar cuánto puede recuperarse del ajuste a SICAM al recalibrar el modelo con pérdida de protección.