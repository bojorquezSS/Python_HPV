# CP1: registro suplementario de aprobaci?n documental

Fecha: **05/11/2026**, America/Hermosillo. Estado: **20 decisiones aprobadas exclusivamente en su alcance documental directo**, por instrucci?n expresa del usuario en esta conversaci?n. ?nico archivo nuevo: este registro. No se cambia el estado archivado de las propuestas ni las marcas de autorizaci?n de los ?ndices anteriores.

## 1. Autoridad, alcance y fuentes

La instrucci?n del usuario autoriza ?exclusivamente las propuestas clasificadas como aprobaci?n documental directa, dentro de sus l?mites expresos? del [informe CP1](../historical_correction_CP1_2026-11-04/informe.md). Este registro materializa esa aprobaci?n en un documento adicional: no reescribe CP1, C0, B0 o B2.1?B2.5 ni constituye aprobaci?n retroactiva de las modificaciones descritas.

La aprobaci?n permite conservar relaciones hist?ricas, distinguir versiones y se?alar inconsistencias de etiquetas. **No constituye aprobaci?n cient?fica de valores, ecuaciones, par?metros, calendarios, referencias bibliogr?ficas ni cambios ejecutables.** Tampoco autoriza editar comentarios de producci?n, comparadores AST, pruebas o manifiestos, ni restaurar los siete comentarios.

Se distinguen dos actos: conservar una afirmaci?n atribuida a su fuente y etapa, y adoptarla como especificaci?n cient?fica vigente. Se aprueba el primero y las aclaraciones descriptivas expresamente limitadas que siguen; el segundo permanece fuera de esta aprobaci?n. Las afirmaciones sobre c?digo actual son descripciones del endpoint documentado en CP1, no instrucciones para cambiarlo ni garant?as universales.

Las referencias S01?S19 de la secci?n 7 identifican por ruta y SHA-256 las fuentes de las decisiones. R1 es el fixture de reorganizaci?n de CI; R2, `waning_month61`; R3, `waning_scientific_20261028`. ?Actual? se refiere al contenido observado en CP1 y vuelto a identificar por hash en este registro. Los hashes calculados aqu? son identificadores documentales, **no nuevos valores esperados para las pruebas**.

## 2. Registro individual D-C01?D-C07

Todas las filas tienen estado **aprobada documentalmente**, con las exclusiones particulares indicadas. Las l?neas son coordenadas de las fuentes conservadas, no nuevas ubicaciones donde se deban insertar comentarios. El texto entre comillas de c?digo conserva literalmente cada token hist?rico.

| Decisi?n y evidencia hist?rica original | Etapa y referencias | Aclaraci?n documental aprobada | L?mites y pendientes cient?ficos |
|---|---|---|---|
| **D-C01** ? `# OJO REVIZAR UBICACI?N DE ESTA CI.`; l?nea 460 de `before/parameters_demography.py.txt`, antes de la cohorte femenina y `CI_Vf` | R1 antes del traslado; S05. Constructor observado: S08 | El aviso pertenece al antecedente arquitect?nico del traslado. La CI femenina vacunada se construye en el m?dulo central de condiciones iniciales | No convertir el aviso en un TODO cient?fico vigente, ni afirmar que el valor previo fuese incorrecto. No se restaura el comentario ni se declara recuperado E01/E28. |
| **D-C02** ? `# Programa masculino no introducido hasta 2025.`; l?nea 464 del mismo archivo, junto a `pm["CI_Vm"] = initial_male_vaccinated` | R1 antes del traslado: S05; escenarios de l?nea base: S15/S19 | Se conserva ?2025? como afirmaci?n del snapshot. El comentario de CI no determina todos los calendarios; la l?nea base incluye escenarios con vacunaci?n masculina desde 2024 | **Calendario masculino 2024/2025 pendiente con el asesor.** No adoptar ninguno como fecha de pol?tica real o calendario cient?fico del estudio ni cambiar tasas/CI. |
| **D-C03** ? `# escala100milH: 100,000 habitantes.`; l?nea 30 de `before/parameters_transmission.py.txt`, junto a `SCALE_100K = 1e5` | R1 antes del traslado: S06; operaciones observadas: S09 | Se conserva la relaci?n de la etiqueta con la constante por 100 000; los pasos de c?lculo y la presentaci?n tienen esa escala donde se indica, y los estados conservan su escala propia | No certifica el denominador poblacional como cient?ficamente adecuado ni exige normalizar totales a uno. No cambia ninguna operaci?n/unidad. Prevalencias y referencias siguen pendientes cuando se pretenda validarlas cient?ficamente. |
| **D-C04** ? `# 2016 R344 y 341; 2017-2023 - R442.`; l?nea 32 del mismo archivo, antes de `_OBSERVED_COUNTS` | R1 antes del traslado: S06; comparaci?n MATLAB: D-MAT01/S16 | Se conservan los c?digos originales, incluido `341` sin prefijo. La fuente MATLAB de trabajo escribe `R341`; se registra como aclaraci?n textual de procedencia | No acredita la identidad, contenido o pertinencia bibliogr?fica de R341/R344/R442. **Referencias y su uso cient?fico pendientes con el asesor**; no se sustituyen datos/a?os. |
| **D-C05** ? `# ?Normalizar? No (comentario original; se conserva la operaci?n).`; l?nea 134 de `before/parameters_transmission.py.txt`, paso 3 | R1 antes del traslado: S06; recorrido observado: S09 | La frase se conserva como historia junto al c?lculo real: tasa por 100 000 y posterior divisi?n por la escala. ?No? no ordena renormalizar estados ni eliminar divisiones | **Interpretaci?n cient?fica de ?normalizar? pendiente con el asesor.** No adopta una nueva hip?tesis ni una obligaci?n N=1; no simplifica operaciones. |
| **D-C06** ? `# Mantener ambas operaciones, sin simplificar el recorrido num?rico.`; l?nea 135 del mismo archivo | R1 antes del traslado: S06; dos operaciones: S09 | Se conserva la advertencia: equivalencia algebraica no garantiza identidad de redondeo. Se describe el recorrido num?rico existente sin proponer simplificaciones | No permite cambiar operaciones, precisi?n, tolerancias o resultados esperados. No implica una nueva validaci?n num?rica ejecutada en esta etapa. |
| **D-C07** ? `# N0_z y vacunaci?n proceden de demography; infecci?n de transmission.`; l?nea 215 de `before/parameters_progression.py.txt`, entrada del constructor CI | R1 antes del traslado: S07; interfaz central observada: S08 | Se separa procedencia hist?rica de arquitectura actual: el constructor central recibe demograf?a/conteos y prevalencias de infecci?n como entradas; cada modelo adapta compartimentos | No presentar el mapa de imports anterior como vigente. No acredita continuidad completa de los m?dulos E ni aprueba cient?ficamente las entradas. |

La conservaci?n documental aprobada **no satisface por s? sola la preservaci?n literal exigida por M02.a**. El m?todo y su identificador hist?rico siguen pendientes. Cualquier restauraci?n en producci?n o reformulaci?n de su contrato queda sin autorizaci?n.

## 3. Registro individual D-A1?D-A3

La identidad de cada par se fija por los dos hashes de la tabla posterior, el libro R1 `python/<ruta>/after_sha256` y el ?ndice B0 (S03/S04). `after` es la etapa de la expectativa exacta; el directorio donde se recuper? el contenido no reconstruye por s? solo una cronolog?a.

### D-A1 ? relaci?n documental de `data/inputs.py`

**Evidencia original:** comentario `# K hist?ricas mensuales para las curvas originales; distintas del ajuste actual que produce omega.` en el respaldo R2. **Endpoint observado:** `# Referencia hist?rica mensual conservada para comparaci?n expl?cita; recalculate no la utiliza.` Se conservan ambos textos y la entrada `legacy_K_monthly` con su llamada.

**Aclaraci?n aprobada:** el delta del par A1 es documental. La selecci?n operativa de K no se cambia en este archivo; el cambio de `data/recalculate.py` pertenece a un tramo C separado. Referencias: S01/S03/S04 y respaldo de la tabla de hashes.

**L?mite:** no aprueba el cambio cient?fico de K ni todo el m?dulo de rec?lculo, no iguala bytes ni resuelve M04.b/G3. Se mantiene pendiente C2 y su revisi?n cient?fica.

### D-A2 ? alcance declarado en `data/__init__.py`

**Evidencia original:** H2 contiene el docstring anterior sin la ampliaci?n. El endpoint ampl?a ?Alcance epidemiol?gico declarado por la investigadora?: poblaci?n de referencia 15?49 a?os y genotipo de inter?s HPV16, con la cautela de que no verifica cada serie y no demuestra que todos los conteos est?n filtrados a HPV16. Los textos completos se conservan en H2 y en el endpoint identificado por hash; no se reemplazan por una par?frasis como evidencia primaria.

**Aclaraci?n aprobada:** se conserva esa ampliaci?n como declaraci?n de alcance atribuida y limitada; importaciones y exportaciones ejecutables del par permanecen id?nticas bajo la comparaci?n auditada. Referencias: S01/S03/S04 y H2 de la tabla.

**L?mite:** no certifica representatividad de todas las entradas, filtrado HPV16 ni adecuaci?n de poblaci?n/prevalencias. Eso requiere evidencia por serie y revisi?n con el asesor. No modifica M04.b ni transforma E02 de `parameters/__init__.py` en A.

### D-A3 ? descripci?n hist?rica y ampliada del paquete Tr0

**Evidencia original H1:** `Tr0 migration: explicit equations and Euler?Maruyama, no diagnostics/plots.` El endpoint documenta m?dulos, diagn?sticos, visualizaci?n y coordinaci?n y declara que la inicializaci?n no ejecuta esos procedimientos. Se preservan ?ntegros ambos docstrings en sus archivos.

**Aclaraci?n aprobada:** ?no diagnostics/plots? describe una entrega hist?rica, no una prohibici?n permanente de incorporar m?dulos. Ambos archivos solo contienen documentaci?n; sus AST sin docstrings son vac?os. Referencias: S01/S03/S04 y H1 de la tabla.

**L?mite:** no valida R0, figuras, simulaci?n o ciencia de Tr0 ni resuelve el conjunto M03.a. No aprueba ninguna diferencia de otros archivos o etapas.

### Hashes de los tres pares y respaldos exactos

| Decisi?n / archivo | Respaldo exacto y procedencia | SHA-256 hist?rico | SHA-256 del endpoint | Bytes hist?rico / endpoint |
|---|---|---|---|---:|
| D-A1 / `src/hpv/data/inputs.py` | [tests/fixtures/waning_month61/before_python/data/inputs.py](../../tests/fixtures/waning_month61/before_python/data/inputs.py); origen: `R2 ya archivado` | `eaca031ab49bb9ca33ead432b5834ea728bd28ce87e56aec831d92a44879b261` | `2bcb8232e44c0b1530628a2a3451eba7e174aec53c48666738d037b6692cc15e` | 8660 / 8659 |
| D-A2 / `src/hpv/data/__init__.py` | [tests/fixtures/revision_evidence/H2.py.txt](../../tests/fixtures/revision_evidence/H2.py.txt); origen: `C:/Users/bojor/AppData/Roaming/Code/User/History/-3874ec08/h1ae.py` | `4966dbc10726bae9d3c1fe0ed8de468b34f85ac14db1237f1a7b3e4604e23ccb` | `47246914f0a7689da20c4e1c9610ff783dc40ab2ef3ff98c27284eda02dcf12d` | 1421 / 2088 |
| D-A3 / `src/hpv/models/tr0/__init__.py` | [tests/fixtures/revision_evidence/H1.py.txt](../../tests/fixtures/revision_evidence/H1.py.txt); origen: `C:/Users/bojor/AppData/Roaming/Code/User/History/17d4fb9b/t1Yk.py` | `27a5fd460bb8e56e83c4be521e5e4ceb010ddcecfde60066f41948a5e633e7a5` | `e82c69de50c5a1de637edbebf20faa21aedc781a1010aaa77085e4ff46f206bf` | 85 / 836 |

La comparaci?n AST citada es la de CP1/B0: excluye solo docstrings iniciales y comentarios, mantiene operaciones/firmas/constantes y no afirma identidad de `__doc__` o introspecci?n. En esta aprobaci?n se comprobaron bytes y hashes, sin repetir evaluadores ni modificar comparadores hist?ricos. Aprobar la anotaci?n de una relaci?n documental **no autoriza a actualizar un hash esperado**.

## 4. Registro individual D-MAT01?D-MAT02

### D-MAT01 ? relaci?n documental del script demogr?fico

**Etapa y evidencia:** captura del manifiesto demogr?fico S16 frente al trabajo identificado en CP1. Captura: `tests/fixtures/demography/main_BD_ParamRev2016_2040.m.txt`; trabajo: `Matlab/9 - Parametrizaci?n Revisada/main_BD_ParamRev2016_2040.m`. Sus hashes se conservan abajo.

**Textos hist?ricos y aclaraciones aprobadas**, sin editar ninguna fuente:

| L?nea de captura | Evidencia original | Trabajo observado / aclaraci?n documental aprobada |
|---:|---|---|
| 148 | `33988771  % 20222648` | `33988771  % 2022`: correcci?n textual del r?tulo, con conteo intacto. |
| 654 | `% 2016 R344 y 341; 2017-2023 - R442` | `% 2016 R344 y R341; 2017-2023 - R442`: aclaraci?n de identificador, sin validaci?n bibliogr?fica. |
| 1006 | Encabezado de infecci?n con prevalencia femenina 2,4 % | Se a?ade ?Prevalencia masculina: 5.0 %.? al encabezado pertinente; no se cambian `0.024` ni `0.05`. |
| 1010 | Encabezado de lesiones cervicales que inclu?a ?Prevalencia masculina: 5.0 %.? | Se retira esa asociaci?n textual del encabezado de lesiones. Los textos completos quedan preservados en ambas fuentes. |

**Aclaraci?n aprobada:** distinguir H de la captura exacta y T de la relaci?n documental con el trabajo mutable, limitada a esos segmentos. **L?mites:** no a?ade un cuarto A Python, no adopta prevalencias/referencias como cient?ficamente v?lidas, no modifica M01.a/M05.g/W1/M13.d ni sus guardas y excepciones. Las referencias y prevalencias siguen sujetas a revisi?n con el asesor.

### D-MAT02 ? inventario de versiones y exclusi?n de HPV18 ejecutable

**Etapa y evidencia:** tres capturas cient?ficas R3, S17, frente a los scripts de trabajo de `Matlab/4 - Perdida de inmunidad/`. `Decaimiento_D_Anticuerpos.m` y `BD_param.m` coinciden por bytes en estos pares. La captura de `CaidaDeAnticuerpos.m` usa `protect.alpha.A18/B18/C18/D18`; el trabajo usa `protect.alpha1` en cuatro cruces y a?ade cuatro llamadas activas de gr?ficas HPV18.

**Aclaraci?n aprobada:** registrar la identidad de los dos primeros scripts y la existencia de esa diferencia **ejecutable** en el tercero; atribuir a la captura el pendiente antiguo sobre `protect.alpha` no definido. **L?mites:** no calificar HPV18 como documental, no aprobar umbral, llamadas ni resultados, no certificar ejecuci?n MATLAB, no crear C4 ni resolver M15.a. MATLAB HPV18 permanece expresamente pendiente de revisi?n con el asesor y autorizaci?n/validaci?n separadas. La identidad de dos fuentes no valida la tercera.

| Par | SHA-256 captura | SHA-256 trabajo identificado | Bytes captura / trabajo |
|---|---|---|---:|
| Demograf?a | `9fbf82174343751089e2e53b5fab78d06ff39f02e4dc3f7f24f4e3dbc8e86209` | `721f50f0456587ba375d22cfa0a47f1a7d697b9a525d2cb1be80cb25631a8c21` | 33156 / 33154 |
| R3 `Decaimiento_D_Anticuerpos.m` | `ff043e19e4e4e03c3c551f842386bb100c14b120e765d5cde83cd5a06a9d4091` | `ff043e19e4e4e03c3c551f842386bb100c14b120e765d5cde83cd5a06a9d4091` | 8016 / 8016 |
| R3 `BD_param.m` | `809c4ebd60d96682d1375049f561a39bfba1ed53d4afc3c49a621a0ad3873cc6` | `809c4ebd60d96682d1375049f561a39bfba1ed53d4afc3c49a621a0ad3873cc6` | 1711 / 1711 |
| R3 `CaidaDeAnticuerpos.m` | `c51249da78f660026b6cbf4beb918c7e3661487f4c6e86c70bc834c09cd701c8` | `f64d7bc9ff6bd5f9edec12288d29d10980b235e7af25417304a6245eb308a683` | 4896 / 5350 |

Las capturas R3 est?n directamente bajo `tests/fixtures/waning_scientific_20261028/`; las rutas de trabajo originales figuran en S16/S17. Estos pares no se confunden con los `before/matlab` de otras etapas.

## 5. Registro individual D-CI01?D-CI02

| Decisi?n / evidencia original | Etapa y referencias | Aclaraci?n documental aprobada | L?mites y pendientes |
|---|---|---|---|
| **D-CI01** ? S08:58, `CI_Im: float = 0.05`, comentario ?Mujeres infectadas: [2.4 % (IC 95 %: 2.1?2.8)] - R523 (Mundial)? | Constructor observado en CP1, no versi?n hist?rica E recuperada. S08:16 y S08:96 se?alan hombres, 5,0 % e IC 4,0?7,0 | Se registra que la etiqueta de la firma es discordante con el campo masculino y su valor existente. El comentario no determina el par?metro | No editar etiqueta ni cambiar `0.05`; no certificar prevalencia/IC/R523. **Prevalencias y referencias pendientes con el asesor.** |
| **D-CI02** ? S08:66, `prevalence_C_100k=60`, comentario ?HSIL general: 0.23% - R522? | Mismo endpoint. S08:92 usa `hpv16_C * prevalence_C_100k / SCALE_100K` y etiqueta CC 60/100 000, R520 | Se registra que la etiqueta HSIL no describe el campo utilizado para CC; se conserva valor, operaci?n y atribuci?n existente | No editar etiqueta ni cambiar `60`, f?rmulas o CI. No certificar R520/R522 ni adecuaci?n de prevalencias; pendiente con el asesor. |

La aprobaci?n establece la anotaci?n de inconsistencias internas; no decide qu? prevalencias deben usarse en el estudio ni crea una autorizaci?n de correcci?n de producci?n. Se preservan las referencias bibliogr?ficas tal como aparecen, sin afirmar haber consultado sus publicaciones.

## 6. Registro individual D-V01?D-V06

Las citas abreviadas identifican pasajes; los textos ?ntegros permanecen en S10/S11/S12 y est?n fijados por sus hashes en la secci?n 7. No se reemplazan los documentos anteriores ni se incorporan n?meros recalculados.

| Decisi?n y evidencia original | Versi?n / referencias | Aclaraci?n documental aprobada | L?mites y asuntos cient?ficos pendientes |
|---|---|---|---|
| **D-V01** ? S10:139?142: ?Esta rama preserva las celdas cruzadas del c?digo original?, con B18/D18 centrales procedentes de B16/D16; listado de pruebas S10:228 ?incluidas celdas cruzadas? | Descripci?n de la etapa anterior de matrices frente a correcci?n por genotipo documentada en S11/R3 | Se atribuyen esos pasajes a la etapa hist?rica cruzada y se remite a la correcci?n por genotipo de otra versi?n, conservando ambas descripciones | No adopta ni revierte matrices ni valida todas las selecciones actuales. La versi?n cient?fica a adoptar sigue pendiente; no se aprueban C1?C3. |
| **D-V02** ? S10:163?164 presenta A16 `0.1049050070589741` y B16 `0.1967471761661783` a?o?? como ?resultados actuales? | Valores registrados en la entrega S10: rama matriz A16/B16, central al 1 %. Sus datos/calendario deben leerse con la etapa que los produjo | Se conservan los n?meros como valores de esa entrega y se limita temporalmente ?actuales?; no se sustituyen por otros | No se certifica que sean los valores vigentes de un ajuste posterior. Si la atribuci?n completa de entradas no est? demostrada, se mantiene esa limitaci?n; no se inventa. Nuevos valores/selecci?n cient?fica requieren revisi?n con el asesor. |
| **D-V03** ? S11, ?Pendiente expl?cito?: cuatro accesos `protect.alpha.A18/B18/C18/D18` no definidos y propuesta de comentar l?neas, ?No se aplic?? | Captura R3; trabajo posterior con `alpha1` y llamadas activas, D-MAT02 | Se atribuye el pendiente antiguo a la captura, y se documenta por separado la diferencia del trabajo sin nueva ejecuci?n certificada | No aplicar la propuesta antigua de comentar instrucciones ni aprobar el cambio ejecutable posterior. **MATLAB HPV18 pendiente con el asesor.** |
| **D-V04** ? S12/S11: K hist?rica almacenada frente a ajuste; mes 61 frente a mes 60; C16 17891/17861; matrices y origen temporal | Versiones hist?rica, month61 y correcci?n cient?fica; R2/R3 | Se separan las etapas en la tabla siguiente; se distinguen K mensual, omega anual y cruce gr?fico desde mes 7, con sus atribuciones existentes | No usar referencias de etapas distintas como intercambiables ni convertir el cruce gr?fico en una nueva omega. Adopci?n cient?fica de entradas/umbrales sigue pendiente. |
| **D-V05** ? S10: alcance ?Tr8 queda fuera?, ?pendiente de elegir omega? y l?mites de entrega/CI | Entrega Tr6 anterior frente a documentaci?n posterior S18 y l?nea base S15/S19 | Se conserva el alcance hist?rico y se enlazan las entregas posteriores, sin tratar el texto anterior como descripci?n exhaustiva del estado posterior | No elegir omega predeterminada, no modificar CI ni afirmar aprobaci?n cient?fica universal de la l?nea base. No recuperar continuidad E mediante enlaces. |
| **D-V06** ? S10/S11: frases sobre conservaci?n e identidad de ecuaciones sin delimitar siempre intervenci?n/modo | Entregas de correcciones y versiones demogr?ficas posteriores S18/B2.5 S13 | Se describen por separado los tres contratos demogr?ficos ya documentados; ?id?nticas? se atribuye a la intervenci?n y etapa donde se escribi?. Conservar total inicial no exige total uno; Nm de Tr8 incluye Vm | No cambiar J_d/J_df, ingresos, CI o pol?ticas `matlab_original`/`population_consistent`. La elecci?n cient?fica del modo sigue pendiente; no constituye aprobaci?n de ecuaciones/calendarios. |

### Separaci?n de etapas aprobada documentalmente para D-V04

| Etapa conservada | Evidencia / descripci?n atribuida | L?mite |
|---|---|---|
| Hist?rica | Fuentes y MAT hist?ricos conservan K almacenada y sus datos/calendario propios | No identificar autom?ticamente K almacenada con K de un nuevo ajuste. |
| Month61 (R2) | A/C ajustan [7,21,48,61]; B/D [7,21,48]. El booster en mes 60 no convierte la observaci?n final en mes 60. La etapa a?n contiene C16=17891 y sustituciones cruzadas de matrices | Se describe la etapa, no se aprueban esas entradas. Cambio de fuente K de curvas pertenece a C2. |
| Correcci?n cient?fica (R3) | C16=17861; celdas B18/D18 por su propio genotipo; curvas con origen mes 7. S11 distingue t_star del ajuste y t_cross gr?fico | Se preservan MAT/Decimal de esta versi?n sin extender su validaci?n al bloque HPV18 no ejecutado entonces. |
| Trabajo MATLAB posterior | D-MAT02: `protect.alpha1` y cuatro llamadas HPV18 activas | Se registra existencia de c?digo, no ejecuci?n v?lida ni aprobaci?n de umbral. |

### Descripci?n de contratos existentes aprobada para D-V06

Seg?n S18/B2.5, `original` conserva ingresos A_f/A_m y egreso CC J_d; no exige poblaci?n constante. `constant_population` compensa con J_df Nf/J_dm Nm y usa J_df para el egreso de CC. `constant_population_differentiated` compensa con J_df(Nf?Cf)+J_d Cf y J_dm Nm, manteniendo J_d en CC. En Tr8 Nm incluye Sm+Vm+Im; Tr6 no tiene Vm. Estos son contratos atribuidos al estado documentado, **no aprobaci?n cient?fica nueva ni correcci?n**. Las pol?ticas CI existentes conservan su tratamiento de Vm inicial positivo, aunque el total efectivo no sea uno.

## 7. Referencias fijadas por hash

Los SHA-256 siguientes se calcularon mediante lectura de archivos para identificar las fuentes del registro. Ning?n manifiesto ni resultado anterior se edita. Las referencias enlazan archivos conservados; sus valores no se incorporan a ninguna lista de aceptaci?n de pruebas.

| Ref. | Archivo | SHA-256 observado |
|---|---|---|
| S01 | [docs\historical_correction_CP1_2026-11-04\informe.md](../../docs\historical_correction_CP1_2026-11-04\informe.md) | `c141fe1e6ab8120eb29309fb9b120ed994ee2e80f6aee76fbbc637da00dd04a9` |
| S02 | [docs/historical_correction_plan_2026-11-04/informe.md](../../docs/historical_correction_plan_2026-11-04/informe.md) | `240044a5c5bf513b69aa19557cb1d77b97fc923e863dc5424abc6ae966b4b3da` |
| S03 | [tests/fixtures/revision_evidence/index.v1.json](../../tests/fixtures/revision_evidence/index.v1.json) | `2f575e0e9aaedb92214912d884ea9f5b8bf15214ccfaf7022c1dfe9c43348829` |
| S04 | [tests/fixtures/initial_conditions_reorganization/source_lineage.json](../../tests/fixtures/initial_conditions_reorganization/source_lineage.json) | `9bd25ec9cd63f55dff7b560403fcd7a5e2c9ab11f81bd46557258839ce6bfe2a` |
| S05 | [tests/fixtures/initial_conditions_reorganization/before/parameters_demography.py.txt](../../tests/fixtures/initial_conditions_reorganization/before/parameters_demography.py.txt) | `25e7daddc8840dbefad9a6fcfce26d86000c0dd741c8685e3175a227e92bf3d1` |
| S06 | [tests/fixtures/initial_conditions_reorganization/before/parameters_transmission.py.txt](../../tests/fixtures/initial_conditions_reorganization/before/parameters_transmission.py.txt) | `b982e2f78b0108c0794289182e669050c88ab1dab4610bf169c00f2a1540f241` |
| S07 | [tests/fixtures/initial_conditions_reorganization/before/parameters_progression.py.txt](../../tests/fixtures/initial_conditions_reorganization/before/parameters_progression.py.txt) | `10c6c960660690fa1d2cfc2d549c9129508cccb9d475e0133e4ae746b775abe9` |
| S08 | [src/hpv/parameters/initial_conditions.py](../../src/hpv/parameters/initial_conditions.py) | `bb3e4b87d1ce5533dc2a45963ba6ba32d4358fd12e46eea9cebf518b16ad20da` |
| S09 | [src/hpv/parameters/transmission.py](../../src/hpv/parameters/transmission.py) | `4feb6945aae4b448d2f809cf183493411dab531410ea90dba040c01741a8809c` |
| S10 | [docs/tr6_formulation.md](../../docs/tr6_formulation.md) | `ad64c5e530ac9b5efe709007493d5c9c2f9a0c19894b0ada813baf756ef7cb96` |
| S11 | [docs/waning_scientific_corrections.md](../../docs/waning_scientific_corrections.md) | `f279cac440577643e66018c899b2b613f7175a63589b60a1d692a7c3c0649f64` |
| S12 | [docs/waning_month61.md](../../docs/waning_month61.md) | `4bc1e3a63c9126ff4c517077e3f4a7d071e2677ced5dd582415379cd3d0a6365` |
| S13 | [docs/test_separation_2D2C_B2_5_2026-11-04/final/results.json](../../docs/test_separation_2D2C_B2_5_2026-11-04/final/results.json) | `4647c93c634249911151ac66eb05cad287459ff1bebb7a09de195e4338976de5` |
| S14 | [docs/test_separation_2D2C_B2_5_2026-11-04/final/comparison.json](../../docs/test_separation_2D2C_B2_5_2026-11-04/final/comparison.json) | `6b6a8832e7d76ffd348cc1403ad8dbd1b9fbacda382b747ab6b4143bb231df6d` |
| S15 | [docs/baseline_tr6_tr8_2026-11-03/manifest.json](../../docs/baseline_tr6_tr8_2026-11-03/manifest.json) | `84fbf05dcb1e1f498c62a98f21c5eb9c3f56f88dec1c776cf2742f7a73a743e3` |
| S16 | [tests/fixtures/demography/manifest.json](../../tests/fixtures/demography/manifest.json) | `cd5d09935df133d26675a1b9773e6bffb09a1bf5ef983deae6ac9f55cd02e4fb` |
| S17 | [tests/fixtures/waning_scientific_20261028/sources_manifest.json](../../tests/fixtures/waning_scientific_20261028/sources_manifest.json) | `a2201580a72e211f8bd2032db124ea4636d0466699d1f300ff90247e06c9df94` |
| S18 | [docs/constant_population_differentiated_2026-11-03/informe.md](../../docs/constant_population_differentiated_2026-11-03/informe.md) | `4aa5fb05dc677a1b9b4815295c28449cdbc68639c88f38e2d790af4b977c0c85` |
| S19 | [docs/baseline_tr6_tr8_2026-11-03/verification.json](../../docs/baseline_tr6_tr8_2026-11-03/verification.json) | `d547f1a28617f1022d8fd60c2cbe9c0f7dfbfd766858afb2b04894483d406ab8` |

El origen de la aprobaci?n es la instrucci?n expl?cita del usuario de esta conversaci?n, fechada 05/11/2026; este informe no atribuye a un hash ni a un campo narrativo de un manifiesto la autoridad de aprobar. Los campos `authorization=not_established` y los estados de los expedientes anteriores conservan su significado hist?rico y no se actualizan. Esta autorizaci?n documental suplementaria se aplica ?nicamente a las 20 decisiones aqu? delimitadas.

## 8. Pendientes y preservaci?n de contratos

Permanecen pendientes de revisi?n con el asesor:

- Calendario masculino 2024/2025 y qu? escenario describe el estudio.
- Interpretaci?n cient?fica de la normalizaci?n y adecuaci?n de denominadores.
- Prevalencias, intervalos, representatividad poblacional/HPV16 y referencias bibliogr?ficas.
- **C1**, cambio de metadatos cient?ficos en `data/provenance.py`; **C2**, fuente operativa de K en `data/recalculate.py`; **C3**, J_d con muC y otros deltas de `models/tr6/parameters.py`. Su documentaci?n no equivale a aprobaci?n formal de esos tramos completos.
- MATLAB HPV18: umbral, cambios ejecutables, representaci?n y validaci?n aislada futura.

Se conservan **A=3, C=3 y E=28**. No se recuperan fuentes E por adoptar aclaraciones, no se crea B/D ni se a?ade un A/C por analog?a. Los **26 identificadores hist?ricos siguen pendientes**, incluidos los enlaces originales de M03/M17 expandidos por pilotos. Ning?n m?todo, punto o expectativa se resuelve por este registro; 18 m?todos, 55 puntos y 609 identidades conservan su correspondencia archivada. M12/M14 mantienen su contrato AST; F coincidente no sustituye ese contrato.

No se implementan CP2?CP7 ni se autoriza una edici?n futura por implicaci?n. Cualquier cambio de c?digo, comentario, comparador, ra?z de evidencia, expectativa o selecci?n cient?fica requiere una instrucci?n posterior que lo delimite. Una revocaci?n de esta aprobaci?n deber?a registrarse suplementariamente, conservando este documento y el historial, sin reescribir sus fuentes.

## 9. Verificaci?n de integridad y cierre

No se ejecutaron suites, simulaciones, evaluadores PEI ni MATLAB. Solo se leyeron documentos y bytes para identificar referencias y comprobar preservaci?n. No se importaron modelos ni se generaron referencias num?ricas.

Se conservaron en memoria los SHA-256 de **1,175 archivos anteriores** (separador de millares: coma), bajo `src`, `tests`, `docs`, `examples`, m?s `run_tests.py` y `pyproject.toml`, excluyendo bytecode. La comparaci?n antes/despu?s confirm? **cero modificaciones y cero eliminaciones**; la ?nica adici?n es `docs/historical_correction_CP1_approval_2026-11-05/informe.md`. El alcance incluye CP1, C0, B2.1?B2.5, sus resultados, fixtures y la l?nea base Tr6/Tr8. Las **cuatro fuentes MATLAB de trabajo consultadas** tambi?n conservaron sus hashes antes/despu?s. El control es delimitado a estos archivos, no una auditor?a universal del disco.

La incorporaci?n de este resultado solo modifica el informe nuevo. Se comprob? que los respaldos y endpoints A1?A3 coinciden con los hashes documentados en B0/CP1. No se crean scripts, manifiestos o registros auxiliares. La etapa termina en este registro documental; no se ejecuta ninguna correcci?n.
