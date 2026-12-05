# CP1: evidencia y propuestas de decisiones documentales suplementarias

Fecha de revisión: **05/11/2026**, America/Hermosillo. Se conserva la ruta fechada solicitada. Único archivo creado: este informe. La autorización comprende preparar evidencia y propuestas; **no adopta todavía ninguna propuesta como especificación vigente ni autoriza editar otros archivos**.

## 1. Alcance y criterio de decisión

Se desarrolla exclusivamente CP1 de [C0](../historical_correction_plan_2026-11-04/informe.md). Se mantienen intactos B2.1–B2.5, sus registros, los contratos históricos y la línea base. No se ejecutaron suites, simulaciones, modelos ni MATLAB. Las verificaciones de esta entrega son lecturas de bytes, hashes, texto y AST en memoria, sin importar ni ejecutar las fuentes comparadas.

**Conservar una afirmación histórica** significa atribuirla a su archivo, etapa y contexto, incluso cuando haya quedado obsoleta o sea ambigua. **Adoptarla como descripción vigente** exige demostrar que describe el contrato actual y delimitar su alcance. La primera decisión no implica la segunda. Tampoco una aprobación documental recupera una fuente E, aprueba un cambio C o transforma una diferencia histórica en coincidencia de bytes.

En este informe, «aprobación directa» significa que el usuario puede autorizar una futura anotación documental suplementaria sin cambiar ciencia. No significa que ya esté aprobada o implementada. «Asesor» señala una consulta recomendada cuando se pretende adoptar una interpretación científica, no una obligación externa inventada. Ninguna opción de esta entrega exige cambiar producción, pruebas, expectativas, manifiestos o snapshots. Cualquier edición posterior de esos archivos necesitaría autorización separada.

Fuentes principales:

- [C0, problemas P01–P04/P12 y bloque CP1](../historical_correction_plan_2026-11-04/informe.md).
- [Auditoría de integridad](../integrity_audit_2026-11-03/informe.md), [plan por aserciones 2D.2B](../test_separation_2D2B_2026-11-03/informe.md) y [B0](../test_separation_2D2C_B0_2026-11-03/informe.md).
- [Índice B0 exacto](../../tests/fixtures/revision_evidence/index.v1.json), [libro R1](../../tests/fixtures/initial_conditions_reorganization/source_lineage.json) y sus tres fuentes `before`.
- [B2.5 consolidado](../test_separation_2D2C_B2_5_2026-11-04/informe.md) y su [cierre final](../test_separation_2D2C_B2_5_2026-11-04/final/results.json). Sus resultados se citan como archivados; no se repiten.

Permanecen **A=3, C=3, E=28**. Los 18 métodos y 26 identificadores originales siguen pendientes, con sus enlaces 55 puntos/609 descriptores preservados. Este documento no reclasifica ninguno. Los 21 contratos F coincidentes de B2.4/B2.5 tampoco sustituyen los comparadores AST históricos de M12/M14.

## 2. D-C01–D-C07: texto, ubicación y significado

Las ubicaciones siguientes son líneas del contenido histórico conservado, no posiciones reconstruidas en producción. D-C02 y D-C03 eran comentarios al final de una instrucción; se reproduce el token de comentario completo. La pérdida literal se refiere al multiconjunto de comentarios de **M02.a**, `test_initial_conditions_reorganization.InitialConditionsReorganizationTests.test_all_associated_comments_preserved_verbatim`. No se propone llenar el código de notas descontextualizadas para satisfacer ese contador.

| ID | Texto original exacto | Ubicación histórica | Significado y límite |
|---|---|---|---|
| D-C01 | `# OJO REVIZAR UBICACIÓN DE ESTA CI.` | `tests/fixtures/initial_conditions_reorganization/before/parameters_demography.py.txt:460`, antes de la cohorte femenina y `CI_Vf` | Advertencia de ubicación arquitectónica de una CI. No demuestra que el valor fuera incorrecto ni que exista hoy un TODO científico pendiente. |
| D-C02 | `# Programa masculino no introducido hasta 2025.` | Mismo archivo, línea 464, junto a `pm["CI_Vm"] = initial_male_vaccinated` | Afirmación temporal del snapshot, asociada a una CI. No es una instrucción ejecutable que seleccione el año de inicio del calendario de vacunación de todos los escenarios. |
| D-C03 | `# escala100milH: 100,000 habitantes.` | `before/parameters_transmission.py.txt:30`, junto a `SCALE_100K = 1e5` | Etiqueta de escala por 100 000. Describe una constante de presentación/cálculo; no convierte los estados de integración en conteos ni exige normalizar un total a uno. |
| D-C04 | `# 2016 R344 y 341; 2017-2023 - R442.` | Mismo archivo, línea 32, antes de `_OBSERVED_COUNTS` | Índice histórico de procedencia de casos femeninos por años. Los códigos R no sustituyen las fuentes bibliográficas ni prueban sus criterios de selección. |
| D-C05 | `# ¿Normalizar? No (comentario original; se conserva la operación).` | Mismo archivo, línea 134, «Paso 3», antes de `incidence_f = tasa_f / SCALE_100K` | Nota histórica potencialmente ambigua: el código sí divide la tasa por la escala. «No» no autoriza eliminar esa división ni imponer una normalización adicional de estados. |
| D-C06 | `# Mantener ambas operaciones, sin simplificar el recorrido numérico.` | Mismo archivo, línea 135, inmediatamente después de D-C05 | Preserva el recorrido de coma flotante: primero tasa por 100 000 y después división por la escala. Igualdad algebraica no garantiza identidad de redondeo. |
| D-C07 | `# N0_z y vacunación proceden de demography; infección de transmission.` | `before/parameters_progression.py.txt:215`, entrada de `calculate_initial_conditions` | Describe la arquitectura/procedencia anterior al traslado central. No debe presentarse como el mapa de imports vigente. |

Los tres archivos históricos se encuentran en [before R1](../../tests/fixtures/initial_conditions_reorganization/before/). En producción se consultaron `src/hpv/parameters/initial_conditions.py` y `transmission.py`. El primero recibe prevalencias explícitas y resultados/conteos demográficos; el segundo conserva `tasa_f`, `tasa_m` y las divisiones posteriores por `SCALE_100K` (líneas 149–160). Esta observación estática no reconstruye el contenido exacto de E01–E04/E28.

### Propuestas individualizadas, todavía no aplicadas

| ID | Conservación histórica propuesta | Descripción vigente propuesta y decisión pendiente | Riesgo / revisión |
|---|---|---|---|
| D-C01 | Citar literal, ubicación y motivo del traslado en una nota suplementaria | «La CI femenina vacunada se construye en el módulo central de condiciones iniciales». Tratar el aviso de ubicación como antecedente, no como defecto vigente | Bajo; aprobación directa del usuario para la anotación. No restaurar el TODO en producción. |
| D-C02 | Conservar literalmente «2025» atribuido al snapshot | «El comentario histórico no determina el calendario de cada escenario; la línea base incluye vacunación masculina activa desde 2024». No afirmar que 2024 o 2025 sea por ello el inicio real de una política nacional | Bajo al separar versiones; aprobación directa de esa separación. Consultar al asesor antes de adoptar una afirmación epidemiológica/calendario del estudio. |
| D-C03 | Vincular literal a `SCALE_100K`, con su valor histórico | «Escala por 100 000 usada en los pasos y presentación indicados; los estados tienen su escala propia». No modificar multiplicaciones, divisiones o unidades | Bajo como descripción de operaciones. Consultar al asesor si se pretende certificar el denominador poblacional o cambiar la interpretación de tasas. |
| D-C04 | Mantener los códigos tal como fueron escritos, incluido `341` sin prefijo | Registrar que la fuente MATLAB de trabajo escribe `R341`; presentarlo como aclaración de referencia, sin atribuir una validación bibliográfica no realizada | Bajo para el índice de procedencia; aprobación directa. La identificación y pertinencia científica de R341 requieren comprobación de la referencia y, si hay duda, asesor. |
| D-C05 | Conservar la pregunta y respuesta como nota histórica, junto a las operaciones | «Se mantiene el recorrido tasa por 100 000 → incidencia dividida por 100 000; no se deduce de la frase una orden de renormalizar estados» | Aprobación directa de la descripción literal del cálculo. Aclarar con el asesor qué quería decir «normalizar» antes de adoptarlo como hipótesis científica. |
| D-C06 | Preservar la advertencia con sus dos operaciones concretas | Mantener la separación entre equivalencia algebraica e identidad numérica; ninguna simplificación propuesta | Bajo; aprobación directa. No requiere un cambio científico. |
| D-C07 | Documentar origen previo al traslado, con atribución de etapa | «La construcción central recibe demografía/conteos y prevalencias de infección como entradas; cada modelo adapta sus compartimentos». Separar procedencia de datos de dependencia de imports | Bajo; aprobación directa del mapa arquitectónico contrastado. No declarar recuperados los módulos postraslado E. |

Opciones futuras para cada literal: mantenerlo solo en evidencia suplementaria, o restaurarlo contextualizado en código si el usuario lo autoriza expresamente. La primera opción conserva información pero **no satisface por sí sola el contrato literal actual de M02.a**. La segunda cambia bytes de producción y queda fuera de CP1. Reformular M02.a sería otra decisión contractual, también fuera de esta entrega.

## 3. A1–A3: pares documentales exactos

Se utilizan los identificadores **D-A1, D-A2 y D-A3 de B0/C0**, sin renumerarlos por el orden de lectura del índice. Para cada par, el esperado es `python/<ruta>/after_sha256` del libro R1; `after` identifica esa expectativa, no una cronología inferida de la carpeta de recuperación. Se volvieron a leer los respaldos durables, comprobar SHA-256 y tamaño, y contrastar los endpoints actuales con los registrados en B0.

| Par / archivo | SHA-256 histórico esperado y comprobado | SHA-256 actual comprobado | Bytes histórico / actual |
|---|---|---|---:|
| A1 / D-A1, `src/hpv/data/inputs.py` | `eaca031ab49bb9ca33ead432b5834ea728bd28ce87e56aec831d92a44879b261` | `2bcb8232e44c0b1530628a2a3451eba7e174aec53c48666738d037b6692cc15e` | 8660 / 8659 |
| A2 / D-A2, `src/hpv/data/__init__.py` | `4966dbc10726bae9d3c1fe0ed8de468b34f85ac14db1237f1a7b3e4604e23ccb` | `47246914f0a7689da20c4e1c9610ff783dc40ab2ef3ff98c27284eda02dcf12d` | 1421 / 2088 |
| A3 / D-A3, `src/hpv/models/tr0/__init__.py` | `27a5fd460bb8e56e83c4be521e5e4ceb010ddcecfde60066f41948a5e633e7a5` | `e82c69de50c5a1de637edbebf20faa21aedc781a1010aaa77085e4ff46f206bf` | 85 / 836 |

### A1: comentario sobre K histórica

Respaldo exacto: [R2 inputs](../../tests/fixtures/waning_month61/before_python/data/inputs.py). El cambio textual en torno a la línea 118 es:

```text
Antes:  # K históricas mensuales para las curvas originales; distintas del ajuste actual que produce omega.
Actual: # Referencia histórica mensual conservada para comparación explícita; recalculate no la utiliza.
```

La entrada `legacy_K_monthly` y su llamada permanecen iguales. La diferencia de este archivo es un comentario; no realiza aquí el cambio de fuente operativa de K. Ese cambio pertenece a **C de `data/recalculate.py`**, no a A1. Puede aprobarse directamente registrar A1 como relación documental entre estos endpoints, preservando ambas frases. Adoptar la nueva selección de K como decisión científica sería otra cuestión.

### A2: alcance declarado y límite de selección HPV16

Respaldo exacto: [H2 durable](../../tests/fixtures/revision_evidence/H2.py.txt), procedente de `C:/Users/bojor/AppData/Roaming/Code/User/History/-3874ec08/h1ae.py`; no se necesita volver a depender del historial del editor. Se amplía el docstring con población de referencia 15–49 años, genotipo de interés HPV16 y la cautela expresa de que ese alcance **no verifica cada serie ni demuestra que todos los conteos estén filtrados a HPV16**. Importaciones y exportaciones ejecutables permanecen idénticas.

Puede aprobarse directamente conservar la ampliación como declaración de alcance atribuida y limitada, sin certificar el filtrado de datos. Para convertirla en una afirmación de representatividad científica de todas las entradas, conviene revisión con el asesor y evidencia de cada serie; CP1 no la aporta.

### A3: descripción del paquete Tr0

Respaldo exacto: [H1 durable](../../tests/fixtures/revision_evidence/H1.py.txt), procedente de `C:/Users/bojor/AppData/Roaming/Code/User/History/17d4fb9b/t1Yk.py`. El docstring anterior decía:

```text
Tr0 migration: explicit equations and Euler–Maruyama, no diagnostics/plots.
```

El actual enumera módulos, diagnósticos, figuras y coordinación, y declara que la inicialización del paquete no los ejecuta. Ambos archivos contienen solo documentación; sus AST sin docstrings son vacíos. «No diagnostics/plots» queda como descripción de una entrega histórica, no como prohibición permanente de esos módulos. Puede aprobarse directamente la atribución por etapa, sin declarar validado el cálculo de R0 o las figuras.

### Regla y límite de la comparación

Se analizaron los textos con `ast.parse`, sin compilación ni ejecución. Se excluyó únicamente el docstring inicial de módulo/clase/función cuando correspondía; los comentarios no forman parte del AST. Se comparó `ast.dump(..., include_attributes=False)`, conservando operaciones, nombres, constantes ejecutables, firmas y anotaciones. **Los tres pares coinciden** bajo esta regla, como en la auditoría. A3 queda vacío; A1/A2 conservan su código/imports.

Esto prueba equivalencia estructural ejecutable bajo esa definición, no igualdad de bytes, de `__doc__`, de introspección o de toda descripción científica añadida. No se cambiaron los comparadores históricos. La propuesta es registrar la relación documental por par; aprobar A3 no resuelve todo M03.a y aprobar A1/A2 no resuelve M04.b ni sus otros archivos/etapas.

## 4. MATLAB de trabajo y capturas: separación por versión

### D-MAT01: script demográfico, diferencia documental delimitada

Captura: [main_BD_ParamRev2016_2040.m.txt](../../tests/fixtures/demography/main_BD_ParamRev2016_2040.m.txt), declarada en [manifiesto demográfico](../../tests/fixtures/demography/manifest.json). Fuente de trabajo: `G:/Mi unidad/4 - Simulación/Matlab/9 - Parametrización Revisada/main_BD_ParamRev2016_2040.m`.

| Objeto | SHA-256 comprobado | Bytes |
|---|---|---:|
| Captura histórica | `9fbf82174343751089e2e53b5fab78d06ff39f02e4dc3f7f24f4e3dbc8e86209` | 33156 |
| Fuente de trabajo | `721f50f0456587ba375d22cfa0a47f1a7d697b9a525d2cb1be80cb25631a8c21` | 33154 |

La comparación textual completa encuentra cuatro sustituciones, todas en comentarios de estas líneas de la captura:

| Línea | Histórico | Trabajo | Propuesta |
|---:|---|---|---|
| 148 | `33988771  % 20222648` | `33988771  % 2022` | Conservar el rótulo histórico y registrar corrección textual del año, sin cambiar el conteo. |
| 654 | `% 2016 R344 y 341; 2017-2023 - R442` | `% 2016 R344 y R341; 2017-2023 - R442` | Registrar aclaración del identificador bibliográfico, vinculada a D-C04. |
| 1006 | Encabezado de infección con prevalencia femenina 2,4 % | Mismo encabezado, añadiendo prevalencia masculina 5,0 % | Describir la recolocación de la etiqueta, manteniendo las asignaciones `0.024` y `0.05`. |
| 1010 | Encabezado de lesiones cervicales que incluía «Prevalencia masculina: 5.0 %.» | Encabezado de lesiones sin esa frase | Registrar eliminación de asociación textual errónea; no alterar lesiones. |

No se aplicó una eliminación genérica mediante regex de todo lo posterior a `%`: se inspeccionaron los segmentos concretos y sus instrucciones contiguas. No se ejecutó MATLAB ni se afirma haber analizado semánticamente cualquier otro script. Esta diferencia documental de MATLAB **no añade un cuarto par A al conjunto Python auditado**.

La decisión directa propuesta es separar H (captura exacta) de T (relación documental con fuente mutable), manteniendo los dos hashes y la evidencia. No se autoriza aún reformular M01.a, M05.g/W1 ni otras instancias relacionadas de M13.d. No se amplía el `SkipTest` excepcional W1 ni las guardas originales.

### D-MAT02: anticuerpos, identidad y exclusión expresa de HPV18

Se leyeron las tres capturas del [inventario científico](../../tests/fixtures/waning_scientific_20261028/sources_manifest.json) y sus fuentes actuales de `Matlab/4 - Perdida de inmunidad/`:

| Fuente / captura en `tests/fixtures/waning_scientific_20261028/` | Hash de captura | Hash de trabajo | Observación |
|---|---|---|---|
| `Decaimiento_D_Anticuerpos.m` | `ff043e19e4e4e03c3c551f842386bb100c14b120e765d5cde83cd5a06a9d4091` | Igual a captura | 8016 bytes; no requiere cambio por identidad en este par. |
| `BD_param.m` | `809c4ebd60d96682d1375049f561a39bfba1ed53d4afc3c49a621a0ad3873cc6` | Igual a captura | 1711 bytes; no requiere cambio por identidad en este par. |
| `CaidaDeAnticuerpos.m` | `c51249da78f660026b6cbf4beb918c7e3661487f4c6e86c70bc834c09cd701c8` | `f64d7bc9ff6bd5f9edec12288d29d10980b235e7af25417304a6245eb308a683` | 4896 / 5350 bytes; **cambio ejecutable**, fuera de aprobación documental. |

En el último archivo se sustituyen cuatro accesos `protect.alpha` por `protect.alpha1` en los cruces A18/B18/C18/D18, y se añaden cuatro llamadas activas de gráficas HPV18. No es una corrección de comentario. No se clasifica como A ni se inventa un cuarto C: queda como diferencia ejecutable de otra expectativa, pendiente de revisión/validación específica. M15.a y su identificador histórico continúan pendientes.

Puede aprobarse directamente **documentar la existencia y los límites** de esta diferencia y atribuir el pendiente antiguo a su snapshot. Adoptar el umbral, la representación HPV18 o afirmar ejecución válida del script requiere una decisión científica y comprobación futura autorizada; CP1 no la realiza. La identidad actual de los otros dos scripts tampoco valida el bloque HPV18.

## 5. Etiquetas de CI y textos que mezclan etapas

### D-CI01 y D-CI02: etiquetas discordantes, sin propuesta de valores nuevos

Fuente: [constructor central actual](../../src/hpv/parameters/initial_conditions.py). Sus líneas son coordenadas de lectura actual, no de una versión esperada recuperada.

| ID / ubicación | Texto observado | Evidencia concordante en el mismo archivo | Redacción suplementaria propuesta |
|---|---|---|---|
| D-CI01, línea 58 | `CI_Im: float = 0.05` acompañado por «Mujeres infectadas: [2.4 % …] - R523 (Mundial)» | Encabezado masculino, línea 16, y `pm["CI_Im"]`, línea 96, dicen hombres, 5,0 % e IC 4,0–7,0 | «La etiqueta de la firma es discordante: `CI_Im` corresponde a hombres y su valor existente es 0.05; el comentario no determina el parámetro». |
| D-CI02, línea 66 | `prevalence_C_100k=60` acompañado por «HSIL general: 0.23% - R522» | `CI_C`, línea 92, usa `hpv16_C * prevalence_C_100k / SCALE_100K` y lo etiqueta CC 60/100 000, R520 | «La etiqueta junto a `prevalence_C_100k` no describe el campo usado para CC; conservar valor, operación y referencia declarada, sin atribuir validación bibliográfica nueva». |

Es seguro aprobar directamente **la anotación de la inconsistencia interna y la correspondencia de campos existente**. Certificar que 5 % y 60/100 000 sean las entradas científicas adecuadas, o que sus referencias justifiquen el estudio, es una decisión distinta para el asesor. No se ha consultado aquí el contenido bibliográfico de R520/R523. No se editan estos comentarios; una autorización posterior para hacerlo afectaría bytes/endpoints de producción, con control de deriva independiente.

### D-V01–D-V06: versiones científicas y arquitectura

| ID / documento y pasaje | Mezcla o ambigüedad | Propuesta de tratamiento documental | Límite para adoptar vigencia |
|---|---|---|---|
| D-V01, `docs/tr6_formulation.md`, «Rama matlab_matrix», líneas 139–142, y listado de pruebas, línea 228 | Describe celdas centrales B18/D18 cruzadas desde B16/D16, mientras la etapa corregida usa su propio genotipo | Marcar el pasaje como descripción histórica de la etapa anterior y remitir a la corrección por genotipo; conservarlo íntegro como evidencia | No autoriza adoptar ni revertir matrices. La corrección científica se revisa por su versión, fuera de CP1. |
| D-V02, mismo documento, líneas 163–164 | Presenta `0.1049050070589741` y `0.1967471761661783` como resultados «actuales» sin versión de ajuste suficientemente delimitada | Etiquetar los valores como los registrados en esa entrega, con datos/calendario/selección; no publicar números sustitutos en CP1 | Revalidar o declarar nuevos valores vigentes requiere cálculo y versión científica autorizados; no se realizó. |
| D-V03, `docs/waning_scientific_corrections.md`, «Pendiente explícito» | Afirma que el script conserva `protect.alpha` no definido y propone comentar líneas; eso describe la captura, no el trabajo actual | Atribuir el pendiente al snapshot y añadir, en documento suplementario, que el trabajo usa `alpha1` y llamadas activas sin nueva ejecución certificada aquí | No aprobar por documentación el umbral HPV18 ni aplicar la antigua propuesta de comentar instrucciones. |
| D-V04, ambos documentos y revisiones month61/científica | K histórica almacenada, K reajustada, observación mes 61, C16 17891/17861, matrices y calendarios aparecen en etapas distintas | Crear una tabla de etapas con datos, ajuste y resultados atribuidos; distinguir K mensual, omega anual y cruce gráfico desde mes 7 | No presentar las etapas como referencias intercambiables, convertir cruce gráfico en omega ni cambiar datos. |
| D-V05, `docs/tr6_formulation.md`, alcance inicial, «Tr8 queda fuera», «pendiente de elegir omega» y párrafos de CI | Son límites de entregas anteriores, no descripción completa de las etapas posteriores de Tr8/modos/línea base | Preservar alcance fechado y enlazar las entregas posteriores, sin reescribir el informe original | No elegir una omega predeterminada ni presentar la línea base como aprobación científica universal. |
| D-V06, formulaciones de egresos y descripción de «conservación poblacional» | Una frase sin modo puede confundir original con los dos modos conservativos, o conservación con normalización a uno | Documentar explícitamente `original`, `constant_population` y `constant_population_differentiated`, con sus diferencias ya registradas en B2.5; atribuir «idénticas» a la intervención científica y fecha concretas | No modificar J_d/J_df ni CI; `Vm` cuenta en Nm de Tr8. Las políticas CI originales permanecen. Validación actual y continuidad histórica son independientes. |

Una tabla documental de etapas puede aprobarse sin nuevos cálculos siempre que cite resultados existentes como históricos y no seleccione un nuevo escenario. La elección de qué versión debe regir la tesis, interpretación clínica/epidemiológica o calibración requiere aclaración con el asesor.

Los **tres C** continúan siendo `data/provenance.py` (metadatos científicos), `data/recalculate.py` (K ajustada como fuente operativa) y `models/tr6/parameters.py` (J_d con muC y otros cambios del par). No se convierten en A por aparecer descritos en documentación. Los **28 E** continúan sin contenido histórico exacto; no se recuperan mediante etiquetas correctas, AST actuales, resultados F o simulaciones previas.

## 6. Matriz de decisiones para revisar individualmente

Todas las filas son propuestas pendientes. «Sí» permite aprobar el contenido documental indicado, sin adoptar ciencia ni autorizar edición de archivos anteriores. Una eventual modificación de prueba o producción debe enumerarse en otra autorización; CP2–CP7 no se implementan.

| Decisión | Propuesta concreta para aprobación | ¿Aprobación directa sin cambio científico? | Aclaración / asesor recomendado | Evidencia que se conserva |
|---|---|---|---|---|
| D-C01 | Atribuir el TODO de ubicación al traslado histórico | Sí | Ninguna para describir arquitectura | Literal, línea 460 y fuente R1. |
| D-C02 | Separar nota 2025 de escenarios 2024 | Sí, solo separación de etapas | Calendario que debe representar el estudio o política real | Literal, CI y calendario de línea base sin alterarlos. |
| D-C03 | Documentar escala por 100 000 sin cambiar operaciones | Sí | Adecuación científica del denominador si se afirma | Constante, fórmulas y unidades de cada objeto. |
| D-C04 | Preservar `341` y registrar aclaración `R341` | Sí, como referencia textual | Identidad bibliográfica/pertinencia si no se acredita | Ambas grafías y tablas fuente. |
| D-C05 | Explicar el cálculo real y conservar la frase «No» como historia | Sí | Significado científico deseado de «normalizar» | Dos pasos y literal completo. |
| D-C06 | Preservar advertencia de recorrido numérico | Sí | Ninguna para mantener operaciones existentes | Fórmulas sin simplificación y advertencia. |
| D-C07 | Separar procedencia histórica e interfaz central actual | Sí | Ninguna para el mapa contrastado | Snapshot y firmas/imports actuales. |
| D-A1 | Registrar relación documental exacta del comentario de K | Sí | Adopción de K operativa pertenece a C, no a esta fila | Dos endpoints, hashes y comentario anterior/actual. |
| D-A2 | Conservar alcance declarado y cautela de selección de datos | Sí, como declaración limitada | Representatividad 15–49/HPV16 de cada serie | H2, endpoint y párrafo completo con su cautela. |
| D-A3 | Atribuir descripción breve/ampliada del paquete a sus etapas | Sí | No certifica R0, figuras ni ciencia Tr0 | H1, endpoint y ambos docstrings. |
| D-MAT01 | Registrar los cuatro deltas de comentarios demográficos | Sí | Solo si se adopta validez científica de referencias/entradas | Captura, trabajo, cuatro segmentos, ambos hashes y MAT previos. |
| D-MAT02 | Documentar identidad de dos scripts y delta ejecutable HPV18 excluido | Sí para el inventario y límite | Umbral/ejecución HPV18 requiere revisión científica y autorización aparte | Tres capturas, fuentes y hashes por etapa. |
| D-CI01 | Señalar etiqueta femenina discordante en campo masculino 0.05 | Sí para corrección documental propuesta | Adecuación científica de la prevalencia/referencia | Firma, encabezado y asignación masculina. |
| D-CI02 | Señalar etiqueta HSIL discordante en campo CC por 100 000 | Sí para corrección documental propuesta | Adecuación científica de 60/100 000 y R520 | Valor, fórmula y las dos etiquetas. |
| D-V01 | Delimitar matriz cruzada como descripción de etapa anterior | Sí para versionado | Qué versión se adopta científicamente | Párrafo original, matrices y corrección archivadas. |
| D-V02 | Retirar la ambigüedad temporal de «actuales» mediante atribución de entrega | Sí, sin sustituir cifras | Nuevos valores vigentes y su selección | Valores literales, umbral, grupo y rama de origen. |
| D-V03 | Atribuir pendiente `protect.alpha` a la captura histórica | Sí | Adopción HPV18 actual: asesor y validación futura | Script inválido capturado, script de trabajo y logs de alcance. |
| D-V04 | Separar tabla de etapas de anticuerpos sin recalcular | Sí, como inventario atribuido | Adopción/interpretación de una etapa para el estudio | K, entradas y MAT/Decimal de cada versión. |
| D-V05 | Delimitar alcance de entregas anteriores y enlazar posteriores | Sí | Selección de escenario/omega no incluida | Documentos fechados y configuración explícita de la línea base. |
| D-V06 | Explicitar diferencias ya documentadas entre modos y totales iniciales | Sí para describir contratos existentes | Elegir modo científico del estudio, si procede | Ecuaciones por modo, políticas CI y resultados archivados B2.5. |

**Decisiones que no se solicitan en CP1:** excluir docstrings en M12/M14, restaurar comentarios en producción, actualizar hashes, reformular M01/M02/M03/M04/M15, adoptar raíces para E o aprobar los tres C. Los comparadores AST exactos siguen incluyendo sus docstrings y mantienen sus resultados históricos. Ninguna decisión documental aquí propuesta permite omitir comparaciones o modificar un calendario para acomodar una frase.

## 7. Verificación, preservación y límites

Verificaciones efectivamente realizadas en CP1: localización de los siete literales en los tres archivos R1; lectura de las etiquetas actuales de CI y pasajes citados; SHA-256/tamaños de los seis endpoints de A1–A3; comparación AST estática de esos tres pares; comparación textual del script demográfico; hashes y comparación de las tres fuentes MATLAB científicas con sus capturas. No se cargaron modelos ni funciones históricas. No se consultaron las publicaciones R, por lo que no se acredita su contenido ni pertinencia.

Los resultados generales de B2.5 —596 métodos, 18 métodos fallidos, 72 registros brutos, 26 enlaces originales; 49 regresiones exactas— son evidencia archivada, no ejecuciones CP1. No se añade un nuevo resultado de suite ni se declara resuelto ningún identificador. La presencia de texto con `?` o problemas de codificación en documentos anteriores no se corrigió ni se tomó como autorización para reescribirlos; los originales permanecen por bytes.

Antes de crear este informe se conservaron en memoria los SHA-256 de **1 174 archivos anteriores** del alcance `src`, `tests`, `docs`, `examples`, `run_tests.py` y `pyproject.toml`, excluyendo bytecode. Este alcance incluye C0, los informes/resultados B2.1–B2.5, los fixtures y los archivos de la línea base. **Resultado final comprobado: cero modificaciones o eliminaciones de esos 1 174 archivos; única adición: este informe.** También se volvieron a comprobar los hashes de las cuatro fuentes MATLAB de trabajo consultadas: el script demográfico y los tres scripts de anticuerpos conservan los bytes observados durante la revisión. Esta incorporación del resultado solo edita el informe nuevo. El control es delimitado al inventario, no una auditoría universal del disco.

La reversión documental consistiría en dejar sin efecto una propuesta mediante una decisión suplementaria conservando esta evidencia; no hace falta restaurar producción porque no se modificó. La aprobación actual de preparar CP1 no equivale a aprobar sus decisiones individuales. La entrega se detiene aquí, antes de cualquier modificación o implementación CP2–CP7.
