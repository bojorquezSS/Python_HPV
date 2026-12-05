# Línea base actual de Tr6 y Tr8

Fecha de establecimiento: 03/11/2026; zona de referencia America/Hermosillo.
Esta es una referencia independiente del estado actual validado. No sustituye snapshots,
manifiestos ni hashes históricos y no afirma haber reconstruido todos los cambios pasados.

## Configuración y entorno

Periodo 2016–2040, t=0…24 años. RK4, pasos 0,1/0,05/0,025 años en escenarios documentados.
Se respetan los cortes anuales y la evaluación por la izquierda de k4 antes de un cambio.
Los parámetros demográficos/transmisión se interpolan linealmente; la vacunación usa el valor
anual previo. No se recortan ni renormalizan estados. original sigue siendo predeterminado.

La selección de omega es A16, alpha=0,01, central, group: se obtiene del cálculo central
existente, sin calibración nueva. Los escenarios documentados usan beta calculada con CI
fijas de 2016. Cada configuración conserva todos los valores, series, metadatos, CI y tasas
de vacunación; central_inputs.json registra las entradas centrales originales seleccionadas.

## Escenarios preservados

A: Tr6 caso 0 y Tr8 caso 0, k_m=0 y Vm(0)=0, CI y parámetros compartidos exactamente iguales.
B: Tr6 caso 1, Tr8 caso 1 y Tr8 caso 4. Los tres comparten vacunación femenina; caso 4 activa
vacunación masculina desde 2024. k_f(2024)=0,6539264674066639 y k_m(2024)=0,2231435513142097
año⁻¹ en caso 4; el control masculino de caso 1 mantiene k_m=0. Hasta 2023 se conserva la
historia documentada. Todos estos escenarios se ejecutan en los tres modos y tres pasos.

C: diagnóstico matemático, no parametrización epidemiológica. Se escalan las CI femeninas
a 1,3 y masculinas a 0,7 en objetos nuevos; se preserva la política masculina existente.
Se usan betas sintéticas explícitas 0,5/0,8 año⁻¹ para respetar la restricción de referencia
fija del modo de beta calculada de Tr8. Se evalúan ambos modos conservativos, h=0,05 años,
en Tr6 caso 1 y Tr8 caso 4. Los parámetros centrales y las CI de producción no se modifican.

## Formulaciones matemáticas

Nf=Sf+Vf+If+L+H+Cf. Tr6: Nm=Sm+Im; Tr8: Nm=Sm+Vm+Im.

| Modo | Af efectivo | Am efectivo | Egreso de Cf | Balance femenino / masculino |
|---|---|---|---|---|
| original | Af original | Am original | d Cf | Af−df(Nf−Cf)−dCf / Am−dmNm |
| constant_population | df Nf | dm Nm | df Cf | 0 / 0 |
| constant_population_differentiated | df(Nf−Cf)+dCf | dm Nm | d Cf | 0 / 0 |

Las entradas compensatorias se calculan desde el estado recibido en cada evaluación RHS,
incluidos los subpasos RK4. Se conserva el total inicial, no se fuerza a uno. La variante
simplificada elimina el egreso diferenciado de CC; la diferenciada lo conserva. Ambos
reclutamientos compensatorios dejan de representar directamente ingresos por edad.

## Referencias, fuentes y reproducción

source_snapshot.zip congela las fuentes Tr6/Tr8 y sus dependencias compartidas, con inventario
individual en manifest.json. No incluye modelos Tr0/Tr4 como dependencias de ejecución.
Las utilidades compartidas se conservan completas, incluidas algunas no importadas en estas
simulaciones. El manifiesto distingue producción, pruebas de contexto y documentos.

Se conservan 49 referencias numéricas: 45 combinaciones documentadas y cuatro diagnósticas.
27 se reutilizan mediante archivos .ref.json con ruta y SHA-256 de CSV ya archivados; no se
duplican. 22 referencias nuevas se guardan como NPZ comprimidos sin pickle, con t, todos los
estados, totales y desviaciones. Las columnas se identifican en manifest.json/verification.json.
Las rutas externas deben conservarse junto con el proyecto; cualquier ausencia o alteración
es detectada por su hash. No se afirma inmutabilidad del sistema de archivos.

Comando desde la raíz del proyecto:

```powershell
.venv/Scripts/python.exe -B docs/baseline_tr6_tr8_2026-11-03/baseline.py verify
```

La verificación extrae el snapshot en un temporal, importa desde esa copia, regenera parámetros
y CI, verifica las configuraciones guardadas, reproduce las 49 referencias y comprueba el
inventario. No escribe resultados en producción. Requiere las versiones registradas de Python
y NumPy; SciPy y Matplotlib quedan registrados como entorno instalado, no son necesarios
para integrar estos escenarios. No se necesita MATLAB para reproducir esta línea base.

manifest.sha256 comprueba manifest.json; ambos se excluyen de la lista de hashes internos
para evitar autorreferencia circular. La checksum detecta alteraciones accidentales y no es
una firma de aprobación externa. El manifiesto enumera todos los archivos nuevos.

## Alcance y límites

Se verifica igualdad exacta de los ocho estados compartidos Tr6–Tr8 y Vm=0 en A y en el
control femenino equivalente de B; conservación numérica en los dos modos conservativos;
ecuación Vm y balances independientes; ausencia estricta de negativos/no finitos; igualdad
con CSV Python existentes; y diferencias directas de RHS en B limitadas al traslado k_m Sm.

Se aplican cotas de redondeo explícitas: 64 epsilon por escala de derivadas para residuos,
y 32 epsilon por número de muestras y escala del total inicial para conservación. No son
porcentajes de aceptación epidemiológica. La reproducción de referencias exige igualdad
exacta de arreglos (atol=rtol=0). Los residuos algebraicos no son cotas del error global.

No se demuestra equivalencia universal con MATLAB ni todas las combinaciones de parámetros,
positividad para cualquier paso o validez clínica de los supuestos. La mezcla de edades de
Cf y las políticas existentes de CI de Tr8 permanecen. Los 26 registros históricos de fallo
no se declaran resueltos; esta referencia solo habilita una separación posterior de pruebas.

## Resultados por referencia

| Referencia | Máx. cambio abs. Nf | Máx. cambio abs. Nm | Máx. residuo de balance |
|---|---:|---:|---:|
| tr6_case0__original__h0p1 | 6.995686e-02 | 9.896179e-02 | 6.886852e-16 |
| tr6_case0__original__h0p05 | 6.995686e-02 | 9.896179e-02 | 2.307182e-16 |
| tr6_case0__original__h0p025 | 6.995686e-02 | 9.896207e-02 | 5.030698e-16 |
| tr6_case0__constant_population__h0p1 | 5.551115e-16 | 3.330669e-16 | 3.081845e-16 |
| tr6_case0__constant_population__h0p05 | 6.661338e-16 | 6.661338e-16 | 3.991490e-16 |
| tr6_case0__constant_population__h0p025 | 1.110223e-15 | 8.881784e-16 | 4.710858e-16 |
| tr6_case0__constant_population_differentiated__h0p1 | 5.551115e-16 | 6.661338e-16 | 2.310435e-16 |
| tr6_case0__constant_population_differentiated__h0p05 | 5.551115e-16 | 7.771561e-16 | 4.271757e-16 |
| tr6_case0__constant_population_differentiated__h0p025 | 1.110223e-15 | 1.443290e-15 | 1.020776e-15 |
| tr8_case0__original__h0p1 | 6.995686e-02 | 9.896179e-02 | 6.886852e-16 |
| tr8_case0__original__h0p05 | 6.995686e-02 | 9.896179e-02 | 2.307182e-16 |
| tr8_case0__original__h0p025 | 6.995686e-02 | 9.896207e-02 | 5.030698e-16 |
| tr8_case0__constant_population__h0p1 | 5.551115e-16 | 3.330669e-16 | 3.081845e-16 |
| tr8_case0__constant_population__h0p05 | 6.661338e-16 | 6.661338e-16 | 3.991490e-16 |
| tr8_case0__constant_population__h0p025 | 1.110223e-15 | 8.881784e-16 | 4.710858e-16 |
| tr8_case0__constant_population_differentiated__h0p1 | 5.551115e-16 | 6.661338e-16 | 2.310435e-16 |
| tr8_case0__constant_population_differentiated__h0p05 | 5.551115e-16 | 7.771561e-16 | 4.271757e-16 |
| tr8_case0__constant_population_differentiated__h0p025 | 1.110223e-15 | 1.443290e-15 | 1.020776e-15 |
| tr6_case1__original__h0p1 | 6.995704e-02 | 9.896179e-02 | 6.886852e-16 |
| tr6_case1__original__h0p05 | 6.995704e-02 | 9.896179e-02 | 2.307182e-16 |
| tr6_case1__original__h0p025 | 6.995704e-02 | 9.896207e-02 | 5.030698e-16 |
| tr6_case1__constant_population__h0p1 | 1.110223e-15 | 5.551115e-16 | 3.081845e-16 |
| tr6_case1__constant_population__h0p05 | 7.771561e-16 | 6.661338e-16 | 3.991490e-16 |
| tr6_case1__constant_population__h0p025 | 8.881784e-16 | 7.771561e-16 | 4.710858e-16 |
| tr6_case1__constant_population_differentiated__h0p1 | 5.551115e-16 | 8.881784e-16 | 2.310435e-16 |
| tr6_case1__constant_population_differentiated__h0p05 | 6.661338e-16 | 7.771561e-16 | 4.271757e-16 |
| tr6_case1__constant_population_differentiated__h0p025 | 1.776357e-15 | 8.881784e-16 | 1.020776e-15 |
| tr8_case1__original__h0p1 | 6.995704e-02 | 9.896179e-02 | 6.886852e-16 |
| tr8_case1__original__h0p05 | 6.995704e-02 | 9.896179e-02 | 2.307182e-16 |
| tr8_case1__original__h0p025 | 6.995704e-02 | 9.896207e-02 | 5.030698e-16 |
| tr8_case1__constant_population__h0p1 | 1.110223e-15 | 5.551115e-16 | 3.081845e-16 |
| tr8_case1__constant_population__h0p05 | 7.771561e-16 | 6.661338e-16 | 3.991490e-16 |
| tr8_case1__constant_population__h0p025 | 8.881784e-16 | 7.771561e-16 | 4.710858e-16 |
| tr8_case1__constant_population_differentiated__h0p1 | 5.551115e-16 | 8.881784e-16 | 2.310435e-16 |
| tr8_case1__constant_population_differentiated__h0p05 | 6.661338e-16 | 7.771561e-16 | 4.271757e-16 |
| tr8_case1__constant_population_differentiated__h0p025 | 1.776357e-15 | 8.881784e-16 | 1.020776e-15 |
| tr8_case4__original__h0p1 | 6.995709e-02 | 9.896179e-02 | 6.886852e-16 |
| tr8_case4__original__h0p05 | 6.995709e-02 | 9.896179e-02 | 2.307182e-16 |
| tr8_case4__original__h0p025 | 6.995709e-02 | 9.896207e-02 | 5.030698e-16 |
| tr8_case4__constant_population__h0p1 | 5.551115e-16 | 5.551115e-16 | 3.081845e-16 |
| tr8_case4__constant_population__h0p05 | 2.331468e-15 | 6.661338e-16 | 3.991490e-16 |
| tr8_case4__constant_population__h0p025 | 6.661338e-16 | 6.661338e-16 | 4.710858e-16 |
| tr8_case4__constant_population_differentiated__h0p1 | 5.551115e-16 | 4.440892e-16 | 2.310435e-16 |
| tr8_case4__constant_population_differentiated__h0p05 | 4.440892e-16 | 1.332268e-15 | 4.271757e-16 |
| tr8_case4__constant_population_differentiated__h0p025 | 6.661338e-16 | 1.554312e-15 | 1.020776e-15 |
| tr6_case1_diagnostic__constant_population__h0p05 | 1.554312e-15 | 7.771561e-16 | 1.646795e-15 |
| tr6_case1_diagnostic__constant_population_differentiated__h0p05 | 2.442491e-15 | 6.661338e-16 | 1.511920e-15 |
| tr8_case4_diagnostic__constant_population__h0p05 | 2.886580e-15 | 7.771561e-16 | 1.646795e-15 |
| tr8_case4_diagnostic__constant_population_differentiated__h0p05 | 1.332268e-15 | 6.661338e-16 | 1.511920e-15 |

## Validación final

Estado de reproducción independiente: **passed**. Archivos previos protegidos: **1226**, sin cambios.

El único directorio nuevo es este. No se modificaron código de producción, pruebas, referencias MATLAB o auditorías anteriores.

## Entorno registrado

```json
{
  "python": "3.13.16 (tags/v3.13.16:cbc944f, Sep 30 2026, 19:17:50) [MSC v.1944 64 bit (AMD64)]",
  "python_version": "3.13.16",
  "executable": "G:\\Mi unidad\\4 - Simulación\\Python_HPV\\.venv\\Scripts\\python.exe",
  "platform": "Windows-11-10.0.26200-SP0",
  "packages": {
    "numpy": "2.5.4",
    "scipy": "1.18.1",
    "matplotlib": "3.11.2"
  },
  "numpy_configuration": "{\n  \"Compilers\": {\n    \"c\": {\n      \"name\": \"msvc\",\n      \"linker\": \"link\",\n      \"version\": \"19.44.35229\",\n      \"commands\": \"cl\"\n    },\n    \"cython\": {\n      \"name\": \"cython\",\n      \"linker\": \"cython\",\n      \"version\": \"3.3.0\",\n      \"commands\": \"cython\"\n    },\n    \"c++\": {\n      \"name\": \"msvc\",\n      \"linker\": \"link\",\n      \"version\": \"19.44.35229\",\n      \"commands\": \"cl\"\n    }\n  },\n  \"Machine Information\": {\n    \"host\": {\n      \"cpu\": \"x86_64\",\n      \"family\": \"x86_64\",\n      \"endian\": \"little\",\n      \"system\": \"windows\"\n    },\n    \"build\": {\n      \"cpu\": \"x86_64\",\n      \"family\": \"x86_64\",\n      \"endian\": \"little\",\n      \"system\": \"windows\"\n    }\n  },\n  \"Build Dependencies\": {\n    \"blas\": {\n      \"name\": \"scipy-openblas\",\n      \"found\": true,\n      \"version\": \"0.3.34.106.0\",\n      \"detection method\": \"pkgconfig\",\n      \"include directory\": \"C:/Users/runneradmin/AppData/Local/Temp/cibw-run-_ivn3drs/cp313-win_amd64/build/venv/Lib/site-packages/scipy_openblas64/include\",\n      \"lib directory\": \"C:/Users/runneradmin/AppData/Local/Temp/cibw-run-_ivn3drs/cp313-win_amd64/build/venv/Lib/site-packages/scipy_openblas64/lib\",\n      \"openblas configuration\": \"OpenBLAS 0.3.34.106.0  USE64BITINT DYNAMIC_ARCH NO_AFFINITY Haswell MAX_THREADS=24\",\n      \"pc file directory\": \"D:/a/numpy-release/numpy-release/.openblas\"\n    },\n    \"lapack\": {\n      \"name\": \"scipy-openblas\",\n      \"found\": true,\n      \"version\": \"0.3.34.106.0\",\n      \"detection method\": \"pkgconfig\",\n      \"include directory\": \"C:/Users/runneradmin/AppData/Local/Temp/cibw-run-_ivn3drs/cp313-win_amd64/build/venv/Lib/site-packages/scipy_openblas64/include\",\n      \"lib directory\": \"C:/Users/runneradmin/AppData/Local/Temp/cibw-run-_ivn3drs/cp313-win_amd64/build/venv/Lib/site-packages/scipy_openblas64/lib\",\n      \"openblas configuration\": \"OpenBLAS 0.3.34.106.0  USE64BITINT DYNAMIC_ARCH NO_AFFINITY Haswell MAX_THREADS=24\",\n      \"pc file directory\": \"D:/a/numpy-release/numpy-release/.openblas\"\n    }\n  },\n  \"Python Information\": {\n    \"path\": \"C:\\\\Users\\\\runneradmin\\\\AppData\\\\Local\\\\Temp\\\\build-env-ynnkfyrr\\\\Scripts\\\\python.exe\",\n    \"version\": \"3.13\"\n  },\n  \"SIMD Extensions\": {\n    \"baseline\": [\n      \"X86_V2\"\n    ],\n    \"found\": [\n      \"X86_V3\"\n    ]\n  }\n}\n",
  "runtime_required": [
    "Python",
    "numpy"
  ],
  "reference_reading": "numpy CSV/NPZ; no MATLAB runtime"
}
```
