# Migración de demografía: primera entrega

Se implementa exclusivamente src/hpv/parameters/demography.py.
No se ejecutan modelos ni se implementan transmisión, progresión, waning o
proyecciones logísticas. La equivalencia numérica no valida las hipótesis
epidemiológicas.

## Fuente y trazabilidad

Fuente: Matlab/9 - Parametrización Revisada/main_BD_ParamRev2016_2040.m,
SBS 10/09/2026, cabecera MATLAB R2024b.
Se conservan los datos numéricos y sus comentarios de año en el módulo.
El snapshot .m.txt preserva íntegramente los comentarios, referencias y
unidades originales, incluidas secciones todavía no migradas; es documentación
y referencia de pruebas, no código ejecutado.

tests/fixtures/demography/manifest.json registra rutas y SHA-256 de la fuente
y de las dos bases MATLAB copiadas byte a byte. No se regeneraron los .mat.
El módulo no depende de estas copias: sólo las pruebas las utilizan.
El hash identifica exactamente la versión inspeccionada.

## Correspondencia y unidades

| MATLAB | Python | Unidad |
|---|---|---|
| pob.* | original_inputs().pob | Personas o defunciones |
| tempo.anios demográfico | inputs.years / result.years | Años 2016–2040 |
| Eje de defunciones CC | inputs.cc_years | Años 2017–2023 |
| pf.N0F, pm.N0M | result.pf/pm, mismo nombre | Población normalizada = 1 |
| N0F_100mil, N0M_100mil | Mismo nombre | 100 000 habitantes |
| Af, Am | Mismo nombre | Fracción de población/año |
| Af_100mil, Am_100mil | Mismo nombre | Personas/año por 100 000 |
| Of, Om | Mismo nombre | Año⁻¹ |
| mf, mm, mfAs | Mismo nombre | Año⁻¹ |
| mC, mCAs, muC | Mismo nombre | Año⁻¹ |
| df, dm, d | Mismo nombre | Año⁻¹ |
| CI_Vf, CI_Vm | Mismo nombre | Fracción poblacional |
| A2_2022_pf, A2_2022_pm | extract_a2_2022(result) | Subconjunto demográfico |
| Disp.* demográficos activos | presentation_values(result) | Por 100 000 o porcentaje/año |

Los vectores columna MATLAB (25, 1) pasan a arrays (25,), sin cambiar el
orden de los años. A2 conserva los alias N0f, N0m y dC. Gamma, beta y PrC
quedan para sus módulos. El módulo no carga archivos ni escribe al importar.

## Datos e hipótesis preservados

1. Cohorte anual aproximada por el grupo quinquenal dividido entre 5.
2. Ingresos normalizados por la población anual correspondiente a cada sexo.
3. Tasas sin normalización adicional; escalas de presentación separadas.
4. Mortalidad por CC: cocientes de sumas 2017–2023.
5. muC = 4967 / 40434; nota GLOBOCAN de referencia/año pendientes.
6. dm = Om + mm; df = Of + mf - mC; d = (mfAs - mCAs) + muC.
7. Vacunación femenina inicial: cohorte de 15 años de 2016 por cobertura de
   2012 de 83 % (R521). Vacunación masculina inicial cero.
8. No se cambia ninguna entrada futura, ni se generan nuevas proyecciones.

## Inconsistencias registradas, sin corrección

- La salida de cáncer combina mortalidades de mujeres 15+ con otros componentes
  demográficos de 15–49 años. Se mantiene la fórmula original.
- muC usa defunciones anuales / prevalencia de cinco años. El original pide
  revisar referencia y año; no se presenta como estimación clínica validada.
- La introducción usa la unidad Personas/año^{-1}; el comentario específico de
  A_z dice fracción de población/año. Se conserva la operación y se documenta
  esa última unidad para el resultado normalizado.
- La fuente contiene datos hasta 2040 sin desglosar aquí qué cifras futuras
  son proyectadas. Se denominan entradas originales, no observaciones.
- Nm_datos contiene el comentario de año 20222648. Se conserva en el módulo
  y el snapshot; su posición en el eje original corresponde a 2022.
- R521 se conserva como referencia de cobertura; no se inventa su ficha.
- Las carpetas 6/10 dividen tasas entre población y omiten muC en su preparación.
  No se trasladan esos procedimientos: se reproduce exclusivamente carpeta 9.
- Las discrepancias de anticuerpos (60/61 meses, 17861/17891 y mezcla de tipos
  16/18) quedan para waning. No se incorpora pérdida de protección aquí.

## Uso y pruebas

Desde la raíz, con NumPy y SciPy instalados:

~~~powershell
.\.venv\Scripts\python.exe -B -m unittest discover -s tests -v
~~~

NumPy es dependencia del módulo; SciPy se usa sólo para leer las referencias
en pruebas. No se necesita ejecutar MATLAB ni acceder al directorio original.
Tolerancias de tasas: rtol=1e-13, atol=1e-15. Conteos y hashes: igualdad exacta.
Presentación: redondeo Decimal independiente a partir de tasas MATLAB guardadas;
no se compara con un Disp exportado.

Ejemplo con el paquete instalado o src en PYTHONPATH:

~~~python
from hpv.parameters.demography import calculate_demography, extract_a2_2022

result = calculate_demography()
print(result.pf["Af"])        # 25 valores, 2016–2040
print(result.pf["muC"])       # Tasa sin redondear
print(extract_a2_2022(result))
~~~
