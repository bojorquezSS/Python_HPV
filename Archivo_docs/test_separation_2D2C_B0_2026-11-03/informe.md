# Etapa 2D.2C, bloque B0: preservaci?n de evidencia documental

Fecha de ejecuci?n: **04/11/2026**, zona America/Hermosillo. Se conserva el nombre de directorio solicitado. Se implementa exclusivamente B0 del [plan 2D.2B](../test_separation_2D2B_2026-11-03/informe.md). No se modificaron contratos cient?ficos ni comprobaciones hist?ricas.

## 1. Fuentes exactas y procedencia

Se localizaron las seis versiones antes de incorporar las copias: cada fuente coincidi? por bytes con el SHA-256 esperado en `python/<ruta>/after_sha256` del libro de reorganizaci?n. La etapa `after` identifica esa expectativa concreta; la ubicaci?n donde se recuper? el contenido puede pertenecer a una captura distinta. No se infiere una fecha ni una cadena de revisiones por el nombre del directorio.

| Evidencia | Archivo hist?rico | Clasificaci?n | SHA-256 esperado y comprobado | Bytes | Respaldo |
|---|---|---|---|---:|---|
| R2-inputs / D-A1 | `src/hpv/data/inputs.py` | A | `eaca031ab49bb9ca33ead432b5834ea728bd28ce87e56aec831d92a44879b261` | 8660 | `tests/fixtures/waning_month61/before_python/data/inputs.py` |
| R2-provenance / C-R2-provenance | `src/hpv/data/provenance.py` | C | `ed7c5ff0116cd728ef45fb45f072c047e6bc608691870a23dd819e2b38a60853` | 21982 | `tests/fixtures/waning_month61/before_python/data/provenance.py` |
| R2-recalculate / C-R2-recalculate | `src/hpv/data/recalculate.py` | C | `748a155e56b316c4eae97f0aedf79f72df55adc6cc4241bdcc38c37e0d86d34d` | 6834 | `tests/fixtures/waning_month61/before_python/data/recalculate.py` |
| R3-tr6-parameters / C-R3-tr6-parameters | `src/hpv/models/tr6/parameters.py` | C | `f6bb35286f7452483c5b99d0e743063fa90a2bfcbd780b06501d25558e39ee80` | 10344 | `tests/fixtures/waning_scientific_20261028/before/python/models/tr6/parameters.py` |
| H1 / D-A3 | `src/hpv/models/tr0/__init__.py` | A | `27a5fd460bb8e56e83c4be521e5e4ceb010ddcecfde60066f41948a5e633e7a5` | 85 | `tests/fixtures/revision_evidence/H1.py.txt` |
| H2 / D-A2 | `src/hpv/data/__init__.py` | A | `4966dbc10726bae9d3c1fe0ed8de468b34f85ac14db1237f1a7b3e4604e23ccb` | 1421 | `tests/fixtures/revision_evidence/H2.py.txt` |

Las cuatro copias R2/R3 se reutilizan por referencia y no se duplicaron. H1 y H2 se copiaron como bytes, sin decodificar, normalizar finales de l?nea ni a?adir comentarios a su contenido hist?rico. Los originales del editor permanecen en:

- H1: `C:/Users/bojor/AppData/Roaming/Code/User/History/17d4fb9b/t1Yk.py`.
- H2: `C:/Users/bojor/AppData/Roaming/Code/User/History/-3874ec08/h1ae.py`.

Se volvi? a comprobar el hash de las seis ubicaciones originales despu?s de la validaci?n. Todas permanecen intactas. La disponibilidad futura del historial del editor deja de ser necesaria para las pruebas nuevas B0; no se modificaron las ubicaciones usadas por el mecanismo anterior 2B.

## 2. ?ndice y pruebas independientes

El [?ndice versionado](../../tests/fixtures/revision_evidence/index.v1.json), esquema 1, conserva ruta, origen, respaldo, secci?n y etapa, hashes esperado/comprobado, tama?o, procedencia, categor?a auditada, limitaciones, endpoint actual auditado, identificador completo de expectativa y registros/aserciones originales. `authorization=not_established` y `historical_continuity_claim=false` impiden presentar este archivo como aprobaci?n retrospectiva o recuperaci?n de otros tramos. El ?ndice es suplementario; no sustituye ning?n manifiesto anterior.

Las relaciones con los registros originales se obtienen por las expectativas completas del recolector. La lista de aserciones conserva los m?todos pertinentes y sus expresiones originales, incluidos M04 y M03 cuando corresponde a modelos. Es un mapa de alcance de esos m?todos: no afirma que cada aserci?n del m?todo fallara por esta fuente ni que B0 la sustituya. Las nuevas pruebas contrastan el mapa con `comparison.json` de 2D.1.

Las nueve pruebas de `tests/test_documentary_evidence.py` verifican:

- Conjunto exacto de seis archivos, hashes, tama?os, rutas relativas de respaldo, secciones/etapas y procedencia sin duplicaciones. Una ausencia o alteraci?n falla; se usan subpruebas para conservar la visibilidad de las dem?s entradas.
- Correspondencia del ?ndice con el libro hist?rico, tabla de auditor?a, identificadores originales y aserciones archivadas.
- D-A1 (`data/inputs.py`), D-A2 (`data/__init__.py`) y D-A3 (`models/tr0/__init__.py`): ambos endpoints exactos, bytes distintos y AST ejecutable id?ntico. Se reutiliza sin modificar el comparador 2B: se excluye solamente el docstring inicial de m?dulos/clases/funciones; el parser omite comentarios. No se exige identidad de documentaci?n.
- Casos temporales negativos: contenido alterado manteniendo tama?o, hash incorrecto, respaldo ausente y asignaci?n a etapa equivocada. Un control positivo comprueba lectura sin mutar el descriptor.
- Negativos del comparador: una cadena de retorno modificada y una expresi?n de cadena adicional s? cambian el AST. Cambiar ?nicamente docstrings iniciales o comentarios mantiene su igualdad.

Las fuentes archivadas solo se leen y analizan; no se importan ni ejecutan. No se reformularon los comparadores AST hist?ricos de utilidades. Cada nueva definici?n `def` de las herramientas escritas para B0 lleva un comentario breve en espa?ol inmediatamente anterior (12 en el m?dulo de pruebas y 1 en el ejecutor de validaci?n). Las dos fuentes hist?ricas copiadas conservan sus bytes originales.

## 3. Validaci?n reproducible

Entorno: `3.13.16 (tags/v3.13.16:cbc944f, Sep 30 2026, 19:17:50) [MSC v.1944 64 bit (AMD64)]`, `Windows-11-10.0.26200-SP0`. Se utiliz? el int?rprete existente, sin instalar dependencias. El lanzador `run_tests.py` se conserv? intacto y establece UTF-8 para las pruebas y sus subprocesos.

```powershell
.venv/Scripts/python.exe -B run_tests.py test_documentary_evidence -v
.venv/Scripts/python.exe -B run_tests.py test_integrity_catalog test_historical_snapshot_integrity test_source_revision_traceability -v
.venv/Scripts/python.exe -B run_tests.py test_integrity_catalog test_historical_snapshot_integrity test_source_revision_traceability test_baseline_package_integrity test_tr6_tr8_current_baseline test_tr6_tr8_scientific_contracts -v
.venv/Scripts/python.exe -B run_tests.py
```

El ejecutor local `validate.py` registra esos cuatro comandos con rutas absolutas, conserva stdout/stderr completos y utiliza el parser existente de 2D.2A sin modificarlo. No usa filtros de fallos, failfast, nuevas omisiones, expected failures ni tolerancias adicionales. La primera ejecuci?n exploratoria de las nueve pruebas tambi?n pas?; la tabla recoge la validaci?n final con el mapa de aserciones completo.

| Grupo | Pruebas | Aprobadas | M?todos fallidos / registros | Errores | Omisiones | Tiempo unittest / proceso (s) |
|---|---:|---:|---|---:|---:|---|
| documentary | 9 | 9 | 0 / 0 | 0 | 0 | 6.188 / 6.947 |
| integrity_traceability_23 | 23 | 23 | 0 / 0 | 0 | 0 | 17.009 / 17.670 |
| separation_86 | 86 | 86 | 0 / 0 | 0 | 0 | 91.104 / 95.649 |
| full_suite | 449 | 431 | 18 / 26 | 0 | 0 | 247.705 / 255.935 |

La suite general aumenta de 440 a 449 m?todos por las nueve pruebas B0: pasa de 422 a 431 aprobados. Conserva los 18 m?todos fallidos, 26 registros, cero errores y cero omisiones de 2D.2A. El c?digo de salida general es **1**, tal como corresponde a esos fallos pendientes. Los otros tres grupos devolvieron 0. No aparecieron identificadores fallidos nuevos; los 26 mensajes de aserci?n coinciden exactamente con 2D.2A. No se declara resuelto ninguno.

Los resultados completos, entorno, comandos, tiempos, tracebacks y comparaci?n por cada identificador est?n en [results.json](results.json). Salidas ?ntegras: [documentary.log](documentary.log), [integrity_traceability_23.log](integrity_traceability_23.log), [separation_86.log](separation_86.log) y [full_suite.log](full_suite.log). Los archivos se abren en modo exclusivo para evitar sobrescribir registros previos.

## 4. Clasificaci?n y l?mites

Se preservan tres tramos A y tres C ya demostrados. Los C son `data/provenance.py` (metadatos de fuentes cient?ficas), `data/recalculate.py` (K ajustada para curvas) y `models/tr6/parameters.py` (J_d con muC, beta/calendario y metadatos). Copiar su versi?n esperada demuestra disponibilidad e identidad, no aprobaci?n formal ni equivalencia ejecutable. Las nuevas pruebas no les aplican el contrato AST de los tres A.

El inventario de trazabilidad sigue siendo A=3, B=0, C=3, D=0, E=28 para los 34 tramos; 27 E pertenecen a los 33 conflictos y el otro al constructor central. No se recuper? ninguna fuente E nueva ni se utiliz? la l?nea base actual para inferir continuidad hist?rica. Se mantienen pendientes las decisiones documentales sobre los siete comentarios, los comparadores AST hist?ricos y la relaci?n de MATLAB de trabajo con sus capturas, adem?s de las decisiones cient?ficas y de trazabilidad existentes.

Las comprobaciones B0 no equivalen a las aserciones de identidad de producci?n hist?rica y no las sustituyen. No se ejecut? MATLAB ni una nueva b?squeda exhaustiva de versiones perdidas. Tampoco se adapt? 2B para leer las copias nuevas: ese cambio est? fuera del bloque autorizado. El ?ndice documenta evidencia, no constituye una firma externa de autorizaci?n.

## 5. Archivos nuevos y preservaci?n

Archivos nuevos de esta entrega (11):

1. `tests/fixtures/revision_evidence/index.v1.json`.
2. `tests/fixtures/revision_evidence/H1.py.txt`.
3. `tests/fixtures/revision_evidence/H2.py.txt`.
4. `tests/test_documentary_evidence.py`.
5. `docs/test_separation_2D2C_B0_2026-11-03/validate.py`.
6. `docs/test_separation_2D2C_B0_2026-11-03/documentary.log`.
7. `docs/test_separation_2D2C_B0_2026-11-03/integrity_traceability_23.log`.
8. `docs/test_separation_2D2C_B0_2026-11-03/separation_86.log`.
9. `docs/test_separation_2D2C_B0_2026-11-03/full_suite.log`.
10. `docs/test_separation_2D2C_B0_2026-11-03/results.json`.
11. Este `informe.md`.

Antes de incorporar los respaldos y el ?ndice se inventariaron en un temporal externo **1 055 archivos anteriores** de `src`, `tests`, `docs`, `examples`, `run_tests.py` y `pyproject.toml`, excluyendo bytecode y el m?dulo de pruebas nuevo ya creado. La comparaci?n posterior da cero archivos anteriores modificados o eliminados. Se verificaron tambi?n los inventarios protegidos existentes de 1 226 archivos y de los 64 archivos de la l?nea base, sin generar ni sustituir expectativas hist?ricas. Es un alcance delimitado por esos inventarios, no una afirmaci?n sobre todo el disco.

Permanecen intactos producci?n, pruebas anteriores, mecanismos 2A/2B/2C, `tests/source_lineage.py`, `run_tests.py`, MATLAB, manifiestos hist?ricos y l?nea base Tr6/Tr8. No se restauraron comentarios, optimizaron simulaciones ni aprobaron cambios cient?ficos. Los 26 registros originales permanecen identificables y pendientes.
