# Resultado de validación: demography.py

Validación ejecutada el 21 de octubre de 2026.

Comando: .\.venv\Scripts\python.exe -B -m unittest discover -s tests -v

Resultado: 8 pruebas aprobadas. No se ejecutó MATLAB ni se regeneraron sus bases.
Las referencias son las salidas MATLAB existentes, copiadas byte a byte.
Los SHA-256 de los tres originales se verificaron nuevamente al terminar.

Entorno: Python 3.13.16, NumPy 2.5.4, SciPy 1.18.1.

Tolerancias: rtol=1e-13, atol=1e-15 para parámetros; conteos exactamente iguales.
Los vectores MATLAB se comparan después de representarlos como arrays 1-D.

| Campo MATLAB | Valores comparados | Error absoluto máximo |
|---|---:|---:|
| pf.N0F_100mil | 1 | 0 |
| pf.N0F | 1 | 0 |
| pf.Af | 25 | 0 |
| pf.Af_100mil | 25 | 0 |
| pf.Of | 25 | 0 |
| pf.mf | 25 | 0 |
| pf.mfAs | 25 | 0 |
| pf.mC | 1 | 0 |
| pf.mCAs | 1 | 0 |
| pf.muC | 1 | 0 |
| pf.df | 25 | 0 |
| pf.d | 25 | 0 |
| pf.CI_Vf | 1 | 0 |
| pm.N0M_100mil | 1 | 0 |
| pm.N0M | 1 | 0 |
| pm.Am | 25 | 0 |
| pm.Am_100mil | 25 | 0 |
| pm.Om | 25 | 0 |
| pm.mm | 25 | 0 |
| pm.dm | 25 | 0 |
| pm.CI_Vm | 1 | 0 |

Total: 21 campos, 309 valores; error absoluto máximo = 0.
Extracción A2: 15 valores demográficos; error máximo = 0.

Además se verificaron los 12 vectores de conteos frente al snapshot del script,
los dos conteos GLOBOCAN, los ejes temporales y los nueve resultados de presentación.
Presentación se contrastó mediante redondeo Decimal independiente de tasas MATLAB;
no se dispone aquí de un Disp exportado por separado.

## Valores para revisión

| Parámetro | 2016 | 2022 | 2040 |
|---|---:|---:|---:|
| pf.Af | 0.0334645731834 | 0.0315411243005 | 0.0270384695701 |
| pm.Am | 0.0361586214946 | 0.0339168191754 | 0.0284169810837 |
| pf.df | 0.023437268547 | 0.0251303445491 | 0.0295372941355 |
| pm.dm | 0.0247634164976 | 0.0255168508447 | 0.0310136479907 |
| pf.d | 0.129079768399 | 0.129241549285 | 0.130780909049 |

Constantes [año⁻¹]:
- mC = 3.9217797426356617e-05
- mCAs = 8.561181029328759e-05
- muC = 0.1228421625364792

CI_Vf = 0.027775595742206824; CI_Vm = 0.

## Límite de esta validación

Se demuestra equivalencia numérica con los archivos MATLAB de referencia y
fidelidad de transcripción a la fuente inspeccionada. No se valida el origen
epidemiológico de los datos ni se certifica una nueva ejecución MATLAB.
Las hipótesis y discrepancias se conservan en demography_migration.md.
Los siguientes módulos quedan pendientes de revisión de esta entrega.
