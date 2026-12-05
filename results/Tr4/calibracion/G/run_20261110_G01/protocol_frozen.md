# Tr4 — Experimento G: compatibilidad epidemiológica conjunta de condiciones iniciales

Fecha de preparación: 10 de noviembre de 2026, America/Hermosillo.

**Estado: protocolo propuesto; dominios pendientes de aprobación de la investigadora. No se ha ejecutado G.** Esta entrega contiene únicamente el protocolo. Se hicieron lectura de archivos, comprobaciones aritméticas y revisión del contrato F2; no se implementó un ejecutor G, no se integraron ecuaciones ni se optimizó.

## 1. Pregunta y alcance de la propuesta

Determinar, después de la autorización, qué ajuste descriptivo a las 31 observaciones SICAM de 2016–2023 permite la formulación F cuando **If0, L0 y H0 se restringen simultáneamente** a los dominios condicionados documentados abajo. Las tres condiciones iniciales y los once parámetros de transmisión/progresión seguirán siendo estimables.

La evidencia local permite fundamentar estos dominios como **escenarios de sensibilidad condicionados** exactamente a los supuestos solicitados. No permite presentarlos como intervalos completos de prevalencia mexicana en 2016, una región de confianza conjunta o una demostración de compatibilidad epidemiológica. Esta diferencia se mantiene incluso si el futuro optimizador obtiene una pérdida pequeña.

G conservará las ecuaciones originales de Tr4 y la formulación F2, con cuatro bloques de transmisión y cuatro de progresión. La única nueva restricción científica frente a F2 será acotar también L0 y H0. No se añadirán parámetros, términos de observación, penalizaciones, bloques temporales ni reconstrucción anterior a 2016.

## 2. Referencias existentes revisadas

La revisión se limita a la documentación y los archivos del proyecto; no se hizo una nueva revisión bibliográfica general ni se atribuyó una ficha primaria a un código R sin documentación.

| Fuente local | Evidencia utilizada | Límite de su alcance |
| --- | --- | --- |
| [Condiciones iniciales centralizadas](../src/hpv/parameters/initial_conditions.py), comentarios iniciales, valores por defecto y construcción de `pf` | If=0.024, intervalo 0.021–0.028; fracciones HPV16 en LSIL/HSIL y sus intervalos; prevalencias generales; Cf e Im | Los códigos R y los comentarios no verifican por sí mismos la publicación primaria, población o denominador |
| [Procedencia de datos](../src/hpv/data/provenance.py), entradas `initial_conditions.*` | R521 para las fracciones HPV16; R522 para prevalencias generales de lesiones; R520 para prevalencia general de CC; R523 para Im | El año 2016 identifica la construcción de CI del proyecto, no acredita que todas las fuentes midieran esa población y ese año |
| [Registro histórico de parametrización](../tests/fixtures/demography/main_BD_ParamRev2016_2040.m.txt), bloque «Prevalencias para CIs → año 2016», líneas 1007–1021 | Reproduce los valores, productos y etiquetas IC 95 % de las fracciones HPV16 | Sólo se leyó el archivo; MATLAB y sus registros no se modificaron |
| [Migración de progresiones](progression_migration.md), sección «Condiciones iniciales originales» | Explicita 0.119×0.05280 y 0.312×0.00230 y sus referencias R521/R522 | Es trazabilidad de la misma parametrización, no evidencia independiente |
| [Plausibilidad epidemiológica](tr4_epidemiological_plausibility.md), discusión de CI | Documenta que faltan fichas completas R521/R522 y que If y la infección agregada no son intercambiables sin verificar su definición | Esa carencia sigue abierta |
| [Compatibilidad CI–progresiones](tr4_initial_conditions_progression_compatibility.md) | If, L, H y Cf son estados excluyentes; el reservorio transmisible femenino es If+L+H | No permite reinterpretar automáticamente el 2.4 % como If fuera de lesiones |
| [Protocolo F](tr4_four_progression_blocks_experiment_F_protocol.md) y [contrato archivado F](../results/tr4_four_progression_blocks_experiment_F/run_20261110_9d6a31f4/execution_contract.json) | Restricción autorizada de If en F2, 14 parámetros, condicionantes, pesos, integración y selección | La autorización F2 no constituye aprobación previa de los nuevos límites L0/H0 de G |

Los comentarios locales de `CI_Im` y `prevalence_C_100k` contienen etiquetas incongruentes ya señaladas en auditorías anteriores. Para esta propuesta se contrastaron las operaciones, la procedencia y el contrato F2: Im0=0.05 y Cf0=0.53×60/100000=0.000318. No se corrigieron comentarios ni valores originales.

## 3. Componentes de incertidumbre disponibles y ausentes

| Componente | Valor central | Intervalo registrado localmente | Interpretación disponible |
| --- | --- | --- | --- |
| Infección femenina HPV16, R521 | 2.4 % | 2.1–2.8 %, rotulado IC 95 % | Su asignación a If fuera de L/H/Cf se conserva exclusivamente como escenario previamente autorizado; equivalencia operativa no verificada |
| Fracción HPV16 entre LSIL, R521 | 11.9 % | 10.2–13.7 %, rotulado IC 95 % en código y registro histórico | Incertidumbre de la fracción de positividad dentro de lesiones; no de la prevalencia total de L0 |
| Prevalencia general LSIL, R522 | 5.28 % | No documentado en las fuentes revisadas | Se mantiene fija para construir el escenario condicionado |
| Fracción HPV16 entre HSIL, R521 | 31.2 % | 25.7–37.2 %, rotulado IC 95 % en código y registro histórico | Incertidumbre de la fracción de positividad dentro de lesiones; no de la prevalencia total de H0 |
| Prevalencia general HSIL, R522 | 0.23 % | No documentado en las fuentes revisadas | Se mantiene fija para construir el escenario condicionado |

No están documentados de forma suficiente para propagar incertidumbre completa: intervalos/errores estándar y tamaños muestrales de las prevalencias generales; covarianzas entre prevalencia y fracción HPV16; dependencia entre las tres CI; correspondencia de población, edades, territorio, fecha y selección de muestras; equivalencia de categorías citológicas/histológicas con L/H; definición de infección de R521 y su denominador respecto de If o If+L+H. La revisión local no autentica de nuevo el nivel de confianza de las publicaciones originales.

Por tanto, no se inventarán los componentes ausentes, no se propagará una incertidumbre completa con información insuficiente y no se declarará cobertura conjunta del 95 %. El producto cartesiano de intervalos propuesto es un dominio de sensibilidad: **no supone independencia estadística ni define una distribución conjunta o un prior**. La incertidumbre de Cf0 e Im0 tampoco se explora en G: permanecen condicionados según F2.

## 4. Dominios candidatos para aprobación

Todos los números siguientes son fracciones de la población femenina de referencia; los porcentajes son sólo otra presentación de las mismas cantidades.

| Parámetro estimable | Referencia central conservada | Límite inferior | Límite superior | Dominio en porcentaje | Procedencia y supuesto |
| --- | --- | --- | --- | --- | --- |
| If0 | 0.024 | 0.021 | 0.028 | 2.1–2.8 % | Intervalo R521 ya utilizado en E2/F2, condicionado a interpretarlo como infección fuera de L/H/Cf |
| L0 | 0.0062832 | 0.0053856 | 0.0072336 | 0.53856–0.72336 % | 0.0528 fija de R522 × fracción HPV16 entre 0.102 y 0.137 de R521 |
| H0 | 0.0007176 | 0.0005911 | 0.0008556 | 0.05911–0.08556 % | 0.0023 fija de R522 × fracción HPV16 entre 0.257 y 0.372 de R521 |

Las operaciones exactas son:

```text
L0 central = 0.0528 × 0.119 = 0.0062832
L0 inferior = 0.0528 × 0.102 = 0.0053856
L0 superior = 0.0528 × 0.137 = 0.0072336

H0 central = 0.0023 × 0.312 = 0.0007176
H0 inferior = 0.0023 × 0.257 = 0.0005911
H0 superior = 0.0023 × 0.372 = 0.0008556
```

Los tres valores centrales están estrictamente dentro de sus dominios. No se sustituyen por puntos medios, no se redondean para el cálculo y no se utilizan tolerancias arbitrarias de ±10 %, ±25 % u otras. Los intervalos de L0/H0 se denominarán en cada artefacto futuro **«intervalos de sensibilidad condicionados a prevalencias generales fijas»**, nunca «IC 95 % completos de L0/H0».

## 5. Condiciones fijas y factibilidad conjunta

Se conserva el orden de Tr4 `(Sf, Vf, If, L, H, Cf, Sm, Im)` y la normalización por sexo: N0F=N0M=1. Se fijan Cf0=0.000318, Im0=0.05 y Vf0=0; Sf0 y Sm0 son derivados, no parámetros adicionales:

```text
Sf0 = 1 − Vf0 − If0 − L0 − H0 − Cf0
Sm0 = 1 − Im0 = 0.95
```

Vf0=0 es el condicionamiento experimental heredado de F2. La función central conserva su cobertura original por defecto de 0.83: F2 obtiene la semilla con `calculate_initial_conditions(coverage=0.)`. G mantendrá esa anulación explícita para la CI, sin cambiar la función central ni desactivar la vacunación anual desde 2016. Cf0 se obtiene de la operación central; su representación binaria archivada `0.00031800000000000003` es redondeo de máquina del mismo valor, no una referencia diferente.

El estado central factible es:

```text
(0.9686812, 0, 0.024, 0.0062832, 0.0007176, 0.000318, 0.95, 0.05)
```

Se verificaron aritméticamente los ocho vértices del dominio, sin simular:

| If0 | L0 | H0 | Sf0 por balance |
| --- | --- | --- | --- |
| 0.021 | 0.0053856 | 0.0005911 | 0.9727053 |
| 0.021 | 0.0053856 | 0.0008556 | 0.9724408 |
| 0.021 | 0.0072336 | 0.0005911 | 0.9708573 |
| 0.021 | 0.0072336 | 0.0008556 | 0.9705928 |
| 0.028 | 0.0053856 | 0.0005911 | 0.9657053 |
| 0.028 | 0.0053856 | 0.0008556 | 0.9654408 |
| 0.028 | 0.0072336 | 0.0005911 | 0.9638573 |
| 0.028 | 0.0072336 | 0.0008556 | 0.9635928 |

Como Sf0 es una función afín decreciente de las tres CI, **todo el dominio cartesiano es factible**, con 0.9635928≤Sf0≤0.9727053. No se necesita recortar ninguna combinación ni imponer un límite de balance adicional que reduzca estos intervalos. Todos los estados son no negativos; los seis femeninos y los dos masculinos suman uno por separado.

El reservorio derivado Bf0=If0+L0+H0 queda entre 0.0269767 y 0.0360892, con valor central 0.0310008. No se impone sobre él el intervalo 0.021–0.028: hacerlo sería un escenario distinto. Este resultado hace explícita la dependencia de G respecto de la interpretación autorizada de If; no demuestra que Bf0 sea la prevalencia observada por R521. La factibilidad del balance tampoco demuestra alcanzabilidad histórica antes de 2016.

## 6. Formulación y catorce parámetros conservados

El vector físico seguirá siendo:

```text
theta_G = (If0, L0, H0, beta_f1, beta_m1, a2, a3, a4,
           PL1, PH1, PrC1, b2, b3, b4)
```

| Periodo | Transmisión | Progresión |
| --- | --- | --- |
| 2016–2018 | beta_f1, beta_m1 | PL1, PH1, PrC1 |
| 2019 | a2·beta_f1, a2·beta_m1 | b2·PL1, b2·PH1, b2·PrC1 |
| 2020–2021 | a3·beta_f1, a3·beta_m1 | b3·PL1, b3·PH1, b3·PrC1 |
| 2022–2023 | a4·beta_f1, a4·beta_m1 | b4·PL1, b4·PH1, b4·PrC1 |

Los factores son independientes respecto del primer bloque y no se acumulan. Las dos betas, las tres tasas base y los seis factores seguirán estimándose; usar valores de F2 como inicialización no los congela. Se conservan los dominios físicos no negativos de F para tasas/factores, sin techos clínicos nuevos.

La implementación futura deberá imponer los límites sobre **If0, L0 y H0 físicos**, no directamente sobre las tres coordenadas simplex secuenciales de F: sus significados dependen de las masas restantes. Dado que toda la caja propuesta satisface el balance, una parametrización admisible es `x_i=li+(ui−li)·z_i`, con `0≤z_i≤1`, para las tres CI, y el `log1p` escalado de F para las otras once coordenadas. Los z son coordenadas numéricas equivalentes, no parámetros epidemiológicos adicionales. Sf0 se calcula siempre por balance. No se recortarán trayectorias ni soluciones después de estimarlas. Esta adaptación numérica se documentará y comprobará antes de cualquier ejecución autorizada.

## 7. Datos, operador de observación y objetivo idénticos a F2

Fuentes archivadas: [observaciones y denominadores](../results/tr4_four_progression_blocks_experiment_F/run_20261110_9d6a31f4/observations_all_fit.csv), [escalas](../results/tr4_four_progression_blocks_experiment_F/run_20261110_9d6a31f4/scales.csv) y [pesos](../results/tr4_four_progression_blocks_experiment_F/run_20261110_9d6a31f4/scientific_and_effective_weights.csv).

Se conservarán 8 observaciones de HPV femenino, 8 de LSIL, 8 de HSIL y 7 de CC. CC 2016 está ausente y seguirá excluido de los residuos. No habrá datos masculinos sintéticos. Todos los años 2016–2023 participan en el ajuste descriptivo; ninguno constituye validación independiente.

| Indicador | n | Escala original en casos |
| --- | --- | --- |
| HPV_f | 8 | 17180.125 |
| LSIL | 8 | 27568.5 |
| HSIL | 8 | 4144.875 |
| CC | 7 | 3156.8571428571427 |

Pesos temporales: 1.0 en 2016–2019; 0.3 en 2020–2021; 1.5 en 2022–2023. Para cada indicador j, Wj suma sólo pesos de años observados: 7.6 para HPV/LSIL/HSIL y 6.6 para CC.

```text
r_yj = sqrt(w_y / W_j) × (predicho_yj − SICAM_yj) / escala_j
J_bal = suma de los 31 r_yj²
```

No se añadirán residuos por prevalencias, priors ni penalizaciones de cercanía a los valores centrales. La restricción es explícita en el dominio. Los cuatro acumuladores siguen siendo las integrales de los flujos originales de adquisición de HPV femenino, If→L, L→H y H→CC; las incidencias no son diferencias netas de stocks. Se conservará la multiplicación por Pob_F de cada año:

| Año | Pob_F |
| --- | --- |
| 2016 | 22604760 |
| 2017 | 22906326 |
| 2018 | 23203138 |
| 2019 | 23485575 |
| 2020 | 23738279 |
| 2021 | 23957350 |
| 2022 | 24168619 |
| 2023 | 24380849 |

## 8. Contrato numérico y comprobaciones futuras

Se preservarán `constant_population_differentiated`, vacunación `quinquenio_15_19` desde 2016, los calendarios e interpolaciones de F, eV=0.93, gamma_f=0.72, gamma_m=1.36, r_I=0.32, r_L=0.22 y las mortalidades originales. Las tasas fijas anteriores conservan sus unidades de años⁻¹ cuando corresponde; eV es adimensional.

Integración heredada: LSODA, rtol=1e-9, atol=1e-12, paso máximo 0.2 años; verificación estricta rtol=1e-11, atol=1e-14 y cuadratura independiente de flujos. Los ocho estados continúan entre años y entre bloques; sólo se reinician los cuatro acumuladores. El proveedor permanece anclado al año integrado hasta su extremo final. t=8 es el cierre de 2023 y no un nuevo periodo de 2024.

Tras aprobación, la preparación de ejecución deberá congelar semillas físicas factibles, transformaciones/escalas, hashes, presupuesto y reglas de selección **antes de evaluar trayectorias**. No se reutilizará directamente el óptimo F2 como semilla completa: sus L0/H0 quedan fuera de G. Se podrán usar sus once tasas/factores con las tres CI centrales, siempre estimando después las catorce coordenadas. Las semillas alternativas deberán pertenecer a los dominios aprobados; una elección numérica de semilla no se etiquetará como incertidumbre epidemiológica.

Como presupuesto de referencia se propone heredar F: seis inicios, etapas CI/tasas/conjunto de dimensiones 3/11/14 y máximos nfev 10/15/80; 1500 integraciones por inicio, 9000 totales y 1800 segundos de búsqueda; reserva separada de 180 integraciones y 90 segundos para comprobaciones y un Jacobiano local. TRF, pérdida lineal, ftol=xtol=1e-7 y gtol=1e-6. La escala y las diferencias finitas de las nuevas coordenadas de CI se registrarán explícitamente y respetarán ambos extremos; no se copiará a ciegas la escala del antiguo simplex. El contrato ejecutable exacto quedará documentado antes de ejecutar; esta propuesta no constituye autorización para usar el presupuesto.

Las comprobaciones previas de la implementación incluirán: catorce parámetros; extremos y centros de los dominios; balance y no negatividad; Cf0/Im0/Vf0 fijos; igualdad del proveedor F a iguales parámetros físicos; saltos de 2019/2020/2022; factores no acumulativos; 31 residuos idénticos; acumuladores y continuidad; precisión estricta; restricciones en diferencias finitas; contadores completos incluso en fallos. Las pruebas que integren ecuaciones también esperarán autorización y consumirán el presupuesto correspondiente. Hasta ahora sólo se verificó aritmética de las CI.

Se conservará el criterio de F: candidatos admisibles y verificados estrictamente, preferencia por convergencia conjunta, después menor J_bal estricto y orden de semillas para empates. Si no hay convergencia conjunta, se identificará al mejor candidato admisible como provisional. No se seleccionará por cercanía al centro ni se ampliarán dominios o presupuestos para mejorar el resultado observado.

## 9. Comparaciones y criterios de interpretación previstos

Las referencias se leerán de sus archivos congelados y no se recalibrarán:

| Referencia | Restricción de CI | Progresiones | J_bal archivado |
| --- | --- | --- | --- |
| F1 | If0/L0/H0 libres con no negatividad y balance | Cuatro bloques | 0.042540690720440824 |
| F2 | Sólo If0 entre 0.021 y 0.028 | Cuatro bloques | 0.15308835184301736 |
| E2 | Sólo If0 entre 0.021 y 0.028 | Un cambio desde 2019, común a años posteriores | 0.46667902466074135 |

F1: `G:\Mi unidad\4 - Simulación\Python_HPV\results\tr4_four_progression_blocks_experiment_F\run_20261110_9d6a31f4\F1`.

F2: `G:\Mi unidad\4 - Simulación\Python_HPV\results\tr4_four_progression_blocks_experiment_F\run_20261110_9d6a31f4\F2`.

E2: `G:\Mi unidad\4 - Simulación\Python_HPV\results\tr4_four_transmission_blocks_experiment_E\run_20261110_4f29c8d6\E2`.

Se informarán J_bal y sus aportes por indicador/periodo; diferencias absolutas y relativas frente a cada referencia; RMSE, MAE y MAPE; errores anuales; 27 cambios interanuales comparables por modelo; caída de 2020 y recuperaciones; las ocho CI; distancia a límites físicos y restricciones activas; tasas por bloque, probabilidades anuales con riesgos competitivos; prevalencia masculina, vacunadas, susceptibles efectivos y fuerzas de infección; compensaciones CI–progresiones y transmisión; variación entre inicios y un Jacobiano local 31×14 con diferencias factibles.

Un Jacobiano de rango numérico completo no acredita identificabilidad epidemiológica ni proporciona intervalos de confianza. Las restricciones activas requieren una interpretación de frontera, especialmente cuando los dominios de L/H son estrechos. La salida deberá distinguir ajuste descriptivo, factibilidad numérica y aceptación epidemiológica.

En términos de familias factibles, G está contenido en F2 y F2 en F1; a igualdad de función objetivo, los ínfimos globales satisfacen `inf J_F1 ≤ inf J_F2 ≤ inf J_G`. Los candidatos archivados son resultados de búsquedas locales: esa relación no obliga a ordenar sus pérdidas numéricas frente a un futuro candidato G. E2 y G no tienen una relación de inclusión directa por combinar restricciones de CI y flexibilidades temporales distintas. Un mal ajuste local de G no demostraría imposibilidad global ni falsedad de las referencias.

«Sin deterioro excesivo» no tiene un umbral numérico autorizado en la solicitud. Se reportará el coste de las restricciones con sus discrepancias por indicador; no se inventará un porcentaje de aceptación ni se declarará compatible todo candidato que cumpla las cotas. La aprobación de dominios tampoco aprobará automáticamente las progresiones, la prevalencia masculina o los estados vacunales resultantes.

## 10. Entregables de esta fase y posteriores

**Único archivo creado en esta fase:**

```text
G:\Mi unidad\4 - Simulación\Python_HPV\docs\tr4_joint_epidemiological_CI_experiment_G_protocol.md
```

Para abrirlo en VS Code: Ctrl+P, pegar la ruta anterior y Enter; Ctrl+Shift+V abre la vista previa Markdown.

**No se han generado resultados ni PNG de G.** Los resultados, tablas, implementación y figuras quedan para la fase autorizada. Destinos previstos, aún no creados por esta preparación:

```text
G:\Mi unidad\4 - Simulación\Python_HPV\docs\tr4_joint_epidemiological_CI_experiment_G_results.md
G:\Mi unidad\4 - Simulación\Python_HPV\results\tr4_joint_epidemiological_CI_experiment_G\
```

La ejecución futura utilizará un subdirectorio nuevo e identificable, sin sobrescribir resultados. Su informe deberá enumerar las rutas efectivamente creadas y los nombres exactos de los PNG de incidencias frente a SICAM, cambios anuales, acumulaciones, ocho estados, transmisión/progresión por bloques, fuerzas de infección, probabilidades de progresión, vacunadas y comparación de CI con los dominios. Cada figura omitida o fallida se declarará expresamente; no se presenta aquí ningún nombre previsto como archivo ya generado.

Las verificaciones de esta preparación fueron: lectura de los valores por defecto mediante AST sin importar ejecutores; multiplicaciones y balances mediante aritmética decimal; pertenencia de los tres centros; no negatividad y suma por sexo en los ocho vértices; contraste del estado central con `central_seed_source.json`; lectura de las 31 observaciones, escalas y contrato F; conservación de las fuentes inspeccionadas. Cero simulaciones, cero optimizaciones y cero cambios en datos, ecuaciones o código de producción.

Huellas de referencia para reproducir la propuesta:

| Archivo | SHA-256 |
| --- | --- |
| `src/hpv/parameters/initial_conditions.py` | `bb3e4b87d1ce5533dc2a45963ba6ba32d4358fd12e46eea9cebf518b16ad20da` |
| `src/hpv/models/tr4/four_progression_blocks_experiment_F.py` | `48001f7edc610f5e7b5547e80323c567ac13ad6a8a1cef92be48e9e5f86dbf9b` |
| `results/tr4_four_progression_blocks_experiment_F/run_20261110_9d6a31f4/execution_contract.json` | `444f2fda0ce848b319cf6ef18387d5ffad03672b8836b205d890dfff92bf99b9` |
| `results/tr4_four_progression_blocks_experiment_F/run_20261110_9d6a31f4/observations_all_fit.csv` | `7b5bbd5d2a9b88779f3915dc8cb748c1fbdabab3e90377c5a1a6dacee8dcf90e` |
| `results/tr4_four_progression_blocks_experiment_F/run_20261110_9d6a31f4/scales.csv` | `cf4dd323fe97c734e2967ec4740df47c227b9b63d43e340afd29642b577ecc59` |

## 11. Decisión pendiente y detención

Se solicita aprobar o corregir conjuntamente:

1. **0.021≤If0≤0.028**, exclusivamente bajo la interpretación condicionada de If autorizada para E2/F2.
2. **0.0053856≤L0≤0.0072336**, manteniendo fija en 0.0528 la prevalencia general LSIL.
3. **0.0005911≤H0≤0.0008556**, manteniendo fija en 0.0023 la prevalencia general HSIL.

La aprobación debe conservar explícitamente la interpretación de sensibilidad condicionada, la falta de cobertura estadística conjunta y las incertidumbres no propagadas. Si alguno de esos supuestos no es aceptado, G permanecerá detenido hasta disponer de una decisión o evidencia compatible; no se reemplazará por un intervalo arbitrario.

La detención responde a la instrucción expresa de la investigadora: **«No ejecutar todavía la calibración hasta presentar el protocolo y recibir autorización de la investigadora para los dominios finales»**. Esta entrega no autoriza ninguna calibración. Se preservan E2, F1, F2, el diagnóstico previo, las fuentes centralizadas, MATLAB, Tr6 y Tr8.
