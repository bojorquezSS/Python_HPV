# Validación de progression.py

Referencias: las bases MATLAB existentes de la carpeta 9. No se ejecutó MATLAB.
Fuente y ambas bases actuales coinciden con los SHA-256 del manifest compartido.
transmission.py y demography.py conservaron sus hashes previos a esta entrega:
- src/hpv/parameters/demography.py: 595ac46528c3fbdd6c230d77cc0d1187eb3e62fd305919b5b51f4ab28d7a727a
- src/hpv/parameters/transmission.py: b0fc2ca762b413daef3e7a8862478be6f8e41cb419e0e9704040b5557a4ea6e9

Comando: .\.venv\Scripts\python.exe -B -m unittest discover -s tests -v
Resultado: 31 pruebas aprobadas (10 demografía, 8 transmisión, 13 progresión).
Entorno: Python 3.13.16, NumPy 2.5.4, SciPy 1.18.1.

## Comparación directa con MATLAB

| Campo | Número de valores | Error absoluto máximo |
|---|---:|---:|
| pf.PL | 8 | 0 |
| pf.PH | 8 | 0 |
| pf.PrC | 8 | 0 |
| pf.rL | 1 | 0 |
| pf.rH | 1 | 0 |
| pf.CI_If | 1 | 0 |
| pf.CI_L | 1 | 0 |
| pf.CI_H | 1 | 0 |
| pf.CI_C | 1 | 0 |
| pf.CI_Vf | 1 | 0 |
| pf.CI_Sf | 1 | 0 |
| pm.CI_Im | 1 | 0 |
| pm.CI_Vm | 1 | 0 |
| pm.CI_Sm | 1 | 0 |

Total: 35 valores; error máximo 0.
A2_2022_pf.PrC: 0.79341974077766697; error 0 (comparación adicional).
Tolerancias: rtol=1e-13, atol=1e-15. Se recorren todos los ocho años históricos.

## Valores históricos completos

| Año | PL | PH | PrC |
|---|---:|---:|---:|
| 2016 | 0.39525604890369342 | 0.39979625856640116 | 0.3182765809589993 |
| 2017 | 1.5796511627906977 | 0.11471928880835763 | 0.62783810463968415 |
| 2018 | 1.779427822668705 | 0.11858738340697103 | 0.78732212160413972 |
| 2019 | 1.5191801009243959 | 0.13548311237837679 | 0.69494467346495981 |
| 2020 | 2.3824409213281483 | 0.1400590118651516 | 1.00672344240251 |
| 2021 | 2.5165716494347281 | 0.14379511595761019 | 0.78771695594125501 |
| 2022 | 2.276526420172829 | 0.15603609209707531 | 0.79341974077766697 |
| 2023 | 2.1198113207547169 | 0.1579884290164664 | 0.77615023474178402 |

## Reconstrucción e intermediarios

casos_CC_2016 antes de round = 1374.369408; después = 1374.
Incidencia CC recalculada de 2016 = 6.0783657955227133 casos/100 000/año.
La pequeña diferencia respecto de 6.08 procede del redondeo original.

Se compararon exactamente los 39 conteos de entrada de cinco series contra
el script. La serie combinada contiene un dato reconstruido y siete observados.
Los ocho valores de incidencia CC se verificaron con fracciones exactas.
Los .mat no almacenan estos intermediarios por separado; no se presenta esta
comprobación como una comparación directa con una variable MATLAB exportada.
La reconstrucción se contrasta también con el PrC 2016 almacenado por MATLAB.

## Condiciones iniciales y presentación

| Compartimento | Fracción de población | Por 100 000, round MATLAB |
|---|---:|---:|
| Sf | 0.94090560425779313 | 94090.56 |
| Vf | 0.027775595742206824 | 2777.56 |
| If | 0.024 | 2400.00 |
| L | 0.0062832000000000001 | 628.32 |
| H | 0.00071759999999999999 | 71.76 |
| C | 0.00031800000000000003 | 31.80 |
| Sm | 0.94999999999999996 | 95000.00 |
| Vm | 0 | 0.00 |
| Im | 0.050000000000000003 | 5000.00 |

Las nueve CI se compararon con los campos guardados por MATLAB. CI_100mil
se verificó con redondeo Decimal independiente a partir de esos campos:
la tabla de presentación no está exportada como variable en la base.
Se conservaron las verificaciones de suma por sexo con tolerancia <1e-6.

También se probó el redondeo MATLAB en empates positivos/negativos, la forma
y alineación temporal, la independencia de arrays, el recálculo con lecturas
de archivos bloqueadas y la propagación de entradas de demography/transmission.

## Discrepancias

No se detectaron discrepancias numéricas en los campos comparados con .mat.
Se conservan los cocientes mayores que uno, la reconstrucción de 2016, la
interpretación anual de razones de conteos y las dudas de genotipo/denominadores.
Las diferencias de beta de Tr0 se documentan en tr0_beta_adjustment.md.
No se implementó esa transformación ni se sustituyeron las betas originales.

Esta validación acredita equivalencia numérica con las referencias guardadas,
no una nueva ejecución MATLAB ni la validez científica de sus hipótesis.
waning.py y projections.py continúan pendientes de revisión/autorización.
