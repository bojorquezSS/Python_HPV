# Tr4: viabilidad de una reconstrucción anterior a 2016

Fecha de revisión científica: 10 de noviembre de 2026.

## 1. Dictamen y alcance

Una reconstrucción mediante **condiciones históricas admisibles e integración hacia adelante** es la formulación preferida. Sin embargo, antes de implementarla debe resolverse una incompatibilidad del enlace vacunal:

> Con las ecuaciones originales, `kf(t)=0` en todo el intervalo histórico y `Vf(t0)=0` implican `Vf(2016)=0`. Por tanto, esa historia no puede alcanzar de manera continua el valor `Vf(2016)=0.027775595742206824` archivado en M1-B y M3.

Imponer únicamente tasa nula no obliga a que la población vacunada inicial sea cero. Un stock vacunal ya existente puede persistir, aunque decrece antes de 2016. Esa interpretación exige una procedencia de las vacunadas y restringe cuánto puede acercarse Sf(t0) al total. No debe confundirse con una historia de población nunca vacunada.

Las magnitudes de infección y lesiones de 2016 tampoco se consideran blancos epidemiológicos definitivos. Son resultados condicionados de calibraciones descriptivas, con incertidumbre y problemas de plausibilidad ya documentados. Una semilla infecciosa pequeña permite iniciar la dinámica, pero no demuestra que una historia admisible alcance esos blancos.

Este documento contiene exclusivamente análisis matemático y diseño conceptual. **No se ejecutaron simulaciones, calibraciones ni optimizaciones; no se modificaron ecuaciones, datos, CI archivadas ni resultados. No se generaron figuras nuevas.** La autorización actual permite analizar la historia anterior a 2016; no implementarla.

## 2. Requisitos científicos y expresiones matemáticas

Sea `T=2016`, interpretado como el inicio del año, y `t0<T`, todavía por definir científicamente. Se conserva el orden de estados de Tr4:

\[
x=(S_f,V_f,I_f,L,H,C_f,S_m,I_m).
\]

En la representación normalizada por sexo utilizada por M1-B y M3:

\[
\Delta=\{x\ge0:\ S_f+V_f+I_f+L+H+C_f=1,\quad S_m+I_m=1\}.
\]

Se formalizan las tres condiciones históricas y el requisito adicional de enlace:

1. **Vacunación nula:** `kf(t)=0` para `t0≤t<T`. Si se exige una ausencia absoluta de vacunación también fuera del horizonte, debe aclararse cómo se interpreta cualquier vacunada presente en t0.
2. **Predominio susceptible, sin igualdad exacta:**

   \[
   0<1-S_f(t_0)\le\delta_f,\qquad 0<1-S_m(t_0)\le\delta_m,
   \qquad \delta_f,\delta_m\ll1.
   \]

   Los símbolos `delta_f` y `delta_m` expresan qué se entiende por «muy cercana»; **no se asigna un porcentaje arbitrario**. Si se usan cantidades absolutas, estas relaciones se aplican a `Sf/Nf` y `Sm/Nm`.
3. **Semilla infecciosa pequeña:** una familia inicial conveniente impone

   \[
   0<I_f(t_0)=\varepsilon_f\le\delta_f,\qquad
   0<I_m(t_0)=\varepsilon_m\le\delta_m.
   \]

   No se fija una prevalencia histórica exacta ni se interpreta la semilla como una estimación observada.
4. **Enlace epidemiológico:** la trayectoria debe llegar a un conjunto admisible de estados de 2016,

   \[
   x(T)\in\mathcal E_{2016},
   \]

   que represente las magnitudes e incertidumbres que se decida conservar. Aún no se define `E_2016` como un único vector de M1-B o M3 ni se asignan tolerancias numéricas como si fueran incertidumbre epidemiológica.

La vacunación que empiece en T puede modificar la derivada desde ese momento, pero una tasa finita no genera instantáneamente un stock positivo al inicio de 2016. No es válido usar vacunaciones acumuladas durante 2016 para justificar retrospectivamente el stock del 1 de enero de ese mismo año.

## 3. Familias de condiciones iniciales históricas admisibles

### 3.1 Familia general

Una familia compatible con balances, susceptibilidad predominante e infección pequeña es:

\[
x(t_0)=
(1-v_h-\varepsilon_f-\ell_h-h_h-c_h,\ v_h,\ \varepsilon_f,
\ell_h,h_h,c_h,\ 1-\varepsilon_m,\ \varepsilon_m),
\]

con

\[
v_h,\ell_h,h_h,c_h\ge0,\quad \varepsilon_f,\varepsilon_m>0,
\]
\[
v_h+\varepsilon_f+\ell_h+h_h+c_h\le\delta_f<1,
\qquad \varepsilon_m\le\delta_m<1.
\]

Así se construye Sf por balance y no se añade una infección pequeña a una población susceptible que ya representa el total. La misma regla se aplica a Sm.

Si «sin vacunación histórica» significa también ausencia de vacunadas iniciales, corresponde `v_h=0`. Si sólo significa ausencia de nuevas administraciones dentro del intervalo, `v_h` puede ser positivo, sujeto a la restricción y al problema de procedencia de la sección 4.

### 3.2 Familia mínima sin lesiones ni vacunadas iniciales

Una opción conceptual sencilla, todavía sin asignar valores, es:

\[
x(t_0)=(1-\varepsilon_f,0,\varepsilon_f,0,0,0,1-\varepsilon_m,\varepsilon_m).
\]

No se propone como reconstrucción verdadera: supone que t0 representa una fase de establecimiento con infección pero sin lesiones ni CC. Si t0 representa una población donde HPV ya era endémico, la ausencia de todas las lesiones podría no ser una hipótesis epidemiológica adecuada. Un comienzo elegido por conveniencia numérica no demuestra el inicio histórico de circulación de HPV16.

### 3.3 Qué estados deben ser positivos

| Componente en t0 | Condición aconsejada para formular el problema | Motivo |
|---|---|---|
| Sf y Sm | Estrictamente positivos y próximos a 1 | Cumplen el predominio susceptible y permiten transmisión entre sexos |
| If e Im | Ambos pequeños y estrictamente positivos en la familia propuesta | Evita un estado libre de infección y expresa la semilla solicitada sin fijar su magnitud |
| L | Puede ser cero | Se genera desde If si PL es positivo durante un intervalo |
| H | Puede ser cero | Se genera después desde L si PH es positivo |
| Cf | Puede ser cero | Se genera después desde H si PrC es positivo |
| Vf | Cero si no hay vacunadas iniciales; positivo sólo con interpretación explícita | Con kf=0 no se produce un stock vacunal nuevo |

La positividad inicial de **ambos** estados de infección es una elección conveniente, no una necesidad matemática absoluta. Con susceptibles presentes y betas positivas, una semilla en uno de los sexos puede infectar al otro. Una semilla en L o H también puede activar la dinámica a través de las transiciones y de la transmisión masculina. En cambio, si `If=L=H=Im=0`, Tr4 no crea infección espontáneamente: las entradas demográficas van a susceptibles. Un Cf positivo, por sí solo, no inicia transmisión porque Cf no participa en el reservorio infeccioso de las ecuaciones.

Que un estado pueda comenzar en cero no significa que siempre llegue a ser positivo: hacen falta tasas positivas y rutas activas. Por ejemplo, con L0=0 y PL idénticamente cero no se puede generar L desde If. La existencia de la ruta If→L→H→Cf no requiere que todos sus estados tengan derivada positiva en el propio instante t0; pueden activarse sucesivamente después.

## 4. Vacunación y compatibilidad del enlace

### 4.1 Resultado exacto con las ecuaciones originales

La ecuación de vacunadas es

\[
V_f'=k_fS_f-[(1-e_V)\lambda_f+d_f]V_f,
\qquad \lambda_f=\beta_f\frac{I_m}{N_m}.
\]

Con kf=0, definiendo `aV(t)=(1−eV(t))lambda_f(t)+df(t)≥0`, resulta:

\[
V_f(t)=v_h\exp\left[-\int_{t_0}^{t}a_V(s)\,ds\right].
\]

Por tanto, para tasas finitas integrables y eficacia entre 0 y 1:

- Si `v_h=0`, entonces `Vf(t)=0` en todo el intervalo, incluido T por continuidad.
- Si `v_h>0`, entonces Vf permanece positivo y no aumenta mientras kf=0.
- Alcanzar el blanco archivado `v*=0.027775595742206824` exige

  \[
  v_h=v^*\exp\left[\int_{t_0}^{T}a_V(s)\,ds\right]\ge v^*.
  \]

  La desigualdad es estricta si hay pérdida acumulada positiva. La cantidad inicial requerida depende también de la trayectoria infecciosa histórica; no puede obtenerse como una cifra autónoma sin definir esa historia.

### 4.2 Restricción sobre «muy susceptible»

Si se conserva el stock vacunal archivado, una condición necesaria es

\[
\delta_f\ge v_h+\varepsilon_f+\ell_h+h_h+c_h>v^*.
\]

En particular, `Sf(t0)<1−v*=0.9722244042577932` cuando además existe infección inicial. Con pérdidas de vacunadas durante la historia, la restricción es aún más exigente. **Si «muy cercana al total» exige menos de 2.7776 % de mujeres fuera de Sf, el enlace continuo con ese Vf archivado es imposible incluso admitiendo vacunadas en t0.** Si se admite una fracción no susceptible mayor, esta objeción concreta no prueba imposibilidad, pero sigue pendiente la procedencia de las vacunadas.

La condición `kf=0` es una regla de flujo; `Vf(t0)=0` es una condición de estado. No son equivalentes. Un `v_h>0` puede describir vacunación anterior a t0 u otro origen externo al horizonte, pero no explica por sí mismo ese origen. Si la investigadora entiende que nunca hubo vacunación antes de 2016 y que la historia debe ser cerrada respecto de vacunadas, tal stock heredado contradice esa interpretación. Tr4 tampoco contiene una entrada demográfica específica a Vf que lo resuelva.

### 4.3 Alternativas conceptuales, sin implementación

| Alternativa | Qué conserva | Qué exige reconocer o autorizar |
|---|---|---|
| Historia continua sin vacunadas: kf=0 y v_h=0 | Ausencia de vacunación y de stock previo; continuidad de los ocho estados | El estado alcanzado en 2016 tendrá Vf=0 y no será el vector completo archivado de M1-B/M3. Habría que definir un estado de enlace histórico distinto, sin sobrescribir los archivos |
| Historia con stock vacunal heredado: kf=0 y v_h>0 | Ausencia de nuevas administraciones dentro del horizonte; posibilidad de un Vf(T) positivo | Procedencia previa del stock y suficiente margen no susceptible; no equivale a población nunca vacunada ni garantiza el enlace de los otros siete estados |
| Enlace explícito al inicio de 2016 mediante una transferencia Sf→Vf | Historia previa con kf=0 y v_h=0; posibilidad algebraica de conservar el stock posenlace de M1-B/M3 | Un evento de frontera adicional y una discontinuidad de Sf y Vf. No pertenece a la solución continua de las ocho ecuaciones originales; requiere autorización y evidencia propias |

Para la tercera alternativa, sólo como descripción matemática, una transferencia `D≥0` tendría

\[
S_f(T^+)=S_f(T^-)-D,\qquad V_f(T^+)=V_f(T^-)+D,
\]

con `D≤Sf(T−)` y continuidad de los otros seis estados. Si `Vf(T−)=0`, obtener el valor archivado exigiría `D=v*`. Se conserva la masa femenina, pero **no se conserva la continuidad de los ocho estados**. No se presenta como un hecho histórico ni como una corrección autorizada. Si la continuidad completa es obligatoria, esta alternativa queda excluida.

No se cambia el requisito kf=0 antes de 2016. Tampoco se considera que activar una tasa finita en T, cambiar silenciosamente el denominador o reiniciar Sf/Vf resuelva la incompatibilidad. Reinterpretar el stock archivado como una cantidad distinta de vacunadas sería otro cambio científico, no una solución dentro de las definiciones actuales.

## 5. Qué debe evolucionar desde t0 y qué puede alcanzarse

Deben evolucionar conjuntamente los ocho estados; las rutas de contagio, lesión, regresión, recuperación, CC y demografía no permiten reconstruir cada compartimento de forma independiente. Con kf=0 y v_h=0, Vf es el componente invariante nulo; los otros siete siguen sus ecuaciones originales. Si v_h>0, también debe evolucionar Vf mediante su ecuación de pérdida, sin fijarlo artificialmente hasta 2016.

Las fuerzas relevantes son las originales:

\[
\lambda_f=\beta_f I_m/N_m,\qquad
\lambda_m=\beta_m(I_f+L+H)/N_f.
\]

Un inicio mayoritariamente susceptible con semillas pequeñas puede, en principio, producir infección en ambos sexos y lesiones sucesivas. Pero una semilla positiva **no garantiza crecimiento ni garantiza alcanzar un estado determinado**. El resultado depende de duración del horizonte, transmisión, recuperación, regresión, progresión y egresos; la infección puede crecer transitoriamente, mantenerse pequeña o disminuir.

Para `Bf=If+L+H` se conserva la identidad:

\[
B_f'=q_f-\gamma_f I_f-d_fB_f-P_{rC}H,
\quad q_f=\lambda_f[S_f+(1-e_V)V_f].
\]

Las progresiones y regresiones internas se cancelan en esta suma, pero determinan su composición y sus posteriores salidas. Alcanzar una reserva de lesiones no se deduce sólo de ajustar la transmisión: requiere que las tasas y el tiempo permitan alimentarla sin pérdidas excesivas. Alcanzar Cf también exige suficiente flujo acumulado PrC·H y supervivencia dentro de Cf.

**No se comprobó alcanzabilidad numérica.** Con los requisitos actuales sólo se demuestra la imposibilidad del componente Vf bajo v_h=0; la alcanzabilidad conjunta de infección, lesiones y CC queda abierta. Que cada componente sea individualmente posible no significa que todos se puedan alcanzar simultáneamente desde una misma semilla y una misma historia.

### Parámetros y demografía anteriores a 2016

Las betas y progresiones estimadas para 2016–2023 no se extrapolan automáticamente. Tampoco se trasladan sin examen los condicionantes de recuperación/regresión, la mortalidad ni la estructura demográfica. Harán falta una hipótesis histórica acotada y su justificación externa; «desconocido» no implica permitir funciones temporales arbitrarias capaces de producir cualquier estado final.

Los proveedores existentes se construyeron para 2016–2023. Por ejemplo, `joint_temporal_calibration.parameter_at` recorta la posición mediante `np.clip`; prolongarlo fuera del dominio puede reutilizar el primer nodo, incluida una vacunación no nula, sin representar una serie histórica. Eso no es evidencia ni implementación válida del requisito kf=0. No se llamó a dichos proveedores fuera de su dominio ni se cambió su comportamiento.

En `constant_population_differentiated`, las entradas efectivas son

\[
A_f=d_f(N_f-C_f)+dC_f,\qquad A_m=d_mN_m.
\]

Así las sumas por sexo se conservan, con tasas no negativas, y Cf mantiene su egreso particular. Conservar este modo para una reconstrucción significa trabajar con esa idealización poblacional, no afirmar que las poblaciones absolutas reales eran constantes. Las magnitudes históricas absolutas requerirían denominadores y poblaciones compatibles; no corresponde aplicar sin evidencia Pob_F(2016) a todos los años anteriores.

## 6. Estado de enlace de 2016: procedencia y compatibilidad

Los valores archivados siguen intactos. En esta tabla «estimado» significa ajustado indirectamente a los 31 conteos femeninos de 2016–2023, condicionado a las ecuaciones y a otras entradas; no observado como prevalencia al inicio de 2016.

| Componente | M1-B | M3 | Procedencia | Compatibilidad histórica |
|---|---:|---:|---|---|
| If | 1.21319035e-21 | 1.10231644e-23 | Estimado con SICAM, prácticamente en el borde | No es exactamente cero; su reproducción literal desde infección positiva necesita examinar fuentes, pérdidas y tasas históricas. No es un blanco epidemiológico preciso establecido |
| L | 0.00233221291 | 0.00286877434 | Estimado con SICAM | Puede generarse desde If con PL>0; magnitud y alcanzabilidad conjunta no comprobadas |
| H | 0.00005186326 | 0.00011059006 | Estimado con SICAM | Puede generarse desde L con PH>0; magnitud y alcanzabilidad conjunta no comprobadas |
| Vf | 0.02777559574 | 0.02777559574 | Condicionado externamente | Incompatible con v_h=0, kf=0 y enlace continuo; posible sólo con stock previo suficiente u otro enlace autorizado |
| Cf | 0.000318 | 0.000318 | Condicionado externamente | Puede generarse desde H; no es observación SICAM de CC 2016 y no está probada su alcanzabilidad conjunta |
| Im | 0.05 | 0.05 | Condicionado externamente | Puede ser positivo sin vacunación; llegar desde una semilla menor depende de transmisión, recuperación, horizonte y población de referencia |
| Sf | 0.96952232809 | 0.96892703986 | Derivado por balance | Depende de todos los stocks femeninos. Si se cambia conceptualmente Vf en un estado alternativo, Sf no puede conservarse como si nada hubiera cambiado |
| Sm | 0.95 | 0.95 | Derivado de Im | Su compatibilidad depende de la de Im; no es una restricción independiente |

La ausencia de vacunación no impide por sí misma infección, LSIL, HSIL o CC. La calificación «puede generarse» expresa una ruta de las ecuaciones, no la viabilidad probada del vector completo ni la plausibilidad de los parámetros necesarios.

### Atención especial a If cercano a cero

Para tasas integrables, sean `aI=PL+gamma_f+df` y `sI=qf+r_I L≥0`. La identidad exacta es

\[
I_f(T)=I_f(t_0)e^{-\int_{t_0}^{T}a_I(s)ds}
 +\int_{t_0}^{T}s_I(u)e^{-\int_u^T a_I(s)ds}\,du.
\]

Con If(t0)>0 y pérdida integrada finita, If(T)>0. Por eso **un blanco exactamente cero sería imposible** en esas condiciones. Los valores archivados son positivos, aunque extremadamente pequeños: no se deduce la misma imposibilidad únicamente de su escritura numérica.

No obstante, fuentes persistentes próximas a T limitan cuánto puede acercarse If(T) a cero. Por ejemplo, si en el intervalo final de longitud `h>0` se tuviera `r_I≥r_min>0`, `L≥L_min>0` y `aI≤A_max`, entonces

\[
I_f(T)\ge r_{min}L_{min}\frac{1-e^{-A_{max}h}}{A_{max}},
\]

con el límite `r_min L_min h` si A_max=0. La infección nueva aporta otra contribución no negativa. Esta desigualdad es condicional: **no se asignan esos límites ni se extienden automáticamente los valores de 2016 hacia atrás**.

El análisis de plausibilidad anterior documentó fuentes positivas de entrada a If en el estado de 2016. Prolongarlas sin examen hacia el pasado haría especialmente difícil interpretar como blanco exacto un If prácticamente nulo junto con L e Im positivos. Esto aconseja definir incertidumbre de enlace y revisar la interpretación de If, en lugar de exigir coincidencia de sus últimos decimales. No se redondea, cambia ni sustituye el valor archivado.

## 7. Integración hacia atrás frente a reconstrucción hacia adelante

| Aspecto | Integrar desde 2016 hacia atrás | Condiciones históricas admisibles e integración hacia adelante |
|---|---|---|
| Necesidad de tasas históricas | Sigue siendo indispensable; invertir el tiempo no las recupera | Se especifican explícitamente como hipótesis antes de integrar |
| Positividad | No está garantizada al invertir el tiempo; una frontera admisible hacia adelante puede llevar a valores negativos hacia atrás | El campo original conserva no negatividad bajo tasas admisibles; requiere verificación numérica en una implementación futura |
| Balances | Las identidades pueden conservarse y aun así aparecer estados negativos | Se imponen desde el inicio y se comprueban durante la trayectoria |
| Estabilidad | La disipación hacia adelante puede amplificar errores hacia atrás | Evita esa inversión directa, aunque no elimina rigidez ni incertidumbre |
| Vf | Si el blanco es positivo, crece al retroceder con kf=0; no descubre una fecha de inicio con Vf=0 | Desde Vf=0 demuestra directamente que no se alcanza el blanco positivo sin otro supuesto |
| If prácticamente nulo | Puede salir muy pronto del dominio no negativo si la derivada de entrada local es positiva | Permite revisar su alcanzabilidad con semillas positivas y tolerancias científicas |
| Identificación de la historia | Una curva inversa condicionada a tasas elegidas no demuestra una historia verdadera | Explicita las familias de historias compatibles, pero tampoco demuestra unicidad |

La conservación hacia adelante se fundamenta en la forma de las ecuaciones: al anular un estado, su derivada es una suma de entradas no negativas. Por ejemplo, en If=0 la derivada es `qf+r_I L≥0`. Al invertir el tiempo cambia el signo, de modo que la misma frontera deja de proteger la positividad. Para un blanco exactamente nulo con entrada izquierda positiva, la expansión `If(T−h)=If(T)−h If'(T−)+o(h)` muestra la incompatibilidad local con un pasado no negativo. Para un blanco positivo diminuto señala fragilidad; no fija sin análisis un horizonte histórico permitido.

Un ejemplo elemental de estabilidad es `z'=-a z`, `a>0`: hacia adelante amortigua perturbaciones, mientras la reconstrucción inversa de longitud tau las amplifica por `exp(a·tau)`. No se afirma que todo modo de Tr4 tenga ese comportamiento, sino que la buena precisión del ajuste de 2016 no garantiza estabilidad de una inversión larga.

En consecuencia, **no se recomienda integrar hacia atrás los vectores M1-B/M3 como procedimiento principal**. Una integración inversa futura tendría, como máximo, un papel diagnóstico acotado y condicionado a tasas previamente justificadas; no está autorizada ni se ejecuta aquí.

## 8. Formulación recomendada para una etapa futura

El problema debe plantearse primero como **viabilidad**, no como búsqueda de un error menor. Con tasas históricas admisibles `p_h(t)`, se define conceptualmente la solución hacia adelante `Phi(T,t0;x_h,p_h)` y se pregunta si existe

\[
x_h\in\Delta_h,\quad p_h\in\mathcal P_h,
\quad \Phi(T,t_0;x_h,p_h)\in\mathcal E_{2016},
\]

donde `Delta_h` contiene semillas, balances y predominio susceptible, y `P_h` exige kf=0 y las restricciones históricas justificadas. Si E_2016 exige el Vf archivado y Delta_h exige v_h=0, **el conjunto factible es vacío**, con independencia del optimizador o del integrador elegido.

El orden científico recomendado, pendiente de revisión, es:

1. **Resolver el significado del enlace vacunal.** Determinar si se exige v_h=0 y continuidad completa. Si ambas son obligatorias, reconocer que no existe enlace completo con los archivos actuales y decidir qué estado histórico de 2016, distinto y explícito, se quiere estudiar. No empezar una búsqueda que oculte esa incompatibilidad.
2. **Definir t0 y el significado de la semilla.** Distinguir establecimiento hipotético de infección frente a población ya endémica. Precisar con evidencia qué significa «muy susceptible» y qué estados adicionales pueden existir inicialmente; no elegir una prevalencia puntual por conveniencia.
3. **Construir un conjunto de enlace con incertidumbre.** Separar stocks estimados y condicionados, evaluar su plausibilidad y evitar exigir igualdad exacta con un óptimo descriptivo. Si se comparan M1-B y M3 como referencias, mantener sus identidades y archivos separados.
4. **Especificar una hipótesis histórica acotada de tasas y demografía.** No prolongar automáticamente betas o progresiones de 2016–2023 ni crear numerosos bloques libres sin información que los sustente. Establecer antes de cualquier implementación qué fuentes y supuestos son aceptables.
5. **Sólo tras autorización, comprobar la existencia de historias hacia adelante.** Usar el mismo sistema epidemiológico, una sola trayectoria en cada historia, tasas no negativas y controles de balances, positividad y precisión. La elección numérica de LSODA no resuelve por sí misma incompatibilidades científicas o del estado final.
6. **Comunicar familias compatibles y límites.** Si varias combinaciones de t0, semillas y tasas enlazan, documentar esa ambigüedad. Si ninguna enlaza bajo una hipótesis acotada, atribuir el resultado a ese conjunto de supuestos; no declarar imposible toda historia de HPV16.

Este diseño no define ni ejecuta una función objetivo nueva, un ajuste a datos anteriores a 2016 o una reconstrucción de casos históricos. La escasez de observaciones históricas permite compensaciones entre tamaño de semilla, duración del horizonte, transmisión y progresión; una imagen final de 2016 no las elimina. Cuanto más flexible sea la historia de tasas, menor será la capacidad de los datos para distinguir historias. No se necesitan MCMC ni una sensibilidad amplia para reconocer primero esta limitación y la incompatibilidad exacta de Vf.

## 9. Decisiones para revisión científica

1. **¿kf=0 significa sólo ausencia de nuevas vacunaciones durante el horizonte, o también población nunca vacunada y Vf(t0)=0?** Si se permite un stock heredado, hace falta su interpretación y compatibilidad con el predominio susceptible.
2. **¿Se exige continuidad de los ocho estados en el inicio de 2016?** Si se exige además ausencia de vacunadas previas, un enlace con Vf=2.7776 % queda excluido. Un evento de frontera requeriría autorización científica explícita y no constituiría una historia continua de los ocho estados.
3. **¿Qué componentes y márgenes de 2016 se consideran defendibles como blancos?** If, L y H son estimaciones condicionadas; Vf, Cf e Im son condicionantes externos. No deben recibir automáticamente el mismo estatus que una observación exacta.
4. **¿Qué representa t0 y cómo se documentará «muy susceptible»?** Esto determina si son defendibles L=H=Cf=0 y qué semillas y horizontes se pueden considerar sin inventar una prevalencia histórica exacta.

Hasta resolver estas decisiones, la recomendación es conservar intactos M1-B y M3 y no implementar la reconstrucción. El resultado establecido aquí es una condición matemática de viabilidad, no una historia estimada ni una nueva selección de parámetros.

## Fuentes internas y trazabilidad

- [Ecuaciones originales de Tr4](../src/hpv/models/tr4/equations.py): fuerzas de infección, entradas y salidas de los ocho estados.
- [Demografía diferenciada](../src/hpv/models/demography.py): conservación de población bajo el modo autorizado.
- [Proveedor de parámetros del calibrador base](../src/hpv/models/tr4/joint_temporal_calibration.py): dominio temporal y recorte de entradas.
- [CI archivadas de M1-B](../results/tr4_temporal_weighted_calibration/run_20261109_76b69df2/B_temporal/initial_conditions.csv) y [CI archivadas de M3](../results/tr4_time_varying_progression/run_20261109_5a73c9e1/M3/initial_conditions.csv): valores y condición estimada/externa/balance.
- [Auditoría de plausibilidad 2016–2023](tr4_epidemiological_plausibility.md): reservas respecto de los blancos y parámetros. Su restricción temporal pertenecía a aquella auditoría; este documento responde a la autorización nueva de analizar conceptualmente el periodo anterior.

**Producto de esta tarea:** únicamente este documento. Sin figuras nuevas, nuevas trayectorias, cálculos de ajuste ni cambios en resultados históricos.
