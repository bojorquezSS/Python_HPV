# Etapa 2D.2C, bloque B1.2: piloto de visibilidad hist?rica M03

Fecha: **04/11/2026**, zona America/Hermosillo. Se implementa ?nicamente el piloto M03 solicitado. Los otros 17 m?todos hist?ricos conservan su contenido y sus contratos; no se autoriza ning?n tramo A, C o E.

## 1. Resultado

La ejecuci?n real de M03 comprueba las **22 rutas exactamente una vez**: una coincide y 21 difieren. Cada ruta utiliza el hash esperado hist?rico, la igualdad SHA-256 exacta, el filtro original y el mensaje original. Las 22 observaciones concuerdan ruta por ruta con el diagn?stico independiente B1.1.

La suite completa tiene **480 pruebas, 462 aprobadas, 18 m?todos fallidos, 46 registros de fallo, cero errores y cero omisiones**. Antes hab?a 468/450 y 26 registros. Las 12 pruebas nuevas aprobaron; los 20 registros adicionales proceden exclusivamente de exponer M03 completo: su ?nico fallo antes visible pasa a 21 fallos de subprueba. Los otros 25 registros conservan sus identificadores y mensajes. Ning?n identificador hist?rico se declara resuelto.

## 2. Evidencia original y versi?n piloto

Antes de cambiar los dos archivos existentes se registraron sus bytes y hashes. El [registro suplementario](../../tests/fixtures/assertion_revisions/m03_b1_2/revision.v1.json), versi?n `M03-B1.2`, conserva la fuente original completa, la definici?n original, sus AST y hashes, las 22 instancias con sus identificadores B1.1 y los resultados archivados. Es evidencia de una revisi?n de pruebas; no es una versi?n autorizada de ning?n modelo.

| Objeto | SHA-256 original | SHA-256 piloto |
|---|---|---|
| Archivo completo de pruebas | `4ac77e9ce3b2f65db201c84d9f433f4034bb1c738041ff6e29afeb9acd0c5ab1` | `852bc447f286391e2b08434242666ed5cd0bb92fbca3d9a879facda2ff781423` |
| Definici?n M03, con indentaci?n y final de l?nea original | `a9c755153135cb72ccf2429f648b736d2283f26f4f4479d19381bd559aad4ccb` | `edb517b7e58a8c1fe9069dfd86da3f3f3fbab4af8d173901ac0ebb8e064a6f94` |
| historical_assertion_support.py | `f3582d58a55e6abab1882dd9633c97aaaf7209cc7b16799e1ce2a969fd87ccae` | `69e073967167f8908c4183481a6207aad7c9cfb7f03bdb1aa937751cabdcb127` |

Los AST completos est?n en `original_method_ast` y `pilot_method_ast` del registro. Sus hashes de representaci?n can?nica, calculados sin atributos de ubicaci?n, son respectivamente `d081cb573a8418c90796a5dbbdb8d1921bb154c026c3ab40ae37639db2f6a521` y `f09031a39f8fa2a94cad7833b568b1bdc466eb770c772eaa8cc400dca2dd7ade`. No se usan como sustitutos de los hashes de bytes.

Fuente original preservada en `tests/fixtures/assertion_revisions/m03_b1_2/original_method.py.txt`:

```python
    def test_all_model_files_unchanged(self):
        manifest=json.loads((FIXTURE/"manifest.json").read_text(encoding="utf-8"))
        for name,digest in manifest["before_python_sha256"].items():
            if name.startswith("src/hpv/models/"):
                self.assertEqual(hashlib.sha256((ROOT/name).read_bytes()).hexdigest(),digest,name)
```

Fuente piloto:

```python
    def test_all_model_files_unchanged(self):
        manifest=json.loads((FIXTURE/"manifest.json").read_text(encoding="utf-8"))
        for name,digest in manifest["before_python_sha256"].items():
            if name.startswith("src/hpv/models/"):
                with self.subTest(point="M03.a",path=name):
                    self.assertEqual(hashlib.sha256((ROOT/name).read_bytes()).hexdigest(),digest,name)
```

La ?nica modificaci?n de ese archivo es envolver la misma aserci?n en `self.subTest(point="M03.a",path=name)` y desplazar su indentaci?n. No se cambian operandos ni mensajes. El original se deten?a ante la primera diferencia; el reparto 1/21 anterior procede del diagn?stico B1.1, no de afirmar que aquel m?todo ejecut? ya las 22 comparaciones. Ahora hay una ejecuci?n real completa.

## 3. Extensi?n versionada y protecci?n de otros m?todos

Se evalu? una extensi?n totalmente aditiva. No bastaba para mantener las 19 pruebas B1.1 existentes: `static_problems` comprueba el SHA del archivo completo de pruebas y las l?neas/AST originales de M02, M03 y M04. Cualquier cambio en M03 invalidaba esas comprobaciones. No se usan monkeypatches del validador, hooks de importaci?n ni excepciones globales de hashes para ocultarlo.

El nuevo `tests/m03_pilot_support.py` implementa el adaptador independiente. A partir del respaldo exacto genera una ?nica transformaci?n permitida. Exige identidad de bytes de todo el archivo piloto con esa transformaci?n, verifica el hash original contra `comparison.json`, los hashes/AST de ambas definiciones, el respaldo del m?todo y el manifiesto hist?rico intacto. Al deshacer esa ?nica envoltura en memoria recupera literalmente el archivo original, lo que demuestra que las otras definiciones no cambiaron. Una edici?n de otro m?todo, comentarios ajenos o de los operandos del piloto queda rechazada.

La modificaci?n m?nima en `historical_assertion_support.py` consiste en tres l?neas antes de las comprobaciones existentes: solo para `tests/test_initial_conditions_reorganization.py`, si su hash ya no es el original, pedir esa vista hist?rica verificada. Se a?ade `ValueError` al tratamiento de error para que un rechazo del adaptador sea una discrepancia de infraestructura, no una aprobaci?n ni una ca?da del inventario. Las comparaciones SHA/AST originales permanecen y se aplican a la vista restaurada exacta. En cualquier otro archivo la verificaci?n conserva su comportamiento anterior.

La validaci?n contrasta tambi?n el soporte modificado con la transformaci?n exacta del respaldo original; no admite modificaciones adicionales. Los 609 descriptores y todos los resultados del diagn?stico completo B1.1 se comprobaron id?nticos tras instalar el adaptador. M13.a, sus operandos, G1?G3, W1 y la excepci?n MATLAB quedan intactos. No se modificaron `comparison.json`, manifiestos anteriores ni pruebas B1.1.

## 4. Correspondencia completa de las 22 comparaciones

Cada fila conserva el identificador de instancia B1.1 ?ntegro en `pilot_execution.json::mapping.rows[].instance_id`. La subprueba real se identifica como el m?todo original m?s `(point='M03.a', path='<ruta>')`. Esa asociaci?n no reemplaza el resultado de la aserci?n.

| Punto | Ruta / par?metro path de la subprueba | Hash hist?rico esperado | Hash observado por assertEqual | Resultado real / B1.1 |
|---|---|---|---|---|
| M03.a | `src/hpv/models/__init__.py` | `7439474654ff38263491354bbed092c9824c2b90801ac54c5481ecd82aee5b96` | `7439474654ff38263491354bbed092c9824c2b90801ac54c5481ecd82aee5b96` | coincide / coincide con diagn?stico |
| M03.a | `src/hpv/models/tr0/__init__.py` | `27a5fd460bb8e56e83c4be521e5e4ceb010ddcecfde60066f41948a5e633e7a5` | `e82c69de50c5a1de637edbebf20faa21aedc781a1010aaa77085e4ff46f206bf` | no_coincide / coincide con diagn?stico |
| M03.a | `src/hpv/models/tr0/initial_conditions.py` | `40cf992e68ce723edc97f1e15f21da92fee1a5fe5d7669a0d11b4be8d8fd9990` | `c3e15f38b173b9c8fe59082eb72c54e849520af737d0b068eefe71ccaf98f2ab` | no_coincide / coincide con diagn?stico |
| M03.a | `src/hpv/models/tr0/vaccination.py` | `440e1106bda854ba51cf598a3e67cdd8f268451d4b7c7421152efc9b981a057f` | `654e2aab5ba19a09ce5b8f936ecad9568c5e4ab6802778f41fcb97dcc314977e` | no_coincide / coincide con diagn?stico |
| M03.a | `src/hpv/models/tr0/parameters.py` | `61178b40dcbd26d1bf32dc74b1ed96acde80edcde2168a72f1cbd3d7b81f11e6` | `91719aaa6f3636c4555cc2302d9e5ff888a3ec41888162313234578aa925b014` | no_coincide / coincide con diagn?stico |
| M03.a | `src/hpv/models/tr0/equations.py` | `a9572af21d6daf3d331148dc6b9764f9b7f7579f6fd88eb6d3543748fbb183fc` | `420b014285efc8c144e454e45d7c81a5e4f84e15e7d1fa98b811b0af087e0a58` | no_coincide / coincide con diagn?stico |
| M03.a | `src/hpv/models/tr0/simulation.py` | `5f23e5b5e5f8cb957e5c15632abb3dfebbe6b4088eee89e4316ad0ad725c5e6e` | `c5bf5b0853f90163310011b1aa8eec5ed139ab5ab017241275bafee8ac32a7a8` | no_coincide / coincide con diagn?stico |
| M03.a | `src/hpv/models/tr0/diagnostics.py` | `75a7cb6c1763bba936319ba0732441c6f70d6b74633e2b76b54b2606bb605b5d` | `f704626b58ba1db6088ce6623fb4ad0bbade19eca7c15c3b1a9b6dddfc020ab5` | no_coincide / coincide con diagn?stico |
| M03.a | `src/hpv/models/tr0/plotting.py` | `0275a485ae8fcac61bb3ceafb238845211d56081158d6006f99853028d440eb1` | `fb6f95968433b65e30d87911e86d20cede9d832836067642eafa6c2fe0f584c0` | no_coincide / coincide con diagn?stico |
| M03.a | `src/hpv/models/tr0/main.py` | `a03aa0644cceffc7bda4cf4ab83b571c3efcd0e2645543b5d70be31bc9ba2966` | `8c6653b44f607e0be728fce75ac1070eaba59869c5c715a9442b9976c29977cc` | no_coincide / coincide con diagn?stico |
| M03.a | `src/hpv/models/tr4/__init__.py` | `5e62e7b8271adc19f105485488d15ebdca1e82107cd8cc0f51ddac2ab16cf8d8` | `d3056d68fb24eb91c876605d83c2f2111fee85e578128165eb74db4caadb0475` | no_coincide / coincide con diagn?stico |
| M03.a | `src/hpv/models/tr4/parameters.py` | `2513cd0714e27d06d57c72101bb3ab2094609bdf139337a3411d4035bd81f24a` | `3051508be145b5e5488a1f05ca782dfdff09f825b9bf7f63b3a846c33e6dd3b9` | no_coincide / coincide con diagn?stico |
| M03.a | `src/hpv/models/tr4/initial_conditions.py` | `8ed2721a0dc54447b5035e88aee6b99c6300f08ae307b6c344856e046c861a5f` | `13989d3d702650976d7c843a49564f97ad582c794b519d43254eb50a9cc48658` | no_coincide / coincide con diagn?stico |
| M03.a | `src/hpv/models/tr4/equations.py` | `62f286f7aaee83d902e88ca0331b5f2aba5562e3260e764396bfe7524a534586` | `e6eeb48ab0482372a7bff2b1c6173980c9dba51ae7f9e08e23b343d4577ca0bc` | no_coincide / coincide con diagn?stico |
| M03.a | `src/hpv/models/tr6/parameters.py` | `f6bb35286f7452483c5b99d0e743063fa90a2bfcbd780b06501d25558e39ee80` | `9223bccb21d9d31b05e84b73727679992380e2bd5cba86531b419856a39c5f30` | no_coincide / coincide con diagn?stico |
| M03.a | `src/hpv/models/tr6/initial_conditions.py` | `97777c9d10e58c8ad9fdacf42617c4c6df81e2e295af3490c386f7a7592064c7` | `c482813ef83d96bcfdf6cb7ee9d5bba0815050294b6c5c29d61add922ac88a5f` | no_coincide / coincide con diagn?stico |
| M03.a | `src/hpv/models/tr6/equations.py` | `9719cfd09282313b40c539a7e6c53446c0bab2f97b99183744f9a66cdbb54710` | `1363fdb8734551dea33bd1482ce4787c4146078a08ff11c61c87b70233b14b87` | no_coincide / coincide con diagn?stico |
| M03.a | `src/hpv/models/tr6/__init__.py` | `84fe49c863f77bd42058f83a9f70b859f18214cd562620c280b284bf8fadcd41` | `ed8750341c451727d8740b670c00ca7c01a1917486d4ae3081dee57f52a0e161` | no_coincide / coincide con diagn?stico |
| M03.a | `src/hpv/models/tr8/parameters.py` | `00538a2adb28efb4a337de4fa3bae6cdb6726886629fd9a8b406db669c4aa0e8` | `f68c26ae671784d8610ed504a9a0352fa405ca79213ab0b100c8dd85b594a7cc` | no_coincide / coincide con diagn?stico |
| M03.a | `src/hpv/models/tr8/initial_conditions.py` | `3ae71e5e71ba734cc789e46cc1f761270c47580651067b8cd8e86b639a845e3a` | `8bbc5f15e610c6cd15c061ade51fdcabbd46868e8bd33c3f2503006a75536180` | no_coincide / coincide con diagn?stico |
| M03.a | `src/hpv/models/tr8/equations.py` | `43d28b4b73ae1d415235fc7e67b6d7e65c0d02997dce2d41935bf7cd8c97b008` | `2346b295593c9bc66088c51663e8d3d51ac3f8f64393f9e7ff2d1c16c22c90e8` | no_coincide / coincide con diagn?stico |
| M03.a | `src/hpv/models/tr8/__init__.py` | `dd4a0a785fe83875a94997e3116d1ce2f282ca9243967958f7c1351b5e62f22a` | `f298dd403b4ee93518657565aa9a60f6c60cafc4333bd254689b40bb18218481` | no_coincide / coincide con diagn?stico |

El observador registra las llamadas reales a `assertEqual`, delegando inmediatamente en el m?todo original, y los callbacks reales de `unittest.addSubTest`, incluidas las coincidencias. No calcula un diagn?stico en lugar de ejecutar M03. El proceso aislado adicional ejecuta M03 sin ese observador y obtiene las mismas 21 subpruebas fallidas. El registro completo contiene las 22 observaciones, los 22 pares de operandos, los identificadores de subprueba y las excepciones.

## 5. Pruebas del piloto

Las 12 pruebas de `tests/test_m03_pilot.py` comprueban:

- Archivo piloto exacto, bytes/AST originales y preservaci?n de otras definiciones; soporte modificado exacto.
- Las mismas 22 rutas/hashes, sin sustituciones; correspondencia con el cat?logo B1.1 y manifiesto original.
- Una llamada real a la igualdad por ruta; una coincidencia y 21 diferencias.
- Asociaci?n de las 22 subpruebas al m?todo hist?rico, M03.a y su instancia completa.
- Acuerdo de la ejecuci?n real con el diagn?stico independiente y con sus resultados archivados.
- Dos discrepancias simult?neas en temporales: ambas visibles y las otras veinte comparaciones contin?an.
- Fuente temporal ausente: `FileNotFoundError` visible como error de esa subprueba, sin cambiar la operaci?n original; las otras 21 contin?an. Este error sint?tico esperado no aparece como error de la suite de validaci?n.
- Hash esperado temporal alterado: falla la comparaci?n real; sustituci?n de un hash hist?rico en el cat?logo candidato: rechazo expl?cito.
- Ruta duplicada o faltante: rechazo expl?cito del conjunto de instancias.
- Cualquier otra edici?n temporal de la versi?n piloto o del resto del archivo: rechazo del adaptador.

No se alteran archivos reales de producci?n para ensayar negativos. Los datos sint?ticos y sus expectativas residen exclusivamente en directorios temporales. Cada nueva definici?n ejecutable tiene inmediatamente antes un comentario breve en espa?ol; las copias hist?ricas se conservan sin editar.

## 6. Validaci?n y resultados comparables

Entorno: `3.13.16 (tags/v3.13.16:cbc944f, Sep 30 2026, 19:17:50) [MSC v.1944 64 bit (AMD64)]`, `Windows-11-10.0.26200-SP0`. Sin dependencias nuevas; el lanzador UTF-8 no se modifica.

```powershell
.venv/Scripts/python.exe -B run_tests.py test_m03_pilot -v
.venv/Scripts/python.exe -B run_tests.py test_initial_conditions_reorganization.InitialConditionsReorganizationTests.test_all_model_files_unchanged -v
.venv/Scripts/python.exe -B run_tests.py test_assertion_mapping -v
.venv/Scripts/python.exe -B run_tests.py test_documentary_evidence -v
.venv/Scripts/python.exe -B run_tests.py test_integrity_catalog test_historical_snapshot_integrity test_source_revision_traceability -v
.venv/Scripts/python.exe -B run_tests.py test_tr6_tr8_current_baseline -k test_regression_ -v
.venv/Scripts/python.exe -B run_tests.py
```

El filtro del grupo de regresiones selecciona las 49 solicitadas. La suite completa se ejecuta sin filtros, failfast ni omisiones nuevas.

| Grupo | M?todos ejecutados | Aprobados | M?todos fallidos | Registros de fallo | Errores / omisiones | Unittest / proceso (s) |
|---|---:|---:|---:|---:|---|---|
| pilot_tests | 12 | 12 | 0 | 0 | 0 / 0 | 2.203 / 2.960 |
| m03_isolated | 1 | 0 | 1 | 21 | 0 / 0 | 0.102 / 1.844 |
| mapping_19 | 19 | 19 | 0 | 0 | 0 / 0 | 5.240 / 6.022 |
| documentary_9 | 9 | 9 | 0 | 0 | 0 / 0 | 5.971 / 6.621 |
| integrity_traceability_23 | 23 | 23 | 0 | 0 | 0 / 0 | 17.407 / 18.033 |
| regressions_49 | 49 | 49 | 0 | 0 | 0 / 0 | 36.296 / 37.900 |
| full_suite | 480 | 462 | 18 | 46 | 0 / 0 | 295.981 / 302.485 |

| Medida | B1.1 | B1.2 |
|---|---:|---:|
| M?todos descubiertos | 468 | 480 |
| Aprobados | 450 | 462 |
| M?todos hist?ricos fallidos | 18 | 18 |
| Registros brutos de fallo | 26 | 46 |
| Registros de fallo de M03 | 1 | 21 subpruebas |
| Identificadores hist?ricos originales representados | 26 | 26, mediante relaci?n 1?21 para M03 |
| Instancias M03 comparadas realmente | El m?todo se interrump?a; 22 descritas por diagn?stico | 22 |
| Instancias M03 discrepantes seg?n diagn?stico / ejecuci?n | 21 / no alcanzadas todas | 21 / 21 |
| Errores / omisiones | 0 / 0 | 0 / 0 |

Los otros 25 registros son id?nticos en identificador y mensaje. El identificador bruto de M03 sin par?metros se sustituye en la salida por los 21 identificadores parametrizados; su identidad hist?rica se conserva expl?citamente en `results.json::comparison_B1_1`, nunca se cuenta como resuelta por haber cambiado el formato de salida. El mensaje de su diferencia antes visible permanece entre los resultados piloto. No se exige mantener 26 fallos brutos.

No hay regresiones ajenas a M03. Las 49 regresiones num?ricas actuales aprobaron. Los grupos focalizados devuelven 0; M03 aislado y la suite general devuelven 1 por sus fallos hist?ricos.

Archivos verificables: [results.json](results.json), [pilot_execution.json](pilot_execution.json), [pilot_tests.log](pilot_tests.log), [m03_isolated.log](m03_isolated.log), [mapping_19.log](mapping_19.log), [documentary_9.log](documentary_9.log), [integrity_traceability_23.log](integrity_traceability_23.log), [regressions_49.log](regressions_49.log) y [full_suite.log](full_suite.log). `validate.py` reproduce la validaci?n y rechaza sobrescribir resultados existentes.

## 7. Cambios e integridad

Archivos anteriores modificados, y solo estos dos:

1. `tests/test_initial_conditions_reorganization.py`: envoltura subTest exclusivamente en M03. Los bytes fuera de esa definici?n se recuperan exactamente al retirar la transformaci?n.
2. `tests/historical_assertion_support.py`: reconocimiento cerrado de la versi?n piloto M03 mediante el adaptador y registro de su rechazo como problema.

Archivos nuevos (17):

- `tests/m03_pilot_support.py` y `tests/test_m03_pilot.py`.
- `tests/fixtures/assertion_revisions/m03_b1_2/original_test_file.py.txt`, `original_method.py.txt`, `original_assertion_support.py.txt` y `revision.v1.json`.
- En este directorio: `validate.py`, `pilot_execution.json`, los siete logs de la secci?n anterior, `results.json` y este `informe.md`.

Se inventariaron **1 076 archivos anteriores** antes de cambiar fuentes. La comparaci?n final reconoce ?nicamente los dos cambios autorizados y sus hashes exactos; los otros **1 074** permanecen intactos. El inventario protegido hist?rico sigue sin editar: **1 225** de sus 1 226 archivos conservan sus bytes; el archivo de pruebas M03 es el ?nico cambio autorizado, validado contra su original por reversi?n en memoria. No se afirma que ese archivo actual conserve su hash anterior. El inventario de los 64 archivos de la l?nea base tambi?n aprob? intacto.

Producci?n, ecuaciones, CI, par?metros, referencias MATLAB, snapshots/manifiestos hist?ricos, l?nea base y `run_tests.py` permanecen intactos. Los respaldos nuevos no reemplazan ninguna referencia anterior. No se restauran comentarios, aprueban cambios A/C/E ni optimizan simulaciones.

## 8. Reversi?n

No se ejecut? una reversi?n. Para revertir el piloto por decisi?n expresa:

1. Verificar los hashes originales de la tabla y de los respaldos independientes. Restaurar literalmente `original_test_file.py.txt` sobre el archivo de pruebas y `original_assertion_support.py.txt` sobre el soporte; comprobar ambos SHA originales.
2. Revertir tambi?n las dos adiciones ejecutables espec?ficas del piloto (`m03_pilot_support.py` y `test_m03_pilot.py`) en el cambio de c?digo que se revierte, conservando antes copias verificadas en un archivo de reversi?n y manteniendo ?ntegros el registro, los respaldos y todos los logs de B1.2. No retirar ninguna prueba hist?rica. Restaurar solo los dos archivos antiguos dejando activos tests que exigen el piloto no constituye una reversi?n completa.
3. Registrar la decisi?n inversa y repetir B1.1, B0, 2A/2B, regresiones y suite general. La vuelta al estado B1.1 debe recuperar los 468 m?todos, 450 aprobados, 18 m?todos fallidos y 26 registros brutos; no se adaptan expectativas para forzar esos n?meros.

La reversi?n no toca modelos ni referencias y no necesita Git. No se borran evidencias ni se sobrescriben informes anteriores.

## 9. Posible extensi?n y pendientes

El mecanismo demuestra que se puede ampliar la visibilidad manteniendo operandos, rutas, hashes y m?todo hist?rico. Una extensi?n a otro m?todo requiere autorizaci?n propia, captura exacta de su versi?n anterior, mapa de todas sus instancias y prueba de transformaci?n limitada. No debe convertirse en una lista global de hashes alternativos ni aceptar un cambio por su clasificaci?n A/C/E.

Un candidato posterior para evaluar es M17, que tiene una sola igualdad y un filtro con siete excepciones: habr?a que demostrar exhaustivamente su dominio de 38 entradas y conservar esas excepciones sin ampliarlas. Los m?todos con guardas MATLAB, aristas REN/CENTRAL/U o G necesitan pruebas espec?ficas de sus ramas y bloqueos antes de aplicar el patr?n. No se implementa ninguno en esta entrega.

Las 28 fuentes E siguen no verificables. Los tres A y tres C conservan su evidencia y sus decisiones pendientes. Los 26 identificadores hist?ricos siguen representados: el piloto expone diferencias que ya estaban en el dominio original y no las corrige.
