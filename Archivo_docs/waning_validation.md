# Validación de waning.py

Comando: .\.venv\Scripts\python.exe -B -m unittest discover -s tests -v
Resultado: 47 pruebas aprobadas, incluidas 16 nuevas de waning; sin omisiones.
Entorno: Python 3.13.16, NumPy 2.5.4, SciPy 1.18.1.
No se ejecutó MATLAB ni se modificaron sus archivos. Se verificaron de nuevo
los SHA-256 de las referencias y de todos los módulos anteriores.

## Referencias y alcance de equivalencia

- BD_params.mat: 108 títulos/límites y 18 valores de tiempos/auxiliares,
  todos coinciden exactamente con la transcripción de BD_param.m.
- k_8Grupos.mat y BD_params.mat: ocho K almacenadas idénticas, transcritas como
  entradas explícitas para las curvas históricas; no se presentan como ajustes.
- BD_omegas.mat de carpetas 4 y 9: misma matriz 4x3 y mismos bytes.
- Error absoluto máximo de omegas mensual frente a BD_omegas.mat: 1.0408340855860843e-17.
- Error máximo de omegas anual frente a pf.omegas_anuales de carpeta 9: 1.1102230246251565e-16.
- Los .mat no guardan las salidas del ajuste actual de los ocho grupos, sus
  tiempos t* ni sus omega completos como estructuras. Para esos resultados,
  la referencia independiente es OLS Decimal de 80 dígitos, a partir de los
  datos del script, sin usar np.polyfit ni las funciones migradas.

| Comparación con referencia Decimal independiente | Error absoluto máximo |
|---|---:|
| K mensual, ocho grupos | 1.1102230246251565e-16 |
| A0, ocho grupos | 4.0017766878008842e-11 |
| t* mensual, 16 valores | 1.5631940186722204e-13 |
| omega mensual, 16 valores | 3.8163916471489756e-17 |

Se verifican además pendiente/intercepto, lnA, Ac, tiempos anuales, todas las
variantes ±10 %, cuatro matrices completas y sus conversiones anuales.
Cada celda de las matrices se contrasta con la expresión literal del script,
incluidas las dos referencias cruzadas de genotipo.

Las 1 152 muestras de las ocho curvas históricas se contrastan con los datos
MATLAB y math.exp independiente; los cuatro cruces activos con math.log.
También se contrastan umbrales medidos y variante lineal, y se prueba que
el cálculo funciona con lecturas de archivos bloqueadas y recalcula cambios.

## Ajuste actual y K almacenadas: discrepancia real preservada

| Grupo | K ajuste actual [mes^-1] | K almacenada [mes^-1] | A0 ajuste [EU/mL] |
|---|---:|---:|---:|
| A16 | 0.040258784239071491 | 0.045197740112994378 | 5037.9205228606834 |
| A18 | 0.041132334439104128 | 0.030508474576271247 | 2455.2319594941146 |
| B16 | 0.075504519154819261 | 0.073292402148887159 | 6342.1189386694523 |
| B18 | 0.068425336554601132 | 0.068303914044512679 | 3376.0474186454489 |
| C16 | 0.045359424207584265 | 0.053107344632768401 | 13302.451328811158 |
| C18 | 0.046322438092912088 | 0.053107344632768422 | 6314.3186245756051 |
| D16 | 0.057317578893239782 | 0.042210283960092104 | 9565.1447313327863 |
| D18 | 0.060914166441459014 | 0.063315425940138143 | 5079.7053747376576 |

No se exige igualdad entre esas dos columnas: proceden de fuentes distintas
y los ocho grupos discrepan. El ajuste actual genera omega; las K almacenadas
reproducen por defecto las curvas de CaidaDeAnticuerpos.m. No se corrigió
ninguna de las dos líneas.

## Resultados de protección: cada alpha se mantiene independiente

| Grupo | alpha | t* [meses] | t* [años] | omega [mes^-1] | omega [año^-1] |
|---|---:|---:|---:|---:|---:|
| A16 | 0.01 | 114.389201587 | 9.53243346562 | 0.00874208392158 | 0.104905007059 |
| A16 | 0.05 | 74.4118912227 | 6.20099093522 | 0.013438712329 | 0.161264547948 |
| A18 | 0.01 | 111.959854669 | 9.32998788906 | 0.00893177293735 | 0.107181275248 |
| A18 | 0.05 | 72.8315646171 | 6.06929705143 | 0.0137303105495 | 0.164763726594 |
| B16 | 0.01 | 60.9919808448 | 5.0826650704 | 0.0163955980138 | 0.196747176166 |
| B16 | 0.05 | 39.676198287 | 3.30634985725 | 0.0252040276834 | 0.302448332201 |
| B18 | 0.01 | 67.3021196222 | 5.60850996852 | 0.014858373044 | 0.178300476528 |
| B18 | 0.05 | 43.7810382001 | 3.64841985001 | 0.0228409384773 | 0.274091261727 |
| C16 | 0.01 | 101.526204674 | 8.46051705616 | 0.00984967381783 | 0.118196085814 |
| C16 | 0.05 | 66.0443188133 | 5.50369323444 | 0.0151413477793 | 0.181696173352 |
| C18 | 0.01 | 99.4155397596 | 8.2846283133 | 0.010058789626 | 0.120705475512 |
| C18 | 0.05 | 64.6712996312 | 5.38927496927 | 0.0154628097116 | 0.185553716539 |
| D16 | 0.01 | 80.344813492 | 6.69540112433 | 0.0124463541147 | 0.149356249376 |
| D16 | 0.05 | 52.2655061745 | 4.35545884788 | 0.0191330778786 | 0.229596934543 |
| D18 | 0.01 | 75.6009719088 | 6.3000809924 | 0.0132273431776 | 0.158728118132 |
| D18 | 0.05 | 49.1795660773 | 4.09829717311 | 0.0203336482967 | 0.24400377956 |

## Matrices mensuales originales (low, base, high)

### Omega_Mujeres_HPV16

| Fila | low | base | high |
|---|---:|---:|---:|
| 1 | 0.00786787552942 | 0.00874208392158 | 0.00961629231374 |
| 2 | 0.0120948410961 | 0.013438712329 | 0.0147825835619 |
| 3 | 0.0147560382125 | 0.0163955980138 | 0.0180351578152 |
| 4 | 0.0226836249151 | 0.0252040276834 | 0.0277244304518 |

### Omega_Mujeres_HPV18

| Fila | low | base | high |
|---|---:|---:|---:|
| 1 | 0.00803859564362 | 0.00893177293735 | 0.00982495023109 |
| 2 | 0.0123572794946 | 0.0137303105495 | 0.0151033416045 |
| 3 | 0.0133725357396 | 0.0163955980138 | 0.0163442103484 |
| 4 | 0.0205568446295 | 0.0228409384773 | 0.025125032325 |

### Omega_Ninnas_HPV16

| Fila | low | base | high |
|---|---:|---:|---:|
| 1 | 0.00886470643605 | 0.00984967381783 | 0.0108346411996 |
| 2 | 0.0136272130014 | 0.0151413477793 | 0.0166554825572 |
| 3 | 0.0112017187032 | 0.0124463541147 | 0.0136909895262 |
| 4 | 0.0172197700907 | 0.0191330778786 | 0.0210463856664 |

### Omega_Ninnas_HPV18

| Fila | low | base | high |
|---|---:|---:|---:|
| 1 | 0.00905291066343 | 0.010058789626 | 0.0110646685886 |
| 2 | 0.0139165287405 | 0.0154628097116 | 0.0170090906828 |
| 3 | 0.0119046088599 | 0.0124463541147 | 0.0145500774954 |
| 4 | 0.018300283467 | 0.0203336482967 | 0.0223670131263 |

omegas selecciona solamente Omega_Mujeres_HPV16; las otras matrices no están
exportadas individualmente por BD_omegas.mat. Sus referencias son el script
y la regresión Decimal independiente.

## Límites

Equivalencia numérica con archivos guardados y con ecuaciones independientes
no equivale a una nueva ejecución de MATLAB ni a validación epidemiológica.
Las diferencias 60/61 meses, 17861/17891, K almacenadas/actuales, Ac/umbral
medido y orígenes temporales se preservan como se explica en waning_migration.md.
El CSV contiene los 16 escenarios y las variantes ±10 % con unidades explícitas.
projections.py permanece sin implementar; no se introduce un modelo de
supervivencia ni otra interpretación probabilística de omega.
