# ¿Cómo considerar la cobertura de vacunación?

**Creación:** 13/11/2026  
**Actualización:** 13/11/2026

## 1. Cobertura de vacunación a niñas de 9 a 11 años

Las coberturas históricas de vacunación contra HPV corresponden principalmente a niñas de 9–11 años. Sin embargo, los modelos matemáticos Tr0, Tr4, Tr6 y Tr8 consideran únicamente a la población femenina de 15–49 años, por lo que la población objetivo original de vacunación no está representada explícitamente.

Se supone que una proporción de las niñas vacunadas conserva la protección adquirida hasta ingresar al grupo de 15–19 años, que constituye el primer intervalo etario de la población modelada.

Por tanto, se considera al grupo femenino de 15–19 años como población de referencia para aproximar el efecto de la vacunación infantil sobre la población femenina representada en los modelos.

La población de 15–49 años comprende siete quinquenios:

1. 15–19 años.
2. 20–24 años.
3. 25–29 años.
4. 30–34 años.
5. 35–39 años.
6. 40–44 años.
7. 45–49 años.

En el periodo histórico de 2016–2023, se considera únicamente el primer quinquenio como población objetivo de vacunación.

## 2. Adaptación de la cobertura de vacunación a la población total

Las coberturas históricas no deben aplicarse directamente a toda la población femenina de 15–49 años, debido a que corresponden a una población objetivo de menor tamaño.

Para representar esta diferencia se utiliza una ponderación poblacional basada en los datos demográficos de CONAPO.

### 2.1. Factor de ponderación poblacional

Se define:

\[
\boxed{
w_y=\frac{P_{15-19,f}(y)}{P_{15-49,f}(y)}
}
\]

donde:

- \(P_{15-19,f}(y)\): población femenina de 15–19 años en el año \(y\).
- \(P_{15-49,f}(y)\): población femenina total de 15–49 años.
- \(w_y\): proporción de la población correspondiente al primer quinquenio.

Se considera el quinquenio completo, sin dividir entre cinco.

### 2.2. Cobertura efectiva de vacunación

Se supone que la cobertura histórica de niñas se aplica únicamente a la proporción poblacional representada por el quinquenio seleccionado.

Por tanto, la cobertura efectiva sobre la población femenina del modelo se define como:

\[
\boxed{
c_{f,y}=w_yc_y
}
\]

donde \(c_y\) es la cobertura histórica de vacunación expresada como una fracción entre 0 y 1.

Esta expresión aproxima la cobertura correspondiente al grupo objetivo respecto de la población total modelada.

### 2.3. Conversión a tasa continua

Una vez obtenida la cobertura efectiva, se convierte en una tasa continua mediante:

\[
\boxed{
k_{f,y}=-\frac{\ln(1-c_{f,y})}{T}
}
\]

Sustituyendo la ponderación poblacional:

\[
\boxed{
k_{f,y}=-\frac{\ln(1-w_yc_y)}{T}
}
\]

Para las coberturas anuales se considera \(T=1\) año.

La proporción poblacional se aplica una sola vez, antes de transformar la cobertura en tasa continua.

La eficacia vacunal \(e_V=0.93\) es independiente de esta conversión.

## 3. Ejemplo con los datos de 2022

| Magnitud | Valor |
|---|---:|
| Cobertura histórica de niñas | 48.01 % |
| Población femenina de 15–19 años | 5,571,193 |
| Población femenina de 15–49 años | 35,326,534 |
| Factor poblacional \(w_{2022}\) | 0.15770562 |
| Cobertura efectiva \(c_{f,2022}\) | 7.57145 % |
| Tasa continua \(k_{f,2022}\) | Aproximadamente 0.07873 año⁻¹ |

Por tanto, una cobertura del 48.01 % en la población objetivo se representa mediante una cobertura efectiva aproximada del 7.57 % respecto a la población femenina total del modelo.

## 4. Aplicación en las simulaciones

La vacunación femenina se representa mediante una transición del compartimento susceptible al vacunado:

\[
\boxed{S_f\xrightarrow{k_fS_f}V_f}
\]

El flujo es:

\[
q_V(t)=k_f(t)S_f(t).
\]

Para las simulaciones retrospectivas se utilizan la cobertura histórica y la proporción poblacional correspondientes a cada año:

\[
k_f(t)=k_{f,y},\qquad t\in[y,y+1).
\]

La tasa permanece constante durante cada intervalo anual y se actualiza al comenzar el año siguiente.

Se considera como condición inicial al comienzo de 2016:

\[
\boxed{V_f(0)=0}.
\]

En los experimentos retrospectivos considerados, la vacunación masculina permanece nula:

\[
k_m=0,\qquad V_m(0)=0
\]

cuando el modelo dispone de vacunación masculina.

## 5. Extensión a diferentes quinquenios de vacunación

Para permitir la evaluación futura de escenarios de vacunación, se contempla seleccionar uno o varios quinquenios de la población femenina de 15–49 años.

Si \(\mathcal Q\) representa el conjunto de quinquenios seleccionados, el factor poblacional será:

\[
\boxed{
w_{\mathcal Q,y}
=
\frac{\sum_{j\in\mathcal Q}P_{j,f}(y)}
{P_{15-49,f}(y)}
}
\]

Si se supone una misma cobertura \(c_y\) en todos los quinquenios seleccionados:

\[
\boxed{
c_{f,y}^{\mathcal Q}=w_{\mathcal Q,y}c_y
}
\]

\[
\boxed{
k_{f,y}^{\mathcal Q}
=
-\frac{\ln(1-c_{f,y}^{\mathcal Q})}{T}
}
\]

Esto permitirá estudiar escenarios como la vacunación del primer quinquenio, de los dos primeros o de cualquier combinación de grupos quinquenales.

Esta extensión corresponde a escenarios hipotéticos y no debe confundirse con las coberturas históricas observadas para niñas de 9–11 años.

## 6. Alcances y limitaciones del supuesto

La formulación representa la vacunación mediante una aproximación agregada, ya que los modelos no distinguen explícitamente la edad de cada mujer dentro de los compartimentos epidemiológicos.

En consecuencia, la ponderación limita la cobertura efectiva respecto de la población total, pero no identifica individualmente a las susceptibles pertenecientes al quinquenio seleccionado.

Tampoco incorpora explícitamente el seguimiento de cohortes vacunadas durante la infancia ni el tiempo transcurrido hasta su ingreso a la población modelada.

La condición inicial de vacunación nula en 2016 constituye un supuesto del modelo y no implica que históricamente no existieran mujeres vacunadas antes de ese año.

## 7. Decisión metodológica y conclusión

Se adopta como formulación de referencia para los nuevos experimentos la ponderación de la cobertura antes de convertirla en tasa continua:

\[
\boxed{
c_{f,y}=w_yc_y,\qquad
k_{f,y}=-\frac{\ln(1-w_yc_y)}{T}
}
\]

Esta formulación sustituye, para los nuevos experimentos, al procedimiento anterior que ponderaba directamente la tasa continua:

\[
k_{f,y}^{\mathrm{anterior}}
=
w_y\frac{-\ln(1-c_y)}{T}.
\]

Se conserva el procedimiento anterior para reproducir los resultados históricos.

La nueva formulación permite representar la cobertura correspondiente a los quinquenios seleccionados dentro de la población femenina total, evitando aplicar directamente la cobertura infantil a toda la población modelada.

**Estado de implementación:** la nueva formulación se está incorporando inicialmente en Tr0. Su aplicación a Tr4, Tr6 y Tr8, así como la selección configurable de múltiples quinquenios, queda pendiente de implementación y validación.