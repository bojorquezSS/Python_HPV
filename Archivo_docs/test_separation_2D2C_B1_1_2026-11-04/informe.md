# Etapa 2D.2C, bloque B1.1: correspondencia de aserciones hist?ricas

Fecha: **04/11/2026**, America/Hermosillo. Se implementa infraestructura independiente para los 55 puntos de [2D.2B](../test_separation_2D2B_2026-11-03/informe.md). Los 18 m?todos hist?ricos y sus contratos permanecen intactos.

## 1. Resultado y alcance

Los 55 sitios est?n representados: **40 aserciones directas y 15 delegaciones** (12 a G, tres a W), en los 18 m?todos y con los 26 identificadores originales. Sus dominios generan **609 descriptores de instancia**, no 609 ejecuciones de los m?todos hist?ricos. Se conservan 574 instancias de ramas aplicables y 35 descriptores de ramas condicionales no aplicables. Las obligaciones G1?G3/W1 se anidan bajo su callsite y no aumentan los 55 sitios.

Las 19 pruebas nuevas aprobaron. Tambi?n aprobaron las 32 comprobaciones de 2A/2B/B0 y las 49 regresiones actuales Tr6/Tr8. La suite completa tiene **468 pruebas, 450 aprobadas, 18 m?todos fallidos que contienen los mismos 26 registros hist?ricos, cero errores y cero omisiones**. Los 26 identificadores y mensajes de aserci?n coinciden exactamente con B0. No se declara resuelto ninguno.

## 2. Infraestructura y sem?ntica

`tests/historical_assertion_support.py` lee la matriz y `comparison.json`, vincula cada punto con m?todo, archivo, l?nea, expresi?n y prop?sito, y contrasta el AST y SHA-256 de las fuentes actuales de esos m?todos con la evidencia archivada. Comprueba tambi?n las cuatro expresiones internas de los helpers en sus l?neas originales. No importa modelos, m?todos de prueba ni fuentes hist?ricas ejecutables.

El expansor recorre los manifiestos originales expl?citos. Cada instancia conserva m?todo, punto, manifiesto/secci?n, clave, ruta, etapa, hash esperado cuando corresponde, operaci?n, operandos, guardas y dependencias. La identidad completa impide fusionar un archivo de dos etapas distintas. Los contratos de tama?o, pertenencia, AST, alias, tipos y firma no se convierten en contratos de hash: el campo puede ser nulo cuando esa aserci?n no tiene un SHA-256 esperado.

El diagn?stico es una evaluaci?n independiente de proposiciones de lectura. **No simula el flujo completo ni afirma qu? l?neas alcanz? la ejecuci?n original.** Por eso cada resultado lleva `original_execution=no_observado_en_B1.1`; los resultados reales originales se conservan en los 26 registros archivados y la nueva salida ?ntegra de la suite. Se eval?an las instancias hermanas independientemente para exponer las que un fallo anterior oculta; se respetan las dependencias l?gicas necesarias para calcular una proposici?n. La secuencia original y sus condiciones permanecen disponibles en `methods[].original_source`, los manifiestos y la matriz.

El cat?logo guarda el texto de la aserci?n y el diagn?stico conserva esperado, observado y resultado booleano o nulo. Las categor?as A/C/E no sustituyen estos operandos ni sus resultados. Los 21 contratos F de alias, valores, tipos y firma se describen pero no se ejecutan mediante este m?dulo; contin?an bajo sus pruebas existentes. Los AST de M12.b/M14.b s? se leen con sus docstrings originales: ?nicamente se normaliza el nombre ya normalizado por M14. No se aplica a esas funciones la regla documental B0.

Los estados son:

| Estado | Significado | ?Cuenta como comparaci?n aprobada? |
|---|---|---|
| `coincide` | Proposici?n coincidente, o retorno directo G porque el hash ya coincide; se identifica la rama | S? para esa proposici?n/rama, sin acreditar ciencia ni autorizaci?n |
| `no_coincide` | Comparaci?n falsa con sus operandos conservados | No |
| `fuente_ausente` | No existe un archivo requerido | No; no se genera una omisi?n aceptada |
| `bloqueado_por_dependencia` | Falta o falla un requisito necesario | No; resultado de aserci?n nulo |
| `no_ejecutado` | Rama no aplicable, contrato F no ejecutado o W1 detr?s del SkipTest especial | No |
| `error_de_infraestructura` | JSON inv?lido, lectura inv?lida, duplicaci?n ambigua u otro error de evaluaci?n | No |

No hay una normalizaci?n global de fallos a ?xito. La CLI del m?dulo devuelve 1 si existen diferencias, estados no evaluados o problemas de cat?logo. Un test sint?tico aprobado significa que se detect? correctamente el estado esperado; no que el archivo discrepante se aprob?.

## 3. Matriz completa de correspondencia

La tabla conserva los 55 identificadores y l?neas del plan. Las instancias completas ?incluidos todos los hashes esperados, rutas, secciones, dependencias y resultados? est?n en [mapping_diagnostics.json](mapping_diagnostics.json), `catalog.instances` y `results`. Los m?todos completos, sus fuentes y los 26 registros se conservan en el mismo archivo. La cobertura se verifica tambi?n por dominios independientes en las pruebas, no solo contando 55 filas.

| Punto / l?nea | M?todo hist?rico | Prop?sito | Expresi?n original | Instancias | Coincide / no coincide / no ejecutado |
|---|---|---|---|---:|---|
| M01.a / 48 | `test_demography.DemographyEquivalenceTests.test_reference_matches_current_matlab_files_when_available` | T | `assert_current_matlab_reference(self,Path(record.get("workspace_source", record["source"])),record["sha256"])` | 3 | 2 / 1 / 0 |
| M02.a / 157 | `test_initial_conditions_reorganization.InitialConditionsReorganizationTests.test_all_associated_comments_preserved_verbatim` | T | `self.assertFalse(old-new)` | 1 | 0 / 1 / 0 |
| M03.a / 163 | `test_initial_conditions_reorganization.InitialConditionsReorganizationTests.test_all_model_files_unchanged` | T | `self.assertEqual(hashlib.sha256((ROOT/name).read_bytes()).hexdigest(),digest,name)` | 22 | 1 / 21 / 0 |
| M04.a / 175 | `test_initial_conditions_reorganization.InitialConditionsReorganizationTests.test_historical_manifests_preserved_and_new_source_hashes` | H | `self.assertEqual(hashlib.sha256((ROOT/path).read_bytes()).hexdigest(),digest,path)` | 12 | 12 / 0 / 0 |
| M04.b / 177 | `test_initial_conditions_reorganization.InitialConditionsReorganizationTests.test_historical_manifests_preserved_and_new_source_hashes` | T | `self.assertEqual(hashlib.sha256((ROOT/path).read_bytes()).hexdigest(),record["after_sha256"],path)` | 38 | 5 / 33 / 0 |
| M04.c / 180 | `test_initial_conditions_reorganization.InitialConditionsReorganizationTests.test_historical_manifests_preserved_and_new_source_hashes` | T | `self.assertEqual(hashlib.sha256((ROOT/path).read_bytes()).hexdigest(),digest,path)` | 1 | 0 / 1 / 0 |
| M05.a / 79 | `test_projections.ProjectionEquivalenceTests.test_earlier_module_hashes_and_matlab_references_remain_unchanged` | T | `self.assertEqual(change["previous_sha256"], digest)` | 5 | 1 / 0 / 4 |
| M05.b / 81 | `test_projections.ProjectionEquivalenceTests.test_earlier_module_hashes_and_matlab_references_remain_unchanged` | T | `self.assertEqual(change["current_sha256"], audit["modules"][name]["after_sha256"])` | 5 | 1 / 0 / 4 |
| M05.c / 85 | `test_projections.ProjectionEquivalenceTests.test_earlier_module_hashes_and_matlab_references_remain_unchanged` | T | `self.assertEqual(digest, ledger[name]["before"])` | 5 | 5 / 0 / 0 |
| M05.d / 91 | `test_projections.ProjectionEquivalenceTests.test_earlier_module_hashes_and_matlab_references_remain_unchanged` | T | `self.assertEqual(digest, change["before_sha256"])` | 5 | 2 / 0 / 3 |
| M05.e / 93 | `test_projections.ProjectionEquivalenceTests.test_earlier_module_hashes_and_matlab_references_remain_unchanged` | T | `assert_source_hash(self,path,digest)` | 5 | 0 / 5 / 0 |
| M05.f / 96 | `test_projections.ProjectionEquivalenceTests.test_earlier_module_hashes_and_matlab_references_remain_unchanged` | H | `self.assertEqual(hashlib.sha256((FIXTURE/name).read_bytes()).hexdigest(),record["sha256"])` | 3 | 3 / 0 / 0 |
| M05.g / 99 | `test_projections.ProjectionEquivalenceTests.test_earlier_module_hashes_and_matlab_references_remain_unchanged` | T | `assert_current_matlab_reference(self,Path(record.get("workspace_source", record["source"])),record["sha256"])` | 3 | 2 / 1 / 0 |
| M06.a / 72 | `test_tr0.Tr0Tests.test_reference_and_existing_module_integrity` | H | `self.assertEqual(hashlib.sha256((FIXTURE/name).read_bytes()).hexdigest(),record["sha256"])` | 19 | 19 / 0 / 0 |
| M06.b / 74 | `test_tr0.Tr0Tests.test_reference_and_existing_module_integrity` | T | `self.assertTrue(path.is_file(),str(path))` | 19 | 19 / 0 / 0 |
| M06.c / 75 | `test_tr0.Tr0Tests.test_reference_and_existing_module_integrity` | T | `self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(),record["sha256"])` | 19 | 19 / 0 / 0 |
| M06.d / 81 | `test_tr0.Tr0Tests.test_reference_and_existing_module_integrity` | T | `self.assertEqual(digest,change["before_sha256"])` | 13 | 2 / 0 / 11 |
| M06.e / 83 | `test_tr0.Tr0Tests.test_reference_and_existing_module_integrity` | T | `assert_source_hash(self,root/name,digest)` | 13 | 3 / 10 / 0 |
| M07.a / 138 | `test_tr0_diagnostics.Tr0DiagnosticsTests.test_original_sources_and_existing_modules_unchanged` | T | `assert_source_hash(self,ROOT/name,digest)` | 26 | 5 / 21 / 0 |
| M07.b / 140 | `test_tr0_diagnostics.Tr0DiagnosticsTests.test_original_sources_and_existing_modules_unchanged` | T | `assert_source_hash(self,ROOT/name,digest)` | 2 | 0 / 2 / 0 |
| M07.c / 143 | `test_tr0_diagnostics.Tr0DiagnosticsTests.test_original_sources_and_existing_modules_unchanged` | H | `self.assertEqual(hashlib.sha256((FIXTURE/name).read_bytes()).hexdigest(),record["sha256"])` | 19 | 19 / 0 / 0 |
| M07.d / 144 | `test_tr0_diagnostics.Tr0DiagnosticsTests.test_original_sources_and_existing_modules_unchanged` | T | `self.assertEqual(hashlib.sha256(Path(record["source"]).read_bytes()).hexdigest(),record["sha256"])` | 19 | 19 / 0 / 0 |
| M08.a / 38 | `test_tr0_main.Tr0MainTests.test_all_previous_sources_and_packaging_unchanged` | T | `assert_source_hash(self,ROOT/name,digest)` | 29 | 5 / 24 / 0 |
| M08.b / 39 | `test_tr0_main.Tr0MainTests.test_all_previous_sources_and_packaging_unchanged` | T | `self.assertEqual(hashlib.sha256((ROOT/"pyproject.toml").read_bytes()).hexdigest(),                          manifest["pyproject_sha256"])` | 1 | 0 / 1 / 0 |
| M08.c / 43 | `test_tr0_main.Tr0MainTests.test_all_previous_sources_and_packaging_unchanged` | T | `self.assertEqual(hashlib.sha256(Path(record["source"]).read_bytes()).hexdigest(),record["sha256"])` | 19 | 19 / 0 / 0 |
| M08.d / 45 | `test_tr0_main.Tr0MainTests.test_all_previous_sources_and_packaging_unchanged` | T | `assert_source_hash(self,ROOT/name,digest)` | 1 | 0 / 1 / 0 |
| M09.a / 55 | `test_tr0_plotting.Tr0PlottingTests.test_all_previous_python_and_matlab_sources_unchanged` | T | `assert_source_hash(self,ROOT/name,digest)` | 28 | 5 / 23 / 0 |
| M09.b / 57 | `test_tr0_plotting.Tr0PlottingTests.test_all_previous_python_and_matlab_sources_unchanged` | T | `assert_source_hash(self,ROOT/name,digest)` | 2 | 1 / 1 / 0 |
| M09.c / 60 | `test_tr0_plotting.Tr0PlottingTests.test_all_previous_python_and_matlab_sources_unchanged` | H | `self.assertEqual(hashlib.sha256((FIXTURE/name).read_bytes()).hexdigest(),record["sha256"])` | 19 | 19 / 0 / 0 |
| M09.d / 61 | `test_tr0_plotting.Tr0PlottingTests.test_all_previous_python_and_matlab_sources_unchanged` | T | `self.assertEqual(hashlib.sha256(Path(record["source"]).read_bytes()).hexdigest(),record["sha256"])` | 19 | 19 / 0 / 0 |
| M10.a / 64 | `test_tr6.Tr6Tests.test_source_snapshot` | T/H | `self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(),record["sha256"])` | 8 | 8 / 0 / 0 |
| M10.b / 67 | `test_tr6.Tr6Tests.test_source_snapshot` | T | `assert_source_hash(self,root/name,digest)` | 34 | 5 / 29 / 0 |
| M11.a / 63 | `test_tr8.Tr8Tests.test_source_snapshot` | T/H | `self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(),record["sha256"])` | 8 | 8 / 0 / 0 |
| M11.b / 66 | `test_tr8.Tr8Tests.test_source_snapshot` | T | `assert_source_hash(self,root/name,digest)` | 38 | 5 / 33 / 0 |
| M12.a / 47 | `test_utils.UtilitiesTests.test_coverage_exact_function_and_import_compatibility` | F | `self.assertIs(old,coverage_to_rate)` | 1 | 0 / 0 / 1 |
| M12.b / 51 | `test_utils.UtilitiesTests.test_coverage_exact_function_and_import_compatibility` | T/F | `self.assertEqual(ast.dump(original,include_attributes=False),ast.dump(current,include_attributes=False))` | 1 | 0 / 1 / 0 |
| M12.c / 57 | `test_utils.UtilitiesTests.test_coverage_exact_function_and_import_compatibility` | F | `assert_array_equal(coverage_to_rate(values,duration),old_function(values,duration))` | 9 | 0 / 0 / 9 |
| M12.d / 58 | `test_utils.UtilitiesTests.test_coverage_exact_function_and_import_compatibility` | F | `self.assertEqual(type(coverage_to_rate(values,duration)),type(old_function(values,duration)))` | 9 | 0 / 0 / 9 |
| M12.e / 59 | `test_utils.UtilitiesTests.test_coverage_exact_function_and_import_compatibility` | F | `self.assertEqual(inspect.signature(coverage_to_rate),inspect.signature(old_function))` | 1 | 0 / 0 / 1 |
| M13.a / 36 | `test_utils.UtilitiesTests.test_hash_lineage_sources_and_all_utility_files` | T | `assert_source_hash(self,ROOT/name,record["after_sha256"])` | 9 | 0 / 9 / 0 |
| M13.b / 38 | `test_utils.UtilitiesTests.test_hash_lineage_sources_and_all_utility_files` | H | `self.assertEqual(hashlib.sha256((ROOT/record["before_snapshot"]).read_bytes()).hexdigest(),record["before_sha256"])` | 9 | 4 / 0 / 5 |
| M13.c / 41 | `test_utils.UtilitiesTests.test_hash_lineage_sources_and_all_utility_files` | H | `self.assertEqual(hashlib.sha256((ROOT/record["snapshot"]).read_bytes()).hexdigest(),record["sha256"])` | 6 | 6 / 0 / 0 |
| M13.d / 43 | `test_utils.UtilitiesTests.test_hash_lineage_sources_and_all_utility_files` | T | `assert_current_matlab_reference(self,Path(record["source"]),record["sha256"])` | 6 | 5 / 1 / 0 |
| M14.a / 68 | `test_utils.UtilitiesTests.test_rounding_original_function_and_alias` | F | `self.assertIs(_matlab_round,matlab_round)` | 1 | 0 / 0 / 1 |
| M14.b / 73 | `test_utils.UtilitiesTests.test_rounding_original_function_and_alias` | T/F | `self.assertEqual(ast.dump(original,include_attributes=False),ast.dump(current,include_attributes=False))` | 1 | 0 / 1 / 0 |
| M15.a / 108 | `test_waning.WaningEquivalenceTests.test_current_matlab_sources_match_snapshots_when_available` | T | `self.assertEqual(hashlib.sha256(Path(record.get("workspace_source", record["source"])).read_bytes()).hexdigest(),                                  record["sha256"])` | 3 | 2 / 1 / 0 |
| M16.a / 79 | `test_waning.WaningEquivalenceTests.test_snapshot_integrity_and_earlier_modules_unchanged` | H | `self.assertEqual(len(raw),record["bytes"])` | 12 | 12 / 0 / 0 |
| M16.b / 80 | `test_waning.WaningEquivalenceTests.test_snapshot_integrity_and_earlier_modules_unchanged` | H | `self.assertEqual(hashlib.sha256(raw).hexdigest(),record["sha256"])` | 12 | 12 / 0 / 0 |
| M16.c / 86 | `test_waning.WaningEquivalenceTests.test_snapshot_integrity_and_earlier_modules_unchanged` | T | `self.assertEqual(change["previous_sha256"], digest)` | 4 | 1 / 0 / 3 |
| M16.d / 88 | `test_waning.WaningEquivalenceTests.test_snapshot_integrity_and_earlier_modules_unchanged` | T | `self.assertEqual(change["current_sha256"], audit["modules"][name]["after_sha256"])` | 4 | 1 / 0 / 3 |
| M16.e / 92 | `test_waning.WaningEquivalenceTests.test_snapshot_integrity_and_earlier_modules_unchanged` | T | `self.assertEqual(digest, ledger[name]["before"])` | 4 | 4 / 0 / 0 |
| M16.f / 98 | `test_waning.WaningEquivalenceTests.test_snapshot_integrity_and_earlier_modules_unchanged` | T | `self.assertEqual(digest, change["before_sha256"])` | 4 | 2 / 0 / 2 |
| M16.g / 100 | `test_waning.WaningEquivalenceTests.test_snapshot_integrity_and_earlier_modules_unchanged` | T | `assert_source_hash(self,path,digest)` | 4 | 0 / 4 / 0 |
| M17.a / 123 | `test_waning_recalculation.WaningRecalculationTests.test_other_production_modules_are_unchanged` | T | `self.assertEqual(hashlib.sha256((ROOT/name).read_bytes()).hexdigest(),digest,name)` | 38 | 11 / 27 / 0 |
| M18.a / 139 | `test_waning_scientific_corrections.WaningScientificCorrectionsTests.test_epidemiological_equations_and_initial_conditions_unchanged` | T | `self.assertEqual(hashlib.sha256((ROOT/name).read_bytes()).hexdigest(),digest,name)` | 8 | 0 / 8 / 0 |

Los prop?sitos se conservan del plan: H integridad archivada; T trazabilidad; F funcionamiento/API; S validaci?n matem?tica/cient?fica directa. Una identidad de bytes de ecuaciones sigue siendo T con intenci?n cient?fica, no una prueba S. Los subdominios de M10.a/M11.a asignan H a la captura y T a la fuente de trabajo.

## 4. Obligaciones delegadas y condiciones conservadas

| Obligaci?n | Condici?n | Proposici?n original | Resultado si no puede alcanzarse |
|---|---|---|
| G1 | Hash actual distinto del hist?rico | Existe `LEDGER.python[ruta]` | Si es falso, se conserva el fallo y se bloquean G2/G3 |
| G2 | G1 coincide | El hash hist?rico pertenece a `historical_sha256` | Si falla, G3 queda bloqueada |
| G3 | G1 y G2 coinciden | Hash actual igual a `after_sha256` | No se admite otro endpoint por aparecer en una auditor?a |
| W1 | Fuente legible y fuera del par especial | Hash de fuente de trabajo igual al hist?rico | Ausencia no es omisi?n aceptada; el par especial deja W1 no ejecutada |

En 191 instancias G hay 11 retornos directos y 180 entradas en la rama del libro. Los retornos directos dejan G1?G3 no ejecutadas, igual que el helper original. En conjunto se registran 385 obligaciones coincidentes, 165 no coincidentes, 33 no ejecutadas y dos bloqueadas. Estos conteos incluyen G y W y no son puntos est?ticos adicionales.

Las dos obligaciones bloqueadas son **G2 y G3 de M13.a para `pyproject.toml`**: G1 no encuentra una entrada en `LEDGER.python` para esa ruta. El esperado procede de `utils/manifest.json::python/pyproject.toml/after_sha256` (`a89eced04b8e05872b73333c2f435c1377779edf1d0b53aa533a6e4df6aa1282`). Es una comprobaci?n posterior a la primera fuente fallida del m?todo original; B1.1 la informa como instancia del dominio, sin inventar una arista ni a?adirla como un 27.? registro original. No se le asigna autom?ticamente categor?a E01?E28.

Se preservan expresamente:

- M01 y M15: guarda colectiva `all(is_file)` con SkipTest original del m?todo; el diagn?stico registra la fuente ausente y bloquea las otras fuentes del grupo, sin aceptar una omisi?n. M05.g: misma guarda de disponibilidad, pero la consecuencia original es no entrar al bucle.
- El retorno directo de G por hash coincidente, las dependencias G1?G2?G3 y la excepci?n W para el par exacto `9fbf821?` / `4e3ae6b?`. El par no se ampl?a. La suite real no activ? ninguna omisi?n.
- Las aristas REN/CENTRAL/U y sus ramas verdaderas/falsas; proyecciones tiene cinco m?dulos y waning cuatro. No se fusionan sus dominios o sus ?pocas.
- Los subdominios MATLAB snapshot/workspace, incluidos los dos por cada fuente de Tr6/Tr8, y las listas propias `unchanged_python`, `new_python` y `matlab_manifest` de cada revisi?n.
- Las nueve combinaciones de M12.c y las nueve de M12.d: tres formas de cobertura por duraciones 0.5, 1 y 2, adem?s de alias, AST y firma separados.
- Las siete excepciones originales de M17, sin a?adir progression ni el constructor central. M18 conserva todos los modelos elegibles, no solo Tr6/Tr8.
- Los tramos E se identifican solo por ruta y hash exactos de la tabla del plan: E01?E27 siguen separados de E28, cuyo descriptor es M04.c, secci?n `new_python`, etapa `new`. Ninguna ra?z actual permite reclasificarlos.

## 5. Pruebas sint?ticas y de cobertura

`tests/test_assertion_mapping.py` contiene 19 m?todos: seis de correspondencia real y trece sint?ticos. Las pruebas de dominios leen los manifiestos por una v?a distinta del expansor y contrastan todas las claves de los 55 puntos, incluidos duplicados leg?timos por subdominio. Se detecta quitar el constructor central oculto o un sitio est?tico completo.

Los temporales comprueban dos discrepancias en un m?todo y una tercera coincidencia; dependencia ausente; G1 sin registro; arista G2 incorrecta; retorno directo sin libro; G3 correcto/incorrecto; dos etapas de una ruta con hashes diferentes; dependencia fallida que no impide otro archivo; MATLAB ausente y su guarda colectiva; l?mite exacto de W; JSON inv?lido; ausencia de archivo; y duplicaci?n ambigua de instancia. Todos conservan fallos/bloqueos como tales.

Se comprobaron determinismo del cat?logo en dos reconstrucciones y del diagn?stico ante inversi?n del orden de entrada. Se verific? por AST que cada nueva definici?n `def` tiene inmediatamente antes un comentario breve en espa?ol, incluso la definici?n decorada de `setUpClass`.

## 6. Ejecuci?n y comparaci?n con B0

Entorno: `3.13.16 (tags/v3.13.16:cbc944f, Sep 30 2026, 19:17:50) [MSC v.1944 64 bit (AMD64)]`, `Windows-11-10.0.26200-SP0`. Se utiliza el lanzador UTF-8 existente, sin cambios ni dependencias nuevas.

```powershell
.venv/Scripts/python.exe -B run_tests.py test_assertion_mapping -v
.venv/Scripts/python.exe -B run_tests.py test_integrity_catalog test_historical_snapshot_integrity test_source_revision_traceability test_documentary_evidence -v
.venv/Scripts/python.exe -B run_tests.py test_tr6_tr8_current_baseline -k test_regression_ -v
.venv/Scripts/python.exe -B run_tests.py
```

El filtro del tercer comando selecciona expl?citamente las 49 regresiones solicitadas; el ?ltimo comando descubre la suite general sin filtros, failfast ni nuevas omisiones. Se conservaron las salidas completas en archivos nuevos.

| Grupo | Pruebas | Aprobadas | M?todos fallidos / registros | Errores / omisiones | Unittest / proceso (s) |
|---|---:|---:|---|---|---|
| assertion_mapping | 19 | 19 | 0 / 0 | 0 / 0 | 4.770 / 5.597 |
| integrity_traceability_documentary_32 | 32 | 32 | 0 / 0 | 0 / 0 | 22.310 / 22.959 |
| regressions_49 | 49 | 49 | 0 / 0 | 0 / 0 | 35.060 / 37.495 |
| full_suite | 468 | 450 | 18 / 26 | 0 / 0 | 248.220 / 254.083 |

B0 ten?a 449 pruebas y 431 aprobadas. B1.1 a?ade 19 y obtiene 468/450, manteniendo 18 m?todos fallidos y 26 registros, todos con identificadores y mensajes exactos de B0. C?digos de salida: 0 en los tres grupos focalizados y 1 en la suite general. No se ocultan los fallos hist?ricos. Las 49 regresiones exigen igualdad exacta de tiempo y trayectorias de producci?n actual y aprobaron.

Archivos de resultados: [results.json](results.json), [assertion_mapping.log](assertion_mapping.log), [integrity_traceability_documentary_32.log](integrity_traceability_documentary_32.log), [regressions_49.log](regressions_49.log) y [full_suite.log](full_suite.log). `results.json::comparison_B0` conserva las 26 correspondencias, sin marcarlas resueltas.

El diagn?stico de proposiciones tiene 293 coincidencias, 260 diferencias y 56 no ejecutadas; no tiene fuentes ausentes ni errores de infraestructura en este entorno. Tampoco hay instancias superiores bloqueadas; las dos obligaciones anidadas bloqueadas se cuentan por separado. Las 56 no ejecutadas son 35 ramas no aplicables y 21 contratos F no ejecutados por dise?o. Las 260 diferencias no son 260 defectos cient?ficos ni sustituyen los 26 registros de unittest.

## 7. Archivos a?adidos e integridad

Adiciones de B1.1 (10 archivos):

1. `tests/historical_assertion_support.py`.
2. `tests/test_assertion_mapping.py`.
3. `docs/test_separation_2D2C_B1_1_2026-11-04/validate.py`.
4. `docs/test_separation_2D2C_B1_1_2026-11-04/mapping_diagnostics.json`.
5. `docs/test_separation_2D2C_B1_1_2026-11-04/assertion_mapping.log`.
6. `docs/test_separation_2D2C_B1_1_2026-11-04/integrity_traceability_documentary_32.log`.
7. `docs/test_separation_2D2C_B1_1_2026-11-04/regressions_49.log`.
8. `docs/test_separation_2D2C_B1_1_2026-11-04/full_suite.log`.
9. `docs/test_separation_2D2C_B1_1_2026-11-04/results.json`.
10. Este informe.

Se compararon los SHA-256 de **1 066 archivos anteriores** inventariados antes de la implementaci?n en `src`, `tests`, `docs`, `examples`, `run_tests.py` y `pyproject.toml`, excluyendo bytecode: cero cambios o eliminaciones. Tambi?n aprobaron el inventario protegido existente de 1 226 archivos y el inventario de 64 archivos de la l?nea base. La comparaci?n final restringe las adiciones a las diez rutas anteriores. Es una verificaci?n delimitada, no un barrido universal del disco.

No se modificaron producci?n, los 18 m?todos, helpers anteriores, mecanismos 2A/2B/2C/B0, hashes/manifiestos hist?ricos, MATLAB, snapshots, l?nea base ni `run_tests.py`.

## 8. Riesgos y propuesta de piloto B1.2

Se propone **M03: `test_all_model_files_unchanged`**, un solo sitio est?tico M03.a con 22 instancias T. Su bucle tiene un filtro expl?cito de modelos y una igualdad SHA directa; no contiene guardas MATLAB, helpers ni aristas de transformaci?n. Permite probar visibilidad completa con el menor n?mero de cambios de control, manteniendo nombre de m?todo, conjunto de 22 rutas, operandos y hashes originales. B0 aporta evidencia contextual del primer archivo documental, pero no autoriza que ninguna de las 22 comparaciones deje de exigir su contrato original.

Antes de implementarlo se debe autorizar una correspondencia suplementaria entre sitio antiguo, versi?n del m?todo piloto y sus subpruebas. La fuente actual est? fijada por el SHA y AST originales en esta infraestructura: modificar el archivo har? fallar intencionalmente ese control hasta que exista una extensi?n versionada aprobada que preserve la fuente original y valide por separado la nueva forma. No se debe actualizar `comparison.json` ni sustituir el hash antiguo para acomodar el piloto.

Criterios propuestos para B1.2: comprobar las mismas 22 instancias, una vez cada una; conservar los fallos brutos aunque se acumulen; mapear expl?citamente cualquier identificador de subprueba nuevo al identificador original y a M03.a; probar una ausencia y dos diferencias simult?neas; mantener todos los tramos E y las decisiones A/C pendientes; y repetir las validaciones focalizadas y generales. El cambio de granularidad puede aumentar los registros de fallo sin ser una regresi?n cient?fica y deber? explicarse mediante ese mapa.

Los riesgos principales son confundir diagn?stico independiente con ejecuci?n original, aprobar bloqueos, perder instancias tras una lectura inv?lida, fusionar etapas, cambiar accidentalmente la guarda colectiva MATLAB o transformar evidencia A/C/E en aceptaci?n de un hash. El cat?logo conserva `catalog_errors` cuando no puede expandir un m?todo y mantiene sus sitios est?ticos; esas expansiones incompletas requieren investigaci?n y no se consideran cobertura aprobada. Los ciclos o duplicaciones deben investigarse como infraestructura.

No se implement? el piloto, no se reorganizaron los 18 m?todos ni se optimizaron simulaciones. Las 28 fuentes E y los 26 registros originales permanecen pendientes.
