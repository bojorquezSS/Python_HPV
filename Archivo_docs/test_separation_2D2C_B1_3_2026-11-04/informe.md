# Etapa 2D.2C, bloque B1.3: segundo piloto M17

Fecha: **04/11/2026**, America/Hermosillo. Se implementa ?nicamente la visibilidad del m?todo hist?rico M17. M03 y los otros 16 m?todos hist?ricos no se modifican. No se aprueba ni corrige ning?n tramo A/C/E.

## 1. Resultado y auditor?a previa

Antes de crear respaldos o modificar archivos se recuperaron fuente, SHA-256 y AST de M17 y se contrastaron con `comparison.json`. El manifiesto W61 contiene **45 entradas**; las siete excepciones originales est?n presentes y dejan **38 instancias aplicables**, exactamente las del cat?logo B1.1. La lectura de las 38 fuentes confirm? **11 coincidencias y 27 diferencias**, iguales al diagn?stico archivado. El control previo habr?a detenido la incorporaci?n ante cualquier diferencia de dominio, hash o resultado.

Esas 38 instancias de B1.1 eran descriptores y un diagn?stico independiente. El m?todo original se deten?a en la primera diferencia; el registro anterior no demuestra que hubiera ejecutado las 38 comparaciones ni sus once coincidencias. El piloto s? ejecuta y observa realmente cada comparaci?n una vez.

La ejecuci?n real actual obtuvo 11 coincidencias y 27 diferencias, sin discrepancias frente a B1.1. Las 14 pruebas nuevas aprobaron. La suite completa tiene **494 m?todos, 476 aprobados, 18 m?todos fallidos, 72 registros de fallo, cero errores y cero omisiones**. El aumento de 26 registros frente a B1.2 procede solo de exponer las 27 diferencias de M17 en vez de su primera diferencia. Los 45 registros ajenos a M17 conservan identificadores y mensajes.

## 2. Evidencia preservada y revisi?n M17-B1.3

El registro [revision.v1.json](../../tests/fixtures/assertion_revisions/m17_b1_3/revision.v1.json) es suplementario y espec?fico de `M17.a`. Contiene versi?n, m?todo, archivo/etapa/manifiesto, fuente y AST originales/piloto, hashes de bytes y AST, las 38 expectativas con identificador completo, los resultados B1.1 y las siete entradas excluidas. Los registros de M03 no se sobrescriben.

| Objeto | SHA-256 original | SHA-256 piloto |
|---|---|---|
| Archivo completo de M17 | `f940ef54ed59cbd801cb544f8afbe6f59e8070f30e987d13289e9003acc3118b` | `10b1488b7cc82056f1dd47d7f0744bb9397b512c952205e49278a3b51d54c8cb` |
| Definici?n M17 con indentaci?n y finales de l?nea | `b533e8f924e0a8c70bd69f5e040dd340cd30b741df810b66892c0c776a8931a8` | `00ef27497f41a76198d5e1deee0c8c416a567073a403369485896b3cd4cfeac8` |
| Representaci?n AST sin atributos de ubicaci?n | `4f93eee53062d72fa346ccd1677c7f1db4a79c308be1382a19f8ed45f352bf3f` | `7830254ed7446b9ae4919e036b98fafd227818914bf1afdaa8f8faa14af530d2` |

Fuentes independientes: `original_test_file.py.txt` y `original_method.py.txt` en `tests/fixtures/assertion_revisions/m17_b1_3/`. Tambi?n se preservan los bytes del soporte B1.2 y de su prueba de infraestructura antes de extenderlos. No se ejecutan las copias archivadas como implementaci?n bajo prueba.

Fuente original del m?todo:

```python
    def test_other_production_modules_are_unchanged(self):
        old=json.loads((FIXTURE/"audit_before.json").read_text(encoding="utf-8"))
        allowed={"src/hpv/parameters/waning.py","src/hpv/data/inputs.py","src/hpv/data/recalculate.py","src/hpv/data/provenance.py","src/hpv/visualization/antibodies.py","src/hpv/models/tr6/parameters.py","src/hpv/models/tr8/parameters.py"}
        for name,digest in old["before_python_sha256"].items():
            if name not in allowed:
                self.assertEqual(hashlib.sha256((ROOT/name).read_bytes()).hexdigest(),digest,name)
```

Fuente piloto:

```python
    def test_other_production_modules_are_unchanged(self):

        old=json.loads((FIXTURE/"audit_before.json").read_text(encoding="utf-8"))

        allowed={"src/hpv/parameters/waning.py","src/hpv/data/inputs.py","src/hpv/data/recalculate.py","src/hpv/data/provenance.py","src/hpv/visualization/antibodies.py","src/hpv/models/tr6/parameters.py","src/hpv/models/tr8/parameters.py"}

        for name,digest in old["before_python_sha256"].items():

            if name not in allowed:

                with self.subTest(point="M17.a",path=name):

                    self.assertEqual(hashlib.sha256((ROOT/name).read_bytes()).hexdigest(),digest,name)
```

La transformaci?n exacta solo a?ade `with self.subTest(point="M17.a",path=name)` y desplaza la indentaci?n de la misma igualdad. Conserva el nombre del m?todo, la lectura de `audit_before.json`, el orden de iteraci?n del diccionario, el filtro `name not in allowed`, ambos operandos SHA-256 y el mensaje `name`. No se admiten hashes actuales como alternativas.

## 3. Las siete excepciones y su efecto

| Ruta excluida original | Hash esperado de su entrada en audit_before | Efecto en M17 |
|---|---|---|
| `src/hpv/data/inputs.py` | `eaca031ab49bb9ca33ead432b5834ea728bd28ce87e56aec831d92a44879b261` | Presente en las 45 entradas; excluida del dominio de 38, sin lectura/comparaci?n M17 |
| `src/hpv/data/provenance.py` | `ed7c5ff0116cd728ef45fb45f072c047e6bc608691870a23dd819e2b38a60853` | Presente en las 45 entradas; excluida del dominio de 38, sin lectura/comparaci?n M17 |
| `src/hpv/data/recalculate.py` | `748a155e56b316c4eae97f0aedf79f72df55adc6cc4241bdcc38c37e0d86d34d` | Presente en las 45 entradas; excluida del dominio de 38, sin lectura/comparaci?n M17 |
| `src/hpv/models/tr6/parameters.py` | `f6bb35286f7452483c5b99d0e743063fa90a2bfcbd780b06501d25558e39ee80` | Presente en las 45 entradas; excluida del dominio de 38, sin lectura/comparaci?n M17 |
| `src/hpv/models/tr8/parameters.py` | `00538a2adb28efb4a337de4fa3bae6cdb6726886629fd9a8b406db669c4aa0e8` | Presente en las 45 entradas; excluida del dominio de 38, sin lectura/comparaci?n M17 |
| `src/hpv/parameters/waning.py` | `f4599e24c95964f28ae50c49972de468f217d7538809349aa52945df4fb6ae67` | Presente en las 45 entradas; excluida del dominio de 38, sin lectura/comparaci?n M17 |
| `src/hpv/visualization/antibodies.py` | `b6bbf2eff008deb2da5de810a49903c15eab2a965681a44c828b80e9cd879672` | Presente en las 45 entradas; excluida del dominio de 38, sin lectura/comparaci?n M17 |

La igualdad del literal de excepciones se verifica en el AST original y en el piloto, adem?s de exigir identidad de bytes con la transformaci?n permitida. No se a?ade progression ni el constructor central. En temporales se omiten deliberadamente las siete fuentes excluidas y las 38 aplicables siguen ejecut?ndose: eso comprueba el efecto del filtro, no solamente su cardinalidad. El nombre original `allowed` no acredita aprobaci?n formal de revisiones posteriores de esos archivos.

## 4. Extensi?n cerrada y preservaci?n de M03

El nuevo `tests/m17_pilot_support.py` es un adaptador independiente. Valida el respaldo original contra el hash esperado de la fuente hist?rica, genera una sola envoltura permitida, exige el archivo piloto exacto, verifica hashes/AST de las definiciones y el manifiesto hist?rico, y devuelve una vista original recuperada literalmente en memoria. Una edici?n ajena o una excepci?n distinta se rechazan.

En `tests/historical_assertion_support.py` se a?aden exclusivamente tres l?neas de reconocimiento para `tests/test_waning_recalculation.py`, antes de sus comprobaciones existentes. La rama M03 se conserva intacta. Los otros archivos siguen bajo las comprobaciones originales. El cat?logo completo y su diagn?stico se contrastaron con B1.1: **los 609 descriptores y todos sus resultados son id?nticos**. M13.a y las obligaciones G1?G3/W1 no cambian.

La extensi?n encontr? una dependencia adicional: una prueba de infraestructura de M03 exig?a que el archivo de soporte completo siguiera teniendo el hash B1.2. Mantener esa comprobaci?n sobre el soporte ampliado producir?a un fallo aunque M03 siguiera intacto. Se version? ?nicamente esa comprobaci?n, sin cambiar el m?todo hist?rico M03, sus doce prop?sitos de prueba, su adaptador o su registro: primero se verifica que el soporte nuevo sea exactamente el B1.2 m?s las tres l?neas M17 y despu?s se compara el hash de la versi?n B1.2 recuperada con **el mismo hash hist?rico** guardado en el registro M03. No se sustituye ese esperado por el hash nuevo ni se acepta cualquier revisi?n.

La prueba de M17 verifica tambi?n que ese cambio en `tests/test_m03_pilot.py` sea la transformaci?n exacta de su respaldo: una importaci?n del verificador y la misma aserci?n aplicada a la vista anterior verificada. Los otros once m?todos de ese m?dulo no se editan. La protecci?n de M03 sigue exigiendo el mismo archivo piloto `852bc447f286391e2b08434242666ed5cd0bb92fbca3d9a879facda2ff781423`, obtenido por su transformaci?n exacta original.

| Infraestructura | SHA-256 antes B1.3 | SHA-256 despu?s B1.3 |
|---|---|---|
| historical_assertion_support.py | `69e073967167f8908c4183481a6207aad7c9cfb7f03bdb1aa937751cabdcb127` | `a30007a38ec602515e608d0ed7be85ab047b1e7e54d16020c26dde719e169346` |
| test_m03_pilot.py, comprobaci?n de infraestructura | `e68e0ab5988e9884e43064eff15dcc9c62f9f88e254b5bfae19fb6eef1d073ce` | `77f8c9d289e04230d5a3bb11a9c8d6486b94169222b112713f5f037b231fce7b` |

No se modifica ning?n registro fechado anterior para que describa un estado nuevo. Los A=3, C=3 y E=28 se verifican sin cambios; las autorizaciones cient?ficas siguen `not_established`. Ninguna l?nea base actual completa una cadena hist?rica E. Las expectativas de W61 se mantienen en su etapa y no se fusionan con las de R1 por compartir nombre de archivo.

## 5. Matriz de las 38 comparaciones reales

Todas las filas corresponden al m?todo hist?rico M17 y a `M17.a`, etapa `before`, manifiesto `tests/fixtures/waning_month61/audit_before.json`, secci?n `before_python_sha256/<ruta>`. La identidad completa de cada instancia y el identificador real de subprueba ?m?todo m?s `(point='M17.a', path='<ruta>')`? est?n en `pilot_execution.json::mapping.rows`.

| Ruta | Hash hist?rico esperado | Hash observado en assertEqual | Resultado real / B1.1 |
|---|---|---|---|
| `src/hpv/__init__.py` | `ae4857c034a684afdb30622cb42f0410df6e2ecb333b13cc95ff4b085290586e` | `ae4857c034a684afdb30622cb42f0410df6e2ecb333b13cc95ff4b085290586e` | coincide / coincide con diagn?stico |
| `src/hpv/parameters/demography.py` | `e96b76e3c60fc6ab87471792f53c62fd319438d562ac3e857c2f590758db087e` | `e96b76e3c60fc6ab87471792f53c62fd319438d562ac3e857c2f590758db087e` | coincide / coincide con diagn?stico |
| `src/hpv/parameters/__init__.py` | `ecbd281febfb5733d012d4de6d908cf6ae39ed47b8fb4cb3173f33f6db7207d4` | `ecbd281febfb5733d012d4de6d908cf6ae39ed47b8fb4cb3173f33f6db7207d4` | coincide / coincide con diagn?stico |
| `src/hpv/parameters/transmission.py` | `4feb6945aae4b448d2f809cf183493411dab531410ea90dba040c01741a8809c` | `4feb6945aae4b448d2f809cf183493411dab531410ea90dba040c01741a8809c` | coincide / coincide con diagn?stico |
| `src/hpv/parameters/progression.py` | `0c2398cb73addf77ba9ac6536051f70f573e6448d690cae30e4f50ac97fce82e` | `1aa333ee93372dc69b453c9ba027f25c8fe765f9813ba1c7358c400db1070081` | no_coincide / coincide con diagn?stico |
| `src/hpv/parameters/projections.py` | `c6761241561fc204af10c675adff764d2574ec8c9881a0b625fd424cce574bab` | `c6761241561fc204af10c675adff764d2574ec8c9881a0b625fd424cce574bab` | coincide / coincide con diagn?stico |
| `src/hpv/parameters/initial_conditions.py` | `bb3e4b87d1ce5533dc2a45963ba6ba32d4358fd12e46eea9cebf518b16ad20da` | `bb3e4b87d1ce5533dc2a45963ba6ba32d4358fd12e46eea9cebf518b16ad20da` | coincide / coincide con diagn?stico |
| `src/hpv/data/schema.py` | `633cafb3660ae7e1869418d74da77a2d64ddb4ec2a9dfa6c342c1def13e672cd` | `633cafb3660ae7e1869418d74da77a2d64ddb4ec2a9dfa6c342c1def13e672cd` | coincide / coincide con diagn?stico |
| `src/hpv/data/model_parameters.py` | `e5f25badac8f13f79f6d7b40abb7fe350b86cb5a7712179180d8618e39e6c871` | `e5f25badac8f13f79f6d7b40abb7fe350b86cb5a7712179180d8618e39e6c871` | coincide / coincide con diagn?stico |
| `src/hpv/data/calculated.py` | `410ad2d2278cb62daec1172add364d95d603b246c690008163f0129349e6f3a4` | `410ad2d2278cb62daec1172add364d95d603b246c690008163f0129349e6f3a4` | coincide / coincide con diagn?stico |
| `src/hpv/data/__init__.py` | `4966dbc10726bae9d3c1fe0ed8de468b34f85ac14db1237f1a7b3e4604e23ccb` | `47246914f0a7689da20c4e1c9610ff783dc40ab2ef3ff98c27284eda02dcf12d` | no_coincide / coincide con diagn?stico |
| `src/hpv/models/__init__.py` | `7439474654ff38263491354bbed092c9824c2b90801ac54c5481ecd82aee5b96` | `7439474654ff38263491354bbed092c9824c2b90801ac54c5481ecd82aee5b96` | coincide / coincide con diagn?stico |
| `src/hpv/utils/vaccination.py` | `5a7b0f382799f62364ae43c115188e2acfafb80c79d38cf10eb418cf7258e27e` | `f192730ac2bdce8cabc8fd701253f9d7feb9a1b075437108bf58cec152a7a337` | no_coincide / coincide con diagn?stico |
| `src/hpv/utils/numerics.py` | `2535668afc4615052df172f33004e8a209075274a42f1faecce6bd5da1f43a13` | `d09bf93e3b4417c6c0f8a1e14cbf5f75a55acf739edb5cb8d2940a3d1a2347b3` | no_coincide / coincide con diagn?stico |
| `src/hpv/utils/colors.py` | `62a466e73920894f743e9501c586263f987cbb00a1ab0bdc8c5cc3345f9f0623` | `803e93ffa063bd47a58b41d97ce8583ded2703448c182488136b3ebff7c2bd81` | no_coincide / coincide con diagn?stico |
| `src/hpv/utils/plotting.py` | `7c4331d0d95baf468bbb8563678cc2a91d6dfca1bb2fa6fb927a7a839a1d4757` | `6b5be47c8b31a85394ddf76ff1da03fba192ca75647b02288fd978e740430a48` | no_coincide / coincide con diagn?stico |
| `src/hpv/utils/__init__.py` | `b89983f82199b06170a9f1cab8607d89f1d3c2ced2d03562f9035409a881fff1` | `9920ef5ab85fc76cafd1a9b90c2106cd66810b893f7bad2f59cbeb4ad7b59081` | no_coincide / coincide con diagn?stico |
| `src/hpv/utils/metrics.py` | `4a665ab9d86511a369462a7f4f2df7c60014dd48395b8bf533dbce3b226fdec7` | `329597abdc1117ba336f325d9af2f1e006bc2e4e75e35d4659397d974843274b` | no_coincide / coincide con diagn?stico |
| `src/hpv/visualization/__init__.py` | `e1f25bd2b969c0f50da9bcfb99da20074ed4215fb878ae1548fd2dd2ffec39a8` | `e1f25bd2b969c0f50da9bcfb99da20074ed4215fb878ae1548fd2dd2ffec39a8` | coincide / coincide con diagn?stico |
| `src/hpv/models/tr0/__init__.py` | `27a5fd460bb8e56e83c4be521e5e4ceb010ddcecfde60066f41948a5e633e7a5` | `e82c69de50c5a1de637edbebf20faa21aedc781a1010aaa77085e4ff46f206bf` | no_coincide / coincide con diagn?stico |
| `src/hpv/models/tr0/initial_conditions.py` | `40cf992e68ce723edc97f1e15f21da92fee1a5fe5d7669a0d11b4be8d8fd9990` | `c3e15f38b173b9c8fe59082eb72c54e849520af737d0b068eefe71ccaf98f2ab` | no_coincide / coincide con diagn?stico |
| `src/hpv/models/tr0/vaccination.py` | `440e1106bda854ba51cf598a3e67cdd8f268451d4b7c7421152efc9b981a057f` | `654e2aab5ba19a09ce5b8f936ecad9568c5e4ab6802778f41fcb97dcc314977e` | no_coincide / coincide con diagn?stico |
| `src/hpv/models/tr0/parameters.py` | `61178b40dcbd26d1bf32dc74b1ed96acde80edcde2168a72f1cbd3d7b81f11e6` | `91719aaa6f3636c4555cc2302d9e5ff888a3ec41888162313234578aa925b014` | no_coincide / coincide con diagn?stico |
| `src/hpv/models/tr0/equations.py` | `a9572af21d6daf3d331148dc6b9764f9b7f7579f6fd88eb6d3543748fbb183fc` | `420b014285efc8c144e454e45d7c81a5e4f84e15e7d1fa98b811b0af087e0a58` | no_coincide / coincide con diagn?stico |
| `src/hpv/models/tr0/simulation.py` | `5f23e5b5e5f8cb957e5c15632abb3dfebbe6b4088eee89e4316ad0ad725c5e6e` | `c5bf5b0853f90163310011b1aa8eec5ed139ab5ab017241275bafee8ac32a7a8` | no_coincide / coincide con diagn?stico |
| `src/hpv/models/tr0/diagnostics.py` | `75a7cb6c1763bba936319ba0732441c6f70d6b74633e2b76b54b2606bb605b5d` | `f704626b58ba1db6088ce6623fb4ad0bbade19eca7c15c3b1a9b6dddfc020ab5` | no_coincide / coincide con diagn?stico |
| `src/hpv/models/tr0/plotting.py` | `0275a485ae8fcac61bb3ceafb238845211d56081158d6006f99853028d440eb1` | `fb6f95968433b65e30d87911e86d20cede9d832836067642eafa6c2fe0f584c0` | no_coincide / coincide con diagn?stico |
| `src/hpv/models/tr0/main.py` | `a03aa0644cceffc7bda4cf4ab83b571c3efcd0e2645543b5d70be31bc9ba2966` | `8c6653b44f607e0be728fce75ac1070eaba59869c5c715a9442b9976c29977cc` | no_coincide / coincide con diagn?stico |
| `src/hpv/models/tr4/__init__.py` | `5e62e7b8271adc19f105485488d15ebdca1e82107cd8cc0f51ddac2ab16cf8d8` | `d3056d68fb24eb91c876605d83c2f2111fee85e578128165eb74db4caadb0475` | no_coincide / coincide con diagn?stico |
| `src/hpv/models/tr4/parameters.py` | `2513cd0714e27d06d57c72101bb3ab2094609bdf139337a3411d4035bd81f24a` | `3051508be145b5e5488a1f05ca782dfdff09f825b9bf7f63b3a846c33e6dd3b9` | no_coincide / coincide con diagn?stico |
| `src/hpv/models/tr4/initial_conditions.py` | `8ed2721a0dc54447b5035e88aee6b99c6300f08ae307b6c344856e046c861a5f` | `13989d3d702650976d7c843a49564f97ad582c794b519d43254eb50a9cc48658` | no_coincide / coincide con diagn?stico |
| `src/hpv/models/tr4/equations.py` | `62f286f7aaee83d902e88ca0331b5f2aba5562e3260e764396bfe7524a534586` | `e6eeb48ab0482372a7bff2b1c6173980c9dba51ae7f9e08e23b343d4577ca0bc` | no_coincide / coincide con diagn?stico |
| `src/hpv/models/tr6/initial_conditions.py` | `97777c9d10e58c8ad9fdacf42617c4c6df81e2e295af3490c386f7a7592064c7` | `c482813ef83d96bcfdf6cb7ee9d5bba0815050294b6c5c29d61add922ac88a5f` | no_coincide / coincide con diagn?stico |
| `src/hpv/models/tr6/equations.py` | `9719cfd09282313b40c539a7e6c53446c0bab2f97b99183744f9a66cdbb54710` | `1363fdb8734551dea33bd1482ce4787c4146078a08ff11c61c87b70233b14b87` | no_coincide / coincide con diagn?stico |
| `src/hpv/models/tr6/__init__.py` | `84fe49c863f77bd42058f83a9f70b859f18214cd562620c280b284bf8fadcd41` | `ed8750341c451727d8740b670c00ca7c01a1917486d4ae3081dee57f52a0e161` | no_coincide / coincide con diagn?stico |
| `src/hpv/models/tr8/initial_conditions.py` | `3ae71e5e71ba734cc789e46cc1f761270c47580651067b8cd8e86b639a845e3a` | `8bbc5f15e610c6cd15c061ade51fdcabbd46868e8bd33c3f2503006a75536180` | no_coincide / coincide con diagn?stico |
| `src/hpv/models/tr8/equations.py` | `43d28b4b73ae1d415235fc7e67b6d7e65c0d02997dce2d41935bf7cd8c97b008` | `2346b295593c9bc66088c51663e8d3d51ac3f8f64393f9e7ff2d1c16c22c90e8` | no_coincide / coincide con diagn?stico |
| `src/hpv/models/tr8/__init__.py` | `dd4a0a785fe83875a94997e3116d1ce2f282ca9243967958f7c1351b5e62f22a` | `f298dd403b4ee93518657565aa9a60f6c60cafc4333bd254689b40bb18218481` | no_coincide / coincide con diagn?stico |

El observador registra los 38 pares de argumentos de las llamadas reales a `assertEqual` y delega inmediatamente en su implementaci?n original. Los callbacks reales de `unittest.addSubTest` conservan las once coincidencias y las 27 excepciones AssertionError. El proceso aislado separado ejecuta M17 sin ese observador y reporta los mismos 27 identificadores fallidos. La evaluaci?n independiente no sustituye ninguna de esas ejecuciones.

## 6. Pruebas y comandos

Las 14 pruebas nuevas cubren fuentes/AST exactos, las dos extensiones de infraestructura, las 38 instancias, las siete excepciones, una llamada por ruta, once coincidencias, 27 diferencias, relaciones M17.a, identidad de los 609 descriptores y del diagn?stico, categor?as A/C/E y protecci?n original M03.

Los negativos sobre temporales comprueban dos diferencias simult?neas mientras contin?an las otras 36; una ausencia con FileNotFoundError visible y otras 37 subpruebas que contin?an; un hash esperado alterado; duplicaci?n y p?rdida de ruta; cambio de excepciones; edici?n fuera de M17 y edici?n adicional del soporte. El error de archivo ausente se conserva como error de esa subprueba sint?tica, no se transforma en aprobado ni omisi?n. La prueba que comprueba ese comportamiento s? pasa; la suite real no presenta ese error.

Entorno: `3.13.16 (tags/v3.13.16:cbc944f, Sep 30 2026, 19:17:50) [MSC v.1944 64 bit (AMD64)]`, `Windows-11-10.0.26200-SP0`. Sin dependencias nuevas ni cambios al lanzador UTF-8.

```powershell
.venv/Scripts/python.exe -B run_tests.py test_m17_pilot -v
.venv/Scripts/python.exe -B run_tests.py test_waning_recalculation.WaningRecalculationTests.test_other_production_modules_are_unchanged -v
.venv/Scripts/python.exe -B run_tests.py test_m03_pilot -v
.venv/Scripts/python.exe -B run_tests.py test_initial_conditions_reorganization.InitialConditionsReorganizationTests.test_all_model_files_unchanged -v
.venv/Scripts/python.exe -B run_tests.py test_assertion_mapping -v
.venv/Scripts/python.exe -B run_tests.py test_documentary_evidence -v
.venv/Scripts/python.exe -B run_tests.py test_integrity_catalog test_historical_snapshot_integrity test_source_revision_traceability -v
.venv/Scripts/python.exe -B run_tests.py test_tr6_tr8_current_baseline -k test_regression_ -v
.venv/Scripts/python.exe -B run_tests.py
```

El filtro de regresiones selecciona las 49 solicitadas. La suite completa se ejecuta sin filtros, failfast ni omisiones nuevas.

| Grupo | M?todos ejecutados | Aprobados | M?todos fallidos | Registros de fallo | Errores / omisiones | Unittest / proceso (s) |
|---|---:|---:|---:|---:|---|---|
| m17_tests | 14 | 14 | 0 | 0 | 0 / 0 | 12.340 / 13.194 |
| m17_isolated | 1 | 0 | 1 | 27 | 0 / 0 | 0.278 / 3.599 |
| m03_tests | 12 | 12 | 0 | 0 | 0 / 0 | 2.458 / 3.309 |
| m03_isolated | 1 | 0 | 1 | 21 | 0 / 0 | 0.100 / 1.972 |
| mapping_19 | 19 | 19 | 0 | 0 | 0 / 0 | 5.221 / 6.004 |
| documentary_9 | 9 | 9 | 0 | 0 | 0 / 0 | 6.104 / 6.747 |
| integrity_traceability_23 | 23 | 23 | 0 | 0 | 0 / 0 | 17.590 / 18.257 |
| regressions_49 | 49 | 49 | 0 | 0 | 0 / 0 | 35.519 / 37.135 |
| full_suite | 494 | 476 | 18 | 72 | 0 / 0 | 256.606 / 261.923 |

## 7. Comparaci?n hist?rica y regresiones

| Medida | B1.2 | B1.3 |
|---|---:|---:|
| M?todos descubiertos | 480 | 494 |
| Aprobados | 462 | 476 |
| M?todos hist?ricos fallidos | 18 | 18 |
| Registros brutos | 46 | 72 |
| Fallos de subprueba M03 | 21 | 21, mismos IDs y mensajes |
| Fallos visibles M17 | 1 | 27 subpruebas |
| Identificadores hist?ricos originales representados | 26 | 26 |
| Errores / omisiones | 0 / 0 | 0 / 0 |

Los 72 registros se explican por 27 subpruebas M17 m?s los 45 registros no M17 que ya exist?an. No se forz? la cantidad: procede de la ejecuci?n ?ntegra y se contrasta despu?s con los IDs/operandos esperados. Los 21 IDs M03 permanecen iguales y los otros 24 registros originales no parametrizados por estos pilotos conservan su identificaci?n. Los dos identificadores hist?ricos de m?todo de M03/M17 se vinculan respectivamente con sus 21/27 resultados fallidos mediante `results.json::original_26_links`. Ninguno se considera resuelto porque cambie su granularidad de presentaci?n.

No hay regresiones nuevas ajenas a M17. Se conserva el mensaje de su primera diferencia antes visible entre los 27 resultados actuales. Las 49 regresiones num?ricas actuales aprobaron. Los grupos focalizados devuelven 0; ambos m?todos aislados y la suite completa devuelven 1 por sus fallos hist?ricos.

Resultados estructurados: [results.json](results.json) y [pilot_execution.json](pilot_execution.json). Salida ?ntegra: [m17_tests.log](m17_tests.log), [m17_isolated.log](m17_isolated.log), [m03_tests.log](m03_tests.log), [m03_isolated.log](m03_isolated.log), [mapping_19.log](mapping_19.log), [documentary_9.log](documentary_9.log), [integrity_traceability_23.log](integrity_traceability_23.log), [regressions_49.log](regressions_49.log) y [full_suite.log](full_suite.log). El ejecutor local `validate.py` abre los registros en modo exclusivo y no sobrescribe entregas anteriores.

## 8. Archivos e integridad

Archivos anteriores modificados (tres):

1. `tests/test_waning_recalculation.py`: ?nicamente la definici?n hist?rica M17, con su envoltura subTest.
2. `tests/historical_assertion_support.py`: tres l?neas de reconocimiento cerrado para M17.
3. `tests/test_m03_pilot.py`: ?nicamente la comprobaci?n de infraestructura que valida el soporte B1.2 a trav?s de su extensi?n verificada. El m?todo hist?rico M03 no reside en este archivo y no cambia.

Adiciones (20 archivos):

- `tests/m17_pilot_support.py` y `tests/test_m17_pilot.py`.
- En `tests/fixtures/assertion_revisions/m17_b1_3/`: `revision.v1.json`, `original_test_file.py.txt`, `original_method.py.txt`, `previous_assertion_support.py.txt` y `previous_m03_test.py.txt`.
- En este directorio: `validate.py`, `pilot_execution.json`, los nueve logs enumerados, `results.json` y este informe.

Se compararon los hashes de **1 093 archivos anteriores**, inventariados antes de las modificaciones: solo cambiaron las tres rutas documentadas; los otros **1 090** permanecen intactos. Los respaldos y transformaciones verifican sus cambios exactos. El inventario protegido original de 1 226 archivos sigue intacto: 1 224 archivos coinciden en bytes; dos diferencias est?n reconocidas expl?citamente, el piloto M03 ya vigente y el nuevo M17. No se afirma que esos dos archivos actuales conserven los hashes originales. No hay cambios inesperados. Los 64 archivos de la l?nea base tambi?n aprobaron su inventario.

La comprobaci?n final verifica por AST los otros 16 m?todos hist?ricos y por hash el archivo hist?rico M03 contra B1.2; ambos permanecen intactos. Cada nueva definici?n ejecutable lleva un comentario inmediato en espa?ol. Las copias hist?ricas no se editan para a?adir comentarios.

Producci?n, ecuaciones, par?metros, CI, referencias MATLAB, manifiestos/snapshots/hashes hist?ricos, el registro M03, su adaptador, `tests/source_lineage.py` y `run_tests.py` no se modifican. No se optimizan simulaciones ni se reescriben informes anteriores. La verificaci?n es delimitada por los inventarios, no un barrido universal del disco.

## 9. Reversi?n a B1.2

No se ejecut? una reversi?n. Para revertir por decisi?n expresa:

1. Verificar los SHA-256 de los tres respaldos B1.3. Restaurar `original_test_file.py.txt` sobre `tests/test_waning_recalculation.py`, `previous_assertion_support.py.txt` sobre `tests/historical_assertion_support.py` y `previous_m03_test.py.txt` sobre `tests/test_m03_pilot.py`. Comprobar los hashes previos. No restaurar ni modificar el archivo hist?rico M03: ya permanece en su estado B1.2.
2. Revertir las dos adiciones ejecutables espec?ficas M17 (`m17_pilot_support.py` y `test_m17_pilot.py`) en el cambio que se revierte, preservando copias verificadas como evidencia y manteniendo el registro y los logs B1.3. No retirar pruebas hist?ricas. Restaurar solo los tres archivos dejando tests activos que exigen M17-B1.3 no constituye una reversi?n completa.
3. Registrar la decisi?n inversa y repetir M03, B1.1, B0, 2A/2B, regresiones y suite completa. El estado B1.2 deber?a volver a 480 m?todos, 462 aprobados, 18 m?todos fallidos y 46 registros; no ajustar expectativas para imponer esos n?meros.

Las evidencias y decisiones anteriores se conservan; no hacen falta operaciones Git ni borrados recursivos para restaurar bytes.

## 10. L?mites y posible extensi?n

El patr?n funciona para un segundo dominio mayor con filtro de excepciones: conserva comparaciones y hace visibles sus resultados sin alterar su significado. No demuestra correcci?n cient?fica de los archivos que difieren ni justificaci?n de sus revisiones. Los tres A, tres C y 28 E mantienen sus evidencias y decisiones pendientes; los 26 IDs originales permanecen vinculados.

Un candidato posterior que podr?a evaluarse por separado es M18, con un filtro expl?cito y ocho expectativas de ecuaciones/CI en otro archivo. Requerir?a otra captura de fuente/AST, mapa exacto del filtro, pruebas de instancias omitidas y autorizaci?n propia; no se implementa ahora. Los m?todos con guardas MATLAB o helpers G/W requieren modelar adem?s bloqueos, retornos y efectos de guardas.

Una edici?n adicional en el mismo archivo que M03 o M17 invalidar? deliberadamente su transformaci?n exacta y necesitar? una revisi?n compuesta expl?cita. La cadena de soporte ya tiene m?s de una etapa: futuras extensiones deben conservar ambos endpoints y sus pruebas, sin acumular listas abiertas de hashes alternativos ni modificar todos los comparadores para que pasen.
