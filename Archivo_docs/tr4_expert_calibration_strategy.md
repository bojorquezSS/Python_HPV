# Tr4 — Etapa 1: diagnóstico experto y estrategia de calibración epidemiológica

Fecha: 9 de noviembre de 2026. Estado: diagnóstico actualizado con la aclaración científica sobre estimación de condiciones iniciales; etapa de calibración pendiente de autorización.

Este informe examina el código vigente, los datos centralizados y los resultados archivados. En esta etapa no se ejecutaron mínimos cuadrados, máxima verosimilitud, MCMC, nuevas calibraciones, integraciones de Tr4 ni análisis nuevos de sensibilidad. Los cálculos adicionales fueron aritmética descriptiva sobre entradas y resultados existentes. No se modificaron ecuaciones, parámetros, datos, resultados previos, MATLAB, Tr6 ni Tr8.

**Aclaración científica incorporada.** Las condiciones iniciales actuales son referencias bibliográficas preliminares, no valores definitivos ni observaciones exactas. Las seis CI independientes `Vf0,If0,L0,H0,Cf0,Im0` forman parte del conjunto candidato a estimación. `Sf0` y `Sm0` se obtienen por balance. Mantener temporalmente una CI en un valor de referencia durante un ajuste condicional es una decisión de ese experimento; no la convierte en una constante científica obligatoria ni demuestra que SICAM la identifique.

**Recomendación principal.** Diseñar una estimación por bloques de condiciones iniciales, transmisión y progresiones, seguida de reestimación conjunta de los parámetros cuya separación pueda sostenerse. Propongo comenzar con `If0,L0,H0` en contextos explícitos de tasas, alternar con un bloque reducido de transmisión/progresión y examinar después un núcleo conjunto de siete candidatos. `Vf0,Cf0,Im0` siguen abiertos a estimación mediante ampliaciones específicas y, cuando haga falta, información externa incierta. La comparación utilizará incidencias integradas anuales y las 31 observaciones femeninas disponibles. Los mínimos cuadrados escalados son una opción para la exploración inicial; una verosimilitud de conteos con sobredispersión justificada permitiría abordar inferencia estadística. No recomiendo liberar los once parámetros de entrada ni comenzar con MCMC.

La evidencia actual demuestra problemas de interpretación, compensación e identificabilidad práctica en configuraciones concretas. **No demuestra que sea imposible ajustar SICAM con una parametrización epidemiológicamente plausible de la configuración solicitada.** Esa viabilidad deberá evaluarse después de resolver las decisiones científicas indicadas al final.

## 1. Diagnóstico del modelo y los datos SICAM

### 1.1 Contrato de referencia y correspondencia con la implementación

| Componente | Referencia para la siguiente etapa | Resultado de la revisión |
|---|---|---|
| Estructura | Ocho compartimentos: `Sf,Vf,If,L,H,Cf,Sm,Im` | Implementada en [equations.py](../src/hpv/models/tr4/equations.py) |
| Vacunación | `quinquenio_15_19` | Predeterminada en `adapt_parameters`; la ponderación se aplica una vez |
| Comparación histórica | `poblacion_total` | Sigue disponible; las series históricas construidas directamente conservan esta convención |
| Demografía | `constant_population_differentiated` | Disponible, pero debe seleccionarse explícitamente: el simulador ordinario conserva `original` como valor predeterminado |
| Integración | LSODA con cortes anuales de vacunación | Implementada; la malla de salida no es el paso adaptativo interno de LSODA |
| Datos y parámetros | Fuentes Python existentes | SICAM y referencias en `hpv.parameters`/`hpv.data`; calendario vacunal en `hpv.utils.vaccination` |
| Ventana de ajuste | Inicio de 2016 a inicio de 2024 | Ocho años completos, `t∈[0,8]`; terminar en `t=7` excluiría casi todo 2023 |

Fuentes: [parameters.py](../src/hpv/models/tr4/parameters.py), [demography.py compartido](../src/hpv/models/demography.py), [simulation.py](../src/hpv/models/tr4/simulation.py), [vaccination.py](../src/hpv/utils/vaccination.py) y [selector vacunal](tr4_vaccination_population_selector.md).

No hay un único conjunto de «parámetros actuales calibrados». La ruta ordinaria usa `beta_mode="tr4_calculated"`: transforma incidencias anuales usando las CI fijas de 2016. La comparación vacunal archivada usa dos betas constantes `anchor2016`. Las calibraciones previas tienen sus propios parámetros y proveedores temporales. Debe identificarse cuál de estas configuraciones se está mostrando antes de interpretar cualquier curva.

Las betas `tr4_calculated` se calculan como:

\[
\beta_f(y)=\frac{\mathrm{inc}_f(y)}{[S_{f0}+(1-e_V)V_{f0}]I_{m0}/N_{m0}},\qquad
\beta_m(y)=\frac{\mathrm{inc}_m(y)}{S_{m0}(I_{f0}+L_0+H_0)/N_{f0}}.
\]

Son transformaciones de datos con un denominador inicial congelado, no estimaciones independientes de transmisión ni garantía de reproducir incidencias sobre estados que evolucionan. Utilizarlas como entradas y después presentar los mismos datos como validación externa introduce reutilización de información.

### 1.2 Ecuaciones e interpretación epidemiológica

Los estados son cantidades normalizadas por sexo. Defino `Nf=Sf+Vf+If+L+H+Cf`, `Nm=Sm+Im`, `df=J_df`, `dm=J_dm`, `d=J_d`, y:

\[
\lambda_f=\beta_f I_m/N_m,\qquad
\lambda_m=\beta_m(I_f+L+H)/N_f.
\]

Las ocho ecuaciones vigentes, reproducidas aquí sin modificarlas, son:

\[
\begin{aligned}
\dot S_f &= A_f+\gamma_f I_f-(\lambda_f+k_f+d_f)S_f,\\
\dot V_f &= k_fS_f-[\lambda_f(1-e_V)+d_f]V_f,\\
\dot I_f &= \lambda_f[S_f+(1-e_V)V_f]+r_I L-(P_L+\gamma_f+d_f)I_f,\\
\dot L &= P_LI_f+r_LH-(r_I+P_H+d_f)L,\\
\dot H &= P_HL-(r_L+P_{rC}+d_f)H,\\
\dot C_f &= P_{rC}H-dC_f,\\
\dot S_m &= A_m+\gamma_m I_m-(\lambda_m+d_m)S_m,\\
\dot I_m &= \lambda_mS_m-(\gamma_m+d_m)I_m.
\end{aligned}
\]

En `constant_population_differentiated`, los ingresos efectivos son:

\[
A_f=d_f(N_f-C_f)+dC_f,\qquad A_m=d_mN_m.
\]

Por tanto, `dNf/dt=dNm/dt=0`; ambos totales permanecen en uno con cualquier CI candidata admisible normalizada, no solo con la referencia bibliográfica. Se mantiene la mortalidad diferenciada de CC. Los `A_f/A_m` centrales no constituyen ingresos independientes ajustables en este modo: el evaluador demográfico los reemplaza por esos balances dependientes del estado.

La estructura es un modelo agregado de infección, lesiones y cáncer con mezcla heterosexual homogénea. Sus consecuencias científicas son:

- `If`, `L` y `H` son estados excluyentes, pero los tres contribuyen con igual peso a la fuerza de infección masculina. Ese peso relativo es un supuesto; SICAM femenino no lo determina por separado.
- La recuperación lleva a susceptibilidad, sin inmunidad natural explícita. Las regresiones son `L→If` y `H→L`; no representan necesariamente aclaramiento completo ni tratamiento.
- La vacuna reduce adquisición mediante el factor `1−eV`; no tiene un efecto directo sobre progresión o regresión. No hay pérdida explícita de protección mientras una mujer permanece en `Vf`. Una infección posvacunal entra en `If` y su recuperación termina en `Sf`: la historia vacunal no se conserva después de esa infección.
- `Cf` solo tiene salida por mortalidad. No existe un estado de curación de CC. Tampoco hay tamizaje, diagnóstico, tratamiento ni remoción de lesiones explícitos. Ajustar datos de un programa de atención puede producir tasas efectivas que mezclen biología y atención sanitaria.
- `Cf` puede incluir mujeres mayores de 49 años, continúa dentro de `Nf`, y los demás estados corresponden a la población modelada de 15–49 años. Conservar población constante no resuelve esa mezcla etaria.
- La dinámica es de tipo Markov: los egresos no dependen de duración de infección o lesión. No separa infección transitoria/persistente ni CIN2/CIN3. Esta agregación limita la traducción directa de estudios clínicos a tasas de Tr4.

Son consecuencias de la formulación existente, no cambios propuestos ya autorizados. Una reformulación de inmunidad, edad, tratamiento o estados necesitaría una decisión posterior.

### 1.3 Datos efectivamente disponibles

La investigadora confirmó durante este diagnóstico el siguiente **supuesto científico de trabajo**: los conteos se interpretan como casos nuevos anuales de infección HPV16, LSIL y HSIL asociadas a HPV16; Tr4 considera ese genotipo. Se utilizan como incidencias, no como stocks. La definición operativa original —primera detección, prueba positiva o diagnóstico de una persona— y la tipificación específica como HPV16 siguen pendientes de verificación documental. R344/R341 identifican las fuentes SICAM de 2016 y R442 las de 2017–2023; esos códigos locales no equivalen a referencias bibliográficas completas verificadas.

Mantengo los conteos intactos. No aplico otra fracción atribuible a HPV16 a estas observaciones: hacerlo cambiaría el supuesto suministrado y podría descontar dos veces el genotipo. Para CC se conservan las siete observaciones existentes dentro de la interpretación HPV16 de Tr4; conviene confirmar explícitamente su atribución genotípica y su definición de cáncer invasor.

| Año | Pob_F SICAM | HPV femenino | LSIL | HSIL | CC observado |
|---|---:|---:|---:|---:|---:|
| 2016 | 22604760 | 27319 | 10798 | 4317 | No disponible |
| 2017 | 22906326 | 22360 | 35321 | 4052 | 2544 |
| 2018 | 23203138 | 18316 | 32592 | 3865 | 3043 |
| 2019 | 23485575 | 22393 | 34019 | 4609 | 3203 |
| 2020 | 23738279 | 6686 | 15929 | 2231 | 2246 |
| 2021 | 23957350 | 10349 | 26044 | 3745 | 2950 |
| 2022 | 24168619 | 14118 | 32140 | 5015 | 3979 |
| 2023 | 24380849 | 15900 | 33705 | 5325 | 4133 |

Fuentes primarias dentro del proyecto: [transmission.py](../src/hpv/parameters/transmission.py), [progression.py](../src/hpv/parameters/progression.py), [inputs.py](../src/hpv/data/inputs.py). Se verificó la tabla por lectura de las constantes Python, sin ejecutar los constructores de calibración.

Hay **31 celdas femeninas registradas**: 8+8+8+7. No son automáticamente 31 observaciones estadísticamente independientes: faltan la deduplicación entre diagnósticos, la relación entre indicadores y el diseño de registro.

Dos productos derivados deben mantenerse fuera del conjunto principal:

- HPV masculino: `casos_HPV_m=1.35·casos_HPV_f`, con `1.35=mean(1.2,1.5)`. No son ocho mediciones masculinas independientes. No deben aumentar el tamaño muestral ni forzar una segunda reproducción de la misma información femenina.
- CC 2016: el constructor reconstruye 1374 casos con una tasa externa de 6.08/100000 y redondeo. Este número existe como referencia derivada, **no como dato SICAM observado**. Se excluye del ajuste, de las métricas principales y de cualquier interpolación destinada a llenar la celda ausente. Su uso eventual como información externa requeriría documentar población, incertidumbre y autorización.

### 1.4 Operador de observación correcto y límites de su equivalencia

Para un año `y`, con `a=y−2016`, los eventos femeninos del modelo son:

\[
\begin{aligned}
q_f(t)&=\beta_f(t)\frac{I_m(t)}{N_m(t)}[S_f(t)+(1-e_V)V_f(t)],\\
q_L(t)&=P_L(t)I_f(t),\quad q_H(t)=P_H(t)L(t),\quad q_C(t)=P_{rC}(t)H(t).
\end{aligned}
\]

El contrato operativo existente para casos equivalentes es:

\[
\mu_{y,j}=\mathrm{Pob\_F}(y)\int_a^{a+1}q_j(t)\,dt,
\qquad j\in\{f,L,H,C\}.
\]

Las tasas por 100000 se obtienen multiplicando la integral por 100000. Con `Nf=1`, no corresponde introducir otra división por la población absoluta. Los acumuladores auxiliares integran eventos sobre las mismas ocho ecuaciones; no agregan compartimentos epidemiológicos.

`If(y)`, `L(y)`, `H(y)`, `Cf(y)` son stocks. Sus diferencias anuales o sus derivadas netas tampoco son incidencias. `rI·L` es regreso a infección dentro de la historia de enfermedad, no una adquisición nueva incluida en `q_f`. `rL·H` no se suma a `q_L` si el evento definido es progresión desde infección. La reinfección o los ciclos de regresión/progresión pueden originar varios eventos por mujer: hace falta comprobar si SICAM cuenta ese mismo objeto.

Los [diagnósticos de Etapa 2](../src/hpv/models/tr4/stage2_diagnostics.py) ya incluyen el término de infección residual de vacunadas y acumuladores anuales. El backend retrospectivo reducido omite vacunación por diseño y no debe reutilizarse como operador completo. [simulation.py](../src/hpv/models/tr4/simulation.py) entrega estados; para comparar con SICAM se necesitan también los flujos integrados.

Multiplicar por `Pob_F` es una hipótesis de transporte entre la población normalizada y el ámbito SICAM. No demuestra cobertura completa ni equivalencia con CONAPO. Por ejemplo, en 2016 `Pob_F=22604760`, frente a `Nf_datos=33866746` de CONAPO; en 2023 son 24380849 y 35530472. Debe verificarse edad, instituciones cubiertas, geografía y condición de tamizaje. No se puede inferir una probabilidad de detección tomando simplemente el cociente de esos denominadores.

Si la documentación confirma que los registros son detecciones de enfermedad ya presente, podría requerirse un operador dependiente de stocks, tamizaje y retrasos, no solo de las transiciones incidentes anteriores. Si son notificaciones incompletas de eventos incidentes, una alternativa es `μ=Pob_F·ρ·∫q`. Estas son hipótesis distintas y necesitarían autorización; no se adoptaron ni se estimó `ρ` en esta etapa.

### 1.5 Señales temporales que el ajuste debe explicar

Entre 2019 y 2020 los conteos descienden 70.14% en HPV femenino, 53.18% en LSIL, 51.59% en HSIL y 29.88% en CC. Después se recuperan. LSIL presenta además un salto de 10798 en 2016 a 35321 en 2017. Son rasgos relevantes para revisar comparabilidad de las fuentes y cambios de detección; no autorizan eliminar 2016 o 2020.

Existe evidencia primaria de interrupciones de tamizaje, colposcopía y atención de CC en México durante la pandemia. Ese estudio utiliza registros administrativos y documenta caídas de servicios; respalda considerar cambios de observación como una explicación posible. No identifica la causa de cada celda de nuestra tabla ni valida su tipificación HPV16. [Cruz-Valdez et al., 2023](https://www.frontiersin.org/journals/oncology/articles/10.3389/fonc.2023.1008560/full).

La disminución simultánea de diagnósticos no debe atribuirse automáticamente a transmisión o progresión. En particular, una menor vacunación no explica por sí sola una caída inmediata de los cuatro indicadores mediante este modelo. Tampoco sería defendible imponer cambios biológicos anuales de gran magnitud únicamente para reproducir un cambio administrativo. La contribución relativa de transmisión, vacunación y detección permanece incierta.

## 2. Principales problemas de las calibraciones anteriores

### 2.1 Resumen de resultados y de su alcance

Los objetivos de Etapa 2B.2 y de progresiones constantes usan `J=Σ[(μ−y)/y]²` sobre las mismas 31 celdas femeninas. La comparación entre esos resultados es histórica y condicionada a `poblacion_total`, no una comparación de nuevas calibraciones con `quinquenio_15_19`.

| Ejercicio archivado | Hallazgo cuantitativo | Interpretación |
|---|---|---|
| Reconstrucción retrospectiva | Betas ≈0.715 y 1.022; utilizó objetivos de 2016, HPV masculino derivado, CC reconstruido, supuestos iniciales sintéticos y ausencia de vacunación | Ejercicio distinto; su `J` no es comparable con el de 31 celdas ni sus estados son CI observadas para la configuración actual |
| Referencia histórica de Etapa 2 | `J≈1369.04` en la comparación femenina de 31 celdas | Fuerte subestimación de HPV y sobreestimación de lesiones/CC |
| Ajuste exclusivo de `a_L` | `a_L≈0.04645`; error LSIL `546.73→5.158`; objetivo femenino conjunto ≈91.64 | Gran mejora respecto a una referencia muy mala; no resuelve las series restantes ni acredita un buen ajuste LSIL |
| Ajuste conjunto de seis parámetros, 2B.2 | `J≈4.08867`, convergencia declarada; `If0≈1.18e−18`, `beta_m≈57.75`, `beta_f≈0.07843`, `a_L≈1.041` | La mejora utiliza una frontera de infección inicial y compensación de transmisión; no valida biológicamente la solución |
| Restricciones de 2B.2 | Con `If0=0.024`, `J≈8.566` y `beta_m≈1000`, techo numérico activo. Con `If0≥0.001` y `beta_m≤6.0144`, `J≈10.502` | Imponer una restricción desplaza la compensación; esos techos y multiplicadores no son límites clínicos |
| Once parámetros y progresiones constantes | Menor `J≈3.31112`, seleccionada no convergida; mejor candidata declarada convergida `J≈3.47149` | Reducir aproximadamente 19% el objetivo no basta para aceptar una parametrización extrema ni afirmar un óptimo |

Fuentes: [retrospectiva](tr4_retrospective_least_squares.md), [PL solamente](tr4_stage2_pl_calibration.md), [ajuste conjunto](tr4_stage2_joint_least_squares.md), [restricciones](tr4_stage2_constrained_calibration.md), [progresiones constantes](tr4_constant_progression_calibration.md) y sus tablas/JSON enlazados en esos informes.

En 2B.2 los errores medios absolutos relativos fueron aproximadamente 33.1% en HPV, 42.5% en LSIL, 21.9% en HSIL y 12.5% en CC. El error reducido no equivale a reproducir uniformemente SICAM.

El coeficiente `beta_m≈57.75` es una señal de compensación respecto al anclaje utilizado, pero no es por sí solo una probabilidad ni una fuerza de infección de 57.75 por año. En esa solución, la fuerza masculina inicial sería aproximadamente `57.75·(L0+H0)≈0.0520 año⁻¹`. Su plausibilidad requiere contrastar contactos, prevalencias y fuerzas de infección durante la trayectoria. El diagnóstico no lo rechaza exclusivamente por su magnitud; la combinación de infección inicial prácticamente nula y dependencias entre parámetros es el problema inferencial.

La candidata de once parámetros tiene `Vf0≈0.99560`, `Sf0≈4.8e−14`, `If0≈1.10e−35`, `H0≈3.90e−10`, `PL≈1.8773`, `PH≈0.06831` y `PrC≈1.1623`. Su cobertura inicial cercana al 100% de la población femenina modelada requiere una evidencia independiente extraordinaria y es incompatible con la construcción central basada en una cohorte. No debe convertirse en referencia científica por haber reducido `J`.

La mejora tampoco es uniforme: respecto a 2B.2, RMSE en casos pasa de 8084 a 7655 en HPV y de 15330 a 10524 en LSIL, pero de 921 a 1014 en HSIL y de 433 a 654 en CC. La concordancia de sentidos de cambio anual pasa de 21/27 a 19/27. Los conjuntos dentro del 1% o 5% de `J` son familias descriptivas de candidatas, **no intervalos de confianza ni muestras posteriores**. [Métricas archivadas](../results/tr4_constant_progression_calibration/run_20261105/indicator_metrics.csv), [resumen interpretativo](../results/tr4_constant_progression_calibration/run_20261105/interpretation_summary.json).

### 2.2 Las progresiones centrales no están estimadas como riesgos de transición

La parametrización central utiliza:

`PL(y)=casos_LSIL(y)/casos_HPV_f(y)`;
`PH(y)=casos_HSIL(y)/casos_LSIL(y)`;
`PrC(y)=casos_CC_completo(y)/casos_HSIL(y)`.

Estos son cocientes entre flujos observados en el mismo año. Su denominador no es tiempo-persona en el compartimento de origen ni una cohorte seguida hasta progresión. Por ello, no estiman directamente tasas anuales de una EDO. Que las EDO reciban esos valores en año⁻¹ no proporciona la justificación epidemiológica que falta. Incluso bajo equilibrio, convertir cocientes de incidencias en tasas requeriría duraciones y balances adicionales.

En 2016–2023, los valores aplicados varían aproximadamente entre 0.395–2.517 para PL, 0.115–0.400 para PH y 0.318–1.007 para PrC. El valor 2016 de PrC hereda CC reconstruido. Sus variaciones mezclan tendencias de registro, cohortes y biología; además reutilizan los objetivos que después se intenta ajustar. No recomiendo conservar estas progresiones por tradición ni usarlas como priors independientes de SICAM.

Un multiplicador de PL conserva esa forma temporal posiblemente contaminada. Estimar tasas constantes es una alternativa defendible para separar biología de registro, pero requiere autorización y apoyo externo; la calibración histórica de once parámetros muestra que hacerlas constantes, por sí solo, no resuelve el problema.

### 2.3 Una incompatibilidad condicional demostrable en LSIL 2016

El diagnóstico archivado proporciona un resultado más informativo que otro intento de optimización. Si se mantienen las progresiones históricas de 2016, `gamma_f`, `df` y entradas no negativas a `If`, entonces:

\[
I_f(t)\ge I_{f0}\exp\!\left[-\int_0^t(P_L(s)+\gamma_f+d_f(s))ds\right].
\]

Por tanto:

\[
\int_0^1P_L(t)I_f(t)dt\ge 0.43414384\,I_{f0}.
\]

Para los 10798 casos registrados, `10798/22604760≈0.00047769`; reproducir exactamente esa incidencia mediante el operador identidad exige **`If0≤0.00110030`**, condición necesaria, no suficiente. Con `If0=0.024`, solo esa contribución mínima equivale a unos 235529 casos, antes de agregar infecciones nuevas y regresiones. La referencia simulada histórica produjo unos 260220.

El coeficiente procede de la [descomposición archivada de LSIL](../results/tr4_stage2_discrepancy/diagnostic_20261105/lsil_2016_decomposition.json); no se recalculó la integral en esta etapa. Su argumento no depende de la tasa vacunal: cambiar únicamente a `quinquenio_15_19` no elimina esta incompatibilidad mientras se conserven esas tasas y el mismo operador de observación. No se extiende automáticamente a progresiones nuevas o a un operador de detección diferente.

Esta es una razón científica concreta para examinar conjuntamente PL, `If0` y la correspondencia del evento. El optimizador que empuja `If0` hacia cero está explotando esa tensión; el resultado no prueba que la prevalencia real fuera casi nula. **La cota `If0≤0.00110030` no se adopta como restricción general de la nueva estimación.** Describe la incompatibilidad de una parametrización histórica concreta con LSIL 2016. Al permitir otras progresiones, debe reexaminarse esa relación; tampoco se exige conservar `If0=0.024`.

### 2.4 Efecto del nuevo selector vacunal y comparabilidad numérica

La comparación determinista ya archivada para `quinquenio_15_19`, demografía diferenciada, CI centrales y betas constantes `anchor2016` produce:

| Año e indicador | Predicción quinquenio archivada | Observación |
|---|---:|---:|
| 2016 HPV femenino | 12032.9 | 27319 |
| 2016 LSIL | 262556.5 | 10798 |
| 2016 HSIL | 52466.7 | 4317 |
| 2017 CC | 29448.1 | 2544 |
| 2023 HPV femenino | 36.4 | 15900 |
| 2023 LSIL | 27564.2 | 33705 |
| 2023 HSIL | 21434.3 | 5325 |

Fuente: [incidencias de la comparación vacunal](../results/tr4_vaccination_population_selector/validation_20261109/annual_incidence_comparison.csv). Son resultados existentes con parámetros fijos, no un ajuste nuevo ni las predicciones de la ruta ordinaria de betas anuales. El selector reduce la presión vacunal respecto a la opción total, pero esa modificación aislada no repara el desequilibrio entre infección y lesiones.

Hay otra diferencia contractual: varias calibraciones cierran todas las tasas no vacunales en su valor de 2023 durante el último año. El proveedor ordinario de 25 nodos interpola hacia las proyecciones de 2024 durante 2023. Una comparación justa debe fijar el mismo cierre, las mismas CI, parámetros, tolerancias y operador anual. Recomiendo un contrato histórico cerrado en 2023 para la futura calibración, pero **no lo implementé ni lo adopté como cambio ya autorizado**.

Los archivos de posprocesamiento de progresiones constantes también registran candidatas que fallaron umbrales de cuadratura/balance a tolerancias de referencia y pasaron con tolerancias más estrictas. Se conservaron finales sin algunas trazas internas de refinamiento. Son límites de trazabilidad y precisión que deben respetarse; no justifican inventar iteraciones faltantes ni atribuir toda la discrepancia a LSODA. [Recuperación documentada](../results/tr4_constant_progression_calibration/run_20261105/postprocessing_recovery.json), [diagnóstico de integración](../results/tr4_constant_progression_calibration/run_20261105/postprocessing_integration_diagnosis.json).

### 2.5 Qué dicen realmente los diagnósticos de identificabilidad existentes

El diagnóstico de CI a betas y tasas fijas encontró información condicional útil para `If0,L0,H0`, y señal mucho más débil o confundida para `Vf0,Cf0,Im0`. Esa conclusión **no se transporta automáticamente** al liberar progresiones y betas ni al cambiar de población vacunada. [Diagnóstico de CI](tr4_stage2_initial_conditions_identifiability.md).

En 2B.2, las columnas de las dos betas tienen coseno cercano a 0.986 en el Jacobiano escalado, y `If0` está en la frontera. En la variante de once parámetros, el diagnóstico físico tiene rango numérico 10; una parametrización tangente admisible recupera rango 11, con condición aproximada de 159525. La discrepancia entre coordenadas muestra el efecto del simplex cerca de `Sf0=0`. Ninguno de esos rangos acredita precisión estadística, identificabilidad estructural ni unicidad global. [Diagnóstico conjunto](../results/tr4_stage2_joint_least_squares/calibration_20261105/identifiability.json), [diagnóstico tangente](../results/tr4_constant_progression_calibration/run_20261105/tangent_identifiability.json).

Las familias de bajo error exhiben además parámetros distintos: entre las siete candidatas dentro del 1% del menor objetivo, `beta_f` varía aproximadamente 0.394–1.550, `beta_m` 1.693–6.738, `Im0` 0.00980–0.03831 y `Cf0` 0.00182–0.00597. Que algunas progresiones varíen poco en esa familia no constituye una prueba global de estimabilidad: las semillas son finitas, varias candidatas no convergieron y la estructura/error están condicionados. [Rangos archivados](../results/tr4_constant_progression_calibration/run_20261105/parameter_family_ranges.csv).

## 3. Parámetros candidatos para estimación y necesidad de información externa

### 3.1 Condiciones iniciales y tasas de referencia

Las CI centrales se conservan como referencias preliminares para inicialización y contraste de plausibilidad; todas las CI independientes son candidatas a estimación. Sus valores actuales son:

| Estado | Valor | Procedencia e interpretación |
|---|---:|---|
| Sf0 | 0.9409056043 | Residuo del balance femenino |
| Vf0 | 0.0277755957 | Cohorte aproximada de 15 años de 2016 × cobertura completa de 2012 de 0.83 |
| If0 | 0.024 | Referencia de prevalencia HPV16, con IC declarado 0.021–0.028; verificar exclusión de lesiones |
| L0 | 0.0062832 | `0.119×0.05280`: fracción HPV16 entre LSIL × prevalencia general de LSIL |
| H0 | 0.0007176 | `0.312×0.00230`: fracción HPV16 entre HSIL × prevalencia general de HSIL |
| Cf0 | 0.000318 | `0.53×60/100000`: atribución HPV16 × referencia de prevalencia de CC |
| Sm0 | 0.95 | Residuo del balance masculino |
| Im0 | 0.05 | Referencia mundial de prevalencia HPV16, IC declarado 0.04–0.07; transporte a México pendiente |

Fuentes: [CI centrales](../src/hpv/parameters/initial_conditions.py), [adaptación Tr4](../src/hpv/models/tr4/initial_conditions.py), [inventario previo de referencias](tr4_least_squares_stage2_methodological_audit.md).

Los productos para L/H/C requieren compatibilidad de población, fecha y método entre sus factores. Sus incertidumbres no se obtienen multiplicando mecánicamente extremos de intervalos y llamándolos IC conjuntos. `If0+L0+H0=0.0310008` es una referencia compuesta, no una medición conjunta de prevalencia. Si la prevalencia fuente de infección incluye mujeres con lesiones, asignarla íntegra a `If0` y añadir L/H duplica personas.

La información bibliográfica puede cumplir tres funciones diferentes: proporcionar semillas numéricas, orientar un contraste de plausibilidad o contribuir como información externa incierta. Una semilla no introduce una restricción estadística. Para agregar una contribución de verosimilitud, penalización o prior se necesitan una definición compatible del observable y una incertidumbre defendible; no se sustituye esa incertidumbre por cero. Si el estudio mide infección incluyendo lesiones, su observable podría ser `If0+L0+H0`, en lugar de `If0` aislado. Tampoco deben tratarse los factores de un producto y el producto resultante como mediciones independientes adicionales.

La vacunación inicial representa una cohorte aproximada, no la reconstrucción de todas las mujeres vacunadas presentes en 2016. También debe revisarse la entrada de nuevas cohortes previamente vacunadas: la demografía las introduce en `Sf`, mientras el modelo agregado aplica vacunación sobre susceptibles presentes. No puede suponerse que esto reproduzca automáticamente su historia de protección.

Las referencias constantes actuales son `gamma_f=0.72`, `gamma_m=1.36`, `r_I=0.32`, `r_L=0.22` año⁻¹ y `eV=0.93`. No son valores intocables. Su revisión bibliográfica debe distinguir aclaramiento viral, regresión histológica y efecto del tratamiento. Tr4 no utiliza las tasas de waning ni ajustes de anticuerpos de otros modelos.

### 3.2 Qué información contienen las incidencias

Los datos observan principalmente productos integrados: `PL·∫If`, `PH·∫L`, `PrC·∫H` y `∫beta_f·Im·[Sf+(1−eV)Vf]`, con tasas constantes en esa escritura simplificada. Las dinámicas enlazan los productos, pero liberar simultáneamente sus factores aumenta las compensaciones.

En particular, `beta_f` se confunde con la trayectoria masculina no observada. Como aproximación ilustrativa, con `Nm=1`, `U=If+L+H` y equilibrio masculino rápido:

\[
I_m\approx\frac{\beta_m U}{\gamma_m+d_m+\beta_m U}.
\]

Si `beta_m·U` es pequeño, los datos femeninos dependen aproximadamente de `beta_f·beta_m/(gamma_m+dm)`. Es una explicación de confusión práctica en ese régimen, no una demostración de una simetría estructural exacta para todo Tr4. Estimar dos betas independientes exige información adicional o una evidencia de separación que todavía no tenemos.

### 3.3 Conjunto candidato y estimabilidad de las CI

El vector candidato completo, si se autoriza trabajar con progresiones constantes, es:

`theta=(Vf0,If0,L0,H0,Cf0,Im0,beta_f,beta_m,PL,PH,PrC)`.

Declarar estos once candidatos no equivale a ajustarlos todos simultáneamente ni a afirmar que SICAM identifica once valores únicos. Hay seis CI independientes y cinco tasas en este vector. Las recuperaciones, regresiones, eficacia, calendario vacunal y demografía permanecen como entradas documentadas y revisables durante este diseño inicial, para no ampliar también sus compensaciones con las CI.

| CI candidata | Información de SICAM y evidencia disponible | Compensación principal | Tratamiento recomendado |
|---|---|---|---|
| If0 | Respuesta fuerte en LSIL temprano en los diagnósticos condicionados archivados | PL, aclaramiento, regresión desde L y nuevas infecciones | Incluir desde el primer bloque de CI y reexaminar conjuntamente con PL; el valor 0.024 es una referencia, no una obligación |
| L0 | Información de HSIL temprano y efectos posteriores en CC | PH, regresión, aporte desde If y H | Incluir desde el primer bloque y revisar su separación respecto de PH e If0 |
| H0 | Información principalmente en CC temprano; falta CC 2016 observado | PrC, aporte desde L y regresión | Incluir como candidata inicial, con atención a su incertidumbre y al contraste clínico de PrC |
| Im0 | Señal indirecta en HPV femenino y su dinámica inicial, dependiente del régimen de transmisión | beta_f, beta_m y gamma_m | Candidata en una ampliación del bloque de transmisión; la información masculina externa probablemente será valiosa |
| Vf0 | Modifica susceptibilidad efectiva y respuesta al calendario vacunal; señal débil/confundida en referencias archivadas | Transmisión, Im0, eficacia, otros stocks y balance | Candidata en una ampliación específica; contrastar información incierta de cohortes vacunadas sin fijarla por defecto |
| Cf0 | CC incidente mide entrada desde H; Cf0 influye indirectamente en susceptibles y reemplazo demográfico | Vf0, transmisión, balance femenino y mortalidad | Candidata con la señal más débil en los escenarios archivados; probablemente necesita prevalencia/supervivencia externa para obtener precisión útil |

La clasificación es de **potencial informativo condicionado**, no una demostración de identificabilidad estructural ni una exclusión definitiva de las CI de señal débil. La evidencia cuantitativa archivada corresponde principalmente a `poblacion_total`; debe distinguirse de la evaluación conjunta futura con `quinquenio_15_19`. Una CI puede ser candidata legítima y, aun así, no resultar estimable con precisión usando solo SICAM.

En el balance normalizado, la susceptibilidad femenina efectiva inicial satisface:

`Sf0+(1−eV)·Vf0 = 1−If0−L0−H0−Cf0−eV·Vf0`.

Esta identidad explica por qué variar una CI también modifica adquisición de infección y puede compensarse con transmisión. No demuestra una equivalencia exacta entre trayectorias futuras ni hace estructuralmente invisibles a Vf0 o Cf0.

| Tasas candidatas | Información y limitación | Papel en la estrategia |
|---|---|---|
| PL, PH, PrC | Productos de tasa por carga del estado de origen; relación con CI y regresiones | Estimación por bloques y posterior evaluación conjunta con If0,L0,H0; no usar cocientes SICAM como riesgos exactos |
| beta_f | Incidencia femenina condicionada al reservorio masculino y a la susceptibilidad efectiva | Primera tasa de transmisión del bloque reducido; reestimar cuando cambien CI |
| beta_m | Información femenina indirecta y posible compensación con beta_f/Im0 | Ampliación específica, sin convertir el anclaje sintético en una medición independiente |

No se propone estimar a la vez todas las CI, ambas betas, progresiones, aclaramiento, regresiones, eficacia y detección. Una relación fija entre betas, una cota clínica nueva o una contribución bibliográfica adicional requerirían justificación explícita. La ausencia de información externa no autoriza fijar una CI permanentemente en el valor original ni aceptar un valor extremo solo porque mejora el objetivo.

### 3.4 Estrategia por bloques con reestimación conjunta

Todos los bloques utilizarán el mismo objetivo global sobre las 31 celdas SICAM, la misma parametrización temporal y las mismas restricciones. No se ajustarán indicadores sucesivos como si no estuvieran acoplados. La información externa, si se incorpora, mantendrá una contribución explícita e invariable durante la comparación de bloques.

| Bloque | Parámetros que se estimarían | Parámetros temporalmente condicionados | Propósito y límite |
|---|---|---|---|
| A — CI de infección y lesiones | `(If0,L0,H0)` | Tasas y `(Vf0,Cf0,Im0)` en contextos admisibles explícitos | Explorar la información temprana sobre CI y su dependencia de las tasas; no declarar definitivos sus valores o intervalos condicionales |
| B — Transmisión y progresión reducidas | `(beta_f,PL,PH,PrC)` | CI del bloque A y condicionantes masculinos del contexto | Revisar las tasas sin confundir sus variaciones con una CI bibliográfica exacta; puede subdividirse en transmisión y progresión si la exploración lo aconseja |
| C — Núcleo conjunto | `(If0,L0,H0,beta_f,PL,PH,PrC)` | `(Vf0,Cf0,Im0,beta_m)` solo en el experimento/contexto declarado | Reestimar conjuntamente CI y tasas para revelar compensaciones ocultas por A/B; siete parámetros no implican siete cantidades identificables |
| D — Ampliaciones dirigidas | Agregar al núcleo `Im0` o `beta_m`, y posteriormente `Vf0` o `Cf0`, en comparaciones separadas | Resto de candidatos no incorporados en cada comparación | Determinar qué CI/tasas adicionales separa SICAM y cuáles dependen de información externa; no expandir automáticamente hasta once parámetros |

En A no se deben congelar como verdad biológica las progresiones anuales calculadas mediante cocientes de los propios objetivos SICAM. Se usarían contextos de tasas explícitos y epidemiológicamente defendibles, con fuentes externas cuando existan; si son solo hipótesis exploratorias, se etiquetarán como tales. Los valores bibliográficos compatibles de CI pueden iniciar las búsquedas, junto con otras semillas admisibles. Ninguna conclusión sobre una CI se basará exclusivamente en una única elección de tasas o de semilla.

La secuencia propuesta es A→B→A→B para preparar candidatos, seguida de C desde varios resultados de esa alternancia. No exige un barrido global de sensibilidad. La alternancia es una herramienta de exploración e inicialización: **no elimina la no identificabilidad**, y que el objetivo apenas cambie entre ciclos no demuestra un mínimo conjunto. El resultado inferencial debe basarse en C —o en un núcleo menor explícitamente declarado si C no se sostiene—, reestimando las CI y tasas seleccionadas en el mismo problema.

Antes de pasar directamente a C pueden estudiarse las parejas `If0–PL`, `L0–PH` y `H0–PrC`, manteniendo explícitos los demás condicionantes. Después debe verificarse su comportamiento al reestimar el resto del núcleo; las parejas no son subsistemas independientes. Para D tampoco se concluye que `Im0` está identificado solo porque lo parezca con ambas betas congeladas. Se debe permitir que los parámetros ya libres se reestimen al agregarlo; si se propone liberar también beta_m, debe examinarse el triplete `Im0–beta_f–beta_m` conjuntamente con los restantes condicionantes declarados.

Una ampliación se justificaría por la pregunta científica, el ajuste y la capacidad de separar el candidato cuando el resto se reestima. Si distintas CI/tasas producen ajustes casi equivalentes, se informarán familias, combinaciones o rangos condicionados. No se publicará una CI puntual como estimación precisa de SICAM cuando su valor dependa principalmente de una fijación temporal, una frontera arbitraria o un prior. En ese caso se identificará la información externa necesaria, sin declarar la CI exacta por conveniencia.

### 3.5 Información externa y restricciones de balance

En mínimos cuadrados, una contribución bibliográfica podría expresarse mediante residuos externos con escalas justificadas; en máxima verosimilitud, mediante un modelo de medición externo; en Bayes, mediante un prior documentado. Son alternativas diferentes: compartir una referencia bibliográfica no vuelve equivalentes sus objetivos. Se informarán por separado el ajuste a SICAM y la contribución externa. Las CI estimadas con ambas fuentes se describirán como inferencias conjuntas, no como cantidades determinadas exclusivamente por SICAM. Las referencias no compatibles se usarán solo para discusión o se descartarán, sin transformarlas en restricciones exactas.

Durante cada evaluación y en todos los bloques se exigirá:

`Vf0,If0,L0,H0,Cf0≥0`; `Vf0+If0+L0+H0+Cf0≤1`;
`Sf0=1−Vf0−If0−L0−H0−Cf0`;
`0≤Im0≤1`; `Sm0=1−Im0`.

No se estimarán Sf0 o Sm0 como coordenadas independientes adicionales. Al variar cualquier CI femenina se recalculará Sf0 por balance; cambiar Im0 implicará cambiar Sm0. La factibilidad se garantizará en la parametrización o las restricciones del problema, no recortando estados o renormalizando después. Cerca de fronteras del simplex, deberá distinguirse falta de información de degeneración de coordenadas; una transformación que excluya cero no sería neutra. Las restricciones se aplican a todas las semillas y candidatas, sin privilegiar las CI originales.

## 4. Métodos estadísticos recomendados

### 4.1 Mínimos cuadrados: útiles si la escala se declara antes

Los mínimos cuadrados no lineales permiten explorar con transparencia el compromiso entre series y comparar con los archivos existentes. Deben utilizar el modelo de observación correcto, escalas explícitas y un conjunto reducido de parámetros.

Las CI son argumentos estimables del mismo mapa de predicción que transmisión y progresión. La estrategia A–D es compatible con mínimos cuadrados, máxima verosimilitud o Bayes: modifica qué parámetros se exploran y condicionan, no la naturaleza observada de los conteos. Para esta fase metodológica, mínimos cuadrados es una opción válida de partida para el núcleo CI–tasas; elegirlo no exige convertir las CI bibliográficas en constantes. No se ha ejecutado ningún ajuste.

El objetivo histórico relativo asigna peso efectivo `1/y²` al error en casos. Penaliza mucho más un mismo error absoluto en una celda pequeña; por ejemplo, da especial influencia relativa a LSIL 2016 y a las caídas de 2020. No es una ponderación por incertidumbre conocida. La precisión Poisson daría aproximadamente peso `1/μ`, no `1/y²`.

Para una exploración que priorice las cuatro series de SICAM, propongo predefinir:

\[
J_{\mathrm{esc}}=\sum_j\frac{w_j}{n_j}\sum_{y\in O_j}
\left(\frac{\mu_{y,j}-Y_{y,j}}{s_j}\right)^2.
\]

`s_j` sería una escala fija por indicador, por ejemplo su media observada, y `w_j=1` una primera opción para dar igual importancia a cada serie; `n_j=8,8,8,7`. Estas son decisiones de utilidad para el ajuste, no varianzas estimadas ni priors. Cualquier prioridad diferente debe acordarse antes de ver resultados. Se conservaría `J_relativo` como métrica histórica secundaria, sin intercambiar objetivos después para elegir el resultado más favorable.

Una pérdida en logaritmos es otra opción para errores multiplicativos, pero tampoco corrige una definición de evento equivocada. No recomiendo pérdidas robustas de entrada: 2020 es una característica epidemiológica/administrativa que debe explicarse, no un dato atípico que pueda descartarse implícitamente.

### 4.2 Máxima verosimilitud: preferida para inferencia sobre los conteos

Como primer modelo estadístico de referencia puede plantearse `Y_yj~Poisson(μ_yj)`. Es simple, conserva la escala de casos y admite celdas ausentes mediante su exclusión. Sin embargo, con conteos de miles, el Poisson puro puede dar una precisión excesiva frente a heterogeneidad de registro, dependencia y errores estructurales.

Si se justifica sobredispersión, recomiendo evaluar una **binomial negativa**:

\[
E[Y_{y,j}]=\mu_{y,j},\qquad
\mathrm{Var}(Y_{y,j})=\mu_{y,j}+\mu_{y,j}^{2}/\kappa.
\]

El límite `κ→∞` recupera Poisson. Con solo siete u ocho observaciones por serie, cuatro dispersiones libres pueden estar pobremente estimadas; comenzar con una dispersión compartida, si resulta científicamente razonable, o con información externa es más prudente. La estimación de dispersión, si se realiza después, también cuenta como calibración y requiere autorización de la etapa siguiente.

La sobredispersión permite representar variabilidad adicional, pero **no corrige un sesgo de la media** ni explica por sí sola una caída sistemática de detección. No debe utilizarse una dispersión enorme como certificado de buen ajuste. La media mecánica, los residuos temporales y las magnitudes clínicas deben seguir examinándose.

Si hay solapamiento de registros o choques comunes por año, el producto de distribuciones por celda sería una verosimilitud de trabajo o compuesta. Sus intervalos ingenuos podrían ser demasiado estrechos. No recomiendo estimar de inicio una covarianza temporal/multivariada compleja con ocho años. Sería preferible obtener información sobre el registro y, de necesitarla, estudiar una dependencia parsimoniosa. Una varianza robusta con solo ocho conglomerados anuales tampoco garantiza inferencia fiable.

No recomiendo binomial usando `Pob_F` como si fueran mujeres efectivamente tamizadas: ese número de pruebas/personas no está documentado. Binomial o multinomial podrían ser pertinentes si posteriormente se obtienen denominadores de tamizaje y categorías compatibles; eso cambiaría el modelo de observación, no solo el algoritmo.

La necesidad de elegir explícitamente el error de observación está desarrollada en [Murphy, Maclaren y Simpson, modelo de medición y verosimilitud](https://arxiv.org/abs/2307.01539). La elección aquí es una recomendación para Tr4, no un resultado empírico de una nueva comparación estadística.

### 4.3 Inferencia bayesiana: ventaja concreta y criterio para posponerla

Bayes aportaría valor si contamos con distribuciones externas defendibles para prevalencias iniciales, progresiones, aclaramiento y eficacia, y queremos propagar esa incertidumbre a los parámetros y predicciones. Permitiría mantener visible qué información viene de SICAM y cuál de esas fuentes.

No aporta datos nuevos ni resuelve por sí mismo la confusión entre transmisión y estados no observados. En las direcciones débiles, la posterior puede quedar determinada por el prior. Una cadena que converge tampoco valida el operador de observación o la plausibilidad clínica. Con los problemas actuales, comenzar MCMC sobre once parámetros agregaría coste y podría producir una falsa apariencia de precisión.

Recomiendo primero la estimación por bloques y la revisión conjunta del núcleo CI–tasas, revisar fronteras y ajuste, y definir qué incertidumbre interesa. Si después se requiere propagación conjunta y existen priors documentados, se podrá proponer Bayes con comparación prior/posterior, diagnóstico de cadenas y comprobaciones predictivas. Una penalización basada en estudios externos puede explorarse antes, siempre separando la contribución SICAM de la contribución externa y sin llamarla información nueva de SICAM.

### 4.4 Identificabilidad e incertidumbre sin exigir un análisis amplio de sensibilidad

No recomiendo repetir ahora una sensibilidad global. Los diagnósticos archivados ya justifican reducir el problema, aunque sus valores numéricos no certifican la configuración nueva. Tras una calibración autorizada, unos pocos **perfiles de verosimilitud** de los parámetros o combinaciones realmente discutidos pueden ser más útiles que un nuevo barrido general: permiten comprobar si cambiar un parámetro puede compensarse reestimando los demás. [Raue et al., 2009](https://doi.org/10.1093/bioinformatics/btp358).

Un perfil con los otros parámetros fijos no es un perfil de verosimilitud. Los umbrales asintóticos de confianza requieren cautela con fronteras, pocas observaciones y verosimilitud compuesta. Si se necesitan intervalos formales en esos casos, un bootstrap paramétrico podría evaluarse después de validar el modelo de observación; no es un requisito para comenzar. Ninguno de estos procedimientos se ejecutó ahora.

Para una CI, la distinción es esencial: un ajuste condicional puede parecer preciso con PL/PH/PrC y betas congeladas y perder esa precisión al reestimarlas. La clasificación posterior debe separar información de SICAM, información bibliográfica y decisiones de condicionamiento. La evidencia local archivada no demuestra identificabilidad estructural del problema conjunto ni determina cuáles CI serán finalmente estimables bajo la configuración nueva.

## 5. Restricciones científicas y fuentes de incertidumbre

### 5.1 Restricciones que deben distinguirse

| Tipo | Restricción o criterio | Fundamento |
|---|---|---|
| Matemático | Estados iniciales ≥0; suma femenina=1; `Sm0=1−Im0`; tasas ≥0; `0≤eV≤1` | Consistencia del sistema y de las unidades |
| Epidemiológico | Rangos/distribuciones sobre duración, progresión, prevalencias y vacunación | Estudios compatibles con HPV16, edad, histología, país y tratamiento |
| Numérico | Escalas de coordenadas, tolerancias, presupuesto, límites operativos del solver | Estabilidad y coste computacional; no son límites clínicos |
| Observacional | Definición del caso, población, año, detección, dependencia | Determina qué predicción puede compararse con SICAM |

Una tasa en año⁻¹ puede ser mayor que uno. Los valores extremos deben evaluarse por sus consecuencias, no por un techo automático de 1 ni por múltiplos arbitrarios del anclaje original. Para un compartimento con riesgos constantes `a_k` y total `a=Σa_k`, la probabilidad de que la **primera salida** sea por la causa `k` antes de `T` es:

\[
\Pr(k,\tau\le T)=\frac{a_k}{a}(1-e^{-aT}).
\]

El tiempo medio hasta la primera salida es `1/a`. Si hay regresiones y reingresos, no son el tiempo total hasta cáncer ni su riesgo acumulado de por vida. Una probabilidad clínica acumulada tampoco debe transformarse con `−ln(1−p)/T` sin comprobar riesgos competitivos y definición del desenlace.

Por ejemplo, con `PrC≈1.1623`, `r_L=0.22` y `df≈0.02344` de la candidata histórica, el tiempo medio de permanencia en H antes de cualquier salida sería aproximadamente 0.711 años, y la probabilidad de primera salida a CC en un año, 62.4%, si las tasas se congelaran. Es una alerta clínica mucho más interpretable que decir simplemente que PrC excede uno. Como referencia de contraste, una cohorte de CIN3 insuficientemente tratado encontró un riesgo acumulado de cáncer de 31.3% a 30 años. No son poblaciones ni estados equivalentes; el contraste no permite deducir una cota exacta para HSIL agregado, pero obliga a justificar una progresión tan rápida. [McCredie et al., 2008](https://pubmed.ncbi.nlm.nih.gov/18407790/).

La OMS describe una historia generalmente prolongada entre infección y cáncer. Ese orden temporal es un control de plausibilidad del recorrido completo; no equivale a fijar `PrC=1/20` ni a sumar inversos de tres tasas de una cadena con regresión. [OMS, HPV y cáncer](https://www.who.int/news-room/fact-sheets/detail/human-papilloma-virus-and-cancer).

Tampoco los IC bibliográficos de `If0` e `Im0` son límites duros de poblaciones transportadas. Antes de convertirlos en restricciones habría que verificar el diseño del estudio y la correspondencia con los estados. Si una restricción externa defendible empeora mucho el ajuste, se documentará la incompatibilidad en vez de ampliarla únicamente para bajar el error.

### 5.2 Vacunación y demografía

La tasa efectiva vigente es:

`k_efectiva(y)=[−ln(1−c_y)/1 año]·P15_19_f(y)/Nf_datos(y)`.

La ponderación va aproximadamente de 0.16732 en 2016 a 0.15661 en 2023; las tasas efectivas son 0.68778, 0.80371, 0.73338, 0.57084, 0.01915, 0.000718, 0.10316 y 0.13493 año⁻¹. La eficacia se aplica después, en la adquisición de infección, no multiplicando nuevamente la tasa vacunal. `Pob_F` SICAM no interviene en el peso etario. La opción `poblacion_total` conserva las tasas originales.

La aproximación exige que las susceptibles de 15–19 años sean aproximadamente la fracción demográfica de todas las susceptibles. No rastrea elegibilidad, edades o agotamiento del grupo. En un grupo cerrado, ponderar una tasa produce `1−(1−c)^w`, que no equivale a vacunar una fracción fija `w` con cobertura `c`. Mantengo esta aproximación autorizada y su incertidumbre; no interpreto `Vf(t)` como validación de la cobertura real por edad. La definición de dosis, edad objetivo y cobertura histórica sigue necesitando documentación externa.

La mortalidad actual de CC utiliza `muC=4967/40434≈0.12284 año⁻¹`, muertes anuales divididas por prevalencia quinquenal. No equivale necesariamente a un riesgo instantáneo de muerte de todos los casos presentes. La correspondencia de año, supervivencia y duración desde diagnóstico merece revisión. Los egresos centrales 2016–2023 son aproximadamente `df=0.0234–0.0258`, `dm=0.0248–0.0276`, `d=0.1291–0.1328`. Se mantendrían como entradas condicionantes, no como variables para absorber errores de incidencia. [Demografía central](../src/hpv/parameters/demography.py).

### 5.3 Incertidumbres que deben acompañar cualquier resultado posterior

- **Observación:** definición de caso, tipificación HPV16 documentalmente pendiente, personas únicas, cobertura institucional, edades y cambio de fuente entre 2016 y 2017.
- **Detección:** número de pruebas, sensibilidad, seguimiento, retrasos y disrupción pandémica. Una notificación menor no identifica una incidencia biológica menor.
- **Inicialización:** prevalencias transportadas, posible superposición de infección y lesión, productos de prevalencias y vacunación reconstruida con una sola cohorte.
- **Historia natural:** infección persistente no separada, HSIL heterogéneo, ausencia de tratamiento explícito y mezcla de tasas biológicas con atención.
- **Transmisión:** población masculina no observada, mezcla homogénea, infectividad igual para If/L/H y ausencia de una estructura explícita de contactos por edad.
- **Demografía/vacunación:** normalización por sexo, reemplazo hacia susceptibles, CC fuera del intervalo etario y composición susceptible del quinquenio.
- **Numérica/estadística:** fronteras, escalamiento, precisión de integrales, terminación por presupuesto, dependencia de observaciones y elección de función objetivo.

No recomiendo añadir simultáneamente una curva libre de transmisión y una curva libre de detección: su producto puede reproducir los mismos conteos. Tampoco una probabilidad de detección independiente para cada celda; podría saturar el conjunto y destruir la capacidad de contrastar el modelo.

## 6. Propuesta ordenada de experimentos para una etapa posterior

Todo lo siguiente es una propuesta pendiente de aprobación. La condición de candidatas a estimación de las seis CI independientes ya está establecida por la investigadora; lo pendiente es concretar el protocolo y ejecutar una etapa posterior autorizada. No se ejecutó ninguno de estos experimentos en este diagnóstico.

| Orden | Experimento y pregunta | Parámetros/decisiones | Criterio de avance |
|---|---|---|---|
| 0 | Cerrar el contrato científico de observación y referencias | Precisar CC, edades, personas/eventos, denominadores y detección; clasificar bibliografía como semillas, contraste o información externa incierta | CI reconocidas como candidatas; incertidumbres y usos de cada fuente explícitos |
| 1 | Establecer una referencia numérica de la configuración solicitada | Ocho estados, LSODA, `quinquenio_15_19`, demografía diferenciada; mismo cierre temporal y operador para todas las comparaciones | Integrales anuales correctas y balance/positividad para CI candidatas admisibles, sin dependencia inadvertida de proyecciones |
| 2 | Estimación condicional de CI y alternancia con tasas: A/B | Estimar `(If0,L0,H0)` bajo contextos de tasas explícitos; alternar con `(beta_f,PL,PH,PrC)`, usando siempre el objetivo global | CI incluidas desde el inicio; dependencia de condicionantes y semillas visible; sin interpretar convergencia por bloques como identificabilidad |
| 3 | Evaluación conjunta del núcleo: C | Reestimar `(If0,L0,H0,beta_f,PL,PH,PrC)` desde varios candidatos de A/B; examinar también núcleos menores si hace falta | Compromiso de ajuste plausible y compensaciones expuestas; distinguir estimaciones conjuntas de condicionales |
| 4 | Ampliaciones dirigidas de CI y transmisión: D | Incorporar `Im0` o beta_m y después `Vf0` o `Cf0` en comparaciones separadas, reestimando los parámetros ya libres | Determinar información de SICAM y necesidad de fuentes externas; ninguna CI fijada permanentemente por tradición |
| 5 | Resolver discrepancias temporales persistentes, especialmente 2020 | Comparar hipótesis de transmisión o detección informadas por pruebas/servicios; no liberar ambas indiscriminadamente | Explicación sustentada y mejor reproducción de la media, sin saturar datos ni atribuir todo el residuo a CI |
| 6 | Cuantificar incertidumbre según la pregunta científica | Perfiles focalizados de CI y tasas con el resto libre reestimado; Bayes solo con priors defendibles y necesidad de propagación conjunta | Separación de información SICAM, fuentes externas y condicionamiento; reconocer rangos amplios o familias |
| 7 | Evaluar predicción temporal y comparación histórica | Reservar, por ejemplo, 2022–2023 cuando la parametrización lo permita; ejecutar `poblacion_total` con el mismo resto del contrato | Evaluación fuera del ajuste sin reutilizar objetivos retenidos para construir tasas; reestimar CI con los datos de entrenamiento |

El experimento 1 podría incluir la reproducción de un archivo histórico con su configuración exacta antes de cambiar el selector; no hay que exigir que un resultado nuevo reproduzca cifras archivadas que usaron otras entradas. La comparación entre opciones vacunales con los mismos parámetros mide el efecto de la parametrización; si posteriormente se recalibran ambas, será un experimento distinto sobre capacidad de ajuste.

Para cada ajuste posterior propongo registrar el vector libre, las CI/tasas temporalmente condicionadas y las entradas externas; sus fuentes, rangos y funciones; objetivo principal y contribuciones externas; residuos por celda; semillas; parámetros iniciales/finales; límites activos; candidatos de varios inicios y presupuesto agotado. Una CI temporalmente condicionada debe identificarse como tal, no como una observación exacta. La convergencia debe acompañarse de estabilidad al precisar la integración y de interpretación clínica; un mensaje `ftol` no basta. Las transformaciones deben respetar balances sin recortar o renormalizar las trayectorias. Un cero admisible tampoco debe excluirse inadvertidamente mediante una exponencial.

Las verificaciones numéricas se concentrarán en el evaluador nuevo y candidatos seleccionados: cortes anuales, balances, no negatividad dentro de tolerancias, concordancia entre acumuladores y flujos, y precisión suficiente para que el error numérico sea pequeño frente al residuo. La malla gráfica por sí sola no demuestra esa precisión. No hace falta repetir toda una batería de análisis sin una pregunta nueva.

La evaluación deberá mostrar RMSE/MAE en casos, errores relativos, residuos temporales, caída de 2020, recuperación posterior y resultados de CC por separado. No propondría aún un umbral universal de error aceptable: debe acordarse qué desviación tolera cada serie y con qué incertidumbre de registro. Tampoco usaría AIC/BIC o una comparación de `J` entre conjuntos con distintas máscaras, pesos o verosimilitudes como criterio automático.

Para una validación temporal, PL/PH/PrC y betas no deben construirse con los conteos reservados. Las tasas anuales derivadas de todos los años contienen información del supuesto conjunto de prueba. También debe declararse qué demografía/vacunación futura se conoce en un ejercicio retrospectivo y qué se conocería en un pronóstico real. Con solo ocho años, la validación tendrá potencia limitada.

Si el modelo con observación acordada y restricciones defendibles falla de forma sistemática, el resultado científico sería documentar esa incompatibilidad y solicitar una decisión sobre observación o estructura. No se cambiarán silenciosamente ecuaciones, eventos, eficacia, coberturas o rangos para producir una curva atractiva.

## 7. Preguntas científicas que debe responder la investigadora

### Decisiones necesarias antes de una nueva calibración

Ya está establecido que las seis CI independientes son candidatas a estimación y que sus valores actuales son referencias inciertas; no se solicita decidir de nuevo si pueden variar. Las siguientes preguntas se refieren a su tratamiento inferencial y al protocolo pendiente.

1. **CC y población objetivo.** ¿Confirmamos que los siete conteos CC también se interpretan como cáncer invasor asociado a HPV16, y que HPV/LSIL/HSIL/CC pueden compararse con una misma población de referencia? Falta verificar edades e instituciones incluidas en `Pob_F`.
2. **Tipo de evento.** Mientras se recupera la documentación operativa de SICAM, ¿se aprueba usar provisionalmente `Pob_F·∫q` como identidad entre transición biológica y caso nuevo registrado, dejando sus conclusiones explícitamente condicionadas? Si el registro corresponde a detecciones de enfermedad prevalente, habrá que reconsiderar ese operador antes del ajuste definitivo.
3. **Historia natural.** ¿Se autoriza sustituir los cocientes anuales PL/PH/PrC por tres tasas constantes candidatas, sustentadas con información clínica externa y aplicadas tanto a ecuaciones como a incidencias? Recomiendo esta alternativa antes de introducir variaciones biológicas anuales.
4. **Uso de bibliografía incierta.** ¿Qué fuentes completas R520–R523 y de aclaramiento/regresión permiten definir observables e incertidumbres compatibles? Para cada referencia de CI, ¿se usará solo como semilla/contraste o se desea una contribución externa explícita cuando esté justificada? Hay que resolver si la prevalencia femenina incluye lesiones, el alcance de `Vf0` y la extrapolación de `Im0`; no se exige que coincidan exactamente con sus valores actuales.
5. **Orden de estimación.** ¿Se aprueba el diseño A/B→C→D: comenzar estimando `(If0,L0,H0)`, alternar con tasas reducidas, reestimar conjuntamente el núcleo de siete candidatos y examinar después `Im0,beta_m,Vf0,Cf0` mediante ampliaciones separadas? La elección de contextos temporales de tasas deberá quedar explícita; no serán cocientes SICAM aceptados como riesgos exactos. Si se prefiere otro primer bloque, se deberá conservar la evaluación conjunta posterior de sus compensaciones.
6. **Objetivo y exigencia de ajuste.** ¿La primera etapa CI–tasas usará mínimos cuadrados escalados con igual importancia por serie o una verosimilitud de conteos? Mínimos cuadrados es apropiado para la exploración por bloques; para incertidumbres estadísticas recomiendo evaluar binomial negativa con Poisson como referencia, una vez justificado el error de observación. Hace falta acordar errores tolerables por indicador y la contribución bibliográfica, sin reajustar sus pesos después de ver el resultado.
7. **Calendario histórico.** ¿Se aprueba cerrar las tasas no vacunales en sus valores de 2023 durante el último año de calibración, evitando que las proyecciones de 2024 influyan en 2023? La comparación ordinaria actual utiliza otro contrato; se conservará para reproducción histórica.

### Información que mejoraría las conclusiones posteriores

8. **Definición documental de SICAM.** Recuperar título, tabla/página y diccionario de R344/R341/R442: primera detección frente a pruebas/diagnósticos, deduplicación, HPV16 explícito, citología frente a histología, y cambios de criterios entre años. La interpretación HPV16 aportada por la investigadora ya está incorporada como supuesto de trabajo; no se exige redefinirla ahora.
9. **Pandemia y observación.** ¿Existen números anuales de pruebas HPV, citologías, biopsias/colposcopías o cobertura de registro? Serían especialmente valiosos para separar la caída de detección de cambios biológicos sin añadir parámetros arbitrarios.
10. **Uso final del modelo.** ¿El objetivo posterior será reproducir notificaciones SICAM, estimar historia natural/transmisión o predecir efectos de vacunación? El ajuste condicionado puede ser útil para el primero, pero inferencia causal y proyección de intervenciones requieren mayor validación de población, detección, historia vacunal y tasas.

Con las decisiones 1–7 podrá concretarse un protocolo de calibración revisable que incluya la estimación de condiciones iniciales desde su diseño. La recomendación no exige Bayes ni un análisis amplio de sensibilidad: exige un evento observable claro, bloques de CI y tasas, evaluación conjunta de sus compensaciones, restricciones con fuentes explícitas y separación entre calidad de ajuste, convergencia e interpretación epidemiológica. Ninguna CI queda impuesta permanentemente por su valor bibliográfico actual. **La etapa actual termina aquí; no se han ejecutado calibraciones.**
