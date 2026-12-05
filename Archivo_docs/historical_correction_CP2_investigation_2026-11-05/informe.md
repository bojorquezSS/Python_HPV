# CP2: investigación de evidencia histórica y diagnóstico de empaquetado

Fecha: **05/11/2026**, America/Hermosillo. Fase exclusivamente de investigación, autorizada por el usuario. Único archivo creado: este informe. No se incorporan copias recuperadas, raíces independientes, referencias nuevas ni correcciones.

## 1. Resultado y alcance

**No se localizó una fuente exacta para ninguno de los 28 hashes E.** Se encontraron versiones atribuidas a los mismos archivos, con hashes diferentes, en fixtures, historial de VS Code y el ZIP de la línea base. Se conserva E01–E28: una versión semejante no reemplaza el contenido esperado. El resultado negativo se limita a las ubicaciones y formatos efectivamente revisados, no prueba inexistencia en otro equipo, copia o servicio.

Para empaquetado se verificó una copia exacta del **before** de utilidades. El **after** esperado por M13/M08 no se encontró. G1 sigue sin registro de `pyproject.toml` en `source_lineage.json/python`. Además, los metadatos de la instalación local no incluyen el extra `reconstruction` declarado actualmente: es una desalineación técnica observada, pendiente de verificación operativa autorizada, no una demostración de fallo de los modelos.

Se conservan **A=3, C=3, E=28**, los 26 identificadores originales pendientes, los 18 métodos y sus correspondencias 55 puntos/609 instancias. Los tres C y MATLAB HPV18 no reciben aprobación científica. No se implementan CP3–CP7. Tampoco se modifica el contrato G o se ejecutan pruebas.

Fuentes de referencia:

- [C0, CP2 y los 28 tramos](../historical_correction_plan_2026-11-04/informe.md).
- [CP1](../historical_correction_CP1_2026-11-04/informe.md) y [aprobación documental limitada](../historical_correction_CP1_approval_2026-11-05/informe.md).
- [Auditoría de integridad](../integrity_audit_2026-11-03/informe.md), [trazabilidad 2B](../test_separation_2B_2026-11-03/informe.md), [plan por aserciones](../test_separation_2D2B_2026-11-03/informe.md).
- [Libro R1](../../tests/fixtures/initial_conditions_reorganization/source_lineage.json), [índice de evidencia B0](../../tests/fixtures/revision_evidence/index.v1.json), [matriz B1.1](../test_separation_2D2C_B1_1_2026-11-04/mapping_diagnostics.json).
- [B2.5 final PEI](../test_separation_2D2C_B2_5_2026-11-04/final/pei_diagnostic.json) y [comparación de IDs originales](../test_separation_2D2C_B2_5_2026-11-04/final/comparison.json). Se leen resultados archivados, no se repiten evaluadores.
- [Manifiesto de utilidades](../../tests/fixtures/utils/manifest.json), [manifiesto Tr0 main](../../tests/fixtures/tr0_main/manifest.json) y [helper original](../../tests/source_lineage.py).

## 2. Búsqueda efectivamente realizada

Se calcularon SHA-256 de bytes sin normalizar finales de línea, codificación ni comentarios. No se aplicaron/revirtieron parches ni se reconstruyeron fuentes aproximadas; los parches existentes se incluyeron como archivos disponibles. Un hash escrito en un informe o JSON es evidencia de una expectativa, no del contenido cuyo hash describe.

| Dominio | Cobertura y resultado |
|---|---|
| Proyecto | **1372 archivos** de `src`, `tests`, `docs`, `examples`, `results` y archivos de la raíz, excluyendo bytecode. Incluye fixtures, índices, parches, respaldos durables, registros B2 y resultados actuales. Ningún contenido de archivo coincide con los 28 hashes buscados. |
| Árbol MATLAB | **234 archivos** con extensiones `.py/.txt/.toml/.json/.m/.bak/.orig/.patch/.zip`, excluyendo `.git`. Se buscan bytes, no equivalencia de fórmulas Python/MATLAB. No se leen MAT como si fueran fuentes Python. |
| ZIP de línea base | **35 miembros** `.py/.toml/.txt/.bak/.orig` leídos directamente de `docs/baseline_tr6_tr8_2026-11-03/source_snapshot.zip`, sin extraer ni ejecutar. No contiene los endpoints E esperados; varios miembros coinciden con producción actual. |
| VS Code History | Se inspeccionaron **44 índices `entries.json`**; **42** asociados a archivos del proyecto. Se leyeron las **136 versiones** asociadas específicamente a los 28 archivos E. Ninguna coincide con su hash esperado. |
| Historial de empaquetado | Ninguno de los 44 índices identifica un `pyproject.toml` asociado a HPV. No se afirma que nunca haya existido historial en otra ubicación. |
| VS Code Backups | `C:/Users/bojor/AppData/Roaming/Code/Backups` existe, pero no contiene archivos en el recorrido realizado: cero buffers disponibles para investigar. |
| Directorios hermanos | Se enumeraron candidatos de fuente/respaldo en `VisualStudio`, `Colab Notebooks` y `Octave`. Solo aparecieron tres scripts de ejemplos ajenos a HPV en VisualStudio; se excluyeron sin leer sus contenidos. No aparecieron candidatos de las extensiones seleccionadas en los otros dos. No se analizaron notebooks como contenedores de fuentes. |
| Historia Git | No se encontró `.git` en Python_HPV ni en sus ascendentes hasta G:/; `git` no está en PATH. No hubo historia de commits accesible en ese alcance. |
| Errores | Cero errores de lectura/ZIP/JSON en los archivos de la búsqueda principal y el historial seleccionado. |

Las 136 versiones son el subconjunto de **E01–E28** de esta búsqueda; no deben compararse como si fueran el mismo denominador que las 175 versiones de los 33 archivos de una auditoría anterior o las 12 del constructor central entonces revisadas por separado. El historial se seleccionó por URI de recurso decodificada y ruta completa del proyecto, no por un nombre genérico como `__init__.py`.

No se consultaron historial remoto de Google Drive, otros equipos, correo, repositorios remotos, papelera, bases SQLite del editor ni todos los perfiles del sistema. No se usaron redes ni herramientas de restauración. La ausencia local no agota esas posibilidades. Los hashes de todos los archivos examinados se compararon por contenido con todos los objetivos, aunque su nombre no coincidiera con la ruta esperada; la asociación de candidatos por archivo se documenta aparte.

## 3. Inventario individual E01–E28

**Identidad del tramo:** E01–E27 usan `tests/fixtures/initial_conditions_reorganization/source_lineage.json#python/<archivo>/after_sha256`; E28 usa `new_python/src/hpv/parameters/initial_conditions.py`. E28 no es una entrada perdida de `python` ni el conflicto G1 de empaquetado.

La columna «puntos exactos» identifica descriptores B1.1 que declaran el mismo archivo y hash esperado. Las dependencias G de otros puntos pueden llegar a ese endpoint desde un hash de entrada distinto: su alcance contextual se separa en la sección 4. Se conservan las etapas diferentes; no se fusionan expectativas por nombre de archivo.

Estado común de todas las filas: **E / fuente exacta no recuperada**; sí hay versiones asociadas no idénticas. «V» cuenta versiones de historial leídas y «H» hashes distintos entre ellas; no son fuentes recuperadas. La evidencia parcial R1/R4/R5/R6 conserva el significado definido en C0.

| E / archivo | SHA-256 histórico esperado | Métodos/puntos exactos | Evidencia parcial disponible y resultado | Historial V/H | Posible referencia independiente posterior |
|---|---|---|---|---:|---|
| **E01** / `src/hpv/parameters/demography.py` | `837381dcaefd04ea4e42eeff7090578598d22f0b0ad34d176fbeeebee459404d` | M04.b | Before R1 y regresión CI R6; falta el endpoint postraslado. **No recuperada.** | 23/22 | N-P: parámetros centrales |
| **E02** / `src/hpv/parameters/__init__.py` | `76fdfafc3864124655e6a7a774b524a0cfd18ea34bc7918c2fc3e0d8d5775585` | M04.b, M05.a, M05.c, M05.e, M06.e, M07.a, M08.a, M09.a, M10.b, M11.b, M16.c, M16.e, M16.g | Contenido actual documental e historial; falta el texto esperado. AST actual vacío no demuestra A. **No recuperada.** | 1/1 | N-P: parámetros centrales |
| **E03** / `src/hpv/parameters/transmission.py` | `5dd8b9f9cc6149c25364bad4756a63dc520be6cb42a7d7aa23af7ade9794ecb5` | M04.b | Before R1 y traslado parcial de CI; no recuperan todo el endpoint. **No recuperada.** | 9/9 | N-P: parámetros centrales |
| **E04** / `src/hpv/parameters/progression.py` | `c1654e46bf01cc9e14da4a69d0e310267207f21dec8f7838cd06cba8a90b5edc` | M04.b | Before R1 y alias/CI; R4 conserva otra etapa. No confundir con el before de M17. **No recuperada.** | 10/10 | N-P: parámetros centrales |
| **E05** / `src/hpv/parameters/waning.py` | `135f02baff9a7c1d210c4d4218b51d944964970c1804a6488244f47a28bbeba6` | M04.b, M05.e, M06.e, M07.a, M08.a, M09.a, M10.b, M11.b | Before R2/R3 y parches/validaciones de sus ajustes; no corresponden al hash esperado. **No recuperada.** | 11/11 | N-P: parámetros centrales |
| **E06** / `src/hpv/parameters/projections.py` | `b791df269166df0bf91e7e5e3fe74d6aebf70b09647b3e29b89b76575a844c48` | M04.b, M06.e, M07.a, M08.a, M09.a, M10.b, M11.b | Datos/logísticas y referencias numéricas R6; no recuperan la fuente completa. **No recuperada.** | 16/16 | N-P: parámetros centrales |
| **E07** / `src/hpv/utils/vaccination.py` | `5a7b0f382799f62364ae43c115188e2acfafb80c79d38cf10eb418cf7258e27e` | M04.b, M07.a, M08.a, M09.a, M10.b, M11.b, M13.a, M17.a | R4 conserva coverage_to_rate anterior; no el módulo compartido esperado. F21 no cubre todo el módulo. **No recuperada.** | 3/3 | N-U: API/utilidades |
| **E08** / `src/hpv/utils/numerics.py` | `2535668afc4615052df172f33004e8a209075274a42f1faecce6bd5da1f43a13` | M04.b, M07.a, M08.a, M09.a, M10.b, M11.b, M13.a, M17.a | R4 conserva el algoritmo previo de redondeo; no el módulo nuevo completo. **No recuperada.** | 3/3 | N-U: API/utilidades |
| **E09** / `src/hpv/utils/colors.py` | `62a466e73920894f743e9501c586263f987cbb00a1ab0bdc8c5cc3345f9f0623` | M04.b, M07.a, M08.a, M09.a, M10.b, M11.b, M13.a, M17.a | Referencias MATLAB y API de color/índices; no una copia Python del endpoint. **No recuperada.** | 4/4 | N-U: API/utilidades |
| **E10** / `src/hpv/utils/plotting.py` | `7c4331d0d95baf468bbb8563678cc2a91d6dfca1bb2fa6fb927a7a839a1d4757` | M04.b, M07.a, M08.a, M09.a, M10.b, M11.b, M13.a, M17.a | R4 y pruebas de figuras/API; no el archivo esperado. **No recuperada.** | 1/1 | N-U: API/utilidades |
| **E11** / `src/hpv/utils/__init__.py` | `b89983f82199b06170a9f1cab8607d89f1d3c2ced2d03562f9035409a881fff1` | M04.b, M07.a, M08.a, M09.a, M10.b, M11.b, M13.a, M17.a | Exports actuales y versión local del módulo; no el contenido esperado. **No recuperada.** | 1/1 | N-U: API/utilidades |
| **E12** / `src/hpv/utils/metrics.py` | `4a665ab9d86511a369462a7f4f2df7c60014dd48395b8bf533dbce3b226fdec7` | M04.b, M07.b, M08.a, M09.a, M10.b, M11.b, M17.a | Fixtures de métricas actuales; no delta completo del módulo. **No recuperada.** | 5/5 | N-U: API/utilidades |
| **E13** / `src/hpv/models/tr0/initial_conditions.py` | `40cf992e68ce723edc97f1e15f21da92fee1a5fe5d7669a0d11b4be8d8fd9990` | M03.a, M04.b, M07.a, M08.a, M09.a, M10.b, M11.b, M17.a, M18.a | Regresión CI R6 y versión local previa; falta el constructor exacto. **No recuperada.** | 2/2 | N-0: Tr0 |
| **E14** / `src/hpv/models/tr0/vaccination.py` | `440e1106bda854ba51cf598a3e67cdd8f268451d4b7c7421152efc9b981a057f` | M03.a, M04.b, M07.a, M08.a, M09.a, M10.b, M11.b, M13.a, M17.a | R4 exacto d5d68b… es before, no el wrapper after esperado 440e11…. **No recuperada.** | 1/1 | N-0: Tr0 |
| **E15** / `src/hpv/models/tr0/parameters.py` | `61178b40dcbd26d1bf32dc74b1ed96acde80edcde2168a72f1cbd3d7b81f11e6` | M03.a, M04.b, M07.a, M08.a, M09.a, M10.b, M11.b, M17.a | Adaptador y referencias numéricas Tr0; no todas las validaciones/imports históricos. **No recuperada.** | 2/2 | N-0: Tr0 |
| **E16** / `src/hpv/models/tr0/equations.py` | `a9572af21d6daf3d331148dc6b9764f9b7f7579f6fd88eb6d3543748fbb183fc` | M03.a, M04.b, M07.a, M08.a, M09.a, M10.b, M11.b, M17.a, M18.a | Referencias MATLAB/fixtures Tr0 no reconstruyen la fuente Python exacta. **No recuperada.** | 3/3 | N-0: Tr0 |
| **E17** / `src/hpv/models/tr0/simulation.py` | `5f23e5b5e5f8cb957e5c15632abb3dfebbe6b4088eee89e4316ad0ad725c5e6e` | M03.a, M04.b, M07.a, M08.a, M09.a, M10.b, M11.b, M17.a | Resultados de integración disponibles; no reconstruyen fuente, RNG y validaciones. **No recuperada.** | 2/2 | N-0: Tr0 |
| **E18** / `src/hpv/models/tr0/diagnostics.py` | `75a7cb6c1763bba936319ba0732441c6f70d6b74633e2b76b54b2606bb605b5d` | M03.a, M04.b, M07.b, M08.a, M09.a, M10.b, M11.b, M17.a | Fixtures R0 disponibles; no recuperan el módulo histórico ni validan toda versión. **No recuperada.** | 4/4 | N-0: Tr0 |
| **E19** / `src/hpv/models/tr0/plotting.py` | `0275a485ae8fcac61bb3ceafb238845211d56081158d6006f99853028d440eb1` | M03.a, M04.b, M08.a, M09.b, M10.b, M11.b, M17.a | Figuras/API actuales; no recuperan el código completo. **No recuperada.** | 3/3 | N-0: Tr0 |
| **E20** / `src/hpv/models/tr0/main.py` | `a03aa0644cceffc7bda4cf4ab83b571c3efcd0e2645543b5d70be31bc9ba2966` | M03.a, M04.b, M08.d, M10.b, M11.b, M17.a | CLI/controlador y manifiesto main; no la configuración completa histórica. **No recuperada.** | 2/2 | N-0: Tr0 |
| **E21** / `src/hpv/models/tr4/__init__.py` | `5e62e7b8271adc19f105485488d15ebdca1e82107cd8cc0f51ddac2ab16cf8d8` | M03.a, M04.b, M10.b, M11.b, M17.a | API actual y versiones locales; no asumir que un init solo tenga docstrings. **No recuperada.** | 3/3 | N-4: Tr4 |
| **E22** / `src/hpv/models/tr4/parameters.py` | `2513cd0714e27d06d57c72101bb3ab2094609bdf139337a3411d4035bd81f24a` | M03.a, M04.b, M10.b, M11.b, M17.a | Formulación Tr4 y parámetros disponibles; falta adaptador íntegro de esa etapa. **No recuperada.** | 2/2 | N-4: Tr4 |
| **E23** / `src/hpv/models/tr4/initial_conditions.py` | `8ed2721a0dc54447b5035e88aee6b99c6300f08ae307b6c344856e046c861a5f` | M03.a, M04.b, M10.b, M11.b, M17.a, M18.a | Fórmulas y R6 CI verificadas anteriormente; falta constructor esperado. **No recuperada.** | 2/2 | N-4: Tr4 |
| **E24** / `src/hpv/models/tr4/equations.py` | `62f286f7aaee83d902e88ca0331b5f2aba5562e3260e764396bfe7524a534586` | M03.a, M04.b, M10.b, M11.b, M17.a, M18.a | R5 conserva revisiones posteriores de modos; falta tramo anterior completo. **No recuperada.** | 4/4 | N-4: Tr4 |
| **E25** / `src/hpv/models/tr6/initial_conditions.py` | `97777c9d10e58c8ad9fdacf42617c4c6df81e2e295af3490c386f7a7592064c7` | M03.a, M04.b, M11.b, M17.a, M18.a | CI actuales/R6 y ZIP de línea base; no el constructor esperado. **No recuperada.** | 2/2 | N-6: Tr6 |
| **E26** / `src/hpv/models/tr6/equations.py` | `9719cfd09282313b40c539a7e6c53446c0bab2f97b99183744f9a66cdbb54710` | M03.a, M04.b, M11.b, M17.a, M18.a | R5 y contratos S/regresiones actuales Tr6; no recuperan todo el tramo R1. **No recuperada.** | 2/2 | N-6: Tr6 |
| **E27** / `src/hpv/models/tr6/__init__.py` | `84fe49c863f77bd42058f83a9f70b859f18214cd562620c280b284bf8fadcd41` | M03.a, M04.b, M11.b, M17.a | API actual/historial y ZIP; no los exports/imports esperados. **No recuperada.** | 3/3 | N-6: Tr6 |
| **E28** / `src/hpv/parameters/initial_conditions.py` | `b6234fa7cf99bd5e5c266dbcc5502cb17623278ea6353b2d0531adb40a2566a7` | M04.c | R6, alias y fórmulas centrales; 12 versiones locales, ninguna exacta. **No recuperada.** | 12/11 | N-CI: constructor central |

N-P/N-U/N-0/N-4/N-6/N-CI son **opciones pendientes**, no referencias creadas ni aprobadas. En especial, N-6 solo puede usar el alcance declarado de la línea base actual; no certifica etapas anteriores ni extiende su validación a Tr0/Tr4/R0. Adoptar una raíz independiente preservaría `historical_continuity_claim=false` y el estado E, y no resolvería una aserción histórica por sustitución.

### Candidatos identificados y hashes: semejanza no equivale a identidad

Para cada E se identifica al menos una versión del mismo recurso en el historial local. Prefijo común **VH**: `C:/Users/bojor/AppData/Roaming/Code/User/History/`. Su URI `resource` apunta a la ruta de la fila E correspondiente. El nombre aleatorio del archivo del editor no se usa para inferir la asociación. La selección es un ejemplo verificable, no «la versión más próxima al esperado»: al faltar el original no puede medirse esa proximidad.

| E | Ejemplo local VH | SHA-256 comprobado | Bytes | Lectura del hallazgo |
|---|---|---|---:|---|
| E01 | `-5cd85b06/sFYK.py` | `e31f310c9499f51b05796bd0523f53b078ca334e71b3546a7fa30cea56d7855b` | 15496 | Versión del recurso con hash distinto del esperado y del actual. |
| E02 | `-40bf0a48/t55n.py` | `ecbd281febfb5733d012d4de6d908cf6ae39ed47b8fb4cb3173f33f6db7207d4` | 1665 | Coincide con endpoint actual; no con esperado. |
| E03 | `-6ad0945c/bw6x.py` | `b06b5a4452a19e6dc4bdde51695acaa5fcf10ac93935126193f7f737be4664e5` | 8231 | Versión del recurso con hash distinto del esperado y del actual. |
| E04 | `-3d6e6955/tibT.py` | `1c69aae0d59b5490907fe8556d407298e8741de6b31a55ed6cb8c0f628d497b6` | 10257 | Versión del recurso con hash distinto del esperado y del actual. |
| E05 | `-5377276/m5ef.py` | `96385bdaa3a855a6fd910baede6d0978b9e87c359cfb3bc2064c85696a96934f` | 13676 | Versión del recurso con hash distinto del esperado y del actual. |
| E06 | `521030c2/btk7.py` | `934bad93e385ba4ca98129e8691282e600f865320039dbb246bda97327395be8` | 7286 | Versión del recurso con hash distinto del esperado y del actual. |
| E07 | `4f935f66/bzvl.py` | `ad18968fe0674422cf601a9b0f5fa5f59b635d16569929efeccb5c0ff6b0ff6f` | 1894 | Versión del recurso con hash distinto del esperado y del actual. |
| E08 | `-5acb26a3/5Y0g.py` | `a0212623874f6e12a55765e9f4cbb3193055aff8a40b8efa975b2e841680732c` | 1082 | Versión del recurso con hash distinto del esperado y del actual. |
| E09 | `-7532424d/0jAU.py` | `4f6cb456fad900e6313b35010cc9f85ffb0e265be042063c975d12922aed3baf` | 3183 | Versión del recurso con hash distinto del esperado y del actual. |
| E10 | `-1e7a378c/JWck.py` | `6b5be47c8b31a85394ddf76ff1da03fba192ca75647b02288fd978e740430a48` | 7579 | Coincide con endpoint actual; no con esperado. |
| E11 | `79c34353/8BAy.py` | `f8c9bb31e789a329dcd6794a54eb5c1a75d8fb106a942405d0ae819017bc13fe` | 1275 | Versión del recurso con hash distinto del esperado y del actual. |
| E12 | `5cb97628/zchS.py` | `4d6d73b79f88162b12f518fac10b9719a2ab13159bb9cea83c63cb0a9aab28bd` | 2835 | Versión del recurso con hash distinto del esperado y del actual. |
| E13 | `-8bec208/VtX6.py` | `0dda63891cb7d3385414c795720f57124c280bb568e80a6ceee4ed7e22daf0ce` | 3028 | Versión del recurso con hash distinto del esperado y del actual. |
| E14 | `-589de2/VNng.py` | `654e2aab5ba19a09ce5b8f936ecad9568c5e4ab6802778f41fcb97dcc314977e` | 2943 | Coincide con endpoint actual; no con esperado. |
| E15 | `-2f56a0bf/yx53.py` | `d8b57f6bffe6c33cf53821a979aa93842b83c64ccbcdcc6aa3d00ab8f53c383f` | 6983 | Versión del recurso con hash distinto del esperado y del actual. |
| E16 | `-3df7ba84/b589.py` | `4385c429d5b11c821f66b1fef910f6b2b80f192f8cfce06957c84820b69726d2` | 3596 | Versión del recurso con hash distinto del esperado y del actual. |
| E17 | `-261d55fc/FgNY.py` | `7587c38c2992d6e6844e2add3d2d111d9fa65d0806d2e17d1a407f3e86bc8337` | 7572 | Versión del recurso con hash distinto del esperado y del actual. |
| E18 | `7d38e157/DYUC.py` | `b494fb7067d727e5ecf0c8004ea1124c2c2930e35894fc0b86b406d8ea355e39` | 16230 | Versión del recurso con hash distinto del esperado y del actual. |
| E19 | `7f9780bc/zF4d.py` | `4dc312ece125c30dd4d659884315a9ec28fd0fe91c1a031cfa42286014123c04` | 28055 | Versión del recurso con hash distinto del esperado y del actual. |
| E20 | `-2c1e93ee/98TO.py` | `7d9b1403c130b0f93409ce717c506fb0cd295c9c9eebc413796004593a61552c` | 27620 | Versión del recurso con hash distinto del esperado y del actual. |
| E21 | `-2e1eea61/giil.py` | `73cb71b08a5ec12c1ac48c245da210acc76278c21ef5d4f3189ac298be31e465` | 1292 | Versión del recurso con hash distinto del esperado y del actual. |
| E22 | `38170845/mxnk.py` | `f74a8eb25fbfc4ff342b23c48565df63a1502a9ff2440975a7e6b98d3456b444` | 9233 | Versión del recurso con hash distinto del esperado y del actual. |
| E23 | `2007a2fc/fn9i.py` | `8678e8549d8a395c4ae89b71963e93db1dc275d823eae4e76236f6cdc72ce674` | 3290 | Versión del recurso con hash distinto del esperado y del actual. |
| E24 | `497f6bf8/47l8.py` | `24cfbb316c3e4443656a4d196a89380eb470e4d4dc812768305d95d446133f70` | 4398 | Versión del recurso con hash distinto del esperado y del actual. |
| E25 | `-4b952a82/kfXK.py` | `8c725095f119533428afd143365112e1def79298d189a08446305a79d7d7f33b` | 3407 | Versión del recurso con hash distinto del esperado y del actual. |
| E26 | `d3aff36/JRze.py` | `2416116258201a4a6e09d3571d0d413bc514cef8bb918da87447dab54d121a7d` | 5500 | Versión del recurso con hash distinto del esperado y del actual. |
| E27 | `-5118dd5f/i6vP.py` | `0c7531cc16ea908bb52c438b6e1c7704570b1d9d69f3d9f9b464d27edc31eb38` | 1443 | Versión del recurso con hash distinto del esperado y del actual. |
| E28 | `-369b082b/yA1b.py` | `089bc8d26a1da52293b9e49f48d0396522186656a48f8fa61728ebf2ea637e5d` | 5152 | Versión del recurso con hash distinto del esperado y del actual. |

No se hicieron copias de estas versiones ni se las incorporó a B0. El editor es evidencia de asociación de contenido con una ruta y secuencia local, no de autorización del cambio. No se ejecutaron ni compilaron esas fuentes.

Ejemplos adicionales disponibles, todos **distintos del hash E esperado**, que explican la evidencia parcial:

| Tramos | Copia disponible | Hash comprobado / alcance |
|---|---|---|
| E01 | `tests/fixtures/initial_conditions_reorganization/before/parameters_demography.py.txt` | `25e7daddc8840dbefad9a6fcfce26d86000c0dd741c8685e3175a227e92bf3d1`: before R1, no after. |
| E03 | `tests/fixtures/initial_conditions_reorganization/before/parameters_transmission.py.txt` | `b982e2f78b0108c0794289182e669050c88ab1dab4610bf169c00f2a1540f241`: before R1. |
| E04 | `tests/fixtures/initial_conditions_reorganization/before/parameters_progression.py.txt` | `10c6c960660690fa1d2cfc2d549c9129508cccb9d475e0133e4ae746b775abe9`: before R1. |
| E05 | `tests/fixtures/waning_month61/before_python/parameters/waning.py` | `f4599e24c95964f28ae50c49972de468f217d7538809349aa52945df4fb6ae67`: otra etapa de ajuste. |
| E05 | `tests/fixtures/waning_scientific_20261028/before/python/parameters/waning.py` | `19f52b26cf3fac6ccec1a870638c331d4c985599e364c75d7d199f01792fdfa6`: before científico distinto. |
| E14 | `tests/fixtures/utils/python_before/src/hpv/models/tr0/vaccination.py` | `d5d68bf2beccf177dd04d2ef17fdd57b875ac87c7db433194e0cc9757e96baf0`: R4 exacto para su propia expectativa, no E14. |
| E02/E06–E12/E25–E28 | Miembros correspondientes de `source_snapshot.zip` | Coinciden con los endpoints actuales indicados en la tabla siguiente, no con E. El ZIP actual no completa una cadena antigua. |

### Endpoints actuales, separados de los esperados

Son hashes observados para documentar qué se comparó, no reemplazos propuestos. La clasificación E pertenece al par completo, no al aspecto del archivo actual.

| E | SHA-256 actual observado |
|---|---|
| E01 | `e96b76e3c60fc6ab87471792f53c62fd319438d562ac3e857c2f590758db087e` |
| E02 | `ecbd281febfb5733d012d4de6d908cf6ae39ed47b8fb4cb3173f33f6db7207d4` |
| E03 | `4feb6945aae4b448d2f809cf183493411dab531410ea90dba040c01741a8809c` |
| E04 | `1aa333ee93372dc69b453c9ba027f25c8fe765f9813ba1c7358c400db1070081` |
| E05 | `c80227f8564644a75ac8c399ba34b2f618aa3586bf913f451899f09a57cc27c3` |
| E06 | `c6761241561fc204af10c675adff764d2574ec8c9881a0b625fd424cce574bab` |
| E07 | `f192730ac2bdce8cabc8fd701253f9d7feb9a1b075437108bf58cec152a7a337` |
| E08 | `d09bf93e3b4417c6c0f8a1e14cbf5f75a55acf739edb5cb8d2940a3d1a2347b3` |
| E09 | `803e93ffa063bd47a58b41d97ce8583ded2703448c182488136b3ebff7c2bd81` |
| E10 | `6b5be47c8b31a85394ddf76ff1da03fba192ca75647b02288fd978e740430a48` |
| E11 | `9920ef5ab85fc76cafd1a9b90c2106cd66810b893f7bad2f59cbeb4ad7b59081` |
| E12 | `329597abdc1117ba336f325d9af2f1e006bc2e4e75e35d4659397d974843274b` |
| E13 | `c3e15f38b173b9c8fe59082eb72c54e849520af737d0b068eefe71ccaf98f2ab` |
| E14 | `654e2aab5ba19a09ce5b8f936ecad9568c5e4ab6802778f41fcb97dcc314977e` |
| E15 | `91719aaa6f3636c4555cc2302d9e5ff888a3ec41888162313234578aa925b014` |
| E16 | `420b014285efc8c144e454e45d7c81a5e4f84e15e7d1fa98b811b0af087e0a58` |
| E17 | `c5bf5b0853f90163310011b1aa8eec5ed139ab5ab017241275bafee8ac32a7a8` |
| E18 | `f704626b58ba1db6088ce6623fb4ad0bbade19eca7c15c3b1a9b6dddfc020ab5` |
| E19 | `fb6f95968433b65e30d87911e86d20cede9d832836067642eafa6c2fe0f584c0` |
| E20 | `8c6653b44f607e0be728fce75ac1070eaba59869c5c715a9442b9976c29977cc` |
| E21 | `d3056d68fb24eb91c876605d83c2f2111fee85e578128165eb74db4caadb0475` |
| E22 | `3051508be145b5e5488a1f05ca782dfdff09f825b9bf7f63b3a846c33e6dd3b9` |
| E23 | `13989d3d702650976d7c843a49564f97ad582c794b519d43254eb50a9cc48658` |
| E24 | `e6eeb48ab0482372a7bff2b1c6173980c9dba51ae7f9e08e23b343d4577ca0bc` |
| E25 | `c482813ef83d96bcfdf6cb7ee9d5bba0815050294b6c5c29d61add922ac88a5f` |
| E26 | `1363fdb8734551dea33bd1482ce4787c4146078a08ff11c61c87b70233b14b87` |
| E27 | `ed8750341c451727d8740b670c00ca7c01a1917486d4ae3081dee57f52a0e161` |
| E28 | `bb3e4b87d1ce5533dc2a45963ba6ba32d4358fd12e46eea9cebf518b16ad20da` |

## 4. Métodos, puntos y expectativas que comparten rutas

Los IDs M conservan los nombres canónicos de B1.1/C0. Para hacer interpretable el inventario sin confundir identidad con contexto:

| Método | Identificador canónico | Relación con esta investigación |
|---|---|---|
| M03 | `test_initial_conditions_reorganization.InitialConditionsReorganizationTests.test_all_model_files_unchanged` | Comparaciones de modelos que incluyen varios E. Piloto vigente intacto. |
| M04 | `test_initial_conditions_reorganization.InitialConditionsReorganizationTests.test_historical_manifests_preserved_and_new_source_hashes` | Libro python (b) y new_python (c) separados. |
| M05 | `test_projections.ProjectionEquivalenceTests.test_earlier_module_hashes_and_matlab_references_remain_unchanged` | Cadena de cinco módulos y revisiones previas. |
| M06 | `test_tr0.Tr0Tests.test_reference_and_existing_module_integrity` | Dependencias Python/snapshots Tr0, no una raíz Tr6/Tr8. |
| M07 | `test_tr0_diagnostics.Tr0DiagnosticsTests.test_original_sources_and_existing_modules_unchanged` | Diagnósticos y dependencias de sus etapas. |
| M08 | `test_tr0_main.Tr0MainTests.test_all_previous_sources_and_packaging_unchanged` | Fuentes y hash directo de empaquetado M08.b. |
| M09 | `test_tr0_plotting.Tr0PlottingTests.test_all_previous_python_and_matlab_sources_unchanged` | Figuras y dependencias de otras etapas. |
| M10 | `test_tr6.Tr6Tests.test_source_snapshot` | Dependencias Tr6; C/E no equivalentes a ciencia actual. |
| M11 | `test_tr8.Tr8Tests.test_source_snapshot` | Dependencias Tr8; equivalencia actual no recupera versiones. |
| M13 | `test_utils.UtilitiesTests.test_hash_lineage_sources_and_all_utility_files` | Hashes de módulos completos y G1 de pyproject. |
| M17 | `test_waning_recalculation.WaningRecalculationTests.test_other_production_modules_are_unchanged` | Before de otra etapa; piloto y siete exclusiones intactos. |
| M18 | `test_waning_scientific_corrections.WaningScientificCorrectionsTests.test_epidemiological_equations_and_initial_conditions_unchanged` | Ocho expectativas filtradas de CI/ecuaciones; falta CI Tr0. |

M01/M02/M12/M14/M15/M16 también conservan sus IDs originales: M16 comparte cadenas centrales con M05; M12/M14 aportan F/AST contextual a E07/E08/E14; M01/M02/M15 no se resuelven buscando fuentes E. Ningún punto funcional o documental se transforma en una comparación del archivo completo.

La siguiente tabla enumera **todas las referencias por ruta** de la matriz archivada, incluidas etapas diferentes y contratos F/AST. No afirma que todos estos puntos esperen el mismo hash E ni que estén ejecutados hoy; sirve para delimitar consumidores y evitar cerrar un método tras recuperar solo su primera fuente.

| E | Puntos con la misma ruta en B1.1, como contexto |
|---|---|
| E01 | M04.b, M05.a, M05.b, M05.c, M05.d, M05.e, M06.d, M06.e, M07.a, M08.a, M09.a, M10.b, M11.b, M13.a, M16.c, M16.d, M16.e, M16.f, M16.g, M17.a |
| E02 | M04.b, M05.a, M05.b, M05.c, M05.d, M05.e, M06.d, M06.e, M07.a, M08.a, M09.a, M10.b, M11.b, M16.c, M16.d, M16.e, M16.f, M16.g, M17.a |
| E03 | M04.b, M05.a, M05.b, M05.c, M05.d, M05.e, M06.d, M06.e, M07.a, M08.a, M09.a, M10.b, M11.b, M16.c, M16.d, M16.e, M16.f, M16.g, M17.a |
| E04 | M04.b, M05.a, M05.b, M05.c, M05.d, M05.e, M06.d, M06.e, M07.a, M08.a, M09.a, M10.b, M11.b, M13.a, M16.c, M16.d, M16.e, M16.f, M16.g, M17.a |
| E05 | M04.b, M05.a, M05.b, M05.c, M05.d, M05.e, M06.d, M06.e, M07.a, M08.a, M09.a, M10.b, M11.b |
| E06 | M04.b, M06.d, M06.e, M07.a, M08.a, M09.a, M10.b, M11.b, M17.a |
| E07 | M04.b, M07.a, M08.a, M09.a, M10.b, M11.b, M12.a, M12.b, M12.c, M12.d, M12.e, M13.a, M13.b, M17.a |
| E08 | M04.b, M07.a, M08.a, M09.a, M10.b, M11.b, M13.a, M13.b, M14.a, M14.b, M17.a |
| E09 | M04.b, M07.a, M08.a, M09.a, M10.b, M11.b, M13.a, M13.b, M17.a |
| E10 | M04.b, M07.a, M08.a, M09.a, M10.b, M11.b, M13.a, M13.b, M17.a |
| E11 | M04.b, M07.a, M08.a, M09.a, M10.b, M11.b, M13.a, M13.b, M17.a |
| E12 | M04.b, M07.b, M08.a, M09.a, M10.b, M11.b, M17.a |
| E13 | M03.a, M04.b, M07.a, M08.a, M09.a, M10.b, M11.b, M17.a, M18.a |
| E14 | M03.a, M04.b, M07.a, M08.a, M09.a, M10.b, M11.b, M13.a, M17.a |
| E15 | M03.a, M04.b, M07.a, M08.a, M09.a, M10.b, M11.b, M17.a |
| E16 | M03.a, M04.b, M07.a, M08.a, M09.a, M10.b, M11.b, M17.a, M18.a |
| E17 | M03.a, M04.b, M07.a, M08.a, M09.a, M10.b, M11.b, M17.a |
| E18 | M03.a, M04.b, M07.b, M08.a, M09.a, M10.b, M11.b, M17.a |
| E19 | M03.a, M04.b, M08.a, M09.b, M10.b, M11.b, M17.a |
| E20 | M03.a, M04.b, M08.d, M10.b, M11.b, M17.a |
| E21 | M03.a, M04.b, M10.b, M11.b, M17.a |
| E22 | M03.a, M04.b, M10.b, M11.b, M17.a |
| E23 | M03.a, M04.b, M10.b, M11.b, M17.a, M18.a |
| E24 | M03.a, M04.b, M10.b, M11.b, M17.a, M18.a |
| E25 | M03.a, M04.b, M11.b, M17.a, M18.a |
| E26 | M03.a, M04.b, M11.b, M17.a, M18.a |
| E27 | M03.a, M04.b, M11.b, M17.a |
| E28 | M04.c, M17.a |

**Caso E04/M17:** el after R1 `c1654e46bf01cc9e14da4a69d0e310267207f21dec8f7838cd06cba8a90b5edc` no es la expectativa `0c2398cb73addf77ba9ac6536051f70f573e6448d690cae30e4f50ac97fce82e` de progression del audit_before de M17, sección `before_python_sha256/src/hpv/parameters/progression.py`. Una copia que resolviera una de esas etapas no resolvería la otra. M05 usa cinco módulos y M16 cuatro; se mantienen sus dominios. E28 aparece también como fuente actual en otra etapa de M17, sin convertir esa expectativa en el new_python de R1. No se añadieron exclusiones ni se extendieron retornos directos G.

## 5. Diagnóstico de pyproject.toml

### 5.1 Fuentes de contenido versus registros de hash

| Objeto / etapa | SHA-256 esperado o comprobado | Disponibilidad |
|---|---|---|
| Before utilidades, `tests/fixtures/utils/python_before/pyproject.toml` | `2a7847e7d644ba85fa621c5d9b440e3563b7c1d0fbdea02111ebf1e61aba9500` | **Copia exacta verificada**, ya conservada; no se creó ni se restauró. |
| After utilidades, `utils/manifest.json#python/pyproject.toml/after_sha256` | `a89eced04b8e05872b73333c2f435c1377779edf1d0b53aa533a6e4df6aa1282` | Expectativa presente, **contenido exacto no recuperado**. |
| Tr0 main, `tr0_main/manifest.json#pyproject_sha256` | Mismo `a89eced…` | Otra aserción/etapa, M08.b, que conserva su propio origen. Igual hash no fusiona contratos. |
| Archivo actual `pyproject.toml` | `da3530d932c4ca7e8694c54654b06002e286fd70cac96ed7e9c55999a27fd43f` | 481 bytes; distinto del before y del after esperados. |
| Libro R1, `python/pyproject.toml` | No hay registro | Ausencia confirmada al leer el libro; no se inventa un hash ni una entrada. |
| Libro R1, `new_python/pyproject.toml` | Tampoco hay registro | No es una rama alternativa del helper G. |

Los audit_before de month61 y científico vuelven a declarar el hash del **fixture before** `2a7847…`. Eso refuerza la identidad de esa copia, no recupera el after `a89eced…`. El hash esperado escrito en dos manifiestos tampoco basta para reconstruir sus bytes.

### 5.2 G1 ausente: comportamiento exacto

En `assert_source_hash`, primero se compara el hash actual con el argumento histórico. Si son iguales, retorna sin consultar el libro. Aquí `da3530… != a89eced…`, por lo que se entra en la rama de libro:

1. **G1:** buscar `LEDGER["python"].get("pyproject.toml")` y exigir que no sea None. No hay registro: **false**, no error de lectura ni fuente actual ausente.
2. **G2:** exigir el argumento histórico dentro de `record["historical_sha256"]`. **Bloqueada por G1**, sin registro para evaluar.
3. **G3:** exigir actual igual a `record["after_sha256"]`. **Bloqueada por G1**, sin aprobación ni coincidencia inferida.

Esto coincide con las obligaciones archivadas en B2.5, que se leyeron sin reejecutarlas. M13.a identifica la instancia `pei1:instance:80a35a81ad5c1253675cce1777754218458efc302a87054d494359e49398e293`; M08.b, comparación directa, es `pei1:instance:13010905bbf577a68738aac48401db2d8013987eb30af4fd03c4b42f177a95e4`. En M08.b esperado `a89eced…` frente a actual `da3530…` es una diferencia de SHA, no un G1.

G1/G2/G3 no se convierten en éxitos por conservar el before o por tener una instalación editable. No se añade un registro al libro, no se desvía a new_python, no se amplía la semántica del helper y no se modifica ninguna aserción. Este hallazgo queda **fuera del denominador E01–E28**, sin inventar E29 ni un nuevo identificador original de fallo.

### 5.3 Delta observado y diagnóstico estático de empaquetado

La lectura TOML con biblioteca estándar confirma que ambos archivos before/actual son sintácticamente válidos. No se ejecutó un backend de construcción ni se probó instalación. Comparación contra el **before disponible**, nunca contra el after perdido:

| Campo | Before exacto | Actual |
|---|---|---|
| Backend | `setuptools.build_meta`, `setuptools>=68` | Igual |
| Proyecto | `hpv-research`, versión `0.1.0`, Python `>=3.10` | Igual |
| Dependencia base | `numpy>=1.24` | Igual |
| Extra test | `scipy>=1.10` | `scipy>=1.10`, `matplotlib>=3.7` |
| Extra plotting | No declarado | `matplotlib>=3.7` |
| Extra reconstruction | No declarado | `scipy>=1.10`, `matplotlib>=3.7` |
| Búsqueda de paquetes | `where = ["src"]` | Igual |

Es un cambio de configuración/dependencias opcionales, no únicamente de comentarios. No puede atribuirse todo este delta a un tramo before→after cuyo endpoint no se tiene, ni inferir autorización formal por la presencia de los extras. No se genera un candidato TOML aproximado a partir de estos campos.

Se leyeron metadatos locales, sin imports del paquete, instalaciones ni comandos pip:

- `src/hpv_research.egg-info/PKG-INFO` y `.venv/Lib/site-packages/hpv_research-0.1.0.dist-info/METADATA` son idénticos: SHA `e20ddffb7a6cc078be0663c4983eaa9d8ba8a72535ef538f43607a55c4ca70be`. Declaran test con scipy/matplotlib y plotting, **pero no reconstruction**.
- `direct_url.json` de esa instalación identifica directorio del proyecto y `editable=true`; SHA `aa63c3cdf2315e9d5a404b0ec9c328c07c78644daff59e71f511a88473931f71`.
- `.venv/Lib/site-packages/__editable__.hpv_research-0.1.0.pth` apunta a `G:/Mi unidad/4 - Simulación/Python_HPV/src`; SHA `1ee4e742585b4f35a5fcae44c2d9ad64dd56e73101ffd461b68873aa81fbed74`.

**Hallazgo técnico:** la declaración actual de reconstruction y los metadatos instalados no están alineados. Es compatible con metadatos generados antes de añadir ese extra, pero no prueba fecha, causa ni derivación exacta; tampoco permite deducir el archivo histórico after a partir de METADATA. No se comprobó disponibilidad de paquetes, resolución de extras, build, wheel o instalación limpia. No se confirmó un fallo operativo del paquete ni se lo descartó. Una verificación/reinstalación o regeneración de egg-info requeriría autorización posterior y un entorno aislado.

## 6. Prioridades y decisiones propuestas, sin implementación

| Prioridad / decisión | Alcance propuesto | Evidencia y criterio de aceptación futuro | Autorización necesaria / riesgo |
|---|---|---|---|
| 1. Preservar el diagnóstico y pedir ubicaciones adicionales concretas | E02/E13/E28 y empaquetado after primero; después resto según impacto científico | Nueva ubicación identificada; bytes con SHA exacto del tramo o estado explícito no recuperado. No aceptar nombre, fecha ni AST semejante como sustituto | Usuario antes de incorporar copias o acceder a nuevas fuentes que lo requieran. Esta investigación ya autorizada no se extiende a cuentas remotas. Riesgo bajo de lectura, alto si se confunde semejanza con recuperación. |
| 2. Investigación técnica de instalación, separada de G1 | Verificar extras/metadatos/build en un entorno temporal nuevo, conservando la instalación vigente | Comprobar qué genera la configuración actual y documentar diferencias; nunca usar esa salida como el after antiguo | Autorización previa para construir, instalar o generar artefactos; no ejecutado aquí. No exige aprobar cambios científicos para diagnosticar empaquetado. |
| 3. Decisión sobre contrato de empaquetado | M08.b y M13.a, cada uno con su expectativa y el hueco G1 | Recuperación exacta de after, o propuesta explícita de nueva referencia independiente. Conservar before/after esperado, helper y registros originales | Usuario para cualquier índice/prueba/contrato nuevo. No editar R1 ni source_lineage.py como atajo. Riesgo medio contractual. |
| 4. Preparar posibles raíces actuales N-P/N-CI | E01–E06/E28, priorizando CI, progresión, transmisión y anticuerpos | Entradas/unidades/API y validación independiente del dominio; `historical_continuity_claim=false`; E sin resolver | Usuario y revisión con asesor para adopción científica. C1–C3 siguen pendientes. No es autorización CP6. |
| 5. Preparar posibles raíces N-0/N-4 | E13–E24 por dominio, separando R0, CI, ecuaciones e integración | Contratos propios de Tr0/Tr4 y etapas; las 49 referencias Tr6/Tr8 no bastan | Usuario y asesor para ciencia/CI/R0. Riesgo alto de aceptar dominios no cubiertos. |
| 6. N-U y wrappers | E07–E12/E14 | Cobertura de módulos completos, firmas, errores, tipos y métricas; F21 solo cubre proposiciones concretas | Usuario para referencias/pruebas nuevas; asesor si cambia interpretación de métricas/calendarios. No reinterpretar la aprobación documental AST como recuperación de módulo. |
| 7. N-6 si no aparecen fuentes | E25–E27 | Usar referencia actual solo en su alcance, manteniendo huecos R1 y evidencias R5 | Usuario para adopción/registro independiente; asesor para seleccionar formulación científica. Regresión actual no autoriza el tramo histórico perdido. |

La secuencia prioriza evidencia recuperable y la delimitación técnica, no revertir ecuaciones para satisfacer un hash. Puede decidirse **mantener los huecos y los contratos originales** sin crear una nueva raíz. Una referencia independiente puede cubrir el funcionamiento actual y seguir dejando fallida la comparación histórica: es un resultado legítimo, no una recuperación ficticia.

No hay base para proponer una corrección científica automática. La revisión del calendario masculino 2024/2025, la interpretación científica de normalización, prevalencias y bibliografía, C1–C3 y MATLAB HPV18 permanece pendiente con el asesor, tal como registra CP1 aprobado.

## 7. Evidencia que debe conservarse y límites

Se conservan los 28 hashes completos, sus secciones y etapas, los before exactos R1/R4, los parches y resultados originales R2/R3, el historial local sin limpieza, B0, B1.1 y las observaciones B2.5. Las versiones del historial **no se copian** en esta fase; si después se autoriza preservarlas, deben etiquetarse como distintas del hash esperado, no como endpoints recuperados.

La investigación diferencia:

- **Fuente exacta:** bytes presentes que coinciden con su expectativa archivada. Se verificó este caso para el before de pyproject ya existente, no para los 28 E.
- **Versión asociada/semejante no idéntica:** recurso, función o etapa relacionada con bytes disponibles y hash diferente. Se cita su alcance sin declarar equivalencia del archivo completo.
- **Fuente esperada no recuperada:** falta el contenido de ese hash, aunque exista una versión actual, una comparación numérica aprobada o el literal de la checksum en un documento.

No se intentó invertir hashes, recomponer fuentes mediante fragmentos, cambiar BOM/finales de línea para generar aparentes originales, ni ejecutar código histórico. No se afirma comparación semántica contra un texto E que falta. No se ejecutó la suite general, simulaciones, MATLAB, pruebas de instalación o evaluadores B2. Ninguna expectativa, clasificación o dato fue modificado.

## 8. Integridad y cierre

Antes de redactar se mantuvo en memoria un inventario SHA-256 de **1 372 archivos anteriores** del proyecto, incluidos resultados y archivos de raíz, excluyendo .venv y bytecode. La comparación final confirmó **cero modificaciones y cero eliminaciones**; única adición: `docs/historical_correction_CP2_investigation_2026-11-05/informe.md`. El alcance incluye B2.1–B2.5, C0, CP1 y su aprobación, producción, pruebas, manifiestos, snapshots y la línea base Tr6/Tr8. También se volvieron a comprobar los cuatro archivos de metadatos de empaquetado citados: PKG-INFO, METADATA, direct_url.json y el .pth conservan sus hashes. No se construyó ni instaló el paquete. Esta incorporación del resultado solo edita el informe nuevo; el inventario es delimitado, no una afirmación de haber auditado todo el disco o todos los archivos del entorno virtual.

Este es el único archivo nuevo autorizado. No se crean scripts auxiliares, registros JSON, copias, manifiestos ni referencias. La investigación concluye aquí y no incorpora recuperaciones o correcciones sin una autorización posterior.

