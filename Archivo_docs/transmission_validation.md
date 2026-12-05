> Actualización: la API Python utiliza incidence_f e incidence_m. Los nombres beta_f y beta_m de las fórmulas y bases MATLAB se conservan como correspondencia histórica. No cambian valores ni operaciones. En los ejemplos anteriores de la API, sustituir esas claves por incidence_f e incidence_m.

# Validación de transmission.py

Comando: .\.venv\Scripts\python.exe -B -m unittest discover -s tests -v
Resultado: 18 pruebas aprobadas (10 demografía, 8 transmisión).
Entorno: Python 3.13.16, NumPy 2.5.4, SciPy 1.18.1.

Se usaron los .mat existentes; no se ejecutó MATLAB ni se regeneraron bases.
Fuente y bases coinciden por SHA-256 con los originales actuales.
El manifest compartido está en tests/fixtures/demography/manifest.json.

## Comparación directa con resultados MATLAB

| Campo | Valores | Error absoluto máximo |
|---|---:|---:|
| pf.gammaf | 1 | 0 |
| pf.CI_If | 1 | 0 |
| pf.beta_f | 8 | 0 |
| pm.gammam | 1 | 0 |
| pm.gammamR | 1 | 0 |
| pm.gammamL | 1 | 0 |
| pm.CI_Im | 1 | 0 |
| pm.beta_m | 8 | 0 |
| pV.eV | 1 | 0 |

Total principal: 23 valores, error máximo 0.
A2: 6 valores adicionales, error máximo 0.
Las 16 betas se calcularon en Python; las siete constantes provienen de las
asignaciones del script. Ningún resultado se importa desde .mat en el módulo.

## Todos los años históricos

| Año | Casos femeninos observados | Casos masculinos estimados | beta_f [año^-1] | beta_m [año^-1] |
|---|---:|---:|---:|---:|
| 2016 | 27319 | 36880.65 | 0.0012085507654140102 | 0.0017712926832349095 |
| 2017 | 22360 | 30186 | 0.00097614955798673261 | 0.0014293502919641874 |
| 2018 | 18316 | 24726.6 | 0.00078937598871325074 | 0.0011533271229501026 |
| 2019 | 22393 | 30230.55 | 0.00095347889076592761 | 0.0013884545422604025 |
| 2020 | 6686 | 9026.1 | 0.00028165479056000645 | 0.00040975883467440167 |
| 2021 | 10349 | 13971.15 | 0.00043197599066674739 | 0.00062820263672309722 |
| 2022 | 14118 | 19059.3 | 0.00058414591251572964 | 0.00084655163890377219 |
| 2023 | 15900 | 21465 | 0.00065215120277394771 | 0.0009425594231791015 |

## Intermediarios y discrepancias

Los .mat no contienen factor_HPV_m, casos_HPV_m ni tasa.HPV_f/m como
variables separadas. Se comprobaron sus 25 valores con fracciones exactas:
un factor, ocho casos estimados y dos incidencias de ocho valores.
Las tres series observadas (24 conteos) se compararon exactamente con la fuente.
No se detectaron discrepancias numéricas en los campos comparados con .mat.

Se conserva el supuesto beta = incidencia/100000 y la estimación masculina
mediante mean([1.2, 1.5]). La validez epidemiológica no forma parte de esta prueba.
Las dudas de denominadores SICAM, genotipo y subregistro están documentadas
sin modificar cálculos en transmission_migration.md.

Los valores futuros 2024–2040 no se han migrado ni validado en esta entrega.
projections.py, progression.py y waning.py siguen sin implementarse.
