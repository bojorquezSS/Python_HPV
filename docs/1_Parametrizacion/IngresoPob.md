# Normalización y dinámica poblacional

Creación: 12/11/2026
Actualización: 12/11/2026

## 1. Normalización de la población

Durante la migración y revisión de los modelos matemáticos en Python, se estableció una población inicial normalizada a la unidad para cada sexo:

\[
N_f(0)=1,\qquad N_m(0)=1.
\]

Las variables de estado representan fracciones de sus respectivas poblaciones de referencia. Para expresar las cantidades normalizadas por cada 100,000 habitantes, se utiliza el factor de escala \(10^5\).

Esta normalización se adoptó para simplificar la formulación, facilitar el análisis matemático y permitir la aplicación de herramientas que trabajan con variables poblacionales normalizadas.

Sin embargo, establecer una población inicial igual a 1 no garantiza que permanezca constante durante la simulación. Su evolución depende del balance entre ingresos y egresos demográficos.


## 2. Ingresos y egresos poblacionales

Los modelos consideran principalmente la población de 15 a 49 años. Los ingresos representan una aproximación de las personas que alcanzan los 15 años, mientras que los egresos incluyen la salida por edad y mortalidad.

Las tasas de ingreso femenino y masculino se calcularon a partir de las proyecciones de CONAPO:

\[
A_f(t)=\frac{P_{15-19,f}(t)/5}{P_{15-49,f}(t)},
\qquad
A_m(t)=\frac{P_{15-19,m}(t)/5}{P_{15-49,m}(t)}.
\]

Estas expresiones aproximan la entrada anual al grupo de 15–49 años y no representan nacimientos.

Los coeficientes de egreso utilizados son:

\[
d_f=O_f+m_f-m_C,
\]

\[
d_m=O_m+m_m,
\]

\[
d=m_f^{As}-m_C^{As}+\mu_C.
\]

Donde \(O_f\) y \(O_m\) representan la salida por edad; \(m_f\) y \(m_m\), las tasas de mortalidad correspondientes; y \(d\), el egreso diferenciado del compartimento CC.


## 3. Alternativas de dinámica poblacional

Al analizar las simulaciones se observó que las poblaciones, aunque inicialmente normalizadas a 1, no permanecían constantes. Esto se debía a que los ingresos y egresos originales se estimaban de manera independiente.

Con el propósito de estudiar el comportamiento del sistema y facilitar su análisis matemático, se consideraron tres alternativas.

### 3.1. Población variable (`original`)

Es la formulación demográfica original, que conserva los ingresos calculados a partir de datos poblacionales y los egresos correspondientes:

\[
\frac{dN_f}{dt}=A_f-d_f(N_f-C_f)-dC_f,
\]

\[
\frac{dN_m}{dt}=A_m-d_mN_m.
\]

La población puede crecer o disminuir dependiendo del balance entre ingresos y egresos.

Esta alternativa conserva la interpretación demográfica original y permanece como opción predeterminada de los simuladores generales.

### 3.2. Población constante (`constant_population`)

Se introdujo una primera alternativa que compensa los egresos mediante nuevos ingresos:

\[
A_f=d_fN_f,\qquad A_m=d_mN_m.
\]

En esta formulación se aplica también la tasa \(d_f\) al compartimento CC, obteniendo:

\[
\frac{dN_f}{dt}=0,\qquad \frac{dN_m}{dt}=0.
\]

La población permanece constante, pero se pierde la distinción entre el egreso general femenino y el egreso específico de CC.

### 3.3. Población constante diferenciada (`constant_population_differentiated`)

Para conservar la población sin eliminar el tratamiento específico de CC, se desarrolló una tercera alternativa:

\[
A_f=d_f(N_f-C_f)+dC_f,
\]

\[
A_m=d_mN_m.
\]

Por construcción:

\[
\frac{dN_f}{dt}=0,\qquad \frac{dN_m}{dt}=0.
\]

Esta formulación mantiene las tasas de egreso diferenciadas y sustituye las salidas poblacionales mediante ingresos compensatorios.

En las dos alternativas conservativas, los ingresos dependen del estado del sistema y dejan de representar directamente las entradas por edad calculadas con datos demográficos.

## 4. Comparación de resultados

Las tres alternativas se evaluaron en Tr4, Tr6 y Tr8 durante el periodo 2016–2040, utilizando RK4 con diferentes pasos temporales.

| Característica | Original | Constante | Constante diferenciada |
|---|---|---|---|
| Población variable                        | Sí | No | No |
| Ingresos estimados con datos demográficos | Sí | No | No |
| Conservación de la población inicial      | No necesariamente | Sí | Sí |
| Egreso específico de CC                   | Sí | No | Sí |
| Interpretación                            | Sistema demográfico abierto | Sistema cerrado simplificado | Sistema cerrado con egreso diferenciado |

En el modo original se observaron aumentos máximos aproximados del **7.00 % en mujeres y 9.90 % en hombres**, seguidos de una disminución posterior.

Las dos alternativas conservativas mantuvieron las poblaciones iniciales con desviaciones numéricas del orden de \(10^{-15}\).

Sin embargo, la conservación poblacional produjo diferencias en las trayectorias epidemiológicas. En particular, el valor final de \(C_f\) para 2040 fue aproximadamente:

|       Alternativa      | \(C_f(2040)\) en Tr4, caso 0 |
|------------------------|------------------------------|
|        Original        |          0.00135336          |
|        Constante       |          0.00720986          |
| Constante diferenciada |          0.00135325          |

La alternativa constante simplificada produjo una acumulación considerablemente mayor de CC, principalmente porque sustituyó su egreso específico por una tasa menor. En cambio, la alternativa diferenciada produjo resultados cercanos a los del sistema original.

Esta proximidad no demuestra equivalencia entre formulaciones ni superioridad epidemiológica.

## 5. Decisiones y consideraciones

Se conservaron las tres alternativas para estudiar distintos supuestos demográficos.

- **`original`:** permanece como formulación predeterminada y permite estudiar la dinámica poblacional abierta.
- **`constant_population`:** representa una simplificación matemática que conserva el total poblacional, pero modifica el egreso de CC.
- **`constant_population_differentiated`:** conserva el total poblacional y mantiene el egreso específico de CC. Se utilizó posteriormente en las calibraciones F1/G de Tr4.

La población constante facilita el análisis matemático y la aplicación de herramientas que requieren un dominio poblacional invariante. No obstante, esta propiedad debe distinguirse de la validez epidemiológica del modelo.

La elección de una alternativa puede modificar los equilibrios, las trayectorias y las propiedades matemáticas del sistema. Por ello, los resultados obtenidos bajo una formulación no deben transferirse automáticamente a otra.

## 6. Conclusión

La normalización poblacional y las alternativas de conservación se incorporaron para facilitar el estudio matemático de los modelos HPV y CC.

La formulación original conserva los ingresos demográficos estimados, mientras que las alternativas constantes sustituyen los egresos mediante ingresos compensatorios.

La tercera alternativa permite mantener constante la población sin eliminar el egreso diferenciado de CC, razón por la que se empleó en experimentos posteriores de calibración.

**

## 7. Documetos originales
| Ruta | Secciones pertinentes |
|---|---|
| [Archivo_docs/demography_review_2026-11-03/informe.md](<G:/Mi unidad/4 - Simulación/Python_HPV/Archivo_docs/demography_review_2026-11-03/informe.md>) | §§1, 3, 5–9: origen de ingresos/egresos, escala, mortalidad, explicación de la deriva y asuntos pendientes. |
| [Archivo_docs/constant_population_2026-11-03/informe.md](<G:/Mi unidad/4 - Simulación/Python_HPV/Archivo_docs/constant_population_2026-11-03/informe.md>) | §§1, 4 y 8–9: conservación simplificada, resultados, cambio de interpretación de CC y propuesta diferenciada todavía pendiente en esa revisión. |
| [Archivo_docs/constant_population_differentiated_2026-11-03/informe.md](<G:/Mi unidad/4 - Simulación/Python_HPV/Archivo_docs/constant_population_differentiated_2026-11-03/informe.md>) | §§1, 3–5 y 8: tres balances, conservación, tabla de CC, otros compartimentos y límites científicos. |
| [Archivo_docs/population_audit_2026-11-02/informe.md](<G:/Mi unidad/4 - Simulación/Python_HPV/Archivo_docs/population_audit_2026-11-02/informe.md>) | §5: máximos y valores finales poblacionales por modelo/caso. |
| [Archivo_docs/tr4_joint_calibration_results.md](<G:/Mi unidad/4 - Simulación/Python_HPV/Archivo_docs/tr4_joint_calibration_results.md>) | §2: uso de `constant_population_differentiated` en la calibración conjunta posterior. |
| [Archivo_docs/tr4_four_progression_blocks_experiment_F_results.md](<G:/Mi unidad/4 - Simulación/Python_HPV/Archivo_docs/tr4_four_progression_blocks_experiment_F_results.md>) | Párrafo anterior a «Condiciones iniciales y semillas»: conservación explícita del modo diferenciado en F. |
| [Archivo_docs/tr4_joint_epidemiological_CI_experiment_G_results.md](<G:/Mi unidad/4 - Simulación/Python_HPV/Archivo_docs/tr4_joint_epidemiological_CI_experiment_G_results.md>) | Párrafo anterior a «Archivos y figuras»: conservación explícita del mismo modo en G. |