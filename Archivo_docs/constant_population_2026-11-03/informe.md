# Conservación poblacional simplificada seleccionable: Tr4, Tr6 y Tr8

Fecha: 03/11/2026. Se implementaron los modos `original` y `constant_population`. El predeterminado sigue siendo `original`. Esta entrega implementa la simplificación autorizada; no corrige los datos originales ni valida epidemiológicamente la mortalidad simplificada de CC.

## 1. Justificación y ecuaciones

Las [auditoría poblacional](../population_audit_2026-11-02/informe.md) y [revisión demográfica](../demography_review_2026-11-03/informe.md) mostraron balances abiertos sin igualdad impuesta entre entradas y salidas, con máximos de aproximadamente 7,00 % y 9,90 % por encima de 1. Se añade una formulación matemática conservativa manteniendo disponible ese modelo abierto.

Los totales son Nf=Sf+Vf+If+L+H+Cf; Nm=Sm+Im para Tr4/Tr6 y Nm=Sm+Vm+Im para Tr8. **Se calculan desde el estado recibido en cada evaluación**, incluidos los estados intermedios de RK4.

En `original` se conservan las tasas centrales y los ingresos por edad:

\[
\dot N_f=A_f-d_f(N_f-C_f)-dC_f,\qquad
\dot N_m=A_m-d_mN_m.
\]

En `constant_population`:

\[
d_{eff}=d_f,\qquad A_{f,eff}=d_fN_f,\qquad A_{m,eff}=d_mN_m.
\]

Solo se sustituyen los ingresos en Sf/Sm y el egreso de Cf. Las demás transiciones y tasas mantienen su expresión y valor. Al sumar:

\[
\dot N_f=d_fN_f-d_f(S_f+V_f+I_f+L+H+C_f)=0,\qquad
\dot N_m=d_mN_m-d_mN_m=0.
\]

Las transferencias por infección, recuperación, vacunación, regresión y progresión a CC siguen cancelándose por parejas. En Tr6 se cancela +omega Vf/−omega Vf; Tr8 añade +omega Vm/−omega Vm y las transferencias masculinas de vacunación e infección residual.

La formulación conserva **cualquier total inicial**, no lo fuerza a uno. Con las CI de referencia Nf0=Nm0=1 conserva ambos en 1 salvo redondeo. No usa recortes, normalización posterior, oscilaciones artificiales ni sustituciones de trayectorias. Los ingresos compensatorios responden a todos los egresos de su sexo y ya no representan directamente los ingresos de 15 años estimados desde CONAPO.

Cf comparte df con los demás compartimentos femeninos: se elimina su mortalidad diferenciada d=(mfAs−mCAs)+muC del término de egreso. Esto cambia deliberadamente su interpretación epidemiológica; no debe describirse como una mejora de los datos de mortalidad ni como preservación del supuesto original de muerte específica por CC. El modo original conserva ese supuesto íntegramente.

## 2. Arquitectura e interfaces

El selector pertenece a la evaluación dinámica, separado de las series de parámetros originales. No se agregaron cadenas de texto a las dataclasses de parámetros numéricos ni se modificaron adaptadores o datos centrales.

- [models/demography.py](../../src/hpv/models/demography.py): modos admitidos, validación explícita y dataclass inmutable `EffectiveDemography`; la función compartida calcula Af,Am,d,df,dm efectivos sin mutar p.
- `tr4/equations.py`, `tr6/equations.py`, `tr8/equations.py`: `derivatives` y `rhs` aceptan `demography_mode` como argumento opcional por nombre. El cálculo ocurre en cada llamada; el integrador no almacena ingresos calculados solo al inicio.
- Los tres `simulation.py` propagan el modo a cada evaluación, lo conservan en `SimulationResult.demography_mode` y lo incluyen en `validate_result`. La firma histórica de RHS se sigue usando en el camino `original`, para mantener compatibilidad con consumidores que interceptan esa función.
- Los tres ejemplos deterministas aceptan `--demography-mode`, exportan estados para los tres pasos y separan tasas originales y efectivas en `effective_demography.csv`. La configuración de `validation.json` y cada validación por paso registran el modo. Tr8 lo registra además en `convergence_check.json`.
- [compare_demography_modes.py](../../examples/compare_demography_modes.py) ejecuta los ejemplos existentes para ambos modos, compara las referencias previas y genera las gráficas comparativas. No duplica los sistemas de ecuaciones.

Se preservan las llamadas anteriores `derivatives(x,p)`, `rhs(t,x,parameters)` y `simulate(parameters,initial,step=...)`. Continúan seleccionando `original`. No se conectó aún el nuevo modo a la reconstrucción retrospectiva, R0 ni control óptimo.

Ejemplo desde Python:

```python
from hpv.models.tr4.simulation import simulate

original = simulate(parameters, initial)  # demography_mode="original"
constant = simulate(parameters, initial, demography_mode="constant_population")
assert constant.demography_mode == "constant_population"
```

Un nombre no admitido produce ValueError; no hay caída silenciosa a otro modo.

## 3. Selección y destinos de salida

Desde la raíz del proyecto:

```powershell
.venv/Scripts/python.exe -B examples/tr4_deterministic.py --demography-mode original --output docs/my_tr4_original
.venv/Scripts/python.exe -B examples/tr4_deterministic.py --demography-mode constant_population --output docs/my_tr4_constant
.venv/Scripts/python.exe -B examples/tr6_deterministic.py --demography-mode constant_population --omega-group A16 --omega-alpha 0.01 --omega-variant central --omega-source group --output docs/my_tr6_constant
.venv/Scripts/python.exe -B examples/tr8_deterministic.py --demography-mode constant_population --case 4 --omega-group A16 --omega-alpha 0.01 --omega-variant central --omega-source group --output docs/my_tr8_case4_constant
```

Los destinos deben estar vacíos o no existir. Sin `--output`, cada ejemplo usa `docs/trN_figures/<modo>`, para separar nuevas salidas de las anteriores. Se conserva el rechazo de directorios ocupados; no se reemplaza una ejecución previa automáticamente. Para separar casos de Tr8, proporcionar destinos diferentes con `--output`.

La comparación de esta entrega se ejecutó con:

```powershell
.venv/Scripts/python.exe -B examples/compare_demography_modes.py --output docs/constant_population_2026-11-03/simulations
```

Ese directorio contiene ahora resultados: para repetir, usar un destino nuevo. No borrar ni reutilizar las auditorías anteriores.

## 4. Escenarios y resultados numéricos

Se ejecutaron 2016–2040, pasos RK4 0,1, 0,05 y 0,025 años: Tr4/caso 0, Tr6/caso 0, Tr8/caso 0 y Tr8/caso 4, en ambos modos. Son 24 simulaciones principales; el ejemplo Tr8/caso 0 comprueba además su reducción a Tr6. Se conservaron las CI centrales, los modos de beta calculada, el calendario `historical_then_fixed` y la selección documentada omega A16, alpha=0,01, central, group (0,10302999672324445 año⁻¹). Alpha es una opción previa de protección, no una tolerancia poblacional.

**Original:** diferencia máxima de estados igual a **0,0** respecto a cada archivo de referencia disponible, en los cuatro escenarios y tres pasos. Para Tr4/0 a h=0,025 se usó el CSV de la auditoría; las otras referencias se detallan en [comparison.json](simulations/comparison.json). No se sobrescribieron esas referencias.

**Constant_population:** desviación máxima de cualquier total respecto al inicial, entre las 12 simulaciones de ese modo, **2,33147e−15**. Los residuos algebraicos femeninos son como máximo aproximadamente 4,82e−16 y los masculinos 4,51e−17. Son magnitudes de redondeo de doble precisión, no un porcentaje de aceptación científica. La conservación exacta algebraica implica una trayectoria constante y no genera oscilaciones reales; las variaciones de los últimos bits son numéricas.

| Escenario | h | max|Nf−Nf0|, constante | max|Nm−Nm0|, constante |
|---|---:|---:|---:|
| Tr4/0 | 0,1 | 6,66134e−16 | 7,77156e−16 |
| Tr4/0 | 0,05 | 4,44089e−16 | 4,44089e−16 |
| Tr4/0 | 0,025 | 9,99201e−16 | 8,88178e−16 |
| Tr6/0 | 0,1 | 5,55112e−16 | 3,33067e−16 |
| Tr6/0 | 0,05 | 6,66134e−16 | 6,66134e−16 |
| Tr6/0 | 0,025 | 1,11022e−15 | 8,88178e−16 |
| Tr8/0 | 0,1 | 5,55112e−16 | 3,33067e−16 |
| Tr8/0 | 0,05 | 6,66134e−16 | 6,66134e−16 |
| Tr8/0 | 0,025 | 1,11022e−15 | 8,88178e−16 |
| Tr8/4 | 0,1 | 5,55112e−16 | 5,55112e−16 |
| Tr8/4 | 0,05 | 2,33147e−15 | 6,66134e−16 |
| Tr8/4 | 0,025 | 6,66134e−16 | 6,66134e−16 |

La [validación completa](validation_summary.md) presenta ambos modos, todos los pasos, residuos, finitud, negativos y convergencia de estados. No hubo estados negativos ni no finitos en los 24 resultados almacenados, usando comparación estricta con cero. No se garantizan por ello todos los escenarios posibles o cualquier paso RK4. La cota usada en pruebas de conservación escala con epsilon de máquina y número de pasos, no con un porcentaje de población. Los residuos de identidad no son cotas del error global de integración.

### Efecto epidemiológico de la simplificación

Valores Cf al finalizar 2040, h=0,025:

| Escenario | Cf original | Cf constante |
|---|---:|---:|
| Tr4/0 | 0,00135335863 | 0,00720985775 |
| Tr6/0 | 0,00135543851 | 0,00721541211 |
| Tr8/0 | 0,00135543851 | 0,00721541211 |
| Tr8/4 | 0,00135355732 | 0,00721207069 |

El aumento de Cf no es una falla de conservación: responde principalmente a su egreso efectivo mucho menor y a los cambios de trayectoria. No debe interpretarse como una predicción más fiable de CC. Cambian también las entradas de susceptibles y, por acoplamiento, los otros estados; conservar la suma no conserva cada trayectoria.

## 5. Gráficas comparativas

Cada escenario incluye PNG y SVG de totales y de If,L,H,Cf,Im,Vf. Los CSV contienen todos los estados, incluido Vm en Tr8, y los ejemplos exportan además sus gráficas individuales de estados masculinos/femeninos.

### Tr4, caso 0

![Totales Tr4](simulations/tr4_case_0/totals.png)

![Compartimentos Tr4](simulations/tr4_case_0/compartments.png)

### Tr6, caso 0

![Totales Tr6](simulations/tr6_case_0/totals.png)

![Compartimentos Tr6](simulations/tr6_case_0/compartments.png)

### Tr8, caso 0

![Totales Tr8 caso 0](simulations/tr8_case_0/totals.png)

![Compartimentos Tr8 caso 0](simulations/tr8_case_0/compartments.png)

### Tr8, caso 4 con vacunación masculina

![Totales Tr8 caso 4](simulations/tr8_case_4/totals.png)

![Compartimentos Tr8 caso 4](simulations/tr8_case_4/compartments.png)

## 6. Pruebas y limitaciones de la suite

Se incorporaron siete pruebas en [test_demography_modes.py](../../tests/test_demography_modes.py): balances con estados no unitarios; diferencia entre modos restringida a tres términos demográficos; cancelación de transferencias en ambos modos; selección CLI y rechazo de sobrescritura; revaluación de demografía en subpasos RK4; ausencia de mutación de parámetros y CI; regresión exacta de referencias, finitud, no negatividad y conservación durante todo el horizonte; validación de nombres y registro independiente de integridad. Varias verificaciones se agrupan en cada método y recorren todos los modelos y pasos.

Las CI no unitarias se prueban con betas sintéticas explícitas para respetar la restricción preexistente de Tr8 que exige coincidencia con su CI fija al usar beta calculada. No se elimina esa restricción ni se modifica una CI de referencia.

Las siete pruebas nuevas y las **19 pruebas existentes de simulación Tr4/Tr6/Tr8** pasan. El registro reproducible final está en [verification_tests.log](verification_tests.log) y su resumen en [verification_tests.json](verification_tests.json). Los resultados originales permanecen exactamente reproducibles.

La suite general ejecutada con `unittest discover -s tests -v` **no queda completamente aprobada**: en su segunda ejecución registró 347 métodos y 26 fallos, sin errores de ejecución. [test_suite_final.log](test_suite_final.log) conserva los detalles. Incluye discrepancias de hashes históricos de demografía, parámetros, módulos Tr0 y referencias MATLAB, además de comprobaciones antiguas de comentarios y AST de utilidades. Varias afectan archivos no modificados en esta entrega; los hashes iniciales/finales de los archivos protegidos permiten comprobarlo. No se cambiaron sus datos ni se relajaron pruebas para hacerlas pasar. El registro completo precede a la incorporación de la séptima prueba de linaje; esta se comprobó en la ejecución focalizada final.

La primera ejecución detectó una incompatibilidad introducida al pasar el nuevo argumento a una RHS interceptada en una prueba; fue corregida y `test_stage_parameters_and_annual_boundaries` pasó después. Se conserva el primer registro para trazabilidad. No se atribuyen esos errores corregidos a problemas anteriores.

Las expectativas antiguas de «todo archivo idéntico» tampoco sustituyen las pruebas de comportamiento del modo original: una ampliación autorizada modifica código aunque conserve resultados. El registro nuevo [source_lineage.json](../../tests/fixtures/constant_population/source_lineage.json) documenta las huellas anterior y actual de las ecuaciones. El libro histórico de integridad permanece exactamente con su hash anterior; las aserciones históricas no se reescribieron.

## 7. Archivos de implementación

Modificados:

- `src/hpv/models/tr4/equations.py` y `simulation.py`.
- `src/hpv/models/tr6/equations.py` y `simulation.py`.
- `src/hpv/models/tr8/equations.py` y `simulation.py`.
- `examples/tr4_deterministic.py`, `tr6_deterministic.py`, `tr8_deterministic.py`.

Agregados:

- `src/hpv/models/demography.py`.
- `examples/compare_demography_modes.py`.
- `tests/test_demography_modes.py` y `tests/fixtures/constant_population/source_lineage.json`.
- Esta carpeta de documentación, con resultados separados por modelo, caso y modo.

Sin cambios: `src/hpv/data/`, `src/hpv/parameters/`, los tres constructores de CI y adaptadores de parámetros, los archivos de reconstrucción retrospectiva, los datos originales y todas las auditorías/resultados previos. [integrity_final.json](integrity_final.json) compara sus archivos protegidos con las huellas tomadas antes de la implementación. No se modificó MATLAB.

## 8. Consecuencias para trabajos posteriores

La nueva variante garantiza una propiedad matemática útil para análisis sobre Nf=Nf0 y Nm=Nm0, pero elimina el riesgo específico de egreso de CC. df mezcla envejecimiento y mortalidad de población general sin CC; aplicarlo a Cf es una simplificación, no una estimación de mortalidad entre diagnosticadas. Las salidas se compensan con entrada de susceptibles, lo que introduce reemplazo instantáneo dependiente del estado y modifica los supuestos poblacionales.

Con parámetros congelados, la conservación permite una familia de niveles poblacionales: el equilibrio libre de enfermedad debe estudiarse sobre una superficie de totales fijados. La dirección correspondiente al total conservado puede producir neutralidad en el espacio completo; no debe confundirse con estabilidad sobre la superficie. Con coeficientes anuales variables se requiere además distinguir un equilibrio autónomo de una trayectoria libre de enfermedad no autónoma.

Antes de calcular R0 se deberán revisar el equilibrio y las matrices F,V de cada modelo. Cambiar ingresos y susceptibilidad efectiva puede afectar su evaluación; eliminar la mortalidad específica de Cf no implica automáticamente un cambio directo en R0 porque Cf no transmite, pero tampoco prueba invariancia. La función actual de R0 de Tr0 no debe transferirse automáticamente a estos modelos. No se calculó ningún nuevo R0.

Antes de mínimos cuadrados se debe fijar explícitamente el modo, la escala observacional y el significado de Cf y sus defunciones. El ajuste podría compensar el mayor tiempo de permanencia en Cf modificando CI u otros parámetros; eso comprometería la comparación entre formulaciones si no se documenta. Los adaptadores retrospectivos actuales siguen funcionando con la formulación que ya utilizaban; el nuevo selector no los migra automáticamente. También deben resolverse las discrepancias históricas de la suite antes de asumir que el repositorio completo tiene validación vigente.

No se implementaron mínimos cuadrados, control óptimo ni cambios en vacunación, omega, transmisión o progresión.

## 9. Alternativas reservadas, sin nuevos modos implementados

**A. Modelo demográfico abierto original.** Permanece disponible como `original`:

\[
\dot N_m=A_m-d_mN_m,\qquad \dot N_f=A_f-d_f(N_f-C_f)-dC_f.
\]

El estudio futuro incluye escala variable, estructura por edades y aproximaciones de mortalidad. No se añadió una segunda versión del modo abierto ni se alteraron sus fórmulas.

**B. Conservación con compensación diferenciada.** Reservada para revisión posterior:

\[
A_m=d_mN_m,\qquad A_f=d_f(N_f-C_f)+dC_f.
\]

Mantendría d específico para CC y compensaría su salida mediante el ingreso femenino ponderado. No se implementó como tercer modo ni se simularon resultados de esa alternativa. Solo se admiten `original` y `constant_population`.
