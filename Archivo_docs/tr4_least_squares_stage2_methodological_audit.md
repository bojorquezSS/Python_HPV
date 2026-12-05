# Auditoría metodológica de Tr4 previa a mínimos cuadrados — Etapa 2

Fecha: 5 de noviembre de 2026. Alcance: diagnóstico del repositorio y propuesta metodológica; no estimación nueva, optimización ni modificación de formulaciones. Se conserva la terminología HPV y CC.

## 1. Dictamen y alcance de la evidencia

Hay información suficiente para construir los objetivos anuales registrados de HPV femenino, LSIL y HSIL de 2016–2023 y CC de 2017–2023, recuperar las referencias provisionales de CI, aplicar el calendario histórico implementado de vacunación y demostrar la conservación de población con `constant_population_differentiated`. No hay información suficiente para considerar observadas las ocho CI de 2016, la incidencia masculina, el stock vacunado o una prevalencia conjunta `If+L+H` comparable sin reservas con SICAM.

Los principales condicionantes antes de estimar son:

1. Los casos masculinos son `1.35 * casos_HPV_f`, no observaciones independientes.
2. `PL`, `PH` y `PrC` se construyen con los mismos conteos que servirían de objetivos. Un ajuste condicionado a esas tasas no constituye validación independiente.
3. Las CI centrales se describen como HPV16; la atribución por genotipo de los registros SICAM no queda confirmada en los módulos revisados. Tampoco queda demostrada la equivalencia de edades y población cubierta.
4. La cobertura histórica de vacunación se aplica en el modelo a todas las susceptibles. La conversión matemática no demuestra que el denominador de la cobertura corresponda a esa población.
5. `Vf(2016)` ya tiene una aproximación por cohorte, distinta de cero y distinta de la cobertura anual de 2016; su precisión y exhaustividad no están establecidas.
6. El backend retrospectivo actual de siete estados conserva el modo demográfico original. No hereda automáticamente la política seleccionada ni puede representar vacunación femenina.

La evidencia aquí es interna: código, metadatos, fixtures y documentos del repositorio. Los códigos bibliográficos R341, R344, R442, R448, R451, R520–R523, etc., se citan como procedencia declarada localmente; no se verificaron artículos externos ni se completó bibliografía ausente. Una etiqueta de metadatos «2016» puede indicar el año de aplicación de una CI, sin demostrar que el estudio fuente mida precisamente esa población en ese año.

## 2. Inventario epidemiológico 2016–2023

### 2.1 Conteos por año e indicador

O = registrado como observado en el repositorio; D = derivado; R = reconstruido. Son casos nuevos anuales según la interpretación de las fuentes locales, no personas presentes en un compartimento al inicio del año. La equivalencia entre casos notificados, diagnósticos únicos y eventos de las ecuaciones necesita confirmación.

| Año | HPV femenino O | HPV masculino D | LSIL O | HSIL O | CC | Estado de CC |
|---|---:|---:|---:|---:|---:|---|
| 2016 | 27319 | 36880.65 | 10798 | 4317 | 1374 | R: tasa 6.08/100000/año y redondeo |
| 2017 | 22360 | 30186.00 | 35321 | 4052 | 2544 | O |
| 2018 | 18316 | 24726.60 | 32592 | 3865 | 3043 | O |
| 2019 | 22393 | 30230.55 | 34019 | 4609 | 3203 | O |
| 2020 | 6686 | 9026.10 | 15929 | 2231 | 2246 | O |
| 2021 | 10349 | 13971.15 | 26044 | 3745 | 2950 | O |
| 2022 | 14118 | 19059.30 | 32140 | 5015 | 3979 | O |
| 2023 | 15900 | 21465.00 | 33705 | 5325 | 4133 | O |

Para cada celda, la incidencia normalizada anual es `casos/Pob_F` para los cuatro indicadores femeninos y `casos/Pob_M` para HPV masculino; multiplicar por 100000 da casos/100000/año. Esta regla y la siguiente tabla especifican las 40 incidencias sin confundirlas con prevalencias. El factor masculino es la media de `(1.2, 1.5)`; sus decimales no representan casos observados fraccionarios.

| Año | Pob_F SICAM | Pob_M SICAM | Nf_datos CONAPO 15–49 | Nm_datos CONAPO 15–49 |
|---|---:|---:|---:|---:|
| 2016 | 22604760 | 20821319 | 33866746 | 32395433 |
| 2017 | 22906326 | 21118686 | 34153811 | 32661942 |
| 2018 | 23203138 | 21439364 | 34429935 | 32963013 |
| 2019 | 23485575 | 21772805 | 34689270 | 33292562 |
| 2020 | 23738279 | 22027835 | 34920702 | 33521831 |
| 2021 | 23957350 | 22239878 | 35124131 | 33697514 |
| 2022 | 24168619 | 22514043 | 35326534 | 33988771 |
| 2023 | 24380849 | 22773100 | 35530472 | 34246138 |

Los denominadores SICAM y CONAPO son diferentes. La normalización separada a uno no demuestra que midan la misma población. Los módulos de transmisión identifican `Pob_F/Pob_M` como referencias SICAM, pero no documentan de manera suficiente el intervalo etario, selección por tamizaje y cobertura de registro para certificar equivalencia con toda la población de 15–49 años. CC tiene además una particularidad: el modelo conserva mujeres en `Cf` después de los 49 años y usa mortalidad femenina de 15 años o más para su egreso.

Fuentes exactas:

- [transmission.py](../src/hpv/parameters/transmission.py): `_OBSERVED_COUNTS`, `original_observations`, `calculate_transmission`; `tasa['HPV_f'/'HPV_m']`, `pf['incidence_f']`, `pm['incidence_m']`, `estimated.casos_HPV_m`. Referencias locales R341/R344 (2016), R442 (2017–2023), R447/R484/R485 (factor masculino).
- [progression.py](../src/hpv/parameters/progression.py): `_OBSERVED_COUNTS`, `ProgressionObservations.tasa_CC_2016`, `calculate_progression`, `reconstructed.casos_CC_2016/completo`, `tasa['CC']`. R448 para la tasa de CC de 2016. `1374/Pob_F*100000 = 6.0783658`, diferente de 6.08 únicamente por redondeo del conteo.
- [demography.py](../src/hpv/parameters/demography.py): `_INPUT_COUNTS`, `original_inputs`, `calculate_demography`; CONAPO R443/R444 e INEGI EDR R483 según los comentarios.
- [inputs.py](../src/hpv/data/inputs.py): `original_dataset`, bloques `original_data['sicam'/'lesions'/'demography']`; [recalculate.py](../src/hpv/data/recalculate.py): `recalculate`; [calculated.py](../src/hpv/data/calculated.py): `CalculatedDataset.at_year`. No hay que confundir los nombres históricos MATLAB `beta_f/beta_m` para incidencias con los coeficientes de transmisión de Tr4.

LSIL y HSIL están almacenados como conteos, pero `calculate_progression` no expone series `tasa['LSIL']` y `tasa['HSIL']`: se obtienen de conteo y `Pob_F`. Los datos anuales de prevalencia de estos estados para 2017–2023 no aparecen en estas entradas. Los datos de anticuerpos son otra clase de medición y no suministran esas prevalencias.

### 2.2 Prevalencias y referencias de CI realmente disponibles

[parameters/initial_conditions.py](../src/hpv/parameters/initial_conditions.py), `calculate_initial_conditions`, reúne referencias bibliográficas y supuestos para aplicarlos a 2016:

| Referencia | Valor central | Naturaleza y límites |
|---|---:|---|
| Infección femenina HPV16 `CI_If` | 0.024 | Prevalencia de referencia R521; IC declarado 0.021–0.028; falta comprobar exclusión de mujeres con lesiones |
| Infección masculina `CI_Im` | 0.05 | Prevalencia HPV16 de referencia mundial R523; IC declarado 0.04–0.07; extrapolación geográfica pendiente |
| HPV16 en LSIL `hpv16_L` | 0.119 | Positividad condicionada a LSIL R521, no prevalencia de LSIL en población |
| LSIL general `prevalence_L` | 0.05280 | Prevalencia de referencia R522 |
| HPV16 en HSIL `hpv16_H` | 0.312 | Positividad condicionada a HSIL R521 |
| HSIL general `prevalence_H` | 0.00230 | Prevalencia de referencia R522 |
| HPV16 en CC `hpv16_C` | 0.530 | Positividad condicionada a CC R521 |
| CC `prevalence_C_100k` | 60/100000 | Prevalencia de referencia R520; comprobar ventana temporal y edad |
| Vacunación completa de 2012 `coverage` | 0.83 | Cobertura histórica de una cohorte R521; no prevalencia vacunal total de 2016 |

Los productos para lesiones son estimaciones indirectas que requieren transportar positividad y prevalencia entre poblaciones compatibles. Los intervalos declarados para positividad son 0.102–0.137 (LSIL), 0.257–0.372 (HSIL) y 0.51–0.55 (CC). No son intervalos conjuntos de los productos ni límites individuales incuestionables de las CI mexicanas de 2016.

Además existe `DemographyInputs.prevalencia5_CC=40434`, mujeres vivas diagnosticadas en cinco años, y `muertes_CC_GLOBOCAN=4967`; se usan para aproximar `muC=4967/40434`, no para observar directamente `Cf(2016)`. El comentario demográfico menciona GLOBOCAN (2024), mientras que los metadatos advierten falta de año explícito para constantes. No debe trasladarse esa prevalencia quinquenal a una prevalencia puntual de 2016.

Los snapshots [parameters_transmission.py.txt](../tests/fixtures/initial_conditions_reorganization/before/parameters_transmission.py.txt), [parameters_progression.py.txt](../tests/fixtures/initial_conditions_reorganization/before/parameters_progression.py.txt) y [parameters_demography.py.txt](../tests/fixtures/initial_conditions_reorganization/before/parameters_demography.py.txt) conservan las referencias anteriores a su reorganización: las infecciones estaban en transmisión, lesiones en progresión y vacunación en demografía. No son muestras epidemiológicas adicionales. [provenance.py](../src/hpv/data/provenance.py), `input_metadata`, conserva las referencias y etiquetas de aplicación.

### 2.3 Qué puede compararse con If+L+H

Existen referencias de prevalencia; no contamos únicamente con incidencias. Sin embargo, no hay una medición conjunta validada de `If+L+H` para una misma población y fecha de 2016. La suma provisional central es:

`0.024 + 0.119*0.05280 + 0.312*0.00230 = 0.0310008`.

Puede presentarse como referencia compuesta condicionada, nunca como prevalencia observada conjunta. Si la prevalencia de infección femenina incluye mujeres con lesiones, sumarlas vuelve a contar personas: hay que comprobar que `If`, `L` y `H` sean categorías excluyentes en la fuente, tal como lo son en Tr4. También deben coincidir genotipo, edad, geografía, fecha y método de detección. La suma de casos nuevos de HPV, LSIL y HSIL de 2016 es otro objeto; dividirla entre población no resuelve esta diferencia.

## 3. Auditoría de vacunación

### 3.1 Historia implementada

[utils/vaccination.py](../src/hpv/utils/vaccination.py), `HISTORICAL_FEMALE`, `vaccination_schedule(scenario='historical_then_fixed', ...)` y `coverage_to_rate`:

| Año | Cobertura femenina | k_f, año⁻¹, T=1 |
|---|---:|---:|
| 2016 | 0.9836 | 4.110474 |
| 2017 | 0.9921 | 4.840893 |
| 2018 | 0.9884 | 4.456750 |
| 2019 | 0.9700 | 3.506558 |
| 2020 | 0.1122 | 0.119009 |
| 2021 | 0.0045 | 0.004510 |
| 2022 | 0.4801 | 0.654119 |
| 2023 | 0.5775 | 0.861566 |

La historia reside en la utilidad compartida, no en la base central de `hpv.data`. `HISTORICAL_SOURCE` la atribuye a la serie indicada por la investigadora. `HISTORICAL_DISCREPANCY` registra para 2018 OFFICIAL=0.9884 confirmado, frente a ADMIN=0.98 no seleccionado, y concordancia declarada con `Set_EsqVac.m`. La auditoría no cambia esa decisión. La cobertura masculina histórica es cero; Tr4 no tiene compartimento masculino vacunado.

`k_f=-ln(1-c_f)/T` proviene de `c_f=1-exp(-k_f*T)` para una cohorte expuesta a una tasa constante sin otros flujos. Es una conversión correcta de ese supuesto, pero no implica que `Vf` al final del año sea `c_f`, ni que se vacune esa fracción de toda la población. En Tr4 compiten infección, vacunación y egresos y existe entrada demográfica. Además la cobertura de un programa por cohorte, dosis o población elegible no se transforma automáticamente en una tasa para todas las mujeres susceptibles de 15–49 años. Las tasas superiores a 4/año de 2016–2018 hacen material esta discrepancia potencial. Se necesita documentar edad objetivo, denominador, dosis/esquema completo, campañas y alcance de cada cobertura antes de certificar la representación epidemiológica. No se propone modificar las ecuaciones en esta etapa.

### 3.2 Eficacia y ecuaciones

`calculate_transmission(..., eV=0.93)` suministra eficacia adimensional fija. `adapt_parameters` la conserva. No se deduce de las coberturas ni equivale a ellas.

En [tr4/equations.py](../src/hpv/models/tr4/equations.py), `derivatives`, se conserva la estructura original de vacunación:

- `Sf -> Vf` mediante `k_f*Sf`.
- Infección desde susceptibles: `lambda_f*Sf`.
- Infección residual de vacunadas: `lambda_f*(1-eV)*Vf`, que ingresa a `If`.
- `Vf` egresa también por `df*Vf`; Tr4 no incluye pérdida de protección con retorno a `Sf` ni estados de dosis separados.

La estructura figura en el snapshot original [mod_Tr4HPV.m.txt](../tests/fixtures/tr4/mod_Tr4HPV.m.txt). Ese snapshot usa además `abs(J)/N` para egresos; la implementación Python revisada conserva directamente las tasas centrales, como documenta `derivatives`. Esta diferencia histórica no se modifica ni se reintroduce aquí.

### 3.3 Estado vacunado inicial

La aproximación implementada es:

`Vf0 = (P15_19_f[2016]/5) / Nf_datos[2016] * 0.83 = 0.0277755957422`.

Supone distribución uniforme en la cohorte quinquenal y que las niñas vacunadas a los 11 años en 2012 llegan a los 15 en 2016. No reconstruye exhaustivamente otras cohortes, coberturas previas, migración, supervivencia, infecciones residuales ni permanencia en el compartimento vacunado. Tampoco prueba que todas las integrantes de esa cohorte sigan en el estado `Vf`, que en Tr4 excluye a las infectadas y a las lesiones. Hay una aproximación útil, no una medición puntual suficiente para fijar el valor como conocido. Debe conservarse como referencia incierta o escenario justificado; ni 0.9836 ni cero son sustituciones automáticas válidas.

### 3.4 Calendario y extremo de 2023

[tr4/parameters.py](../src/hpv/models/tr4/parameters.py), `Tr4ParameterSeries.at_time`, evalúa `year=2016+t`: `k_f` usa selección previa (`searchsorted(..., side='right')-1`); cada valor rige `[año,año+1)`. Las demás series anuales se interpolan linealmente entre nodos; recuperación, regresión y eficacia son constantes. Por tanto no todos los parámetros permanecen constantes dentro de un año.

[tr4/simulation.py](../src/hpv/models/tr4/simulation.py), `simulate`, utiliza `integrate_ode` con cortes en años enteros y método predeterminado `lsoda`; conserva `rk4` como alternativa. Un objetivo de incidencia de 2023 requiere integrar hasta el inicio de 2024 (`t=8`); detener en `t=7` solo llega al inicio de 2023. Con el interpolador actual, las tasas no vacunales durante 2023 usan también el nodo de 2024, que es proyectado. Es una dependencia del extremo que debe decidirse explícitamente: conservarla como supuesto declarado o autorizar posteriormente otra política para el último intervalo. No debe introducirse silenciosamente una proyección en un ajuste denominado exclusivamente histórico. La vacunación de 2024 no se necesita para el interior de 2023; el valor puntual en la frontera no aporta un año de exposición.

## 4. Auditoría de los ocho compartimentos iniciales

Los valores provienen de `parameters.initial_conditions.calculate_initial_conditions`; [models/tr4/initial_conditions.py](../src/hpv/models/tr4/initial_conditions.py), `initial_conditions`, adapta el vector central de nueve estados al Tr4 de ocho estados, sin `Vm`.

| Estado | Valor provisional 2016 | Cómo se obtiene | Uso defendible antes de confirmar compatibilidad |
|---|---:|---|---|
| Sf | 0.940905604258 | Residuo de los seis estados femeninos | Restricción de balance, no incógnita adicional independiente |
| Vf | 0.027775595742 | Cohorte de 15 años × cobertura de 2012 | Referencia incierta; prior externo/escenarios o candidata a estimación indirecta |
| If | 0.024 | Prevalencia HPV16 R521 | Aproximación inicial o restricción externa condicionada; posible CI a estimar |
| L | 0.0062832 | `0.119*0.05280` | Aproximación indirecta; candidata a estimación condicionada |
| H | 0.0007176 | `0.312*0.00230` | Aproximación indirecta; candidata a estimación condicionada |
| Cf | 0.000318 | `0.530*60/100000` | Referencia de prevalencia indirecta; requiere soporte externo preferentemente |
| Sm | 0.95 | `1-Im` | Restricción de balance |
| Im | 0.05 | Prevalencia mundial HPV16 R523 | Aproximación incierta extrapolada; confusión importante con las betas |

Todos son adimensionales; la escala de presentación por 100000 no representa nuevos datos. La suma femenina y la masculina son uno por construcción. Son válidas las fórmulas:

`Sf0=1-Vf0-If0-L0-H0-Cf0`, `Sm0=1-Im0`.

Requieren estados no negativos, `Vf0+If0+L0+H0+Cf0<=1` e `Im0<=1`. Los susceptibles no deben estimarse además de los otros seis valores: eso duplicaría grados de libertad. Las sumas no negativas son restricciones matemáticas justificadas; transportar intervalos bibliográficos a límites duros exige una justificación adicional.

Las observaciones anuales de LSIL/HSIL/CC aportan información indirecta sobre `If0/L0/H0` mediante los flujos `PL*If`, `PH*L`, `PrC*H`, siempre condicionada a las tasas y a la correspondencia de datos. No observan directamente esos stocks ni los determinan como `casos/tasa` en el inicio del año. La incidencia de CC observa entrada a `Cf`, no su stock. `Cf0` solo puede influir indirectamente en infección, susceptibles y reemplazo demográfico bajo los balances; no tiene una medición directa en los objetivos de incidencia. `Vf0`, `Im0` y `Cf0` requieren información adicional o comprobación específica de identificabilidad antes de declararlos estimados. No se demuestra aquí que todos sean estructuralmente no identificables: tampoco se demuestra que los datos disponibles los identifiquen.

## 5. Parametrización histórica y betas

### 5.1 Disponibilidad y dependencias

| Grupo de Tr4 | Disponibilidad 2016–2023 | Dependencia de datos/CI | Tratamiento conceptual |
|---|---|---|---|
| `A_f`, `A_m` originales | Anual | Cohortes CONAPO / población; sin CI epidemiológicas | Conservar en la base, no ajustar |
| `J_df`, `J_dm`, `J_d` | Anual | Mortalidad, egreso por edad, promedios de CC 2017–2023 y referencia GLOBOCAN | Fijos condicionados; justificar traslado temporal y edades |
| `PL`, `PH`, `PrC` | Anual | Cocientes de los conteos del propio año | Fijos condicionados con advertencia de reutilización de objetivos |
| `gamma_f`, `gamma_m` | Constantes 0.72, 1.36/año | Entradas de referencia; no CI ni incidencias anuales | Fijos; no autorizar ajuste adicional |
| `r_I`, `r_L` | Constantes 0.32, 0.22/año | Entradas R451; mapeo `pf.rL -> r_I`, `pf.rH -> r_L` | Fijos |
| `eV` | Constante 0.93 | Entrada de referencia | Fijo, justificar correspondencia de vacuna y desenlace |
| `k_f` | Serie histórica externa a la base central | Cobertura y T, no CI | Fijo condicionado a población objetivo |
| `incidence_f`, `incidence_m` | Anual | Casos/población; masculino derivado | Objetivos/referencias, no coeficientes beta |
| `beta_f`, `beta_m` | Explícitos o `tr4_calculated` | En modo calculado: incidencia anual y CI fijas de 2016 | Únicos coeficientes epidemiológicos candidatos al ajuste |

Las constantes masculinas alternativas `gammamR=1.63` y `gammamL=1.17` también existen en la base, pero el adaptador Tr4 selecciona `gammam=1.36`; no son series estimadas por año ni parámetros libres adicionales.

`PL=casos_LSIL/casos_HPV_f`, `PH=casos_HSIL/casos_LSIL`, `PrC=casos_CC_completo/casos_HSIL`. Son cocientes adimensionales interpretados operacionalmente como tasas efectivas anuales para un intervalo de un año, no riesgos longitudinales individuales. Pueden superar uno; no deben recortarse para aparentar probabilidades.

| Año | PL | PH | PrC |
|---|---:|---:|---:|
| 2016 | 0.395256 | 0.399796 | 0.318277 |
| 2017 | 1.579651 | 0.114719 | 0.627838 |
| 2018 | 1.779428 | 0.118587 | 0.787322 |
| 2019 | 1.519180 | 0.135483 | 0.694945 |
| 2020 | 2.382441 | 0.140059 | 1.006723 |
| 2021 | 2.516572 | 0.143795 | 0.787717 |
| 2022 | 2.276526 | 0.156036 | 0.793420 |
| 2023 | 2.119811 | 0.157988 | 0.776150 |

Esas tasas no dependen de las CI provisionales. Mantenerlas fijas respeta la limitación de ajustar solo betas, pero significa tratar como conocidas funciones de datos ruidosos. Los residuos y sus errores quedan correlacionados con ellas. Un error pequeño condicionado no valida por separado progresión, CI y transmisión. Reservar un año como validación mientras se usan sus propios conteos para construir sus tasas también filtra información del año reservado.

`df=Of+mf-mC`, `dm=Om+mm`, `d=mfAs-mCAs+muC`. `mC` y `mCAs` se calculan agrupando defunciones y poblaciones 2017–2023; `muC` usa la razón GLOBOCAN descrita antes. «Parámetros de 2016» no significa información disponible exclusivamente antes o durante 2016.

### 5.2 Betas históricas calculadas

En [tr4/parameters.py](../src/hpv/models/tr4/parameters.py), `calculate_beta_for_tr4`:

`beta_f[y]=incidence_f[y]/((Sf0+(1-eV)*Vf0)*Im0/Nm0)`

`beta_m[y]=incidence_m[y]/(Sm0*(If0+L0+H0)/Nf0)`.

Los denominadores utilizan siempre las CI de 2016, incluso para años posteriores. Con las entradas actuales, las referencias de 2016 son aproximadamente 0.0256361 y 0.0601442/año. No son una calibración de trayectorias y no garantizan reproducir las incidencias posteriores: los estados evolucionan. Si cambian las CI, cambia la fórmula de referencia. Recalcular estas betas dentro de una estimación de CI obligaría a interpretar una dependencia algebraica adicional, no dos parámetros de transmisión independientes.

Pueden usarse como referencias descriptivas o candidatos iniciales claramente etiquetados, pero no como evidencia independiente, prior estadístico independiente o validación del ajuste a las mismas incidencias. En una estimación posterior deben distinguirse las betas libres de esa transformación histórica, sin imponer las fórmulas como identidades de cada candidato salvo decisión metodológica explícita.

Las betas retrospectivas publicadas en [tr4_retrospective_least_squares.md](tr4_retrospective_least_squares.md), aproximadamente `(0.7147663609, 1.022122685)` para horizonte 10, corresponden a otro problema: semilla sintética, tasas de 2016 constantes, ausencia de vacunación y demografía original. Tampoco son estimaciones transferibles automáticamente al periodo 2016–2023.

### 5.3 Constantes frente a anuales: alternativas pendientes

Betas constantes implican dos coeficientes y permiten evaluar primero cuánto explica la historia conocida de vacunación y progresión. Su parsimonia no prueba que la transmisión fuera constante; podrían absorber diferencias de vigilancia o de población. Betas anuales implican 16 valores para ocho intervalos y mayor flexibilidad, con mayor confusión con CI y cobertura. No hay ocho series masculinas independientes para sostener ocho betas masculinas sin más supuestos.

Debe decidirse si «anuales» significa tramos constantes, nodos interpolados o multiplicadores de una forma histórica. Si se preserva la interpolación lineal y se integra todo 2023, hace falta definir el nodo o regla de cierre de 2024; dejar también libres dos nodos extra daría 18 coeficientes, no 16. No se selecciona ni implementa ninguna alternativa en esta auditoría.

## 6. Normalización y demografía

En [models/demography.py](../src/hpv/models/demography.py), `effective_demography(..., demography_mode='constant_population_differentiated')`, se calcula en cada evaluación:

`Af_eff=df*(Nf-Cf)+d*Cf`, `Am_eff=dm*Nm`, conservando `d=J_d`, `df=J_df`, `dm=J_dm`.

Sumando las primeras seis ecuaciones de Tr4, infección, vacunación, recuperación, regresiones y progresiones se cancelan por pares:

`dNf/dt=Af_eff-df*(Sf+Vf+If+L+H)-d*Cf`

`=df*(Nf-Cf)+d*Cf-df*(Nf-Cf)-d*Cf=0`.

Análogamente:

`dNm/dt=Am_eff-dm*(Sm+Im)=dm*Nm-dm*Nm=0`.

La identidad vale con vacunación femenina y parámetros temporales; comenzando en uno, ambos totales permanecen uno en la solución exacta. El integrador puede introducir error de redondeo/tolerancia, que se verifica, no se corrige renormalizando. El modo conserva cualquier total inicial: no lleva automáticamente a uno un estado retrospectivo que llegue con otros totales.

`A_f/A_m` centrales siguen disponibles en `Tr4Parameters` y no se sobrescriben; el helper devuelve un objeto `EffectiveDemography` y `derivatives` usa ingresos locales efectivos. En 2016 `Af_original≈0.03346457318`, `Am_original≈0.03615862149`; con las CI provisionales y N=1, los efectivos son los balances anteriores, no esos reclutamientos originales. Debe registrarse por separado qué cantidades se simulan y cuáles son referencias almacenadas.

Importante para ejecutar una etapa posterior: `derivatives`, `rhs` y `simulate` tienen todavía `demography_mode='original'` por defecto; la política seleccionada necesita pasarse explícitamente. No se cambian defaults en esta auditoría. [examples/tr4_deterministic.py](../examples/tr4_deterministic.py), `run`, también permite seleccionar el modo. Su informe tiene una etiqueta literal `method='RK4'` aunque la llamada actual a `simulate` usa por defecto LSODA: la etiqueta por sí sola no acredita el método. Se registra esta discrepancia documental sin modificar el ejemplo ni resultados históricos.

La conservación matemática no resuelve la mezcla de edades de `Cf`, la equivalencia SICAM/CONAPO ni la interpretación de un reemplazo demográfico que entra siempre a `Sf`. Esas son cuestiones de interpretación que deben justificarse manteniendo la formulación acordada.

## 7. Periodo anterior a 2016: posibilidad de descenso–mínimo–aumento

Este requisito solo concierne a `If` e `Im` antes de 2016. No se incorpora como objetivo, penalización ni criterio de forma de 2016–2023.

Para un estado inicial con Nf=Nm=1, las condiciones exactas de descenso son:

`beta_f*Im*(Sf+(1-eV)*Vf)+r_I*L < (PL+gamma_f+df)*If`

`beta_m*(If+L+H)*Sm < (gamma_m+dm)*Im`.

Si ambas se cumplen inicialmente, hay descenso local; para un mínimo se necesita un cruce posterior de derivada negativa a positiva. Superar después el valor inicial exige además suficiente crecimiento y duración. Las condiciones iniciales de descenso por sí solas no lo garantizan.

Con vacunación nula antes de 2016 como escenario explícito, no como hecho histórico probado, y cerca del estado libre de infección, el subsistema `(If,L,H,Im)` linealizado es:

```text
M = [ -(PL+gamma_f+df)       r_I                 0               beta_f       ]
    [  PL                  -(r_I+PH+df)         r_L             0            ]
    [  0                    PH                 -(r_L+PrC+df)    0            ]
    [  beta_m               beta_m              beta_m         -(gamma_m+dm)]
```

El reservorio de lesiones, que contribuye a infección masculina y regresa hacia `If`, permite que el descenso inicial de ambas infecciones coexista con un modo de crecimiento posterior. No hay una prohibición algebraica general de esa forma.

Comprobación local sin integrar ni optimizar: con las tasas fijas de referencia de 2016, betas retrospectivas documentadas `(0.7147663609, 1.022122685)` y semilla `(Sf,Vf,If,L,H,Cf,Sm,Im)=(0.999,0,0.001,0,0,0,0.999,0.001)`, el modo demográfico diferenciado da `If'≈-0.0004246417` e `Im'≈-0.0003636629`. El mayor autovalor real de M es aproximadamente `+0.0582852/año` (otros: −2.06553, −0.76224, −1.05892). Por tanto esas tasas permiten descenso inicial y una inestabilidad local capaz de crecimiento ulterior. Es un indicio mecanístico condicionado, no una trayectoria calculada que certifique mínimos y superación de los valores iniciales en 5, 10 o 30 años. La dinámica no lineal, lesiones iniciales, betas y horizonte determinan si se alcanza lo solicitado y las referencias de 2016. No toda pareja de betas ni toda semilla lo permite.

Con L=H=Vf=0 y susceptibles casi uno, ambas pendientes negativas requieren aproximadamente `beta_m/(gamma_m+dm) < Im0/If0 < (PL+gamma_f+df)/beta_f`; esto ayuda a verificar compatibilidad local, pero omite deliberadamente el reservorio futuro y no sustituye una comprobación posterior de trayectoria.

El backend actual [retrospective_reconstruction/dynamics.py](../src/hpv/retrospective_reconstruction/dynamics.py), `reduced_derivatives`, inserta Vf=0, exige k_f=0 y llama `derivatives` sin modo demográfico explícito: utiliza `original`. [historical_parameters.py](../src/hpv/retrospective_reconstruction/historical_parameters.py), `reference_parameters`, fija las tasas de 2016 y k_f=0; [configuration.py](../src/hpv/retrospective_reconstruction/configuration.py), `Configuration`, fija la semilla, horizonte, políticas constantes y betas como únicos coeficientes ajustables. El resultado histórico reporta totales de 2016 cercanos a 1.08922 y 1.10094; no satisface la nueva expectativa de conservación desde uno y no debe renormalizarse ni declararse validado por este diagnóstico. Cualquier adaptación futura requiere decisión explícita y conservación de los antecedentes. Para vacunación durante 2016–2023 corresponde exclusivamente Tr4 completo.

## 8. Observación e identificabilidad

### 8.1 Operador de observación que debe acordarse

Los estados son stocks. Los candidatos naturales a flujos de eventos del Tr4 completo son:

`q_f=beta_f*(Im/Nm)*(Sf+(1-eV)*Vf)`

`q_m=beta_m*((If+L+H)/Nf)*Sm`

`q_L=PL*If`, `q_H=PH*L`, `q_C=PrC*H`.

Las regresiones `r_I*L` y `r_L*H` no son casos nuevos de HPV o lesiones en esta definición. `If'`, `L'`, `H'` y `Cf'` son cambios netos, no incidencias. Para el año y, la propuesta conceptual es comparar `integral_[y,y+1) q_j(t) dt` con los casos normalizados de ese año, o multiplicar esa integral por una escala poblacional del mismo ámbito. Es necesario justificar que las notificaciones representan esos eventos, incluyendo reinfecciones y eventual repetición de diagnósticos. No se añade un parámetro de detección libre sin autorización.

La reconstrucción existente ya distingue flujos y acumuladores: [trajectory.py](../src/hpv/retrospective_reconstruction/trajectory.py), `Trajectory.cases`, integra cinco acumuladores y usa escalas SICAM fijas de 2016; [observations.py](../src/hpv/retrospective_reconstruction/observations.py), `from_dataset`, extrae únicamente objetivos de 2016. Su `incidence_flows` omite el término vacunado porque es un backend reducido. No puede reutilizarse como operador completo sin una adaptación futura autorizada. El simulador completo actual entrega ocho estados, no esos cinco acumuladores anuales.

Decisiones de escala pendientes: objetivos normalizados por denominador anual SICAM, conteos con escala anual SICAM o escala fija justificada. Multiplicar por CONAPO reproduce otra población. Si se elige una escala anual variable, debe documentarse como modelo de observación; conservar N=1 no equivale a simular crecimiento de población absoluta.

### 8.2 Conteo de información e incógnitas

- Ocho estados menos dos balances dejan seis CI independientes candidatas: `(Vf0,If0,L0,H0,Cf0,Im0)`.
- Con dos betas constantes hay hasta ocho incógnitas conjuntas. Si se fijan externamente algunas CI, se reduce esa dimensión. La etapa que estima CI y la que calibra betas deben declarar exactamente qué se mantiene fijo.
- Con 16 betas anuales por tramos y las seis CI serían 22 incógnitas; con nodos lineales libres hasta 2024 serían 24. Son conteos de candidatos, no una autorización a ajustar todos ni pruebas de identificabilidad.
- Hay 40 celdas anuales de indicadores: 8 HPV femenino, 8 HPV masculino, 8 LSIL, 8 HSIL y 8 CC. Solo 31 son conteos femeninos etiquetados como observados (8+8+8+7); CC 2016 es reconstruido desde una tasa externa y las ocho celdas masculinas son derivadas. La tasa externa de CC puede aportar una referencia adicional, pero no convierte el conteo redondeado en una observación independiente de ella.
- Ni las 31 celdas registradas son necesariamente estadísticamente independientes: pueden compartir vigilancia, tamizaje y personas. No hay errores de medición ni covarianza cuantificados en los módulos revisados.

En [objective.py](../src/hpv/retrospective_reconstruction/objective.py), `residuals`, el término masculino es `(cases_m-factor*cases_f)/target_m`: expresa coherencia con la relación supuesta, no una observación adicional. Para la etapa futura hay que conservar esa distinción, o excluirlo del componente de evidencia observada y declararlo como restricción de escenario. No duplicar su peso como si fuera una muestra masculina.

### 8.3 Confusiones y límites

`q_f` combina beta_f, Im y susceptibilidad efectiva `Sf+(1-eV)*Vf`; `q_m` combina beta_m y el reservorio femenino. Variaciones de CI y betas pueden compensarse. `Vf0` puede confundirse con transmisión y con el alcance de la vacunación. `Cf0` no aparece en `q_C`; su influencia indirecta puede ser débil. La incidencia masculina derivada no ancla por sí sola la prevalencia masculina real. `PL/PH/PrC` pueden inducir aparente concordancia entre indicadores al reutilizar sus cocientes.

Separar las etapas de CI y betas no elimina esas dependencias: estimar CI con betas supuestas da CI condicionales; fijarlas luego omite su incertidumbre. Si se usan los mismos ocho años para ambos pasos, no hay validación independiente por hacerlo secuencialmente. Tampoco es correcto deducir identificabilidad del simple hecho de que 40 exceda ocho.

La comprobación futura debe incluir sensibilidades del operador anual respecto de las incógnitas realmente libres, rango y valores singulares del Jacobiano escalado, correlaciones, perfiles y dependencia del punto inicial. Un rango local completo es necesario para algunas afirmaciones locales, pero no garantiza unicidad global ni precisión práctica. Los diagnósticos históricos de [diagnostics.py](../src/hpv/retrospective_reconstruction/diagnostics.py), `diagnose`, son condicionales a CI y tasas fijas y no resuelven este problema ampliado. No se calcularon aquí intervalos de confianza ni un nuevo Jacobiano de ajuste.

## 9. Estrategia metodológica propuesta por etapas

1. **Contrato epidemiológico de datos.** Resolver población, edad, genotipo y definición de caso de cada indicador; confirmar exclusividad de los estados y compatibilidad de prevalencias. Mantener separados observado, derivado, reconstruido y supuesto. Documentar qué incertidumbres no pueden cuantificarse.
2. **Contrato de vacunación y tiempo.** Justificar el uso de cada cobertura sobre `Sf`, eficacia y stock inicial; elegir tratamiento incierto de Vf0. Resolver el cierre de 2023 y las escalas de observación. Conservar la historia elegida y no reemplazarla por cobertura fija desde 2016.
3. **Definición de CI provisionales.** Usar referencias externas para construir escenarios plausibles normalizados, sin llamarlos estimaciones. Fijar externamente o variar por escenarios Cf0 y Vf0 si falta información para estimarlos. No convertir automáticamente todas las referencias en valores fijos.
4. **Estudio de estimabilidad de CI.** Con tasas no beta fijas, y betas de referencia explícitamente condicionantes, evaluar qué subconjunto de CI afecta de forma distinguible a los objetivos anuales. If0/L0/H0 son candidatos más directamente vinculados a los flujos de lesiones; Im0, Vf0 y Cf0 necesitan especial cautela. Elegir el subconjunto después del diagnóstico, no solo por número de datos. La estimación de CI debe declarar betas fijadas y propagar su incertidumbre mediante escenarios/perfiles posteriores.
5. **Calibración de betas.** Con CI condicionadas o escenarios de CI, ajustar únicamente beta_f y beta_m; decidir previamente constante frente a anual y su regla temporal. PL, PH, PrC, recuperaciones, regresiones, eficacia y demografía permanecen fijas bajo sus supuestos. Comparar flujos integrados de Tr4 de ocho estados, usando LSODA y `constant_population_differentiated` explícitos; RK4 permanece como alternativa de comprobación. No ampliar tasas libres para reducir residuos.
6. **Evaluación conjunta de incertidumbre.** Comprobar cuánto varían las betas al cambiar CI admisibles y cuánto cambian las CI al variar las betas de referencia; si no se separan, reportar familias condicionales y solicitar información adicional. Cualquier refinamiento conjunto futuro debe distinguir CI desconocidas de parámetros epidemiológicos, mantener solo betas libres entre estos últimos y requerir decisión metodológica explícita. No atribuir certeza estadística a resultados condicionados a cocientes de datos tratados como exactos.
7. **Reconstrucción previa a 2016 como problema separado.** Elegir horizonte, semilla y política histórica; verificar pendientes, mínimos y superación de valores iniciales únicamente en If/Im y compatibilidad de estados de 2016. Mantener N=1 mediante la política acordada, sin recortar ni renormalizar trayectorias históricas. El comportamiento solicitado no es una observación de 2016–2023.
8. **Validación y trazabilidad.** Verificar no negatividad, balances y tolerancias numéricas; distinguir convergencia del integrador, convergencia del optimizador y adecuación epidemiológica. Si se reserva información para validar, evitar que esa información entre por tasas de progresión o betas calculadas. Preservar resultados y pruebas anteriores en sus rutas originales.

No se proponen definiciones nuevas de funciones en esta auditoría. Si la implementación posterior requiere funciones nuevas, cada definición `def` deberá tener inmediatamente antes un comentario breve en español, como solicita la investigadora.

## 10. Riesgos y decisiones que debe tomar la investigadora

| Decisión pendiente | Por qué cambia la interpretación |
|---|---|
| ¿SICAM corresponde al HPV16 y a las edades/población de Tr4? | Define si los objetivos y las prevalencias son comparables; si no se confirma, el ajuste solo puede ser condicionado |
| ¿If de la referencia excluye LSIL/HSIL/CC? | Evita doble conteo y determina si puede usarse la suma If+L+H |
| ¿La cobertura del programa puede actuar sobre todas las susceptibles? | Define si el calendario implementado representa la exposición real sin cambiar formulaciones |
| ¿Cómo tratar Vf0 y Cf0: referencia externa, escenarios o CI a estimar? | Ambos carecen de observación directa anual de stock en los objetivos |
| ¿Qué subconjunto de CI se intentará estimar y con qué betas condicionantes? | Evita presentar seis CI como identificadas sin diagnóstico |
| ¿Betas constantes o parametrización anual, con qué cierre de 2023? | Determina dimensión, flexibilidad y entrada de proyecciones |
| ¿Se aceptan PL/PH/PrC como tasas efectivas fijas derivadas de los objetivos? | Obliga a declarar ajuste condicionado y limita validación e inferencia |
| ¿Qué escala poblacional y definición de evento se compararán? | Los denominadores SICAM, CONAPO y las categorías del modelo no son equivalentes automáticamente |
| ¿Qué pesos, errores y tratamiento del indicador masculino/CC reconstruido? | Define el significado de mínimos cuadrados; los pesos históricos no son precisiones estadísticas |
| ¿Qué horizonte y supuestos anteriores a 2016 son defendibles? | Condiciona la factibilidad de descenso–mínimo–aumento y la compatibilidad de los stocks de llegada |

No hace falta volver a decidir el integrador principal, ampliar tasas ajustables ni sustituir la política demográfica: LSODA, betas como únicos parámetros epidemiológicos libres y `constant_population_differentiated` son decisiones recibidas. Sí debe asegurarse que la implementación futura las pase explícitamente a las rutas correspondientes.

## 11. Comprobaciones efectuadas y límites de esta auditoría

Se leyeron los archivos y funciones enlazados, la parametrización central, el adaptador completo y el backend retrospectivo. No se encontraron archivos `AGENTS.md` en las búsquedas del proyecto y de su directorio padre. Se recalcularon en memoria únicamente transmisión, progresión, demografía y CI con sus constructores originales, sin llamar a `recalculate` (que incluye ajuste de anticuerpos), sin integrar trayectorias y sin invocar optimizadores.

Se comprobaron coberturas/tasas, los valores de las tablas, la suma provisional de prevalencias, las pendientes locales y autovalores descritos arriba. Como contraste algebraico adicional se evaluaron las ocho derivadas sobre 20 estados normalizados no negativos generados con semilla 42: máximos absolutos de las sumas de derivadas aproximadamente `5.55e-17` para mujeres y `2.22e-16` para hombres bajo el modo diferenciado. Esto respalda la identidad de balance; no es una nueva simulación histórica ni una prueba de identificabilidad.

No se ejecutaron pruebas históricas, nuevas optimizaciones ni simulaciones. No se alteraron ecuaciones, entradas originales, parámetros centrales, MATLAB ni resultados previos. El único entregable nuevo es este informe. El ejecutable `git` no estaba disponible en el entorno de comandos para obtener un estado de versión; esa limitación no se interpreta como evidencia de ausencia de cambios ajenos en el espacio de trabajo.
