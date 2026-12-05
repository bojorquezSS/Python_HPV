# Comprobación de fidelidad MATLAB–Python

Alcance: transcripción, cálculos y equivalencia numérica de los cinco módulos.
No se revisó la validez bibliográfica ni se cambió la interpretación epidemiológica.
No se ejecutó MATLAB; se usaron sus archivos fuente y bases existentes.

## Cobertura

- Demografía: todas las entradas poblacionales y defunciones se cotejan con el
  script; 309 salidas, incluidas tres constantes prescritas, con error máximo cero.
- Incidencia: todas las posiciones de 2016–2023, poblaciones, casos, estimación
  masculina, normalización, constantes y extracción de 2022.
- Progresión: HPV, LSIL, HSIL, CC, reconstrucción de CC de 2016, cocientes PL,
  PH, PrC y condiciones iniciales; comparación completa con las referencias.
- Pérdida de inmunidad: ocho grupos, valores centrales/límites, tiempos,
  ajustes, umbrales, variantes ±10 %, conversiones y matrices completas.
  Los resultados no guardados en MATLAB se cotejan con OLS Decimal independiente.
- Proyecciones: 125 valores completos, incluidos los 85 proyectados, parámetros
  logísticos y transición 2023–2024; referencia adicional Decimal independiente.
- Prueba conjunta: los 41 campos y 460 valores de BD_Rev_2016a2040.mat,
  sin campos ausentes o adicionales, y los 22 escalares de BD_Rev_A2.mat.
  Estas cifras incluyen salidas ya verificadas en las pruebas individuales.

Error absoluto máximo conjunto: 1.1102230246251565e-16, en omegas anuales.
Los demás campos de la prueba conjunta coinciden exactamente.
Tolerancias de comparación conjunta: rtol=1e-13, atol=1e-15.
Las funciones productivas no cargan las bases .mat: se usan sólo como referencias
de prueba. Las pruebas de perturbación y bloqueo de lectura comprueban recálculo.

## Cambio autorizado de nombres

MATLAB pf.beta_f corresponde a Python pf.incidence_f.
MATLAB pm.beta_m corresponde a Python pm.incidence_m.
Esto se aplica a los históricos, proyecciones y extracción A2.
extract_a2_2022_matlab es el adaptador explícito a los nombres originales;
no calcula coeficientes de transmisión. No se implementó calibración beta.

Se contrastaron las firmas AST de las funciones anteriores y posteriores,
normalizando únicamente estos nombres y omitiendo docstrings: coinciden.
El registro incidence_rename conserva hashes anteriores y posteriores.
Demografía, progresión y waning conservan sus cálculos y archivos originales.

En 2022: incidence_f=0.0005841459125157296;
incidence_m=0.0008465516389037722. Son los valores originales de carpeta 9,
sin reemplazarlos por coeficientes ajustados de Tr0.

## Dimensiones y trazabilidad de referencias

Las series conservan longitud, valores y correspondencia temporal.
La orientación no es idéntica: NumPy usa vectores (25,), mientras MATLAB
guarda demografía (25,1) y proyecciones (1,25). Las matrices omega conservan (4,3).
No se cambió esta convención preexistente ni se declara identidad de forma física.

Las rutas absolutas históricas de los manifiestos no resolvían en este entorno.
Se conservan y se agrega workspace_source con la ruta encontrada en el workspace;
todos los originales de carpetas 4 y 9 coinciden por SHA-256 con las capturas.
No se modificaron archivos MATLAB.

## Discrepancias originales preservadas

- Las ocho K almacenadas difieren de las calculadas por el script de ajuste.
  Se mantienen como ramas distintas; no se fuerza su igualdad.
- Medición C16: 17861 en la tabla frente a 17891 en el ajuste;
  también se conserva la diferencia de 61 frente a 60 meses.
- Las matrices de omega mantienen las referencias cruzadas de genotipo del script.
- Se conservan los desplazamientos temporales de las curvas originales.
- La reconstrucción de CC de 2016 y los saltos logísticos 2023–2024 permanecen.

Son diferencias de los originales, no correcciones realizadas durante la migración.
Su evaluación conceptual se pospone, al igual que cualquier revisión del significado
de omega, las unidades interpretativas o el procedimiento de calibración de beta.
Véanse los informes de waning, progression y projections para el detalle por fórmula.

No se generó una base centralizada ni un generador de parámetros.
El ensamblaje global existe exclusivamente dentro de las pruebas.
