# Plan de separación de pruebas históricas y actuales

Fecha: 03/11/2026. Etapa exclusivamente de análisis y planificación. Este informe es el único archivo que se crea. Las rutas y nombres de pruebas nuevos que aparecen a continuación son propuestas, no implementaciones realizadas ni autorizaciones para modificar expectativas.

## 1. Decisión propuesta y evidencia consultada

Mantener cuatro comprobaciones independientes: integridad de archivos archivados, trazabilidad de revisiones, funcionamiento de la implementación actual y validez de sus contratos científicos. Una coincidencia numérica actual no completa una cadena histórica perdida; una diferencia de hash de producción tampoco demuestra por sí sola un error científico.

Se revisaron los cuerpos de los 18 métodos asociados a los 26 registros de fallo, `tests/source_lineage.py`, las pruebas de los dos modos conservativos, `pyproject.toml`, los JSON baseline/full, el informe de integridad y los tres documentos de la línea base actual solicitados: `informe.md`, `manifest.json` y `verification.json`.

Los registros de `docs/constant_population_differentiated_2026-11-03/` indican 348 métodos en baseline y 354 en full, los mismos 26 identificadores de fallo y cero errores. Son resultados archivados; no se ejecutó una suite nueva en esta etapa. Los mensajes y hashes históricos permanecen en sus archivos originales. La clasificación causal se apoya en la segunda auditoría; no se repitió la recuperación de las 175 versiones del editor ni una ejecución MATLAB.

Referencias locales:

- [Segunda auditoría y sus evidencias R1–R6](../integrity_audit_2026-11-03/informe.md).
- [Línea base actual](../baseline_tr6_tr8_2026-11-03/informe.md), [manifiesto](../baseline_tr6_tr8_2026-11-03/manifest.json) y [verificación](../baseline_tr6_tr8_2026-11-03/verification.json).
- [Identificadores originales full](../constant_population_differentiated_2026-11-03/full_tests.json) y [baseline](../constant_population_differentiated_2026-11-03/baseline_tests.json).

No se declara resuelto ninguno de los 26 registros por la existencia de esta propuesta o de la nueva línea base. Tampoco se amplía su alcance a Tr0/Tr4: esos modelos necesitan sus propios contratos actuales y conservan sus pruebas existentes.

## 2. Propósitos y mezclas existentes

Se emplean las etiquetas H (integridad histórica), T (trazabilidad), F (validación funcional/numérica) y S (validación científica). Son ejes, no categorías excluyentes. S exige fórmulas, unidades, entradas y referencia científica versionadas; ni un hash ni una regresión de trayectorias bastan para acreditarla.

| Archivo y método existente | Qué comprueba realmente | Propósito / mezcla |
|---|---|---|
| `test_demography.py::test_reference_matches_current_matlab_files_when_available` | Identidad del MATLAB de trabajo con la captura; admite ausencia del workspace | T; no es validación de las fórmulas demográficas |
| `test_initial_conditions_reorganization.py::test_all_associated_comments_preserved_verbatim` | Inclusión de un multiconjunto de comentarios literales | T documental; no comprueba operaciones |
| Mismo archivo, `test_all_model_files_unchanged` | Bytes actuales de todos los modelos frente a una etapa anterior | T; confunde el contrato de una operación pasada con inmovilidad futura |
| Mismo archivo, `test_historical_manifests_preserved_and_new_source_hashes` | Manifiestos antiguos, fuentes postraslado y sección `new_python` | H + T; tres bucles se abortan ante la primera aserción fallida |
| `test_projections.py::test_earlier_module_hashes_and_matlab_references_remain_unchanged` | Cadena de hashes Python, snapshots y MATLAB de trabajo | H + T; subpruebas para módulos, pero otros bucles no aíslan cada archivo |
| `test_tr0.py::test_reference_and_existing_module_integrity` | Snapshots, MATLAB de trabajo y revisiones Python | H + T; exige fuentes externas y puede ocultar comprobaciones posteriores |
| `test_tr0_diagnostics.py::test_original_sources_and_existing_modules_unchanged` | Python anterior/nuevo, snapshots y MATLAB de trabajo | H + T; no prueba el valor científico de R0 |
| `test_tr0_main.py::test_all_previous_sources_and_packaging_unchanged` | Fuentes Python, empaquetado y MATLAB de trabajo | T; varios contratos de versiones mezclados, sin prueba funcional de empaquetado aquí |
| `test_tr0_plotting.py::test_all_previous_python_and_matlab_sources_unchanged` | Python, capturas y MATLAB de trabajo | H + T; no comprueba el contenido de las figuras |
| `test_tr6.py::test_source_snapshot` | Captura MATLAB, MATLAB de trabajo y dependencias Python actuales | H + T; nombre insuficiente para los tres objetivos |
| `test_tr8.py::test_source_snapshot` | Igual estructura que Tr6 | H + T; la reducción Tr8→Tr6 se prueba en otro método |
| `test_utils.py::test_coverage_exact_function_and_import_compatibility` | Alias, AST con docstring, resultados, tipos y firma | T + F; el fallo AST impide alcanzar parte de F |
| Mismo archivo, `test_hash_lineage_sources_and_all_utility_files` | Fuentes actuales, snapshots Python/MATLAB y MATLAB de trabajo | H + T; un primer hash impide continuar parte del inventario |
| Mismo archivo, `test_rounding_original_function_and_alias` | Alias y AST tras cambiar el nombre de la función histórica | T + F; todavía incluye docstrings |
| `test_waning.py::test_current_matlab_sources_match_snapshots_when_available` | MATLAB de trabajo frente al snapshot científico | T; no acredita que el script actual se ejecute ni que produzca los MAT |
| Mismo archivo, `test_snapshot_integrity_and_earlier_modules_unchanged` | Tamaño/hash de capturas y cadenas de fuentes Python | H + T; usa subpruebas pero combina contratos distintos |
| `test_waning_recalculation.py::test_other_production_modules_are_unchanged` | Producción actual frente al audit_before y una lista de excepciones | T; no valida numéricamente las revisiones exceptuadas |
| `test_waning_scientific_corrections.py::test_epidemiological_equations_and_initial_conditions_unchanged` | Hashes de ecuaciones y CI frente a una etapa anterior | T con intención de proteger S; no comprueba matemáticas ni CI por sí misma |

Las pruebas F/S útiles ya existen fuera de estos fallos: derivadas racionales, balances, adaptadores, unidades y políticas de CI en `test_tr6.py`/`test_tr8.py`; revisiones corregidas en `test_tr6_corrected.py`/`test_tr8_corrected.py`; referencias MAT/Decimal en las pruebas de anticuerpos; y pruebas de demografía en `test_demography_modes.py` y `test_demography_differentiated.py`. Deben conservarse. Sus resultados actuales no se deducen de los logs históricos ni se dan por ejecutados en esta planificación.

## 3. Arquitectura propuesta

### 3.1 Integridad histórica

Una nueva prueba `tests/test_historical_snapshot_integrity.py` recorrería un catálogo derivado de los manifiestos existentes, sin escribirlos. Verificaría cada snapshot, MAT, NPZ, parche o manifiesto cuya checksum ya esté declarada. La clave sería `(manifiesto, sección, ruta, hash esperado)`: un mismo archivo con expectativas distintas debe conservar todas sus expectativas. Un fichero referenciado pero ausente es una discrepancia, no una razón para omitirlo.

Este grupo no compararía una fuente mutable de `src/` o del workspace MATLAB contra una captura esperando inmovilidad permanente. Esa relación pertenece a T. La copia histórica seguiría siendo objeto de H aunque su implementación ya no fuera la vigente. No se inventaría un hash esperado para archivos que nunca tuvieron uno; se informarían como cobertura no disponible. Tampoco se ejecutarían automáticamente fuentes antiguas recuperadas.

Las pruebas originales continuarían presentes y ejecutables sin cambiar sus valores esperados. Primero se añadirían las comprobaciones separadas; cualquier descomposición posterior de los métodos mixtos requeriría autorización específica y una correspondencia de cada aserción original con su destino. No se propone retirarlas del descubrimiento, introducir `skip`/`xfail`, convertir sus fallos en éxitos ni filtrar los 26 del resultado general.

### 3.2 Trazabilidad de revisiones

Un recolector propuesto en `tests/integrity_catalog.py` produciría registros estructurados, sin aserciones que aborten el recorrido. `tests/test_source_revision_traceability.py` contrastaría cada arista declarada, cada sección `python`/`new_python`, sus contenidos recuperados y la evidencia documental disponible.

Cada registro separaría: ruta, etapa, hash esperado/obtenido, existencia de ambas fuentes, tipo de delta, evidencia de autorización, validaciones científicas y estado del tramo completo. Los estados de la auditoría A–E se conservarían como información de evidencia. A (documental demostrado) y C (cambio científico documentado) no equivalen automáticamente a aprobación individual de toda la cadena. E permanece «contenido esperado no recuperado», aunque una revisión posterior esté autorizada y sus pruebas pasen.

Un registro futuro de decisiones sería adicional y versionado, nunca una reescritura del libro antiguo. Tendría alcance exacto, identificador de decisión y evidencia comprobable. Inicialmente contendría pendientes, no aprobaciones inferidas. La línea base nueva se declararía como raíz actual independiente, con `historical_continuity_claim=false`; no habría una arista ficticia desde una fuente perdida.

Se revisaría el comportamiento de `tests/source_lineage.py` solo tras autorización. Hoy `assert_source_hash` acepta identidad histórica o una entrada del libro de reorganización, no una cadena general; `assert_current_matlab_reference` contiene un `SkipTest` para un par específico de hashes. No se extendería esa excepción ni se utilizaría como patrón de resolución. Las discrepancias conocidas se informarían explícitamente. Mientras no se autorice el cambio del helper, las nuevas pruebas usarían un recolector separado y no alterarían su semántica.

### 3.3 Implementación actual

`tests/test_tr6_tr8_current_baseline.py` leería los 49 descriptores existentes y compararía **la producción actual de `src/hpv`** con las referencias archivadas. No escribiría resultados esperados ni importaría los modelos del ZIP como implementación bajo prueba.

Es esencial distinguirla del comando existente `baseline.py verify`: ese comando extrae `source_snapshot.zip`, reproduce desde las fuentes congeladas y comprueba su inventario. Es útil para reproducibilidad histórica de la línea base, pero seguiría pasando ante ciertos cambios posteriores en `src/`; por sí solo no valida el código actual. La prueba actual comprobaría el origen real de los módulos importados y aislaría procesos para evitar contaminación de `sys.modules` entre producción y snapshot.

Los hashes de `production_sources` permitirían detectar cualquier cambio de fuente, incluso si las trayectorias muestreadas coinciden. Sería una prueba T de deriva actual separada de F/S: un comentario puede cambiar el hash y dejar pasar las pruebas matemáticas. Ninguna coincidencia con el snapshot actual demostraría por sí sola continuidad con las versiones E de la auditoría.

### 3.4 Contratos científicos explícitos

`tests/test_tr6_tr8_scientific_contracts.py` cubriría los tres modos, usando expectativas algebraicas independientes del helper de producción y reutilizando las pruebas racionales ya archivadas. Para estados no triviales y `J_d != J_df`:

| Modo | Entrada femenina | Entrada masculina | Egreso Cf | dNf/dt y dNm/dt esperados |
|---|---|---|---|---|
| `original` | A_f original | A_m original | J_d Cf | A_f−J_df(Nf−Cf)−J_d Cf; A_m−J_dm Nm |
| `constant_population` | J_df Nf | J_dm Nm | J_df Cf | 0; 0 |
| `constant_population_differentiated` | J_df(Nf−Cf)+J_d Cf | J_dm Nm | J_d Cf | 0; 0 |

Nf suma los seis estados femeninos. Nm incluye Sm+Im en Tr6 y Sm+Vm+Im en Tr8. En Tr8 se verificaría su ecuación completa de Vm (ingreso k_m Sm, infección de vacunados, waning y egreso), no solo que Vm sea positivo. Se comprobarían las tasas, eficacias y denominadores de la ecuación existente sin proponer nuevos parámetros.

Se conservarían los contratos de CI: con Vm inicial positivo, `matlab_original` puede sumar un total distinto del nominal, mientras `population_consistent` descuenta Vm de Sm. Se probarían ambas políticas tal como están documentadas; no se normalizarían silenciosamente sus estados. Conservación significa preservar el total inicial efectivo.

Los contratos de parámetros abarcarían unidades anuales, J_d con muC, selección explícita de omega, matrices corregidas por genotipo, interpolación y calendario vacunal. Las etapas de anticuerpos histórica, month61 y científica corregida conservarían referencias diferentes. La línea base A16 no sustituye la cobertura de otros grupos, ni una referencia Python reemplaza la validación MATLAB/Decimal independiente.

## 4. Conversión de la línea base en pruebas permanentes

La línea base contiene 45 ejecuciones documentadas (cinco escenarios × tres modos × tres pasos) y cuatro diagnósticos no unitarios. Sus 27 comparaciones, cuatro controles de subpasos y dos comprobaciones del modo predeterminado no representan otras 33 trayectorias completas que deban repetirse.

| Evidencia existente | Prueba permanente propuesta | Reutilización y criterio |
|---|---|---|
| 49 referencias | Regresión de t, orden de estados y trayectorias actuales | Cada combinación se integra una sola vez por sesión/proceso; todos los demás consumidores reciben ese resultado sin mutarlo |
| 27 archivos `.ref.json` | Resolución de CSV externo con ruta, hash, cabecera, columnas y años | Leer el CSV ya archivado; no copiarlo ni convertirlo en otro fixture |
| 22 NPZ | Lectura con `allow_pickle=False`, claves y dimensiones verificadas | Reutilizar los NPZ existentes; no generarlos durante la prueba |
| Siete configuraciones y entradas centrales | Reconstrucción desde los adaptadores actuales y comparación de series, CI, unidades y metadatos | No cargar los parámetros esperados como parámetros reales de la simulación: eso ocultaría cambios en los adaptadores |
| A: Tr6/0 y Tr8/0 | Ocho estados compartidos iguales y Vm=0 | Mapeo explícito `[0,1,2,3,4,5,6,8]` de Tr8; igualdad de parámetros compartidos antes de comparar trayectorias |
| B: Tr6/1, Tr8/1 y Tr8/4 | Control femenino equivalente; efecto de vacunación masculina | El control caso 1 debe reducirse a Tr6. Caso 4 comparte vacunación femenina y activa k_m desde 2024; antes de activarse, igualdad; RHS al mismo estado difiere solo por −k_m Sm/+k_m Sm en Sm/Vm |
| Balances, finitud y positividad de 49 ejecuciones | Aserciones por escenario, modo, sexo y estado | Recorrer arreglos ya calculados; nunca recortar negativos o renormalizar para satisfacerlas |
| Cuatro diagnósticos con Nf(0)=1,3 y Nm(0)=0,7 | Conservación del total no unitario | Mantener beta explícita sintética 0,5/0,8 y su procedencia; no reinterpretarla como calibración epidemiológica |
| Cuatro controles RK4 | Estado actual y Cf de cada subpaso | Pruebas cortas separadas; no otra integración de 24 años. Contrastar con fórmula independiente, no solo con el retorno del helper observado |
| Dos comprobaciones default | Modo omitido equivale a `original` | Reutilizar la trayectoria explícita y hacer una ejecución corta por modelo para la interfaz; no repetir el horizonte entero solo por el default |
| Fuentes, ZIP, manifiesto y referencias externas | Integridad del paquete y deriva de fuentes actuales, en pruebas distintas | El manifiesto se comprueba con `manifest.sha256`; no tratarlo como firma externa de autorización |
| Tres tamaños de paso | Regresión por paso y estudio numérico separado | Igualdad con la referencia del mismo paso; no exigir igualdad entre pasos ni inferir convergencia de orden cuatro solo por conservación |

Las cotas ya registradas son `64*eps*max(1,sum(abs(rhs)))` para residuos algebraicos y `32*eps*n_muestras*max(1,abs(N_inicial))` para conservación, con `rtol=0`; positividad estricta y valores finitos. No son límites de error global ni tolerancias clínicas. La reproducción registrada exige igualdad exacta de arreglos. Se conservaría ese criterio en el entorno registrado (Python 3.13.16, NumPy 2.5.4); no se ampliaría automáticamente al cambiar de plataforma o versión. Un entorno distinto tendría resultado explícito de reproducción no certificada y una investigación de diferencias, sin convertirse en aprobado ni justificar un `skip` silencioso. Las pruebas algebraicas seguirían siendo evaluables según sus cotas.

El proveedor compartido propuesto en `tests/tr6_tr8_baseline_support.py` usaría caché únicamente en memoria, indexada por modelo, caso, modo, paso, horizonte, configuración y origen de fuentes. Entregaría arreglos de solo lectura o copias. Un fallo en un caso no impediría ejecutar los demás. No se persistiría una caché que pudiera confundir resultados anteriores con producción actual.

No se añadiría una segunda batería completa a los horizontes ya existentes. Tras autorización, los bucles Tr6/Tr8 de `test_original_regression_and_constant_horizon` y `test_regression_and_full_horizon` consumirían ese proveedor, conservando sus aserciones y sus comparaciones con referencias anteriores. Las pruebas Tr4 seguirían intactas. Primero se inventariarían también los horizontes de `test_tr6_simulation.py`/`test_tr8_simulation.py`: solo se compartirían ejecuciones con configuración y semántica exactamente iguales. Validaciones de integrador con otras entradas no serían duplicados.

En la ejecución general completa habría 49 integraciones actuales para esta matriz, controles cortos y las pruebas distintas existentes. Una reproducción congelada completa sería un trabajo de verificación explícito independiente, no otra llamada dentro de cada test de producción. No se promete tiempo de CI hasta medirlo; dividir trabajos puede repetir cachés de proceso y debe contabilizarse.

## 5. Tratamiento individual de los 26 registros

Abreviaturas de métodos (archivo `tests/<nombre>.py`):

- **DEM**: `test_demography::test_reference_matches_current_matlab_files_when_available`.
- **IC-C**, **IC-M**, **IC-L**: `test_initial_conditions_reorganization::{test_all_associated_comments_preserved_verbatim, test_all_model_files_unchanged, test_historical_manifests_preserved_and_new_source_hashes}` respectivamente.
- **PROJ**: `test_projections::test_earlier_module_hashes_and_matlab_references_remain_unchanged`.
- **T0**, **T0D**, **T0M**, **T0P**: métodos de Tr0, diagnostics, main y plotting nombrados íntegramente en la sección 2.
- **T6**, **T8**: `test_tr6::test_source_snapshot` y `test_tr8::test_source_snapshot`.
- **U-C**, **U-H**, **U-R**: los tres métodos de `test_utils` de la sección 2, respectivamente coverage, hashes y rounding.
- **W-M**, **W-H**: `test_waning::{test_current_matlab_sources_match_snapshots_when_available, test_snapshot_integrity_and_earlier_modules_unchanged}`.
- **W-R**, **W-S**: `test_waning_recalculation::test_other_production_modules_are_unchanged` y `test_waning_scientific_corrections::test_epidemiological_equations_and_initial_conditions_unchanged`.

La numeración siguiente respeta el orden de `full_tests.json`. «Pendiente» identifica decisiones necesarias para cambiar la prueba o adoptar una referencia; no autoriza ahora esos cambios. R1–R6 y H1 son las evidencias definidas en la segunda auditoría.

| Nº / prueba fallida | Motivo identificado | Verificación que corresponde | Evidencia disponible y tratamiento propuesto | Decisión pendiente |
|---|---|---|---|---|
| 1 DEM `[main_BD_ParamRev2016_2040.m.txt]` | MATLAB de trabajo difiere en comentarios | H de captura; T de fuente de trabajo; F/S demográfica aparte | Comparación documental de la auditoría; preservar captura/MAT y registrar delta, sin igualar hashes | Documental: aceptar/versionar relación; no cambio de fórmula propuesto |
| 2 IC-C | Faltan siete comentarios literales | T documental, independiente de F | R1 conserva originales; identificar cadenas y contexto, mantener contador literal mientras no cambie el contrato | Documental: restaurar texto correcto o aprobar criterio semántico explícito |
| 3 IC-M | Primera aserción en `tr0/__init__.py`; el bucle no alcanza el resto | T por cada archivo; F/S donde corresponda | H1 exacto demuestra delta documental de esa primera fuente; otros modelos tienen C/E. Recorrer todo el conjunto sin aprobarlo globalmente | Documental para primera aserción; trazabilidad y revisión científica del resto |
| 4 IC-L | 33 conflictos en `python`; además un conflicto en `new_python` oculto por el primer fallo | H de libros antiguos; T completa de ambas secciones | Seis fuentes exactas: A=3, C=3; E=27 de los 33. Constructor central adicional E. Crear inventario exhaustivo, sin sustituir hashes | Decisiones por tramo; fuentes faltantes o adopción explícita de otra raíz |
| 5 PROJ `[demography.py]` | Hash postraslado esperado no corresponde a fuente actual | T; F/S demográfica independiente | R1 before y R6 numérica no recuperan el contenido postraslado exacto. Mantener E | Recuperación o nueva base con alcance declarado |
| 6 PROJ `[__init__.py]` | Hash esperado de `parameters/__init__.py` no recuperado | T de contenido | El actual es documental, pero falta el esperado. No inferir equivalencia por AST actual vacío | Documental/trazabilidad; E |
| 7 PROJ `[transmission.py]` | Fuente actual difiere del hash postraslado | T y F de transmisión/CI | R1/R6 acreditan aspectos del traslado, no todo el delta de ese hash | Trazabilidad; E |
| 8 PROJ `[progression.py]` | Hash postraslado distinto | T, F de alias/CI y S de progresión | R1/R6 y alias verificables; identidad numérica no reconstruye fuente | Trazabilidad; E |
| 9 PROJ `[waning.py]` | Revisiones de calendario, C16 y matrices posteriores a la expectativa | T y S versionada | R2/R3 validan etapas conocidas; no se recuperó el archivo exacto de ese hash. Mantener E y probar ciencia actual con referencia corregida | Versionado científico/documental; no nueva calibración |
| 10 PROJ sin subprueba | Aserción MATLAB fuera de `subTest`, tras módulos; mismo delta documental del registro 1 | H y T por fuente | No es un sexto módulo Python. Separar captura, fuente de trabajo y expectativa ejecutable; preservar referencia original | Misma decisión documental que 1 |
| 11 T0 | Primera discrepancia Python en demography; dependencias posteriores no evaluadas | H/T de cada entrada; F/S de Tr0 aparte | Manifiestos Tr0 y R1; nueva línea base no cubre Tr0. Recolectar también fuentes MATLAB y resto de Python | Dependencias completas y tramos E; sin aprobación de Tr0 por extensión |
| 12 T0D | Bucle de fuentes aborta en dependencias antes de completar el inventario | H/T; F/S específica de diagnósticos | Manifiesto de diagnostics; no es evidencia de error ni validez universal de R0 | Trazabilidad; contratos propios de R0 si se modificaran |
| 13 T0M | Fuentes previas difieren; empaquetado y otras comprobaciones pueden quedar ocultos | T por fuente y versión de empaquetado; F de ejecución aparte | Manifiesto main y pyproject disponibles; revisar todos los contratos sin reemplazar el primer hash | Trazabilidad y política de versionado de empaquetado |
| 14 T0P | Fuentes previas distintas; mezcla capturas, trabajo MATLAB y Python | H/T; F de figuras aparte | Manifiesto plotting; preservar referencias de figuras y separar identidad de fuentes | Trazabilidad/documental; no afirmar que la figura sea incorrecta por hash |
| 15 T6 | Dependencias Python no coinciden con cadena limitada del helper | H/T; F/S actual de Tr6 | R3 demuestra cambio científico en J_d (incluye muC) y cambios beta/calendario; R5 modos autorizados recientes; quedan E. Añadir contratos actuales independientes | Cadena completa pendiente; no revertir muC ni modos para igualar hash |
| 16 T8 | Dependencias difieren de expectativas históricas | H/T; F/S actual de Tr8 | Capturas Tr8, revisiones documentadas y línea base actual; equivalencia Tr6 no demuestra historia completa | Cadena pendiente; preservar políticas CI/Vm |
| 17 U-C | AST compara también docstring | T ejecutable/documental separadas y F de API/resultados | Función previa exacta disponible en R4; normalización limitada propuesta, conservando prueba de firma, tipos, errores y alias | Aprobar comparador que excluya solo docstring, sin borrar otras expresiones |
| 18 U-H | Primer hash de fuente actual falla antes de verificar todo el inventario | H de snapshots y T por revisión | R4 permite comprobar funciones/etapas parciales; no hay wrapper completo esperado de Tr0/vaccination. No aprobar módulo por una función | Trazabilidad; E donde falte fuente exacta |
| 19 U-R | AST de redondeo difiere por documentación aun normalizando nombre | T ejecutable y F numérica/API | R4 conserva función original; comparación ejecutable y pruebas Decimal, empates, formas y no mutación separables | Aprobar exclusión estricta del docstring; no normalizar constantes u operaciones |
| 20 W-M `[CaidaDeAnticuerpos.m]` | Fuente de trabajo activa HPV18 y sustituye `protect.alpha` por `protect.alpha1` | H de captura; T y S de versión actual MATLAB | R3 conserva script anterior; cruces Python verifican umbral, pero no ejecutan MATLAB actual. Mantener ambas etapas diferenciadas | Científica/documental: versionar cambio y validar ejecución aislada antes de nuevas referencias |
| 21 W-H `[demography.py]` | Mismo conflicto postraslado que 5 | H de capturas y T de módulo; F/S aparte | R1/R6; agrupar evidencia con 5 conservando ambos identificadores | Misma decisión que 5; E |
| 22 W-H `[__init__.py]` | Mismo archivo/hash ausente que 6 | H/T | No hay fuente exacta esperada; AST actual no la sustituye | Misma decisión que 6; E |
| 23 W-H `[transmission.py]` | Mismo conflicto que 7 | H/T; F independiente | R1/R6; sin nueva equivalencia histórica | Misma decisión que 7; E |
| 24 W-H `[progression.py]` | Mismo conflicto postraslado que 8 | H/T; F/S independiente | R1/R6; no confundir con expectativa de otra época en 25 | Misma decisión que 8; E |
| 25 W-R | Expectativa audit_before de progression de una etapa distinta | T por etapa; F de recálculo aparte | Hash esperado `0c2398…`, distinto del postraslado `c1654e…`. Preservar ambas expectativas y reconstruir su alcance | Trazabilidad de esa etapa; no hacer sustitución por nombre de archivo |
| 26 W-S | Primera aserción en CI de Tr0, luego existen revisiones demográficas posteriores | T por archivo y S/F de ecuaciones/CI | Hash esperado `40cf99…` no recuperado; R6 verifica CI, no contenido total. R5 cubre revisiones recientes, no todo el tramo | CI Tr0 E y revisión completa del bucle; no actualizar CI para arreglar hash |

Los registros 15 y 16 afectan directamente la trazabilidad de Tr6/Tr8; los 4, 18 y 26 también pueden abarcar sus archivos por sus bucles. Los conflictos centrales de parámetros repercuten en varios modelos. Tr0 tiene cuatro métodos propios fallidos y la primera CI del registro 26. Tr4 aparece en los bucles de modelos/ecuaciones, aunque no tiene aquí un registro de fallo exclusivo. El recolector deberá determinar el alcance completo por rutas, no por el primer archivo mostrado.

La tabla conserva 26 filas y 18 métodos, sin contarlos como 26 defectos científicos. No se propone una nueva suma de «resueltos»: la aprobación de un comparador o una raíz nueva no puede sustituir la evidencia histórica que falta.

## 6. Informar todas las discrepancias

El recolector recorrería primero todos los manifiestos y fuentes; después formularía las aserciones. Lectura, JSON inválido, ausencia, tamaño, hash, relación entre etapas y duplicidad conflictiva serían registros distintos. Un manifiesto ilegible no permite inventariar sus entradas, pero se informaría ese límite y se continuarían los otros manifiestos.

Campos mínimos por discrepancia: identificador original asociado (uno o varios), propósito, ruta/manifiesto/sección, etapa, esperado, obtenido o ausencia, evidencia, autorización y estado. Se ordenaría de forma determinista. Se agruparía una misma causa compartida para revisión humana conservando todas las expectativas y los 26 identificadores originales.

El formato de salida propuesto sería JSON más resumen de `unittest`, con `subTest` por entrada o una aserción agregada después del recorrido. Se evitaría usar `assert` como control principal en las nuevas pruebas, porque `python -O` puede eliminarlo. Las comprobaciones no dependerían de que la suite deje de usar `failfast`: el inventario completo se obtiene antes de fallar el método. Para contratos numéricos también se recogerían diferencias por estado/tiempo, máximos absolutos, primera divergencia y tolerancia, sin dividir por un valor esperado cero.

Ausencia del workspace MATLAB sería «fuente externa no comprobada», nunca H aprobada por omisión. H de las capturas locales seguiría ejecutándose. El diseño no añadiría desactivaciones de pruebas originales. La presentación de un trabajo actual aprobado junto a un trabajo histórico fallido no convertiría la suite general en verde: el estado global conservaría los pendientes visibles.

## 7. Archivos y pruebas cuya implementación se propondría

Todos los nombres siguientes son destinos propuestos. No se crean en esta etapa.

| Archivo | Acción futura propuesta / pruebas | Justificación | Riesgo y control |
|---|---|---|---|
| `tests/integrity_catalog.py` | Crear recolector de snapshots, fuentes y aristas con errores acumulados | Ver todos los conflictos y secciones ocultas | Omitir entradas por esquema: inventariar cada manifiesto y probar fallos de lectura/ausencia |
| `tests/test_integrity_catalog.py` | Crear pruebas del recolector con archivos temporales: dos hashes erróneos, ausente, JSON inválido y expectativas distintas | Verificar que no se detiene en la primera discrepancia | Pruebas sobre temporales, sin tocar fixtures reales |
| `tests/test_historical_snapshot_integrity.py` | Crear H por captura/manifiesto/artefacto | Históricos verificables sin exigir inmovilidad de producción | No copiar ni sustituir capturas; informar cobertura ausente |
| `tests/test_source_revision_traceability.py` | Crear T por tramo y deriva actual, incluidas secciones `new_python` | Separar autorizaciones, deltas demostrados y E | No aceptar un hash nuevo solo porque esté registrado en una línea base |
| `tests/fixtures/test_separation/decisions.json` | Crear solo después de revisión, como índice adicional de decisiones y pendientes | Registrar alcance y evidencia sin editar libros anteriores | No inventar aprobaciones; referencias de decisión verificables; pendiente sigue pendiente |
| `tests/tr6_tr8_baseline_support.py` | Crear lector CSV/NPZ/configuraciones y proveedor en memoria de resultados actuales | Evitar duplicar 49 trayectorias entre tests | Detectar origen de imports, no usar snapshot como producción; no mutar caché |
| `tests/test_tr6_tr8_current_baseline.py` | Crear regresión de 49 escenarios y comparaciones A/B, origen de fuentes y configuración | Probar implementación actual frente a referencia declarada | Registrar entorno y discrepancias sin ampliar tolerancias automáticamente |
| `tests/test_tr6_tr8_scientific_contracts.py` | Crear/componer pruebas independientes de modos, Vm, balances y políticas CI | Una regresión no prueba por sí sola matemáticas | Reusar racionales existentes; expectativas independientes de `effective_demography` |
| `tests/test_baseline_package_integrity.py` | Crear chequeo de checksum, ZIP, NPZ, punteros y cobertura de 49 identificadores | Detectar referencias alteradas/ausentes sin integrar | No tratar checksum autocontenida como autorización externa |
| `tests/source_lineage.py` | Proponer adaptación posterior al recolector; revisar excepción `SkipTest` existente | Evitar equivalencias globales y discrepancias ocultas | Alto alcance: todos los consumidores deben mapearse antes de cambiar semántica |
| `tests/test_utils.py` | Separar AST ejecutable, documentación, API y referencias históricas | Dos fallos AST no deben impedir comprobar funcionamiento | Excluir solo docstring inicial y nombre documentado; conservar firmas, literales y código |
| Los 13 archivos de pruebas enumerados en sección 2 | Descomponer métodos mixtos solo tras aprobación de correspondencia por aserción | Conservar H y T como contratos diferentes | No eliminar métodos ni alterar expectativas; mantener originales durante transición |
| `tests/test_demography_modes.py` y `tests/test_demography_differentiated.py` | Compartir resultados Tr6/Tr8 coincidentes con el proveedor; conservar Tr4 y pruebas cortas | Evitar ejecuciones largas duplicadas | Comparar clave completa y mantener regresiones anteriores, CLI, errores y mutaciones |
| `tests/test_tr6_simulation.py`, `tests/test_tr8_simulation.py` | Revisar duplicación antes de cualquier adaptación | No reutilizar una trayectoria de otro escenario por comodidad | No cambiar semántica de las pruebas ni perder escenarios especiales |
| Nuevo documento `docs/test_separation.md` | Documentar propósitos, comandos de grupos, decisiones y correspondencia original→nueva | Hacer la transición auditable | No reescribir informes fechados ni presentar plan como ejecución |

El informe presente no autoriza modificar ninguno de esos archivos. En particular, adoptar un registro adicional de decisiones, adaptar el helper o descomponer pruebas originales requiere revisar primero esta propuesta. No se propone cambiar producción, MATLAB, hashes antiguos o el paquete de línea base.

## 8. Secuencia y criterios de aceptación

1. Aprobar la taxonomía y la correspondencia de los 26 registros; fijar por separado las decisiones documentales/científicas pendientes. Conservar los logs, libros y capturas actuales.
2. Implementar de forma aditiva el recolector y H. Verificar con temporales que devuelve todos los errores y distingue expectativas de etapas distintas. Debe incluir los 33 conflictos y el constructor central adicional cuando se evalúen los libros correspondientes; ese 34.º archivo no debe presentarse como otro fallo original del log.
3. Incorporar T sin inferir continuidad de los E. La decisión de usar una base actual independiente debe permanecer separada de la recuperación histórica. Ningún tramo pendiente se convierte en aprobado por pasar F/S.
4. Añadir las pruebas actuales de Tr6/Tr8 con lectura de las 49 referencias existentes y construcción desde producción. En el entorno de reproducción declarado, los 49 arreglos deben coincidir exactamente; A/control B deben reducirse a Tr6, B activo debe respetar Vm y su calendario, y los balances deben satisfacer sus cotas.
5. Añadir/verificar contratos algebraicos cortos: d y df distintos, Cf y Vm no nulos, totales no unitarios, subpasos, políticas CI y modo predeterminado. La prueba debe detectar un ingreso calculado con CI fijas en vez del estado actual, una omisión de Vm en Nm, o un cambio de egreso Cf entre los modos. Comprobar esta capacidad con sustituciones temporales en memoria o implementaciones diagnósticas; nunca editar producción para ensayar fallos.
6. Medir ejecuciones y compartir solo escenarios idénticos. Mantener referencias anteriores y cobertura Tr0/Tr4 y anticuerpos. No añadir nuevas copias numéricas ni una ejecución congelada completa por cada comprobación.
7. Solo después de autorizar cambios de pruebas, ejecutar la suite completa y comparar identificadores con los logs originales. Informar nuevos, persistentes, tratados por decisión y todavía no verificables. La desaparición mecánica de un identificador no prueba su resolución: debe tener evidencia y prueba sustituta explícitas.

El resultado aceptable de la reorganización no es obligatoriamente una suite verde inmediata. Es que H, T, F y S tengan resultados separados, que la producción actual esté realmente bajo prueba, que ninguna discrepancia quede oculta tras la primera aserción y que cada pendiente conserve su causa y condición de cierre.

## 9. Alcance de esta entrega

Se crea únicamente `docs/test_separation_plan_2026-11-03/informe.md`. No se ejecutan simulaciones, suite general ni MATLAB; no se generan referencias ni decisiones nuevas. Los resultados numéricos citados proceden de la línea base archivada, cuya reproducción independiente declara 49 escenarios y diferencia máxima 0,0 dentro de su alcance.

No se modifica ninguna prueba ni código de producción. Se preservan snapshots, hashes, manifiestos, políticas de CI y modos demográficos. La verificación final contrasta los 1 226 archivos del inventario protegido anterior y los 64 archivos de la línea base con sus hashes ya archivados, sin crear otro manifiesto ni alterar los existentes. Se comprueba también que el informe sea la única adición dentro del alcance de ese inventario. Un intento de inventario general de ambos árboles encontró un archivo que Windows no permitió leer (`OSError: Invalid argument`); no se presenta ese barrido incompleto como una comparación universal de todos los archivos del disco. La comprobación delimitada no requiere repetir simulaciones.
