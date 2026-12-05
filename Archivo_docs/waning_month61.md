# Corrección operativa de K de anticuerpos HPV — medición final en 61 meses

## Flujo actual

Entradas de ajuste actuales -> regresión de ln(títulos) -> K mensual y A0.
El mismo ajuste alimenta umbrales relativos, tiempos hasta umbrales y omega,
así como las K de las curvas exponenciales y de la variante lineal.

- A/C: tiempos [7,21,48,61].
- B/D: tiempos [7,21,48]; se excluye la medición de 61 meses, posterior al
  booster administrado en el mes 60.
- K mide decaimiento de anticuerpos, en meses^-1.
- A0 es la exponencial del intercepto extrapolado, en EU/mL.
- Ac=alpha*A0; t*=log(A0/Ac)/K en meses; omega=1/t* en meses^-1.
- El tiempo anual se obtiene dividiendo por 12 y omega anual multiplicando por 12.
- Las variantes low/high de omega mantienen factores 0.9 y 1.1.

Se mantienen exactamente polyfit y las expresiones exponenciales y lineales.
Las curvas siguen utilizando el GTM seleccionado y los orígenes temporales de
MATLAB, no A0. Los títulos de ajuste, las mediciones y los IC no se fusionan:
modificar fit_titers recalcula K/A0 y los resultados dependientes; modificar
GTM afecta las amplitudes gráficas y sus umbrales, sin reescribir fit_titers.

## Referencia antigua y compatibilidad

_LEGACY_K_MONTHLY permanece intacta. constants["legacy_K_monthly"] se conserva
por compatibilidad como referencia no operativa: cambiarla no afecta recalculate.
legacy_decay_rates_monthly() solo devuelve esa referencia para comparaciones.

legacy_antibody_curves() conserva nombre, argumentos, ecuaciones y estructura
de salida. Si K_monthly se omite calcula K con el ajuste actual; una reproducción
antigua exige pasar explícitamente legacy_decay_rates_monthly().
El campo central legacy_curves conserva su nombre por compatibilidad, aunque
ahora almacena curvas originales evaluadas con las K actuales del escenario.

La visualización utiliza recalculated por defecto; historical, both, --compare y
--overlay mantienen su función. historical designa un snapshot antiguo, no la
salida del script MATLAB actualizado ni un método de ajuste alternativo demostrado.

## Referencias sin sustitución

tests/fixtures/waning_month61 contiene copias nuevas de fuentes y resultados
MATLAB de la corrección de 61 meses, manifiesto de integridad y una referencia
independiente calculada con regresión Decimal de 80 dígitos desde el script MATLAB.

Todos los archivos de fixtures existentes antes de esta entrega se conservan
byte a byte. Los tests que comparan omega contra la parametrización general
combinan explícitamente parámetros generales históricos y omega de la nueva
versión; no se modifica el MAT general antiguo.

Los tests de 60 meses siguen siendo reproducibles proporcionando esos tiempos
explícitamente, y las curvas históricas se verifican con K explícitas.
La comparación de la antigua reorganización de CI conserva la comprobación de
los parámetros no afectados; los resultados de anticuerpos autorizados a cambiar
tienen sus propias referencias y pruebas.

audit_before.json conserva hashes del estado inicial y los resultados de la
suite previa: 249 pruebas, 577 registros de fallo y cero errores. Muchos
registros eran subtests numéricos de referencias antiguas. Esto distingue las
referencias obsoletas de posibles regresiones nuevas.

## Inconsistencias preservadas

- C16: 17861 en mediciones y 17891 en títulos de ajuste.
- Sustituciones HPV16 en dos celdas de matrices HPV18.
- Desplazamientos temporales distintos A/B frente a C/D y cruces C/D.
- Hipótesis de protección definida por umbral de anticuerpos y omega=1/t*.
- Aplicabilidad de grupos experimentales a poblaciones de cada modelo, pendiente
  de revisión científica, sin calibraciones nuevas.

No se cambia ningún modelo epidemiológico ni se ejecutan nuevas calibraciones.

## Resultado de verificación de esta entrega

69 pruebas funcionales aprobadas (incluyen nueve nuevas de propagación).
Suite completa: 258 pruebas, 22 registros de fallo, cero errores.
Los fallos restantes son controles de hashes, comentarios y correspondencia de
fuentes, no comparaciones numéricas de la corrección operativa.

Las fuentes MATLAB actuales difieren además de las copias capturadas al inicio:
Decaimiento_D_Anticuerpos.m cambió una celda B18 central, y CaidaDeAnticuerpos.m
activó cruces HPV18. No se trasladaron esos cambios por la restricción expresa
de conservar las matrices y formulaciones actuales de Python. Véase
matlab_source_differences.patch en las referencias nuevas.

Git no está disponible. Se revisó scope_diff.patch y se verificó por AST que las
nueve funciones matemáticas del ajuste, protección y curvas conservan sus
operaciones. En recalculate solo cambian las dos selecciones de K. Los cinco
diccionarios numéricos de waning y todos los snapshots anteriores están intactos.
