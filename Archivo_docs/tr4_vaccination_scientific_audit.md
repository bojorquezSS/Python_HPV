# Tr4 — Auditoría científica y técnica de la vacunación

Fecha: 6 de noviembre de 2026. **Etapa exclusivamente de diagnóstico.** Se analizaron las fuentes y las once candidatas archivadas, se hicieron comprobaciones algebraicas y se ejecutaron las pruebas existentes del calendario vacunal. No se integraron nuevas trayectorias, no se ejecutaron mínimos cuadrados y no se modificaron ecuaciones, condiciones iniciales, parámetros científicos ni antecedentes. Las alternativas del apartado 7 no constituyen cambios autorizados.

Contrato y antecedentes: [auditoría de progresiones constantes](tr4_constant_progression_calibration_audit.md), [calibración ejecutada](tr4_constant_progression_calibration.md), [auditoría metodológica anterior](tr4_least_squares_stage2_methodological_audit.md). Fuentes locales: parametrización central, módulos y pruebas. No se verificó una fuente bibliográfica externa de las coberturas; esa carencia de procedencia forma parte del dictamen.

**Dictamen:** la transferencia `Sf→Vf`, la infección residual y la cancelación poblacional son coherentes en el código inspeccionado. La conversión cobertura→tasa es correcta para un experimento cerrado de vacunación, pero no demuestra la equivalencia entre una cobertura de cohorte y una tasa sobre todo `Sf`. Vf0≈0.9956 es una reconstrucción no convergida sobre una cara del simplex, no evidencia de cobertura real. Hay una asociación matemática clara entre vacunación, susceptibilidad efectiva y transmisión, pero esta auditoría no demuestra que la vacunación sea la causa única del resultado.

Resultados nuevos: [carpeta de auditoría](../results/tr4_vaccination_scientific_audit/audit_20261106/). [Programa reproducible, exclusivamente diagnóstico](../examples/tr4_vaccination_scientific_audit.py). Los hallazgos distinguen evidencia implementada, consecuencias condicionadas y decisiones científicas pendientes.

## 1. Representación actual de la vacunación

Con `λf=beta_f·Im/Nm`, las ecuaciones inspeccionadas son:

```text
Sf′ = Af + gamma_f·If − (λf+k_f+df)·Sf
Vf′ = k_f·Sf − [λf·(1−eV)+df]·Vf
If′ = λf·[Sf+(1−eV)·Vf] + r_I·L − (PL+gamma_f+df)·If
```

Evidencia: [equations.py](../src/hpv/models/tr4/equations.py), función `derivatives`, líneas 66–74; [initial_conditions.py de Tr4](../src/hpv/models/tr4/initial_conditions.py), `COMPARTMENTS` e `initial_conditions`.

| Hallazgo | Evidencia y consecuencia | Certeza | ¿Decisión científica? |
|---|---|---|---|
| F1. Vf es un stock epidemiológico actual de vacunadas sin infección activa en este modelo | Ingresan desde Sf; una infección residual las transfiere a If. No es un contador de dosis ni de todas las mujeres alguna vez vacunadas. Puede disminuir. | Alta: ecuaciones | Sí, para validar su interpretación observacional |
| F2. La elegibilidad implementada es pertenecer a Sf | El flujo es `k_f·Sf`, sin máscara por edad, cohorte, dosis, historia vacunal o elegibilidad. Matemáticamente alcanza a todo Sf, no a todas las mujeres: excluye If/L/H/Cf y a quienes siguen en Vf. | Alta: ecuaciones | Sí, para justificar el grupo elegible |
| F3. Tr4 no conserva la historia vacunal tras la infección | La recuperación `gamma_f·If` retorna a Sf, aunque la infección hubiera procedido de Vf; después puede volver a entrar en Vf. No se distingue una revacunación de una primera vacunación. | Alta: topología de flujos | Sí, si esa historia es relevante para el objetivo |
| F4. No hay pérdida explícita de protección ni separación de dosis | Las únicas salidas de Vf son infección residual y egreso `df·Vf`; no existe retorno directo por waning. | Alta: ecuaciones | Sí, para justificar duración y esquema |

El marco demográfico declara mujeres de 15–49 años, pero no hay edades internas: aplicar la tasa a ese agregado es la interpretación del modelo, no una comprobación de la edad de las personas vacunadas. Además, Nf incluye Cf, cuyo diseño conserva mujeres con CC incluso después de 49 años; el denominador tampoco es una representación etaria exacta de toda la población 15–49. Se conserva esta convención de CC.

Vf no equivale a «protegidas al 100%». La protección implementada es de susceptibilidad reducida: cada unidad de Vf contribuye `1−eV=0.07` a la susceptibilidad efectiva. Una identidad como `eV·Vf` puede expresar susceptibilidad evitada en una comparación instantánea condicionada, pero no define un nuevo compartimento observado.

Todos los ingresos demográficos efectivos entran en Sf, no en Vf. En `constant_population_differentiated`, `Af=df·(Nf−Cf)+d·Cf`; el código no distingue adolescentes que ingresan ya vacunadas de ingresos no vacunados. Evidencia: [demography.py](../src/hpv/models/demography.py), `effective_demography`, y la entrada Af en Sf. **Certeza alta de implementación; justificación epidemiológica pendiente.**

## 2. Origen y transformación de las coberturas históricas

### 2.1 Procedencia disponible y límites

La serie no procede del conjunto central `hpv.data`: está declarada en [utils/vaccination.py](../src/hpv/utils/vaccination.py), constantes `HISTORICAL_FEMALE`, `HISTORICAL_SOURCE` y `HISTORICAL_DISCREPANCY`. Su procedencia registrada es «serie indicada por la investigadora». Para 2018 se selecciona **OFFICIAL=0.9884**, confirmado en ese registro, frente a ADMIN=0.98; el módulo declara coincidencia con `MATLAB/10 - Trs/Set_EsqVac.m`. Esta última coincidencia es una declaración de trazabilidad del módulo, no una verificación independiente de un archivo primario en esta auditoría.

**F5 — Carencia de procedencia epidemiológica suficiente.** No acompañan a esa serie, en los metadatos inspeccionados, una referencia primaria verificable, numerador, denominador, edades/cohortes elegibles, territorio detallado, dosis o esquema completo, definición de cobertura anual/acumulada, ni correspondencia con HPV16. La denominación OFFICIAL no los sustituye. **Certeza alta de la carencia en las entradas inspeccionadas; población de referencia real no determinada. Requiere decisión científica y recuperación de la fuente.** La fuente R521 y el 83% de 2012 corresponden a otra entrada, la inicialización central; no deben atribuirse automáticamente a esta serie.

### 2.2 Valores y unidades utilizados

`coverage_to_rate(c,T)=−ln(1−c)/T`, con c adimensional y **T=1 año** en el calendario utilizado por la calibración. Las tasas son riesgos instantáneos en año⁻¹, no probabilidades anuales; pueden superar uno.

| Año | c como proporción | Cobertura % | k_f, año⁻¹ |
|---|---|---|---|
| 2016 | 0.9836 | 98.36 | 4.11047394 |
| 2017 | 0.9921 | 99.21 | 4.84089252 |
| 2018 | 0.9884 | 98.84 | 4.45675018 |
| 2019 | 0.9700 | 97.00 | 3.50655790 |
| 2020 | 0.1122 | 11.22 | 0.11900879 |
| 2021 | 0.0045 | 0.45 | 0.00451016 |
| 2022 | 0.4801 | 48.01 | 0.65411879 |
| 2023 | 0.5775 | 57.75 | 0.86156583 |

La [tabla con precisión completa](../results/tr4_vaccination_scientific_audit/audit_20261106/historical_conversion.csv) coincide exactamente con las tasas congeladas empleadas en la calibración. `vaccination_schedule` admite otro T, pero no infiere que una vacuna tenga un plazo concreto: T es una entrada de conversión. No es la duración de protección ni la edad objetivo.

### 2.3 Cobertura anual y acumulada

Para el sistema cerrado **solo de vacunación**, sin infección, entradas ni salidas:

```text
Sf′=−k·Sf, Vf′=k·Sf
Sf(T)=Sf(0)·exp(−kT)
Vf(T)−Vf(0)=Sf(0)·[1−exp(−kT)]=c·Sf(0)
```

**F6 — Conversión correcta, interpretación condicionada.** La fórmula vacuna una fracción c del susceptible que permanece en riesgo durante ese intervalo bajo esas hipótesis. No impone `Vf(T)=c`, ni c veces el total de mujeres. Con infección y egresos, la vacunación es un riesgo en competencia; con ingresos y recuperación, Sf se repone. En Tr4 el incremento neto es `ΔVf=∫k_f·Sf dt−∫[λf(1−eV)+df]·Vf dt`. **Certeza matemática alta; equivalencia con las coberturas observadas no demostrada y requiere decisión científica.**

La documentación de la utilidad dice «cobertura acumulada», mientras el calendario convierte cada valor anual por separado y vuelve a aplicarlo al remanente. Eso es compatible con una fracción objetivo por intervalo del grupo en riesgo; no convierte una serie de stocks acumulados observados en sus incrementos. Si c fuera un objetivo acumulado de una misma cohorte cerrada y hubiera cobertura inicial c₀, correspondería resolver `k=−ln[(1−c_T)/(1−c₀)]/T`, bajo las mismas hipótesis y c_T≥c₀. Esto es un contraste algebraico, **no una propuesta implementada**. Las caídas de la serie impiden interpretarla sin más como vacunación acumulada monótona de una cohorte cerrada; tampoco prueban por sí solas qué definición real tuvo cada dato.

Un diagnóstico cerrado, sin simular Tr4 y partiendo de cero vacunadas, da `Sf(8)/Sf(0)=Π(1−c_y)≈8.7529×10⁻⁹`. Tras los cuatro primeros intervalos, la fracción vacunada sería 0.9999999549. No son predicciones de la calibración: muestran la intensidad acumulativa de repetir riesgos sobre el mismo agregado. La dinámica demográfica y epidemiológica explica por qué las trayectorias guardadas no son exactamente esa expresión.

### 2.4 Extremos y fronteras temporales

**F7 — Calendario consistente en la ruta calibrada.** `Tr4ParameterSeries.at_time` selecciona el valor previo de k_f; cada tasa rige `[año,año+1)`. `stage2_diagnostics.parameters_at` mantiene la tasa del segmento durante todo el reinicio anual de LSODA, incluido su extremo; el siguiente segmento utiliza la tasa nueva. El proveedor de progresiones constantes conserva esa política. Se comprobaron 21 consultas a izquierda, en y a derecha de las siete fronteras internas. Integrar hasta t=8 incluye todo 2023; la configuración congelada mantiene k_f de 2023 durante ese último intervalo. El selector genérico con un calendario completo podría devolver el valor de 2024 justo en t=8, pero no es la política del segmento 2023 utilizado por este objetivo. **Certeza alta; no se encontró un error de frontera en esta ruta.** [Comprobaciones](../results/tr4_vaccination_scientific_audit/audit_20261106/annual_boundaries.csv).

La función rechaza c=1 y c>1: `lim(c→1⁻)k=+∞`; c=0 da k=0. La cobertura histórica 0.9921 se conserva, sin recortarla a 0.99. El límite 0.99 corresponde a coberturas personalizadas del selector, no a la historia. Con c=0.99, 0.999 y 0.999999 se obtienen aproximadamente 4.60517, 6.90776 y 13.81551 año⁻¹ para T=1. La sensibilidad de la tasa es `dk/dc=1/[T(1−c)]`, elevada cerca de uno. **Certeza alta; documentar la incertidumbre de c cerca del límite requiere decisión científica.**

## 3. Interpretación de Vf0

### 3.1 Referencia central frente a reconstrucción libre

La parametrización central **no supone vacunación previa igual a cero**. [parameters/initial_conditions.py](../src/hpv/parameters/initial_conditions.py), líneas 80–93, calcula:

```text
Vf0 = [(P15_19_f[2016]/5)/Nf_datos[2016]]·0.83
    = 0.027775595742206824
```

El 83% está registrado como cobertura completa de 2012, referencia local R521. La división por cinco aproxima una cohorte anual dentro del grupo quinquenal; su interpretación es la cohorte de 15 años en 2016 vacunada previamente. No incorpora exhaustivamente todas las cohortes ni demuestra supervivencia sin infección de todas las vacunadas hasta 2016. La ficha primaria R521 no se valida aquí. Es una aproximación central, no una observación independiente de Vf al inicio de 2016.

La calibración constante dejó libres las seis CI y usó esa referencia solo como semilla. Vf0 representa el stock que **ya está en el estado Vf al inicio de 2016**, no las vacunaciones nuevas del año 2016. No aparece una observación de ese stock entre los 31 residuos SICAM; tampoco se encontró en las entradas revisadas una medición independiente representativa del total de Vf0. Esto no afirma que no existan datos fuera del proyecto.

**F8 — El supuesto de vacunación nula corresponde a otro problema.** El backend [retrospective_reconstruction/historical_parameters.py](../src/hpv/retrospective_reconstruction/historical_parameters.py) fija k_f=0, y [dynamics.py](../src/hpv/retrospective_reconstruction/dynamics.py) exige ese cero y usa un sistema con Vf=0. La [auditoría metodológica anterior](tr4_least_squares_stage2_methodological_audit.md), apartado 7, lo distingue como escenario retrospectivo provisional. No se aplica como restricción al Tr4 completo 2016–2023. **Certeza alta del alcance en el código; cambiar o vincular ambos problemas requiere decisión científica.**

Si se exigiera literalmente «ninguna vacunación previa» para la misma población y sin otro mecanismo de inicialización, Vf0 positivo sería incompatible con ese supuesto. Dejar Vf0 libre es matemáticamente admisible si se abandona esa condición histórica o se mantienen separados ambos escenarios; no valida retrospectivamente la hipótesis nula. k_f=0 en el pasado solo prohíbe nuevas vacunaciones en ese intervalo, y por sí solo no obliga a Vf=0 si ya existía un stock al inicio. El backend reducido sí impone ambos.

### 3.2 Balance y frontera

`Sf0=1−Vf0−If0−L0−H0−Cf0`, `Sm0=1−Im0`. Aumentar Vf0 manteniendo las demás CI femeninas reduce Sf0 en la misma cantidad. Para la candidata seleccionada:

- Vf0=0.9955971685; Sf0≈4.7962×10⁻¹⁴; If0≈1.10×10⁻³⁵.
- L0≈0.002584798 y Cf0≈0.001818033 completan casi todo el remanente.
- La frontera relevante es **Sf0≈0**, no que Vf0 sea exactamente uno. En las coordenadas sucesivas del optimizador, la última proporción femenina alcanza su límite superior; If0 también está en el límite inferior.

**F9 — Solución sobre el simplex, sin validación de cobertura.** Es una candidata no convergida (presupuesto agotado), con J=3.3111151. No constituye evidencia de que el 99.56% de las mujeres estuvieran vacunadas, ni de protección efectiva del 99.56%. Ninguna CI se fijó o alteró durante esta auditoría. **Certeza alta del estado numérico; interpretación epidemiológica no sustentada y requiere decisión científica.**

## 4. Consistencia matemática de los flujos

### 4.1 Transferencias y no negatividad

El aporte exclusivo de vacunación a `(Sf,Vf,If,L,H,Cf,Sm,Im)` es:

```text
(−k_f·Sf, +k_f·Sf, 0, 0, 0, 0, 0, 0)
```

Su suma es exactamente cero algebraicamente y `k_f·Sf≥0` para k_f,Sf≥0. En Sf=0 el flujo se anula; en Vf=0 el aporte a Vf es no negativo. La infección residual cancela entre la salida de Vf y la entrada a If; la recuperación entra en Sf. En el modo calibrado, `Nf′=Af−df·(Nf−Cf)−d·Cf=0` y `Nm′=Am−dm·Nm=0`, por la elección de los ingresos efectivos. El egreso demográfico de Vf no es waning: elimina personas de ese agregado y el ingreso compensatorio se dirige a Sf.

**F10 — Transferencias coherentes bajo parámetros admisibles.** Se comprobaron 250 puntos algebraicos normalizados (50 estados sintéticos × cinco tiempos), sin integración. Error máximo de transferencia vacunal: 4.44×10⁻¹⁶; de derivada poblacional: 5.69×10⁻¹⁶. El flujo vacunal fue no negativo. Estas comprobaciones complementan la identidad algebraica; no constituyen validación epidemiológica ni prueba continua de una trayectoria. **Certeza alta; no requiere corregir ecuaciones por estos resultados.**

Dimensiones: c y eV son adimensionales; k_f, λf, df y gamma_f tienen dimensión año⁻¹; un flujo sobre estados normalizados tiene dimensión fracción poblacional/año. T debe estar en años. No hay incompatibilidad dimensional en `−ln(1−c)/T` ni en `k_f·Sf`; la duda es su correspondencia poblacional y temporal, no las unidades.

### 4.2 Eficacia e incidencia

**F11 — eV se usa una sola vez para reducir susceptibilidad.** El flujo Sf→Vf no se multiplica por eV. La inicialización central tampoco lo hace; usa 0.83 como cobertura, no como eficacia. `eV=0.93` aparece como `1−eV` en la infección desde Vf, que se resta de Vf y se suma a If. El acumulador femenino utiliza exactamente `q_HPV=λf·[Sf+(1−eV)·Vf]`: repetir ese mismo flujo en el acumulador cuenta los eventos, no vuelve a proteger a la persona. Error máximo frente a la identidad con 0.07: 5.55×10⁻¹⁷ en los puntos de prueba. **Certeza alta en la ruta inspeccionada; no se encontró duplicación de protección.**

Evidencia adicional: [stage2_diagnostics.py](../src/hpv/models/tr4/stage2_diagnostics.py), `incidence_flows`, `parameters_at` y `simulate`; [constant_progression_calibration.py](../src/hpv/models/tr4/constant_progression_calibration.py), `ConstantProgressionProvider` y `Evaluator.physical`; [tests/test_tr4.py](../tests/test_tr4.py), prueba de extremos de eficacia. La utilidad de cobertura no contiene eV. Que el 0.93 sea adecuado al evento HPV16, edades y duración de esta aplicación es una pregunta científica separada: el código no la demuestra.

No se confunden incidencias con stocks: q_HPV se integra anualmente y se convierte a casos con los denominadores SICAM; Vf e If siguen siendo estados, no casos nuevos. Se conserva CC 2016 fuera del objetivo.

## 5. Relación con los resultados de calibración

### 5.1 Dos familias numéricas observadas

Se leyeron las ocho candidatas principales y los tres refinamientos ya guardados. «Convergió» reproduce el estado del optimizador, no una certificación de óptimo epidemiológico; los puntos con ftol/xtol satisfecho tampoco garantizan gradiente pequeño.

| Candidata | Convergió | J | Vf0 | Sf0 | beta_f | beta_m |
|---|---|---|---|---|---|---|
| previous_central | No | 3.317672 | 0.990629 | 0.0008284 | 0.393866 | 6.73775 |
| previous_joint | Sí | 3.471919 | 0.308153 | 0.689158 | 0.0114596 | 423.241 |
| small_reservoir | Sí | 3.473351 | 0.222841 | 0.774480 | 0.0122438 | 376.408 |
| vaccinated_seed | No | 3.311910 | 0.994308 | ≈0 | 1.23015 | 2.13255 |
| cancer_stock_seed | Sí | 3.471486 | 0.377957 | 0.619371 | 0.0106577 | 485.370 |
| male_reservoir_seed | No | 3.312061 | 0.994491 | ≈0 | 1.04786 | 2.50794 |
| fast_progression_seed | Sí | 3.472796 | 0.258459 | 0.738835 | 0.0121625 | 378.045 |
| simplex_seed_20261105 | No | 3.312694 | 0.993660 | ≈0 | 0.874212 | 3.00939 |
| strict_male_reservoir_seed | No | 3.311295 | 0.995518 | ≈0 | 1.37653 | 1.90670 |
| strict_simplex_seed_20261105 | No | 3.311591 | 0.995089 | ≈0 | 1.23396 | 2.12805 |
| strict_vaccinated_seed | No | 3.311115 | 0.995597 | ≈0 | 1.55010 | 1.69278 |

[Valores completos y flujos iniciales](../results/tr4_vaccination_scientific_audit/audit_20261106/candidate_vaccination_summary.csv). En las cuatro convergidas, Im0 es prácticamente cero, beta_f≈0.0107–0.0122 y beta_m≈376–485. En las siete no convergidas de menor J, Vf0≈0.991–0.996, beta_f≈0.394–1.55, beta_m≈1.69–6.74 e Im0≈0.0098–0.0383. El producto beta_f·beta_m es aproximadamente 2.62–2.65 en esta última familia y 4.60–5.17 en la convergida: es una regularidad de estos puntos, no una invariancia demostrada del modelo. Los refinamientos comparten linaje con sus semillas; once candidatas no son once réplicas independientes.

**F12 — Compensaciones observadas, causalidad no identificada.** Hay conjuntos con balances vacunales y transmisión muy distintos que explican incidencias con J próximo. La diferencia entre el menor J y el mejor convergido también mezcla geometría del problema y presupuesto; no puede atribuirse íntegramente a no identificabilidad o a vacunación. **Certeza alta de los valores, moderada del mecanismo como explicación global; requiere decisión científica para discriminarlo.**

### 5.2 Mecanismo instantáneo y sensibilidad de las incidencias

Definiendo `E0=Sf0+0.07·Vf0`, con las demás CI femeninas constantes:

```text
E0=1−If0−L0−H0−Cf0−0.93·Vf0
q_HPV(0)=beta_f·Im0·E0       [Nm0=1]
∂q_HPV(0)/∂Vf0=−0.93·beta_f·Im0
```

Por tanto, Vf0 altera conjuntamente la población susceptible y su protección; beta_f e Im0 pueden compensar parte de ese cambio. beta_m actúa mediante la dinámica de Im, no directamente en esa identidad instantánea. En la seleccionada, E0≈0.0696918 y q_HPV(0)≈0.00105853 fracción/año. El flujo de nuevas vacunaciones inicial es apenas 1.97×10⁻¹³ fracción/año porque Sf0≈0: Vf0 elevado no significa un gran flujo vacunal nuevo en 2016. Una disminución algebraica de Vf0 en 0.01, transfiriéndola a Sf0 y manteniendo lo demás, aumenta E0 en 0.0093 (≈13.35%). Es un contraste instantáneo, no una incidencia anual simulada ni un ajuste nuevo.

Se reutilizó el Jacobiano físico archivado 31×11. Su columna Vf0 se calculó hacia atrás, con paso 0.000995597, intercambiando masa con Sf0. Las sensibilidades de los residuos relativos anuales son:

| Indicador | Residuos | Norma de columna por unidad Vf0 | Máxima derivada absoluta | Norma linealizada para −0.01 Vf0 |
|---|---|---|---|---|
| HPV femenino | 8 | 2.98930 | 2.42285 | 0.0298930 |
| LSIL | 8 | 4.16496 | 3.92583 | 0.0416496 |
| HSIL | 8 | 1.78579 | 1.06921 | 0.0178579 |
| CC | 7 | 1.71007 | 0.895683 | 0.0171007 |

[Tabla](../results/tr4_vaccination_scientific_audit/audit_20261106/archived_Vf0_sensitivity.csv). La última columna es una aproximación local a la norma del cambio de residuos, sin recalcular trayectorias ni reoptimizar; no es un incremento de J ni un intervalo de confianza. La selección no es un punto estacionario certificado. La derivada para aumentar Vf0 manteniendo las otras CI no es admisible junto a Sf0≈0; tampoco se debe reemplazar una dirección bloqueada por una conclusión de ausencia de efecto.

### 5.3 Dependencias y trayectorias guardadas

En el Jacobiano físico, los cosenos de la columna Vf0 son −0.6592 con beta_f, −0.5080 con beta_m, **−0.9683 con Im0**, **+0.9875 con Cf0** y −0.7849 con PL. Estos son ángulos de vectores de sensibilidad, no correlaciones estadísticas de estimadores. En la carta admisible que deriva Vf0 por balance, la columna Sf0 representa intercambiar Sf con Vf: cosenos +0.9683 con Im0 y +0.6592 con beta_f. Cf0 tiene allí −0.7074, distinto del ángulo físico porque su compensación de masa también es distinta. La carta local tiene rango numérico 11 y condición escalada ≈159525; rango completo no implica identificación práctica.

**F13 — Dependencias locales y alternativas de errores próximos.** `small_reservoir` y `cancer_stock_seed`, ambas convergidas, difieren apenas **0.05373% en J** y hasta **0.15512 de Vf** y **0.15511 de Sf** en la malla común guardada, con su mayor separación al inicio. [Pares con diferencia de J≤1%](../results/tr4_vaccination_scientific_audit/audit_20261106/close_J_vaccination_pairs.csv). Es evidencia de reconstrucciones distintas dentro de esta búsqueda finita; no prueba formal de no identificabilidad estructural. **Certeza alta del contraste; no autoriza escoger una como cobertura real.**

La historia común de tasas altas aproxima rápidamente las trayectorias: el rango Vf entre las once candidatas pasa de **0.22284–0.99560 en 2016** a **0.97897–0.98962 en 2017**; en 2020 es 0.98608–0.98981 y al inicio de 2024, 0.95834–0.96078. Son stocks simulados archivados, no mediciones de cobertura. El hecho de que se acerquen no identifica sus estados iniciales ni valida el supuesto de vacunación de todo Sf. [Trayectorias leídas, sin reintegración](../results/tr4_vaccination_scientific_audit/audit_20261106/saved_vaccination_trajectories.csv).

Los datos SICAM solo informan eventos anuales; no observan directamente Vf, elegibilidad o historia vacunal. No permiten por sí solos escoger una explicación única entre estas compensaciones. Tampoco se ha realizado aquí el contraste causal de cambiar el calendario: no está autorizado como modificación científica y podría alterar otras compensaciones simultáneamente.

## 6. Supuestos que requieren justificación epidemiológica

| Prioridad / hallazgo | Evidencia y consecuencia | Certeza | Decisión científica necesaria |
|---|---|---|---|
| P1. Población y definición de c | F5: metadatos anuales sin denominador ni esquema completo; aplicar c a todo Sf no está validado | Alta de la laguna; desconocida su magnitud real | Recuperar fuente primaria, edades, dosis, numerador, denominador y periodo |
| P1. Cohorte frente a población total | Inicialización central convierte una cohorte mediante su peso poblacional; la tasa histórica no incluye tal factor | Alta del contraste de implementaciones | Justificar que ambos representan la misma población objetivo o diseñar una traducción coherente |
| P1. Significado de Vf0 | No es cobertura de 2016 ni observación SICAM; la referencia de cohorte es aproximada y el mejor punto está en una frontera | Alta | Definir qué dato independiente mediría el stock inicial y su incertidumbre; no fijarlo por conveniencia numérica |
| P2. Ingresos vacunados y elegibilidad | Af entra íntegramente en Sf; no hay estado etario ni historia de vacunación tras infección | Alta del código | Precisar si la población que ingresa puede estar ya vacunada y si la elegibilidad depende de historia |
| P2. Eficacia | 0.93 actúa sobre susceptibilidad todo el horizonte, sin waning | Alta de la implementación, no validación del valor | Justificar endpoint HPV16, producto, edades y duración; distinguirlos de cobertura |
| P2. Identificabilidad | F12–F13: sensibilidad, condición elevada y alternativas con J próximo | Alta de los diagnósticos; no demostración estructural | Acordar información independiente y alcance de la interpretación, sin inventar cotas |
| P3. Coherencia entre etapas | Escenario reducido anterior con Vf=k_f=0 frente a CI libres y calendario histórico | Alta | Mantener los problemas separados o definir explícitamente su enlace |

Una cobertura de cohorte `dosis completadas / personas elegibles de esa cohorte` no es una proporción `Vf / total mujeres 15–49`. Aun con la misma definición de vacunada, exige ponderar tamaño y composición de cohortes y su evolución. No es válido multiplicar c por eV y volver a tratar el resultado como la misma cobertura sin redefinir el operador: en la formulación actual eso introduciría otra hipótesis y podría duplicar protección si también se conserva `1−eV`.

## 7. Alternativas metodológicas para una etapa posterior

**Solo opciones para evaluación y autorización posterior; ninguna fue implementada.**

| Opción | Qué resolvería | Requisitos y limitaciones |
|---|---|---|
| Mantener el modelo agregado y documentar c como riesgo anual sobre Sf | Conserva exactamente el operador actual | Solo defendible si la fuente realmente corresponde a ese grupo y periodo; no elimina automáticamente la confusión de CI/transmisión |
| Traducir dosis o cobertura de elegibles a flujo poblacional agregado | Separa tamaño del grupo elegible de la cobertura de ese grupo | Requiere denominadores, esquema y definición de primeras dosis/completitud; no basta aplicar un factor de cohorte arbitrario a k_f |
| Representar el ingreso de personas previamente vacunadas | Aborda la discrepancia entre cohortes que entran al rango y Af dirigido a Sf | Necesita historia de cohortes y balance demográfico; alteraría la formulación y exige autorización explícita |
| Reconstruir Vf0 con datos vacunales independientes y su incertidumbre | Vincula la CI con información distinta de SICAM | Debe medir un stock compatible con Vf y contemplar sus salidas; una semilla histórica no equivale a un dato |
| Definir un operador de observación vacunal explícito | Distingue dosis, alguna vez vacunada, esquema completo y estado Vf | Requiere decidir qué cantidad registra la fuente; no comparar directamente c con Vf por conveniencia |
| Diagnósticos futuros preespecificados sobre el calendario e identificabilidad | Podrían separar efecto del supuesto vacunal y compensaciones de transmisión | Fijar diseño, presupuesto y criterios antes de ajustar; reportar convergencia y no presentar el menor J como validación |
| Estratificación por edad/cohorte como opción de investigación más amplia | Podría explicitar elegibilidad y recambio | Implica cambios científicos y datos adicionales; no se agregó ni se recomienda como modificación automática de esta etapa |

No se propone resolver el problema imponiendo Vf0=0, Vf0=0.02778 o límites de tasas escogidos para producir parámetros menos extremos. La decisión debe seguir a la definición epidemiológica y los datos independientes.

## 8. Conclusiones y recomendaciones priorizadas

1. **Resolver primero la procedencia y el denominador de la serie 2016–2023.** La transcripción numérica es trazable dentro del proyecto, pero no está demostrada su equivalencia a un riesgo sobre todas las susceptibles del agregado.
2. **Definir por separado el estado Vf, la observación de cobertura y la CI Vf0.** La implementación representa vacunadas actualmente en ese estado, no vacunación acumulada. La referencia central sí incorpora vacunación previa a 2016; el escenario reducido sin vacunación es distinto.
3. **Conservar como resultado exploratorio el ajuste de frontera, junto con sus alternativas.** Vf0≈0.9956 y Sf0≈0 no son evidencia de cobertura real. La relación con beta_f, beta_m e Im0 está sustentada por identidades y sensibilidades, pero no identifica una causa única del óptimo explorado.
4. **No corregir ecuaciones por un error que esta auditoría no encontró.** Las transferencias, las unidades y el uso único de eV son coherentes. El conflicto principal detectado es de correspondencia entre datos, población y operador, con incertidumbre de identificación y convergencia.
5. **Decidir posteriormente si la definición vacunal puede sostenerse o necesita reformulación.** Cualquier cambio de CI, tasa, entradas demográficas, eficacia, operador o estructura requerirá autorización científica; las opciones anteriores no son cambios aprobados. No se continuó con otras calibraciones, MATLAB, Tr6 o Tr8.

### Evidencia de ejecución y preservación

- 250 puntos algebraicos y 21 comprobaciones de fronteras anuales; historia congelada y tasas del calendario idénticas.
- 15 pruebas existentes del calendario vacunal aprobadas: [registro](../results/tr4_vaccination_scientific_audit/audit_20261106/vaccination_tests.txt). Se evitó la suite de calibración porque esta auditoría prohíbe ejecutar mínimos cuadrados.
- Cero llamadas a optimización, cero integraciones ODE y cero sensibilidades reintegradas. Se reutilizaron Jacobianos y trayectorias archivadas.
- 1639 archivos anteriores comprobados sin cambios por SHA-256: [manifiesto](../results/tr4_vaccination_scientific_audit/audit_20261106/preservation_manifest.json). El informe nuevo se creó después de terminar esa comprobación.
- Presupuesto realizado: 53.56 segundos para el programa diagnóstico, incluyendo lectura, comprobaciones, pruebas y huellas; sin presupuesto de ajuste. Los puntos sintéticos solo verifican identidades, no representan escenarios científicos nuevos ni cambian parámetros guardados.
- [Resumen numérico](../results/tr4_vaccination_scientific_audit/audit_20261106/audit_checks.json); [dependencias archivadas](../results/tr4_vaccination_scientific_audit/audit_20261106/archived_column_dependencies.csv).

Reproducción desde la raíz, con una carpeta que no exista:

```powershell
python -B examples/tr4_vaccination_scientific_audit.py --output results/tr4_vaccination_scientific_audit/otra_auditoria
```

El programa rechaza sobrescrituras y no genera este texto interpretativo ni modifica archivos científicos. El dictamen queda limitado a las fuentes locales, la configuración guardada y la búsqueda multiinicio ya realizada; no reemplaza la validación externa de cobertura, eficacia o elegibilidad.
