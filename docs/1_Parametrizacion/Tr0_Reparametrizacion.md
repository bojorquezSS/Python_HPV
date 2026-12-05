# Tr0 — Normalización, parametrización y conservación de población

**Creación:**  12/11/2026
**Actualización:**  12/11/2026

**Modelo:** Tr0  
**Estado:** Normalización revisada, vacunación adaptada y conservación poblacional determinista implementada.

## 1. Objetivos

Revisar la consistencia de la parametrización del modelo Tr0 y establecer una formulación con poblaciones femenina y masculina normalizadas y constantes, como preparación para su posterior calibración con SICAM.

Los objetivos específicos fueron:

1. Verificar la normalización de los estados y parámetros de Tr0.
2. Adaptar la cobertura de vacunación femenina a la población representada por el modelo, reutilizando el procedimiento desarrollado en Tr4.
3. Incorporar un modo demográfico que mantenga constantes las poblaciones femenina y masculina.
4. Conservar la formulación original para permitir su reproducción y comparación.

## 2. Trabajo realizado

Se revisaron las ecuaciones, condiciones iniciales y parámetros vigentes de Tr0, identificando sus unidades y procedencia.

La revisión confirmó que Tr0 tiene nueve estados:

\[
X=(S_f,V_f,I_f,R_f,C_f,S_m,V_m,I_m,R_m).
\]

Se verificó que los estados iniciales están normalizados por sexo y que no existen factores poblacionales duplicados en las ecuaciones.

Posteriormente, se adaptó la vacunación femenina para utilizar la relación entre la población objetivo de vacunación y la población femenina total de 15–49 años, de acuerdo con el procedimiento vigente en Tr4.

Finalmente, se implementó el modo demográfico `constant_population_differentiated`, conservando el modo `original` como predeterminado.

Durante estas etapas no se modificaron los coeficientes de transmisión, los parámetros de progresión ni los valores de referencia de 2022. Tampoco se realizaron calibraciones con SICAM.

## 3. Metodología

### 3.1. Normalización de los estados

Tr0 utiliza poblaciones femenina y masculina normalizadas independientemente.

Las condiciones iniciales verificadas fueron:

| Estado | Valor inicial |
|---|---:|
| \(S_f\) | 0.975682 |
| \(V_f\) | 0 |
| \(I_f\) | 0.024 |
| \(R_f\) | 0 |
| \(C_f\) | 0.000318 |
| \(S_m\) | 0.95 |
| \(V_m\) | 0 |
| \(I_m\) | 0.05 |
| \(R_m\) | 0 |

Por tanto:

\[
N_f(0)=S_f+V_f+I_f+R_f+C_f=1
\]

\[
N_m(0)=S_m+V_m+I_m+R_m=1.
\]

Todos los estados iniciales son no negativos.

La revisión dimensional confirmó que las ecuaciones utilizan estados adimensionales y tasas expresadas por año. Los resultados pueden convertirse a cantidades por 100,000 habitantes mediante el factor \(10^5\).

Esta conversión corresponde a cantidades relativas a la población inicial cuando se utiliza el modo demográfico `original`. En el nuevo modo de población constante, la población normalizada permanece igual a uno.

### 3.2. Parametrización de referencia

Tr0 utiliza como referencia principal los parámetros demográficos y epidemiológicos seleccionados para 2022.

La selección anual mantiene estos valores constantes durante la simulación. Sin embargo, no todos los parámetros proceden exclusivamente de observaciones de 2022: algunos son constantes heredadas o estimaciones obtenidas mediante información de varios años.

Los coeficientes de transmisión \(\beta_f\) y \(\beta_m\) se conservaron sin modificaciones, debido a que se estimarán posteriormente durante la calibración.

También quedó identificada una diferencia estructural importante respecto a Tr4: Tr0 no contiene compartimentos independientes para LSIL y HSIL. Su progresión explícita es de \(I_f\) hacia \(C_f\).

Por esta razón, el parámetro `prC` y su interpretación deberán revisarse antes de calibrar el modelo con SICAM.

### 3.3. Adaptación de la vacunación femenina

Los datos disponibles representan cobertura de vacunación en niñas, mientras que el modelo utiliza como población de referencia a las mujeres de 15–49 años.

Para relacionar ambas poblaciones se reutilizó el procedimiento de Tr4.

Primero se define el factor poblacional:

\[
w=\frac{P_{15-19,f}^{\mathrm{CONAPO}}}
{N_{15-49,f}^{\mathrm{CONAPO}}}.
\]

La tasa de vacunación femenina se calcula mediante:

\[
\boxed{
k_f=w\frac{-\ln(1-c_{\mathrm{niñas}})}{T}
}
\]

donde \(c_{\mathrm{niñas}}\) representa la cobertura original y \(T\) el periodo de aplicación en años.

La cobertura efectiva equivalente para la población femenina del modelo es:

\[
\boxed{
c_f=1-(1-c_{\mathrm{niñas}})^w
}
\]

No se introduce un factor adicional de eficacia ni se divide el quinquenio poblacional entre cinco.

Se conservaron dos opciones:

- `quinquenio_15_19`: ponderación por la proporción poblacional, utilizada como predeterminada.
- `poblacion_total`: sin ponderación, para reproducir el tratamiento anterior.

#### Valores de referencia de 2022

| Magnitud | Valor |
|---|---:|
| Cobertura histórica de niñas | 48.01 % |
| Población femenina de 15–19 años | 5,571,193 |
| Población femenina de 15–49 años | 35,326,534 |
| Factor poblacional \(w\) | 0.157705621503 |
| Cobertura efectiva femenina | 9.801574 % |
| Tasa continua \(k_f\) | 0.103158210880 año⁻¹ |

La cobertura histórica de 48.01 % se mantiene diferenciada del escenario hipotético de 48 %.

También se conservaron los siete escenarios de vacunación existentes, con sus coberturas originales y tasas masculinas, adaptando únicamente la tasa femenina.

### 3.4. Conservación de población

La revisión de las nueve ecuaciones de Tr0 permitió recuperar los balances poblacionales originales:

\[
\frac{dN_f}{dt}
=b_FN_{0F}-d_F(N_f-C_f)-d_cC_f
\]

\[
\frac{dN_m}{dt}
=b_MN_{0M}-d_MN_m.
\]

Estos balances permiten variaciones de las poblaciones durante la simulación.

Para conservar las poblaciones normalizadas se incorporó el modo `constant_population_differentiated`.

Los ingresos demográficos efectivos se definieron como:

\[
\boxed{
B_{f,\mathrm{eff}}=d_F(N_f-C_f)+d_cC_f
}
\]

\[
\boxed{
B_{m,\mathrm{eff}}=d_MN_m
}
\]

Estos ingresos se recalculan utilizando los estados actuales en cada evaluación del integrador.

Al sustituirlos en los balances deterministas:

\[
\frac{dN_f}{dt}=0,\qquad
\frac{dN_m}{dt}=0.
\]

Por tanto:

\[
\boxed{N_f(t)=N_m(t)=1}.
\]

Se conservó el egreso diferenciado del compartimento CC, cuya ecuación determinista permanece:

\[
\frac{dC_f}{dt}=prC\,I_f-d_cC_f.
\]

No se sustituyó \(d_c\) por \(d_F\), ni se renormalizaron artificialmente los estados después de cada integración.

## 4. Resultados

### 4.1. Validación de vacunación

La adaptación de vacunación se comprobó mediante 31 pruebas automatizadas.

Se verificó la equivalencia con el procedimiento de Tr4, la aplicación única del factor poblacional, la separación entre cobertura y tasa anual, y la conservación de los siete escenarios.

La adaptación no modificó las condiciones iniciales, las betas, la eficacia vacunal ni los parámetros restantes.

### 4.2. Conservación numérica

Se evaluaron los siete escenarios de vacunación durante 25 años, utilizando LSODA, RK4 y Euler–Maruyama con \(\sigma=0\).

Los errores máximos de conservación fueron:

| Integrador | \(\max|N_f-1|\) | \(\max|N_m-1|\) |
|---|---:|---:|
| LSODA | \(3.22\times10^{-15}\) | \(4.22\times10^{-15}\) |
| RK4 | \(8.88\times10^{-16}\) | \(8.88\times10^{-16}\) |
| Euler–Maruyama, \(\sigma=0\) | \(9.99\times10^{-16}\) | \(1.33\times10^{-15}\) |

Los resultados confirman la conservación numérica de las dos poblaciones dentro de la precisión de punto flotante.

Todos los estados evaluados fueron finitos y no negativos.

La implementación del modo demográfico y sus comprobaciones concluyeron con **46 pruebas aprobadas**.

### 4.3. Comparación con el modo original

El modo `original` se conservó sin cambios en su comportamiento.

Para el escenario 0, sin vacunación, después de 25 años se obtuvieron:

| Población | Modo original | Modo constante |
|---|---:|---:|
| \(N_f(25)\) | 1.112658227394 | 1 |
| \(N_m(25)\) | 1.155250815517 | 1 |

Esto confirma que la normalización inicial no implicaba conservación poblacional en la formulación original.

El nuevo modo mantiene las poblaciones constantes mediante la compensación de los ingresos y egresos demográficos.

### 4.4. Limitación de la formulación estocástica

Tr0 incluye un término estocástico asociado con el compartimento CC:

\[
\sigma C_f\,dW.
\]

Por tanto, incluso con los ingresos demográficos compensados, el balance femenino estocástico es:

\[
\boxed{dN_f=\sigma C_f\,dW}.
\]

El balance masculino permanece:

\[
dN_m=0.
\]

En consecuencia, la conservación exacta de la población femenina está garantizada únicamente para la formulación determinista, con \(\sigma=0\).

Para conservar la población femenina en cada trayectoria estocástica sería necesario compensar los coeficientes de difusión entre compartimentos. Esa modificación no se realizó.

## 5. Decisiones científicas

Se establecieron las siguientes decisiones:

1. Mantener la normalización independiente de las poblaciones femenina y masculina, ambas con valor inicial igual a uno.
2. Utilizar el procedimiento de Tr4 para adaptar la vacunación femenina a la población representada en Tr0.
3. Conservar los parámetros de referencia de 2022 mientras se prepara la calibración.
4. Estimar posteriormente los coeficientes de transmisión mediante mínimos cuadrados, sin utilizar los valores actuales como estimaciones definitivas.
5. Incorporar `constant_population_differentiated` como opción para las simulaciones deterministas con población constante.
6. Mantener `original` como modo predeterminado para preservar la reproducibilidad histórica.
7. Conservar el término estocástico original, sin introducir todavía una compensación de ruido.

## 6. Conclusiones

La revisión confirmó que Tr0 ya utilizaba estados normalizados y condiciones iniciales compatibles con \(N_f(0)=N_m(0)=1\).

Se identificó y corrigió una diferencia en la aplicación de la cobertura de vacunación femenina, incorporando la ponderación poblacional utilizada en Tr4. Esta adaptación permite distinguir la cobertura de niñas de su aplicación efectiva sobre la población femenina representada por el modelo.

Asimismo, se implementó y validó el modo `constant_population_differentiated`, que conserva ambas poblaciones normalizadas durante la simulación determinista, con errores numéricos del orden de \(10^{-15}\).

**Tr0 dispone ahora de una formulación determinista con vacunación adaptada y población constante, conservando su versión original y sin alterar los parámetros epidemiológicos pendientes de calibración.**

El trabajo pendiente consiste en definir los observables de SICAM para la estructura reducida de Tr0 y estimar sus parámetros mediante mínimos cuadrados. Este proceso deberá distinguir las observaciones anuales de HPV, LSIL, HSIL y CC de los estados y flujos representados explícitamente por el modelo.