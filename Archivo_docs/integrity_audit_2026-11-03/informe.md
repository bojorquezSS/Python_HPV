# Segunda auditoría de integridad y trazabilidad

Fecha: 03/11/2026. Único archivo creado: este informe. No se modificaron fuentes, pruebas, parámetros, modos demográficos, CI, referencias MATLAB, hashes ni registros históricos. Las comparaciones, las reconstrucciones y los escenarios diagnósticos se evaluaron en memoria.

## 1. Resumen ejecutivo

Los 26 registros de fallo de los logs corresponden a 18 métodos, no a 26 defectos científicos independientes. Los JSON de baseline (348 métodos) y full (354) contienen los mismos 26 identificadores de fallo y cero errores. Se mantiene la distinción entre una expectativa histórica de identidad de bytes y una validación científica actual.

Esta segunda auditoría recuperó **seis versiones cuyo SHA-256 coincide exactamente con el esperado** para los 33 conflictos: cuatro en fixtures y dos en el historial local de VS Code. Se comparó su código ejecutable excluyendo únicamente docstrings y comentarios:

| Estado estricto del tramo hash esperado → actual | Archivos |
|---|---:|
| A. Cambio documental demostrado | 3 |
| B. Reorganización autorizada demostrada para todo ese tramo | 0 |
| C. Cambio científico documentado, con comparación exacta | 3 |
| D. Cambio no justificado demostrado con ambas fuentes | 0 |
| E. No verificable íntegramente: falta fuente exacta esperada | 27 |
| **Total solicitado** | **33** |

**E no significa que el código actual sea erróneo ni que no exista autorización para cambios posteriores conocidos.** Significa que no se puede atribuir exhaustivamente el delta de ese hash sin su contenido. La evidencia de un traslado B o una revisión C en una etapa intermedia no reconstruye automáticamente toda la cadena.

Se resuelve la primera aserción de uno de los cinco pendientes: `models/tr0/__init__.py` cambió solo documentación, demostrado con copia exacta recuperada. Los otros cuatro registros siguen pendientes: dos corresponden al mismo `parameters/__init__.py`, uno a la preservación literal de siete comentarios y otro al constructor de CI de Tr0.

Además se detectó **un conflicto adicional**, fuera de los 33: la entrada `new_python` del constructor central de CI. Se detalla por separado; no se altera el denominador de la tabla solicitada.

Las siete comprobaciones focalizadas de CI/anticuerpos pasaron. Las 12 trayectorias deterministas archivadas para Tr4/0, Tr6/0, Tr8/0 y Tr8/4, en los tres modos y h=0,025 años, se reprodujeron con diferencia máxima de estados **0,0**. Esto verifica esos escenarios; no demuestra equivalencia universal de fuentes o hipótesis.

## 2. Alcance de la búsqueda y nivel de evidencia

Se revisaron fuentes actuales, los manifiestos y snapshots de `tests/fixtures`, documentos de migración y revisiones, parches y los dos logs/JSON de `docs/constant_population_differentiated_2026-11-03/`. Se buscaron coincidencias SHA en archivos de código/referencia de Python_HPV y MATLAB. No se encontraron respaldos adicionales .bak/.orig que resolvieran los casos pendientes.

No se encontró `.git` en Python_HPV ni en los ascendentes revisados G:/, G:/Mi unidad y G:/Mi unidad/4 - Simulación. `git` no está disponible en PATH. Por tanto, no hubo historia de commits local accesible; esto no afirma que no exista una copia Git en otro equipo o ubicación.

Se consultaron exclusivamente entradas de historial VS Code asociadas a archivos de Python_HPV. Los 33 archivos tenían entradas: se revisaron **175 versiones**. El constructor central adicional tuvo **12 versiones**, sin coincidencia con su hash esperado.

Las variantes de codificación, BOM y finales de línea se ensayaron únicamente en memoria, sin nuevas coincidencias. Se intentó aplicar y revertir los parches archivados contra las fuentes disponibles. Se reconstruyeron hashes esperados de inputs, recalculate y provenance que ya estaban recuperados; no surgieron versiones esperadas adicionales. Ninguna reconstrucción se escribió sobre el proyecto o los respaldos.

Referencias empleadas:

- **R1:** `tests/fixtures/initial_conditions_reorganization/`: `source_lineage.json`, `manifest.json`, `before/`, `before_outputs.npz` y `validation.json`; [documento del traslado](../initial_conditions_reorganization.md).
- **R2:** `tests/fixtures/waning_month61/`: `before_python/`, parches, auditorías y manifiesto; [corrección de 61 meses](../waning_month61.md).
- **R3:** `tests/fixtures/waning_scientific_20261028/`: copias before, fuentes MATLAB, MAT corregidos, referencia Decimal y auditorías; [correcciones científicas](../waning_scientific_corrections.md).
- **R4:** `tests/fixtures/utils/`: manifiesto y fuentes previas de extracción.
- **R5:** `tests/fixtures/constant_population/source_lineage.json` y `constant_population_differentiated/source_lineage.json`; informes de ambas implementaciones.
- **R6:** prueba de regresión de reorganización en seis escenarios y 6 222 resultados, más referencias numéricas originales.

Historial exacto recuperado (no copiado ni modificado):

| Clave | Archivo esperado recuperado | Copia local verificada |
|---|---|---|
| H1 | src/hpv/models/tr0/__init__.py | `C:/Users/bojor/AppData/Roaming/Code/User/History/17d4fb9b/t1Yk.py` |
| H2 | src/hpv/data/__init__.py | `C:/Users/bojor/AppData/Roaming/Code/User/History/-3874ec08/h1ae.py` |

El historial del editor es evidencia de contenido y secuencia local; **no acredita por sí mismo autorización del cambio**. Los documentos/manifiestos del proyecto registran autorizaciones de traslados y correcciones científicas; no se dispone de la instrucción original completa para todas las etapas. En esta auditoría la evidencia documental no se presenta como prueba de aprobación criptográfica.

## 3. Los cinco registros pendientes

### 3.1 Preservación literal de comentarios

Prueba: `test_initial_conditions_reorganization.py::test_all_associated_comments_preserved_verbatim`, línea 147 y siguientes.

Original disponible: los tres `before/parameters_{demography,transmission,progression}.py.txt`, identificados por el manifiesto previo. La comparación se hace con esos tres módulos actuales más `parameters/initial_conditions.py`.

Se exige que la diferencia de multiconjuntos de comentarios sea vacía. Faltan literalmente siete entradas:

```text
# OJO REVIZAR UBICACIÓN DE ESTA CI.
# Programa masculino no introducido hasta 2025.
# escala100milH: 100,000 habitantes.
# 2016 R344 y 341; 2017-2023 - R442.
# ¿Normalizar? No (comentario original; se conserva la operación).
# Mantener ambas operaciones, sin simplificar el recorrido numérico.
# N0_z y vacunación proceden de demography; infección de transmission.
```

Parte de la información sigue en docstrings o comentarios reformulados, pero eso no satisface la preservación literal. No se demuestra una operación numérica alterada por esta pérdida. El documento del traslado promete preservar comentarios; no se encontró una autorización específica para retirar esas siete cadenas.

**Estado:** pendiente de decisión documental. Propuesta: restaurar únicamente el texto histórico que siga siendo correcto, o aprobar expresamente un criterio semántico que conserve su información y las anotaciones históricas. No restaurar frases incompatibles con la arquitectura actual sin indicar su contexto.

### 3.2 Identidad de todos los archivos de modelos

Prueba: `test_initial_conditions_reorganization.py::test_all_model_files_unchanged`, línea 159 y siguientes.

Primera aserción: `src/hpv/models/tr0/__init__.py`.

- Esperado: `27a5fd460bb8e56e83c4be521e5e4ceb010ddcecfde60066f41948a5e633e7a5`.
- Actual: `e82c69de50c5a1de637edbebf20faa21aedc781a1010aaa77085e4ff46f206bf`.
- Se recuperó H1 con coincidencia exacta del hash esperado.
- Ambas versiones solo contienen documentación: sus AST ejecutables son vacíos.

**Estado:** diferencia documental A demostrada. No se necesita una decisión científica para esa primera aserción. No se encontró una autorización individual para cada edición de texto; podría aprobarse su nueva versión documental con ambos contenidos preservados. **El método completo no queda resuelto:** su bucle sigue incluyendo otros modelos con revisiones científicas o tramos E.

### 3.3 y 3.4 parameters/__init__.py en proyecciones y waning

Pruebas:

- `test_projections.py::test_earlier_module_hashes_and_matlab_references_remain_unchanged`, subprueba `module='__init__.py'`.
- `test_waning.py::test_snapshot_integrity_and_earlier_modules_unchanged`, misma subprueba.

Ambos registros corresponden a un solo archivo y a una misma versión esperada:

- Esperado: `76fdfafc3864124655e6a7a774b524a0cfd18ea34bc7918c2fc3e0d8d5775585`.
- Actual: `ecbd281febfb5733d012d4de6d908cf6ae39ed47b8fb4cb3173f33f6db7207d4`.

El módulo actual solo contiene documentación y no ejecuta importaciones. Sin embargo, no se recuperó la versión esperada en el repositorio, MATLAB, historial local ni mediante variantes o parches. Un manifiesto que enumera el hash no contiene el texto original.

**Estado:** E, ambos registros pendientes. La hipótesis de edición documental es plausible, pero no está demostrada para ese hash. Falta la fuente histórica o una decisión explícita de adoptar una nueva línea base independiente sin afirmar equivalencia completa con aquella versión.

### 3.5 Condiciones iniciales de Tr0

Prueba: `test_waning_scientific_corrections.py::test_epidemiological_equations_and_initial_conditions_unchanged`, línea 135 y siguientes.

Primera aserción: `src/hpv/models/tr0/initial_conditions.py`.

- Esperado: `40cf992e68ce723edc97f1e15f21da92fee1a5fe5d7669a0d11b4be8d8fd9990`, registrado tanto en R1 como en el audit_before científico.
- Actual: `c3e15f38b173b9c8fe59082eb72c54e849520af737d0b068eefe71ccaf98f2ab`.
- Hay versiones de este archivo en el historial local, pero ninguna coincide con el hash esperado.
- La fórmula actual coincide con la documentación y la regresión de CI en seis escenarios archivados pasa.

**Estado:** E, no resuelto por la regresión. No se puede certificar si todo el delta fue documental, de importaciones o de validaciones. Se requiere recuperar la versión exacta o aprobar otra línea base con un alcance de validación explícito. No se cambiará la CI ni se adaptará su valor para resolver un hash.

## 4. Tabla completa de los 33 conflictos

El hash esperado es `after_sha256` de la sección `python` del libro R1, no el hash de un MAT ni necesariamente la primera versión MATLAB. Los hashes actuales se calcularon leyendo los bytes de cada archivo.

Se usa una clasificación estricta del tramo completo. Cuando falta la versión exacta se asigna E y se especifica la evidencia parcial existente, aunque haya un cambio B o C conocido en otra etapa.

| Archivo | Hash esperado | Hash actual | Diferencia identificada | Evidencia del cambio | Estado |
|---|---|---|---|---|---|
| `src/hpv/parameters/demography.py` | `837381dcaefd04ea4e42eeff7090578598d22f0b0ad34d176fbeeebee459404d` | `e96b76e3c60fc6ab87471792f53c62fd319438d562ac3e857c2f590758db087e` | Fórmulas actuales y traslado de CI contrastados con un snapshot anterior; falta la versión postraslado de hash esperado. | R1: before/parameters_demography.py.txt; R6: regresión de 6 222 resultados. | **E** |
| `src/hpv/parameters/__init__.py` | `76fdfafc3864124655e6a7a774b524a0cfd18ea34bc7918c2fc3e0d8d5775585` | `ecbd281febfb5733d012d4de6d908cf6ae39ed47b8fb4cb3173f33f6db7207d4` | Actualmente solo contiene documentación. No se recuperó el contenido de la versión esperada. | R1: hash histórico y manifiestos; historial local sin coincidencia. | **E** |
| `src/hpv/parameters/transmission.py` | `5dd8b9f9cc6149c25364bad4756a63dc520be6cb42a7d7aa23af7ade9794ecb5` | `4feb6945aae4b448d2f809cf183493411dab531410ea90dba040c01741a8809c` | Traslado de CI a módulo central identificado contra una etapa anterior; falta el contenido exacto postraslado esperado. | R1: before/parameters_transmission.py.txt; R6. | **E** |
| `src/hpv/parameters/progression.py` | `c1654e46bf01cc9e14da4a69d0e310267207f21dec8f7838cd06cba8a90b5edc` | `1aa333ee93372dc69b453c9ba027f25c8fe765f9813ba1c7358c400db1070081` | Traslado de clase/constructor CI y reexportación por alias; cuerpo de funciones compartidas contrastado con etapa anterior, no con el hash esperado. | R1: before/parameters_progression.py.txt; R6. | **E** |
| `src/hpv/parameters/waning.py` | `135f02baff9a7c1d210c4d4218b51d944964970c1804a6488244f47a28bbeba6` | `c80227f8564644a75ac8c399ba34b2f618aa3586bf913f451899f09a57cc27c3` | Se conocen cambios científicos de 61 meses, C16, matrices y curvas; no se reconstruyó la versión exacta que identifica este hash esperado. | R2 y R3: snapshots, parches, MAT y referencias Decimal; autorización documental de esas revisiones. | **E** |
| `src/hpv/parameters/projections.py` | `b791df269166df0bf91e7e5e3fe74d6aebf70b09647b3e29b89b76575a844c48` | `c6761241561fc204af10c675adff764d2574ec8c9881a0b625fd424cce574bab` | Logísticas y separación histórico/proyectado documentadas; falta la fuente exacta esperada para determinar todo el delta. | R1: hash; datos numéricos históricos y R6, sin copia exacta. | **E** |
| `src/hpv/data/inputs.py` | `eaca031ab49bb9ca33ead432b5834ea728bd28ce87e56aec831d92a44879b261` | `2bcb8232e44c0b1530628a2a3451eba7e174aec53c48666738d037b6692cc15e` | AST ejecutable idéntico tras excluir docstrings; difieren comentarios/documentación, no las operaciones. | R2: before_python/data/inputs.py, coincidencia SHA exacta. | **A** |
| `src/hpv/data/provenance.py` | `ed7c5ff0116cd728ef45fb45f072c047e6bc608691870a23dd819e2b38a60853` | `5ff4f9dc4fe603407ea8177fb604959b2c071910c45992b5c5a1c122a244d240` | Cambian metadatos de procedencia: K antigua deja de describirse como fuente operativa; se registran C16/matrices/calendario corregidos. Cambia salida de metadatos, no calcula directamente las curvas. | R2: before_python/data/provenance.py exacto; R2/R3 y sus documentos de corrección. | **C** |
| `src/hpv/data/recalculate.py` | `748a155e56b316c4eae97f0aedf79f72df55adc6cc4241bdcc38c37e0d86d34d` | `22db7742d05ae569772af4aa57b9558e1b0711300bdb7c9154ddec90e6bc3334` | Curvas exponenciales y lineales pasan de c['legacy_K_monthly'] a fit.K_monthly. Sí altera resultados gráficos/derivados. | R2: before_python/data/recalculate.py exacto; parche reversible; docs/waning_month61.md. | **C** |
| `src/hpv/data/__init__.py` | `4966dbc10726bae9d3c1fe0ed8de468b34f85ac14db1237f1a7b3e4604e23ccb` | `47246914f0a7689da20c4e1c9610ff783dc40ab2ef3ff98c27284eda02dcf12d` | Importaciones y exportaciones ejecutables idénticas al historial recuperado; cambian documentación y comentarios. | H2: historial VS Code h1ae.py; coincidencia SHA exacta. | **A** |
| `src/hpv/utils/vaccination.py` | `5a7b0f382799f62364ae43c115188e2acfafb80c79d38cf10eb418cf7258e27e` | `f192730ac2bdce8cabc8fd701253f9d7feb9a1b075437108bf58cec152a7a337` | coverage_to_rate conserva su cuerpo frente a una referencia más antigua; hay selector y calendario vacunal posterior. No se recuperó el archivo completo de hash esperado. | R4: snapshot previo de vacunación Tr0; código actual y sus metadatos; no copia exacta del archivo esperado. | **E** |
| `src/hpv/utils/numerics.py` | `2535668afc4615052df172f33004e8a209075274a42f1faecce6bd5da1f43a13` | `d09bf93e3b4417c6c0f8a1e14cbf5f75a55acf739edb5cb8d2940a3d1a2347b3` | Algoritmo de redondeo idéntico al constructor anterior _matlab_round, salvo nombre/docstring. Falta el archivo completo de hash esperado. | R4: progression.py previo; comparación de función, no identidad del archivo esperado. | **E** |
| `src/hpv/utils/colors.py` | `62a466e73920894f743e9501c586263f987cbb00a1ab0bdc8c5cc3345f9f0623` | `803e93ffa063bd47a58b41d97ce8583ded2703448c182488136b3ebff7c2bd81` | Funciones actuales de color e índices disponibles y con pruebas; no hay fuente exacta esperada para atribuir todo el cambio. | R1/R4: hashes y referencias MATLAB, sin copia exacta Python. | **E** |
| `src/hpv/utils/plotting.py` | `7c4331d0d95baf468bbb8563678cc2a91d6dfca1bb2fa6fb927a7a839a1d4757` | `6b5be47c8b31a85394ddf76ff1da03fba192ca75647b02288fd978e740430a48` | Herramientas de figuras actuales disponibles; delta exacto respecto de esta versión no verificable. | R4: manifiesto de extracción y archivo actual, sin copia exacta. | **E** |
| `src/hpv/utils/__init__.py` | `b89983f82199b06170a9f1cab8607d89f1d3c2ced2d03562f9035409a881fff1` | `9920ef5ab85fc76cafd1a9b90c2106cd66810b893f7bad2f59cbeb4ad7b59081` | Exporta utilidades y APIs actuales; falta versión exacta para comparar importaciones/exportaciones de esa etapa. | R4 y R1: manifiestos, sin copia exacta. | **E** |
| `src/hpv/utils/metrics.py` | `4a665ab9d86511a369462a7f4f2df7c60014dd48395b8bf533dbce3b226fdec7` | `329597abdc1117ba336f325d9af2f1e006bc2e4e75e35d4659397d974843274b` | Métricas actuales disponibles; falta versión exacta esperada. Una prueba numérica parcial no demuestra igualdad del módulo completo. | R1: linaje y código actual. | **E** |
| `src/hpv/models/tr0/__init__.py` | `27a5fd460bb8e56e83c4be521e5e4ceb010ddcecfde60066f41948a5e633e7a5` | `e82c69de50c5a1de637edbebf20faa21aedc781a1010aaa77085e4ff46f206bf` | Ambas versiones contienen únicamente docstrings; AST ejecutable vacío en ambas. Diferencia documental comprobada. | H1: historial VS Code t1Yk.py, coincidencia SHA exacta. | **A** |
| `src/hpv/models/tr0/initial_conditions.py` | `40cf992e68ce723edc97f1e15f21da92fee1a5fe5d7669a0d11b4be8d8fd9990` | `c3e15f38b173b9c8fe59082eb72c54e849520af737d0b068eefe71ccaf98f2ab` | Fórmula actual y regresión de CI verificadas; no se localizó la fuente exacta esperada. No puede afirmarse que todo el delta sea documental. | R1/R3: hashes; R6: resultados de CI archivados. | **E** |
| `src/hpv/models/tr0/vaccination.py` | `440e1106bda854ba51cf598a3e67cdd8f268451d4b7c7421152efc9b981a057f` | `654e2aab5ba19a09ce5b8f936ecad9568c5e4ab6802778f41fcb97dcc314977e` | Delegación actual a coverage_to_rate común y alias funcional comprobados contra etapa previa; falta wrapper exacto postextracción esperado. | R4: snapshot anterior al traslado, no el archivo de hash esperado. | **E** |
| `src/hpv/models/tr0/parameters.py` | `61178b40dcbd26d1bf32dc74b1ed96acde80edcde2168a72f1cbd3d7b81f11e6` | `91719aaa6f3636c4555cc2302d9e5ff888a3ec41888162313234578aa925b014` | Adaptación central actual documentada y con referencias numéricas; falta la fuente exacta de esta versión para comparar operaciones/validaciones. | R1: linaje; docs y fixtures Tr0. | **E** |
| `src/hpv/models/tr0/equations.py` | `a9572af21d6daf3d331148dc6b9764f9b7f7579f6fd88eb6d3543748fbb183fc` | `420b014285efc8c144e454e45d7c81a5e4f84e15e7d1fa98b811b0af087e0a58` | Ecuaciones actuales disponibles; no existe copia exacta esperada. No se certifica su delta mediante un hash ni por tests de otra versión. | R1 y referencias MATLAB/fixtures Tr0; no copia exacta Python. | **E** |
| `src/hpv/models/tr0/simulation.py` | `5f23e5b5e5f8cb957e5c15632abb3dfebbe6b4088eee89e4316ad0ad725c5e6e` | `c5bf5b0853f90163310011b1aa8eec5ed139ab5ab017241275bafee8ac32a7a8` | Integración actual disponible y probada; no se recuperó versión exacta esperada. | R1 y fixtures Tr0; sin copia exacta. | **E** |
| `src/hpv/models/tr0/diagnostics.py` | `75a7cb6c1763bba936319ba0732441c6f70d6b74633e2b76b54b2606bb605b5d` | `f704626b58ba1db6088ce6623fb4ad0bbade19eca7c15c3b1a9b6dddfc020ab5` | Diagnósticos/R0 actuales disponibles; el contenido del hash esperado no se recuperó. No se revisa ni recalcula R0 en esta auditoría. | R1 y fixtures de diagnósticos Tr0. | **E** |
| `src/hpv/models/tr0/plotting.py` | `0275a485ae8fcac61bb3ceafb238845211d56081158d6006f99853028d440eb1` | `fb6f95968433b65e30d87911e86d20cede9d832836067642eafa6c2fe0f584c0` | Gráficas actuales y pruebas disponibles; delta de fuente exacto pendiente. | R1 y fixtures de gráficas Tr0. | **E** |
| `src/hpv/models/tr0/main.py` | `a03aa0644cceffc7bda4cf4ab83b571c3efcd0e2645543b5d70be31bc9ba2966` | `8c6653b44f607e0be728fce75ac1070eaba59869c5c715a9442b9976c29977cc` | Coordinador actual disponible; no hay copia exacta esperada para comparar su configuración completa. | R1 y fixtures de ejecución Tr0. | **E** |
| `src/hpv/models/tr4/__init__.py` | `5e62e7b8271adc19f105485488d15ebdca1e82107cd8cc0f51ddac2ab16cf8d8` | `d3056d68fb24eb91c876605d83c2f2111fee85e578128165eb74db4caadb0475` | Exportaciones actuales incluyen APIs posteriores; falta archivo exacto esperado para atribuir el delta completo. | R1 y docs/tr4_formulation.md. | **E** |
| `src/hpv/models/tr4/parameters.py` | `2513cd0714e27d06d57c72101bb3ab2094609bdf139337a3411d4035bd81f24a` | `3051508be145b5e5488a1f05ca782dfdff09f825b9bf7f63b3a846c33e6dd3b9` | Egresos centrales y beta calculada actuales documentados; sin fuente exacta esperada de este tramo. | R1; docs/tr4_formulation.md; referencias de simulaciones. | **E** |
| `src/hpv/models/tr4/initial_conditions.py` | `8ed2721a0dc54447b5035e88aee6b99c6300f08ae307b6c344856e046c861a5f` | `13989d3d702650976d7c843a49564f97ad582c794b519d43254eb50a9cc48658` | CI de ocho estados verificadas numéricamente y contra fórmulas; falta fuente exacta esperada. | R1/R6 y src/hpv/models/tr4/initial_conditions.py. | **E** |
| `src/hpv/models/tr4/equations.py` | `62f286f7aaee83d902e88ca0331b5f2aba5562e3260e764396bfe7524a534586` | `e6eeb48ab0482372a7bff2b1c6173980c9dba51ae7f9e08e23b343d4577ca0bc` | Se conocen egresos directos y selector de tres modos posteriores, autorizados en entregas recientes; falta el tramo anterior desde este hash. | R1, R5: dos registros nuevos de linaje; informes de modos demográficos. | **E** |
| `src/hpv/models/tr6/parameters.py` | `f6bb35286f7452483c5b99d0e743063fa90a2bfcbd780b06501d25558e39ee80` | `9223bccb21d9d31b05e84b73727679992380e2bd5cba86531b419856a39c5f30` | Frente a copia exacta: J_d antes omitía muC y ahora usa pf.d; añade beta calculada, calendario vacunal y metadatos corregidos. No es equivalencia documental. | R3: before/python/models/tr6/parameters.py exacto; docs/tr6_formulation.md y pruebas corregidas; alcance científico documentado. | **C** |
| `src/hpv/models/tr6/initial_conditions.py` | `97777c9d10e58c8ad9fdacf42617c4c6df81e2e295af3490c386f7a7592064c7` | `c482813ef83d96bcfdf6cb7ee9d5bba0815050294b6c5c29d61add922ac88a5f` | CI actuales coinciden con Tr4 y escenarios históricos; no se recuperó fuente exacta esperada. | R1/R6; constructor actual. | **E** |
| `src/hpv/models/tr6/equations.py` | `9719cfd09282313b40c539a7e6c53446c0bab2f97b99183744f9a66cdbb54710` | `1363fdb8734551dea33bd1482ce4787c4146078a08ff11c61c87b70233b14b87` | Se conocen egresos directos y selector actual, con autorizaciones recientes; no se verificó el tramo completo desde el hash esperado. | R1/R5; informes de modos y referencias numéricas. | **E** |
| `src/hpv/models/tr6/__init__.py` | `84fe49c863f77bd42058f83a9f70b859f18214cd562620c280b284bf8fadcd41` | `ed8750341c451727d8740b670c00ca7c01a1917486d4ae3081dee57f52a0e161` | Exportaciones actuales disponibles; falta la versión exacta esperada para verificar si el delta es solo documentación o también API. | R1 y módulo actual. | **E** |

### 4.1 Conflicto adicional en new_python, fuera de los 33

La prueba del libro de linaje también recorre la sección `new_python`, pero se detiene antes en los conflictos de `python`. Se encontró:

| Archivo | Esperado | Actual | Estado |
|---|---|---|---|
| src/hpv/parameters/initial_conditions.py | `b6234fa7cf99bd5e5c266dbcc5502cb17623278ea6353b2d0531adb40a2566a7` | `bb3e4b87d1ce5533dc2a45963ba6ba32d4358fd12e46eea9cebf518b16ad20da` | E: versión esperada no recuperada |

Se revisaron 12 versiones del historial local de este archivo y los fixtures disponibles. Las fórmulas y alias actuales se verificaron numéricamente, pero eso no prueba identidad del contenido anterior. Este es un **34.º conflicto de archivo respecto de ambas secciones**, no un nuevo registro de fallo de los logs originales.

### 4.2 Cambio científico concreto que no debe confundirse con documentación

La copia exacta recuperada de `tr6/parameters.py` omitía muC en J_d:

```python
# Versión esperada recuperada
J_d = series("pf", "mfAs") - series("pf", "mCAs")
# Versión actual
J_d = series("pf", "d")  # d central incluye muC
```

También se añadieron betas calculadas con CI fijas y calendarios de vacunación. Esto altera entradas del modelo y su egreso de CC. Está descrito en `docs/tr6_formulation.md` y sus pruebas corregidas; no debe resolverse afirmando que todo el archivo cambió solo en comentarios.

En `data/recalculate.py`, la fuente operativa de K para curvas y variante lineal pasó de K histórica a K ajustada. En `data/provenance.py` se actualizan fuentes y notas de esa revisión; el delta de este último afecta metadatos, no calcula directamente nuevas trayectorias.

## 5. Verificación de condiciones iniciales

Se calcularon objetos nuevos en memoria con entradas centrales existentes, sin sustituir datos ni escribir escenarios. Las cantidades son adimensionales, normalizadas de manera independiente por sexo. La escala por 100 000 se usa para presentación y no reemplaza los estados de integración.

| Modelo | Orden | CI actual |
|---|---|---|
| Tr0 | Sf,Vf,If,Rf,Cf,Sm,Vm,Im,Rm | (0.975682, 0, 0.024, 0, 0.000318, 0.95, 0, 0.05, 0) |
| Tr4 | Sf,Vf,If,L,H,Cf,Sm,Im | (0.9409056042577931, 0.027775595742206824, 0.024, 0.0062832, 0.0007176, 0.000318, 0.95, 0.05) |
| Tr6 | Sf,Vf,If,L,H,Cf,Sm,Im | Igual a Tr4 |
| Tr8 | Sf,Vf,If,L,H,Cf,Sm,Vm,Im | (0.9409056042577931, 0.027775595742206824, 0.024, 0.0062832, 0.0007176, 0.000318, 0.95, 0, 0.05) |

Los cuatro vectores son finitos y no negativos; sus sumas femenina y masculina son 1. Las pequeñas diferencias de representación binaria no son cambios de CI. Tr0 fija V/R iniciales a cero; no debe forzarse a usar la vacunación inicial o las lesiones L/H de Tr4/Tr6/Tr8.

La vacunación femenina central se obtiene de la cohorte de 15 años aproximada por P15_19_f/5, dividida por Nf_datos de 2016 y multiplicada por 0,83. L, H y Cf son productos de prevalencias documentadas; no se sustituyen por probabilidades de progresión. Los parámetros anuales de referencia de Tr0 se consultan en 2022, pero sus prevalencias iniciales proceden del constructor central. Esta convención temporal debe conservarse explícita, no inferirse de los nombres de archivo.

Se verificó que:

- `progression.calculate_initial_conditions is initial_conditions.calculate_initial_conditions`.
- `progression.ProgressionInitialConditions is initial_conditions.InitialConditions`.
- La anchura de cohorte y los conteos suministrados se propagan al escenario actual sin recargar entradas originales silenciosamente.
- La prueba de regresión en seis escenarios, incluida cobertura, infección, lesiones y cambios demográficos, conserva los resultados archivados no afectados por las revisiones de anticuerpos.

### 5.1 Límite de normalización de Tr8 con Vm inicial no nulo

Con `initial_male_vaccinated=0.1` suministrado **solo a un objeto diagnóstico en memoria**:

- Política `matlab_original`: Nm(0)≈1,1 porque Sm=N0M−Im y Vm se suma aparte.
- Política `population_consistent`: Nm(0)=1 porque Sm=N0M−Vm−Im.

Es una diferencia de formulación documentada y preservada. Los escenarios de referencia tienen Vm(0)=0 y no exhiben ese exceso. La conservación de un total inicial por los modos demográficos no corrige esta construcción ni debe forzarlo artificialmente a uno.

### 5.2 Reproducibilidad de trayectorias disponibles

Se ejecutaron en memoria 12 simulaciones de 2016–2040, h=0,025: Tr4/0, Tr6/0, Tr8/0 y Tr8/4 por los tres modos. Cada una coincidió exactamente con su CSV de `docs/constant_population_differentiated_2026-11-03/simulations/`: máximo absoluto 0,0.

Esta verificación no es una referencia MATLAB independiente ni cubre todos los escenarios posibles. La equivalencia Tr6–Tr8 ya verificada en los tres modos no demuestra la equivalencia de ambos con cada script MATLAB histórico.

### 5.3 Documentación de CI que necesita aclaración

En el constructor central actual hay comentarios que describen CI_Im como mujeres/2,4 %, aunque el valor es 0,05 y el campo corresponde a hombres; el comentario de prevalence_C_100k tampoco describe correctamente su entrada. Las operaciones verificadas usan los campos correctos. Se propone una corrección documental posterior, sin tocar parámetros. No se modificaron esos comentarios durante esta auditoría.

## 6. Trazabilidad científica de anticuerpos

| Etapa | Fuentes y referencias | Criterio de cálculo y limitación |
|---|---|---|
| Histórica | `tests/fixtures/waning/matlab4/`, matlab9, MAT antiguos y tabla K conservada | No identificar automáticamente K almacenada con la K de un nuevo ajuste. El ajuste histórico usa una etapa distinta del calendario/datos. |
| Corrección month61 | R2: fuentes MATLAB capturadas, MAT, referencia Decimal y Python before/parche | A/C usan [7,21,48,61]; B/D [7,21,48]. El booster es en 60 meses y no convierte la última observación en mes 60. Esta etapa aún conserva C16=17891 en el ajuste y sustituciones cruzadas de matrices. Las curvas centrales pasan a K ajustada. |
| Corrección científica posterior | R3: fuentes corregidas, fit_reference.mat, curves_reference.mat, Decimal y parches | C16 del ajuste pasa a 17861; celdas centrales B18/D18 usan su propio genotipo; curvas comparten origen del estudio en mes 7. El fit/omega tiene referencia MATLAB propia. |
| Snapshot de gráficas de R3 | CaidaDeAnticuerpos.m archivado y curvas de referencia | El script archivado conserva las cuatro referencias HPV18 a protect.alpha, no definida. Su captura no prueba que se ejecutara correctamente ese bloque HPV18; la referencia de curvas/cruces ejecutada debe interpretarse según su alcance. |
| MATLAB de trabajo posterior | CaidaDeAnticuerpos.m actual | Sustituye los cuatro campos por protect.alpha1 y activa cuatro llamadas de gráficas HPV18; ya no coincide con el hash del snapshot R3. |
| Python actual | waning.py y módulos centrales actuales | Usa ajuste de 61 meses, C16=17861, matrices corregidas y cruces para los ocho grupos; la elección alpha1 para las curvas representa el umbral del 1 % existente, no una tolerancia poblacional. |

K sigue siendo decaimiento mensual de anticuerpos; omega es una tasa efectiva derivada de un umbral. El ajuste usa A0 extrapolado para su umbral, mientras las curvas y cruces usan el pico medido y su calendario. No se debe convertir el tiempo del cruce gráfico en una omega alternativa sin cambiar el modelo científico.

Se verificaron las siguientes siete pruebas, todas aprobadas:

1. Regresión numérica no afectada de la reorganización de CI.
2. Identidad de alias centrales de CI.
3. Propagación de conteos y anchura de cohorte.
4. Fit y protección actuales contra el MAT corregido.
5. Cambio de título de ajuste limitado a C16 frente a la etapa antes de la corrección.
6. Dos celdas de matrices corregidas con el mismo ajuste.
7. Igualdad de selección por grupo/matriz en Tr6/Tr8 para los grupos HPV18 comprobados.

También se evaluó en memoria cada cruce actual: pico*exp(−K*(t_cross−7)) coincide con el umbral alpha1 con residuo absoluto máximo aproximado **1,28e−13 EU/mL**. Esto verifica la identidad numérica Python; no reemplaza una ejecución completa del script MATLAB actual ni valida clínicamente el umbral.

### 6.1 Comparaciones que no deben tratarse como equivalencias

- No comparar K histórica almacenada con K reajustada esperando identidad.
- No comparar ajustes de 60 y 61 meses como si usaran las mismas entradas.
- No comparar C16=17891 y C16=17861 con un mismo esperado sin indicar versión.
- No exigir igualdad de celdas B18/D18 antiguas cruzadas con las corregidas por genotipo.
- No comparar curvas con origen temporal distinto sin explicitarlo.
- No exigir que el MATLAB de gráficas HPV18 posterior conserve el hash de un script con campos no definidos.
- No presentar una copia previa a la corrección de muC como equivalente al adaptador Tr6 actual.

Hay documentación de varias etapas mezclada en un mismo archivo: `docs/tr6_formulation.md` conserva párrafos sobre celdas HPV18 cruzadas y valores omega anteriores, mientras código y otros apartados describen matrices corregidas. `docs/waning_scientific_corrections.md` conserva un pendiente HPV18 que ya difiere del script de trabajo actual. Deben versionarse o marcarse como historia; no usarse simultáneamente como especificación actual.

## 7. Qué puede corregirse y qué debe seguir pendiente

La decisión siguiente cubre cada uno de los 26 registros originales. “Actualizable” significa que hay una propuesta verificable para una nueva prueba/versionado; **no** que deba reemplazarse el hash antiguo ni que un método entero quede resuelto.

Abreviaturas: PROJ = `test_projections.py::test_earlier_module_hashes_and_matlab_references_remain_unchanged`; WAN = `test_waning.py::test_snapshot_integrity_and_earlier_modules_unchanged`.

| Registro / prueba | Decisión diagnóstica | Evidencia o condición necesaria |
|---|---|---|
| 1. Demography: identidad MATLAB | Actualizable separando snapshot y versión de trabajo | Se compararon ambas fuentes; delta solo en comentarios. Mantener snapshot y MAT históricos. |
| 2. Reorganización: comentarios literales | Pendiente de decisión documental | Siete cadenas identificadas; no hay autorización específica de retirada literal. |
| 3. Reorganización: todos los modelos intactos | Primera aserción Tr0 init actualizable; método completo pendiente | H1 demuestra A. El resto del bucle incluye cambios distintos, varios E. |
| 4. Reorganización: libro de linaje | No actualizar globalmente | Revisar 33 conflictos más la entrada new_python adicional; solo seis tramos exactos recuperados. |
| 5. PROJ [demography] | Identidad E; añadir validación numérica actual independiente es viable | Recuperar versión postraslado esperada o aprobar línea base nueva sin afirmar continuidad exacta. |
| 6. PROJ [parameters init] | Pendiente | Falta fuente esperada; no se resuelve por AST vacío actual. |
| 7. PROJ [transmission] | Identidad E; regresión funcional disponible | Falta fuente exacta esperada; la evidencia del traslado no completa ese tramo. |
| 8. PROJ [progression] | Identidad E; alias y regresión funcional disponibles | Igualdad numérica no sustituye recuperación de fuente. |
| 9. PROJ [waning] | Versión científica actual validable; hash histórico pendiente | Elegir referencias por versión; no igualar épocas de ajuste distintas. |
| 10. PROJ [MATLAB] | Actualizable como registro 1 | Separar equivalencia ejecutable e identidad histórica. |
| 11. Tr0: integridad general | Pendiente de dependencias completas | Se detiene en demography; no evalúa todos sus módulos. |
| 12. Tr0 diagnostics: integridad | Pendiente de dependencias completas | No demuestra un fallo en el cálculo de diagnósticos ni permite aprobar todas las fuentes. |
| 13. Tr0 main: integridad | Pendiente de dependencias completas | Revisar cada archivo, no reemplazar solo el primer hash. |
| 14. Tr0 plotting: integridad | Pendiente de dependencias completas | Separar snapshots de prueba de versión actual de figuras. |
| 15. Tr6: source_snapshot | Pendiente de cadena completa; pruebas matemáticas actuales separables | Incluye dependencias con E y cambios C documentados. |
| 16. Tr8: source_snapshot | Igual que registro 15 | Su equivalencia actual con Tr6 no valida todo su pasado de fuentes. |
| 17. Utils: AST coverage_to_rate | Comparador funcional actualizable con evidencia disponible | La referencia de función sí está archivada; solo difiere el docstring en ese AST. Mantener referencia y tests de firma/tipos/errores. |
| 18. Utils: integridad de archivos | Archivo esperado V0 pendiente; alias funcional validable | No reemplazar todo el hash de Tr0/vaccination por comprobar una función compartida. |
| 19. Utils: AST redondeo | Comparador funcional actualizable | AST ejecutable coincide tras normalizar nombre/excluir docstring; conservar referencia original. |
| 20. Waning: MATLAB de trabajo | Versionar revisión HPV18 y validar su ejecución aislada posteriormente | Cambio activo, no documental; los cruces Python pasan identidad de umbral. No hay nueva ejecución MATLAB completa aquí. |
| 21. WAN [demography] | Igual que registro 5 | E para tramo exacto. |
| 22. WAN [parameters init] | Igual que registro 6 | Es el mismo archivo, no otro defecto independiente. |
| 23. WAN [transmission] | Igual que registro 7 | E para tramo exacto. |
| 24. WAN [progression] | Igual que registro 8 | E para tramo exacto. |
| 25. Waning recalculation: otros módulos intactos | Pendiente de su etapa exacta y revisión del alcance | Su hash esperado de progression es 0c2398..., distinto del postraslado c1654e...; no confundir ambas etapas. |
| 26. Scientific corrections: ecuaciones/CI intactas | CI Tr0 pendiente; resto del bucle requiere versionado | El primer archivo falla antes de alcanzar cambios demográficos autorizados posteriores. |

### 7.1 Estrategia que preserva el valor de las pruebas

Se propone conservar separadamente:

1. **Integridad histórica:** verificar que los snapshots archivados y sus manifiestos siguen intactos.
2. **Cadena de revisiones:** enlazar fuentes recuperadas con cambios aprobados, indicando explícitamente los tramos que no se pueden reconstruir.
3. **Implementación actual:** una referencia de versión declarada, pruebas numéricas independientes y controles de API.
4. **Versiones científicas:** referencias distintas para cada calendario/dato/ecuación intencionalmente diferente.

Si una fuente antigua no puede recuperarse, se podría aprobar una línea base actual verificada, pero debe decir “nueva línea base”, no afirmar que se demostró igualdad o derivación exhaustiva desde los hashes perdidos. No se proponen saltos silenciosos, skip globales, eliminación de pruebas ni reemplazos masivos de hashes.

## 8. Riesgos científicos y límites

- **Riesgo alto de trazabilidad:** los bucles se detienen en el primer fallo y ocultan otras revisiones. Los 26 registros no delimitan todo el trabajo pendiente.
- **Egresos de CC:** Tr6 pasó de omitir muC a incluirla en J_d, y los modos conservativos tienen mecanismos diferentes. Una referencia anterior no es equivalente por definición.
- **Anticuerpos:** mezclar calendarios, genotipos y K almacenada/ajustada puede cambiar omega o la interpretación de las curvas.
- **CI:** los valores de referencia y alias actuales son coherentes en las pruebas realizadas, pero faltan fuentes exactas de varios constructores y de la nueva sección central del libro.
- **Tr8 con Vm inicial positivo:** la política original puede dar un total mayor que el nominal. No lo corrige la conservación del total inicial.
- **Documentación:** algunos párrafos y comentarios describen etapas diferentes o etiquetas incorrectas; pueden inducir decisiones científicas equivocadas sin alterar las operaciones actuales.
- **Fuentes E de Tr0 y otros módulos:** no se puede certificar que sus diferencias completas sean solo comentarios, aunque sus pruebas numéricas disponibles pasen.

No se confirmó en estas comprobaciones una inconsistencia numérica nueva de los escenarios de referencia. Esa afirmación tiene el alcance de las pruebas descritas, no el de una auditoría universal de todos los posibles datos, modos o resultados de R0.

## 9. Prioridad de correcciones propuestas

1. Conservar y localizar durablemente las seis fuentes recuperadas —incluido el historial local del editor— tras autorización; no sobrescribir el historial ni los snapshots existentes.
2. Recuperar fuentes esperadas de CI/Tr0/parameters init y revisar la entrada central adicional. Definir qué tramos seguirán declarados no verificables.
3. Fijar una matriz de versiones científicas de anticuerpos y de egresos, con referencias correspondientes y documentación histórica claramente delimitada.
4. Resolver la preservación de los siete comentarios y las etiquetas documentales incorrectas de CI.
5. Diseñar una ampliación explícita del linaje y separar comprobaciones históricas, funcionales y científicas; examinar todos los archivos aunque falle uno.
6. Ejecutar entonces las pruebas corregidas y la suite completa, distinguiendo fallos nuevos, resueltos y deliberadamente pendientes.

## 10. Tabla de decisiones para autorización

| Acción propuesta | Archivos afectados | Justificación | Riesgo | ¿Requiere autorización? |
|---|---|---|---|---|
| Archivar copias recuperadas con hash y procedencia | Nuevo fixture de auditoría, H1/H2 y cuatro copias exactas | El historial local no garantiza conservación futura | Bajo; no cambia cálculos | Sí, para crear referencias nuevas; no se hizo |
| Recuperar versiones faltantes o declarar formalmente el hueco | 27 archivos E y constructor central adicional | No inventar contenido a partir de hashes | Alto si se aceptan sin revisión | Sí para adoptar una nueva línea base; búsqueda adicional de lectura no altera producción |
| Resolver preservación de comentarios | Tres módulos de parámetros y constructor central | Existe promesa de preservación literal y siete pérdidas | Bajo numérico; relevante documental | Sí |
| Corregir etiquetas documentales de CI | parameters/initial_conditions.py | Comentarios de sexo/prevalencia no describen sus valores | Bajo, si no se tocan fórmulas | Sí |
| Versionar documentación de anticuerpos y modelos | docs/tr6_formulation.md, waning_scientific_corrections.md y referencias relacionadas | Evitar mezclar etapas antiguas y actuales | Medio de interpretación científica | Sí |
| Añadir validación aislada de MATLAB HPV18 actual | Nuevo fixture o salida aislada, sin sobrescribir MATLAB | Referencia antigua no acredita el bloque nuevo | Medio | Sí para generar referencias; no se ejecutó aquí |
| Ampliar linaje y comparadores de integridad | tests/source_lineage.py y pruebas involucradas | Mantener trazabilidad sin equivalencias falsas | Medio si se relajan verificaciones | Sí; no modificar hashes históricos automáticamente |
| Ajustar comparación AST de utilidades | tests/test_utils.py | Docstring no debe confundirse con cambio de algoritmo | Bajo, conservando tests de resultados/API | Sí |
| Cambiar ecuaciones, CI, parámetros o modos demográficos | Producción Tr0/Tr4/Tr6/Tr8 | No existe autorización de corrección en esta auditoría | Alto científico | Sí, con propuesta y validación separadas; no se propone una corrección automática |

El único cambio realizado en el espacio del proyecto durante esta auditoría es la creación de este informe. La comparación final de SHA-256 verificó **952 archivos anteriores intactos**, ningún archivo anterior modificado o eliminado y este informe como único archivo nuevo. No se guardaron scripts auxiliares, resultados numéricos nuevos ni copias del historial local.

