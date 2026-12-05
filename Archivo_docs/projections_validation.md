> Actualización: la API Python utiliza incidence_f e incidence_m. Los nombres beta_f y beta_m de las fórmulas y bases MATLAB se conservan como correspondencia histórica. No cambian valores ni operaciones. En los ejemplos anteriores de la API, sustituir esas claves por incidence_f e incidence_m.

# Validación de projections.py

Resultado: 57 pruebas aprobadas, incluidas diez nuevas de proyecciones.
Comando: .\.venv\Scripts\python.exe -B -m unittest discover -s tests -v
Entorno: Python 3.13.16, NumPy 2.5.4, SciPy 1.18.1.

Fuente actual y ambas bases MATLAB mantienen los hashes del manifest original.
Todos los módulos anteriores mantienen los hashes registrados antes de implementar
projections.py. No se ejecutó MATLAB ni se modificaron sus archivos.

## Parámetros logísticos originales

| Serie | y0 (2023) | Factor | K | r [año^-1] | t0 |
|---|---:|---:|---:|---:|---:|
| beta_f | 0.00065215120277394771 | 1.5 | 0.0018128261481210155 | 0.35 | 2028 |
| beta_m | 0.0009425594231791015 | 1.5 | 0.0026569390248523642 | 0.35 | 2028 |
| PL | 2.1198113207547169 | 1.2 | 3.0198859793216735 | 0.2 | 2028 |
| PH | 0.1579884290164664 | 1.2 | 0.47975551027968139 | 0.2 | 2028 |
| PrC | 0.77615023474178402 | 1.2 | 1.2080681308830119 | 0.15 | 2028 |

y0 y K tienen unidades año^-1 según la interpretación de los parámetros en MATLAB.
La logística usa año calendario y no se reancla para asegurar continuidad.

## Equivalencia de las cinco series completas

| Serie | Valores completos / futuros | Error máximo MATLAB | Error máximo Decimal futuro |
|---|---:|---:|---:|
| beta_f | 25 / 17 | 0 | 2.1684043449710089e-19 |
| beta_m | 25 / 17 | 0 | 4.3368086899420177e-19 |
| PL | 25 / 17 | 0 | 4.4408920985006262e-16 |
| PH | 25 / 17 | 0 | 1.1102230246251565e-16 |
| PrC | 25 / 17 | 0 | 2.2204460492503131e-16 |

125 valores comparados con MATLAB, error absoluto máximo 0.
85 valores futuros comparados con Decimal, error máximo 4.4408920985006262e-16.
Los 40 valores históricos coinciden exactamente y se preservan sin redondeo.
Tolerancias: rtol=1e-13, atol=1e-15.

## Transición original y valor final

| Serie | 2023 | 2024 | Salto absoluto | Salto relativo [%] | 2040 |
|---|---:|---:|---:|---:|---:|
| beta_f | 0.000652151202774 | 0.00088175140711 | 0.000229600204336 | 35.206591 | 0.00179567829969 |
| beta_m | 0.000942559423179 | 0.00128169132952 | 0.000339131906337 | 35.979897 | 0.00263161072628 |
| PL | 2.11981132075 | 2.3988574338 | 0.279046113046 | 13.163724 | 2.94502434292 |
| PH | 0.157988429016 | 0.257744435341 | 0.0997560063247 | 63.141337 | 0.452993274488 |
| PrC | 0.776150234742 | 0.929197617468 | 0.153047382726 | 19.718783 | 1.14680011737 |

Los cinco saltos son no nulos y coinciden con los de la base MATLAB.
No se impuso continuidad artificial. Se verificó también que 2028 alcanza
(y0+K)/2 y que cada completo contiene exactamente ocho históricos más 17 futuros.

## Series generadas completas

| Año | Origen original | beta_f | beta_m | PL | PH | PrC |
|---|---|---:|---:|---:|---:|---:|
| 2016 | Calculado | 0.0012085507654140102 | 0.0017712926832349095 | 0.39525604890369342 | 0.39979625856640116 | 0.3182765809589993 |
| 2017 | Calculado | 0.00097614955798673261 | 0.0014293502919641874 | 1.5796511627906977 | 0.11471928880835763 | 0.62783810463968415 |
| 2018 | Calculado | 0.00078937598871325074 | 0.0011533271229501026 | 1.779427822668705 | 0.11858738340697103 | 0.78732212160413972 |
| 2019 | Calculado | 0.00095347889076592761 | 0.0013884545422604025 | 1.5191801009243959 | 0.13548311237837679 | 0.69494467346495981 |
| 2020 | Calculado | 0.00028165479056000645 | 0.00040975883467440167 | 2.3824409213281483 | 0.1400590118651516 | 1.00672344240251 |
| 2021 | Calculado | 0.00043197599066674739 | 0.00062820263672309722 | 2.5165716494347281 | 0.14379511595761019 | 0.78771695594125501 |
| 2022 | Calculado | 0.00058414591251572964 | 0.00084655163890377219 | 2.276526420172829 | 0.15603609209707531 | 0.79341974077766697 |
| 2023 | Calculado | 0.00065215120277394771 | 0.0009425594231791015 | 2.1198113207547169 | 0.1579884290164664 | 0.77615023474178402 |
| 2024 | Estimado | 0.00088175140710998533 | 0.0012816913295165939 | 2.3988574338008246 | 0.25774443534114833 | 0.92919761746764995 |
| 2025 | Estimado | 0.00095302728249828926 | 0.0013869696482629117 | 2.4387470999438881 | 0.27200456512621862 | 0.94432211765437291 |
| 2026 | Estimado | 0.0010372773421781503 | 0.0015114115381597588 | 2.481022388057708 | 0.28711752929699397 | 0.95995612756764825 |
| 2027 | Estimado | 0.0011319538217715143 | 0.0016512538135735381 | 2.52499433192214 | 0.30283702978515897 | 0.97594256275863411 |
| 2028 | Estimado | 0.0012324886754474817 | 0.0017997492240157328 | 2.5698486500381952 | 0.31887196964807385 | 0.99210918281239802 |
| 2029 | Estimado | 0.0013330235291234491 | 0.0019482446344579276 | 2.6147029681542504 | 0.33490690951098878 | 1.0082758028661618 |
| 2030 | Estimado | 0.0014277000087168129 | 0.0020880869098717069 | 2.6586749120186823 | 0.35062640999915373 | 1.0242622380571478 |
| 2031 | Estimado | 0.0015119500683966739 | 0.0022125287997685535 | 2.7009502001325023 | 0.36573937416992908 | 1.039896247970423 |
| 2032 | Estimado | 0.0015832259437849779 | 0.0023178071185148718 | 2.7408398662755658 | 0.37999950395499948 | 1.0550207481571459 |
| 2033 | Estimado | 0.0016409914746367978 | 0.0024031299284619535 | 2.7778186213075631 | 0.39321901409467763 | 1.0694996695935557 |
| 2034 | Estimado | 0.0016862002011422586 | 0.0024699056599872104 | 2.8115410028628394 | 0.40527440548138949 | 1.0832220481782282 |
| 2035 | Estimado | 0.0017206238143884509 | 0.0025207511965448333 | 2.8418367103569961 | 0.41610479747433737 | 1.0961041707107702 |
| 2036 | Estimado | 0.0017462914133925304 | 0.0025586636270086135 | 2.8686899846755645 | 0.4257045563583427 | 1.1080898423630723 |
| 2037 | Estimado | 0.0017651325310414497 | 0.0025864929756988057 | 2.8922094305140078 | 0.43411250715257255 | 1.1191490330169342 |
| 2038 | Estimado | 0.0017788041762956841 | 0.0026066867343726989 | 2.9125944499824321 | 0.44139993398257793 | 1.1292752824381089 |
| 2039 | Estimado | 0.0017886419250855634 | 0.0026212176208361016 | 2.9301030918853859 | 0.44765908654106223 | 1.1384822923323701 |
| 2040 | Estimado | 0.0017956782996928699 | 0.0026316107262829426 | 2.9450243429228133 | 0.45299327448804072 | 1.1468001173658005 |

Calculado identifica parámetros históricos, no observaciones crudas; Estimado
identifica la proyección logística, como la tabla comentada del código original.

## Discrepancias y límites

No se detectaron discrepancias fuera de las tolerancias numéricas. El salto
2023–2024, los límites y los cocientes mayores que uno son parte de la fórmula
original y se conservan. No se introducen nuevos supuestos ni una calibración.

Esta validación acredita correspondencia con archivos guardados y una
evaluación matemática independiente de la logística; no representa una nueva
ejecución MATLAB ni validación de las hipótesis epidemiológicas.
La integración con modelos de transmisión sigue pendiente de revisión.
