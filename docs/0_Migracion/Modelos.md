# Migración de los modelos matemáticos de MATLAB a Python

Creación: 12/11/2026
Actualización: 12/11/2026

## 1. Objetivo

La migración tuvo como propósito trasladar los modelos matemáticos desarrollados originalmente en MATLAB a Python, para facilitar su simulación, análisis, modificación y posterior aplicación a problemas de calibración y control óptimo.

Se consideraron cuatro formulaciones epidemiológicas de HPV y CC: **Tr0, Tr4, Tr6 y Tr8**.

El objetivo inicial fue reproducir las formulaciones originales y establecer una referencia numérica antes de introducir modificaciones científicas.

## 2. Trabajo realizado

Se trasladaron a Python los componentes principales de los modelos:

- Sistemas de ecuaciones diferenciales ordinarias (EDO).
- Variables de estado y condiciones iniciales (CI).
- Parámetros epidemiológicos y demográficos.
- Esquemas de vacunación y pérdida de protección.
- Métodos de integración numérica.
- Procedimientos de simulación y representación de resultados.

También se migró la parametrización compartida, incluyendo cálculos demográficos, incidencias, progresiones y proyecciones para 2016–2040.

Se organizó el proyecto para separar ecuaciones, datos, parámetros, simulaciones y pruebas. Durante el proceso se revisaron la normalización poblacional, las unidades, los balances demográficos y la consistencia matemática de las formulaciones.

Los modelos Tr4, Tr6 y Tr8 incorporaron correcciones científicas respecto a las formulaciones históricas, principalmente en el tratamiento de tasas demográficas, egresos por CC y transmisión.

## 3. Verificación de la migración

La validación distinguió entre comparaciones directas MATLAB–Python, comprobaciones matemáticas independientes y pruebas de reproducibilidad dentro de Python.

### 3.1. Parametrización compartida

Se contrastaron **460 valores correspondientes a 41 campos** de la parametrización MATLAB 2016–2040 y 22 parámetros escalares adicionales.

La diferencia absoluta máxima fue de **\(1.11\times10^{-16}\)**, utilizando tolerancias relativas de \(10^{-13}\) y absolutas de \(10^{-15}\).

Estos resultados confirmaron la fidelidad numérica de la parametrización evaluada, antes de las correcciones científicas posteriores.

### 3.2. Modelos matemáticos

| Modelo | Verificación realizada | Resultado |
|---|---|---|
| **Tr0** | Comparación parcial con resultados MATLAB y evaluación independiente de ecuaciones deterministas y estocásticas. | Se verificaron 2,000 actualizaciones con diferencia máxima de 0. La reproducción estocástica completa quedó pendiente por falta de incrementos brownianos originales. |
| **Tr4** | Verificación de balances matemáticos y convergencia mediante refinamiento de RK4. | Consistencia numérica comprobada. No se demostró equivalencia directa de la formulación revisada con MATLAB. |
| **Tr6** | Balances matemáticos, reducción bajo condiciones específicas y regresiones numéricas. | Pruebas de consistencia y reproducibilidad en Python satisfactorias; comparación directa con MATLAB pendiente. |
| **Tr8** | Balances, comparación con Tr6 sin vacunación masculina y regresiones numéricas. | Equivalencia con Tr6 en los escenarios evaluados, con diferencia máxima de 0. No se demostró equivalencia directa con MATLAB. |

### 3.3. Métodos numéricos

Se conservaron RK4 y Euler–Maruyama para sus aplicaciones correspondientes y posteriormente se incorporó `solve_ivp/LSODA` para la integración determinista.

La transición de `odeint/LSODA` a `solve_ivp/LSODA` se verificó en **13 configuraciones**, obteniendo una diferencia máxima de \(8.23\times10^{-9}\).

Asimismo, se reprodujeron exactamente **49 referencias numéricas de Tr6/Tr8** generadas previamente en Python mediante RK4.

Estas pruebas respaldan la reproducibilidad numérica de las implementaciones evaluadas, pero no constituyen comparaciones directas con MATLAB ni validaciones epidemiológicas.

## 4. Conservación de las versiones originales

Las formulaciones MATLAB y las referencias numéricas utilizadas durante la migración se conservan como antecedentes históricos.

La documentación técnica y las evidencias de esta etapa permanecen en `Archivo_docs/`, mientras que las implementaciones científicas se encuentran en `src/hpv/` y los resultados en `results/`.

Las referencias históricas permiten consultar las formulaciones iniciales y recuperar comparaciones cuando exista una duda específica.

## 5. Desarrollo posterior en Python

Se adoptó Python como entorno principal para continuar el desarrollo científico de los modelos, incluyendo:

- Modificación de ecuaciones y supuestos epidemiológicos.
- Revisión de parámetros y estimación de CI.
- Calibración y reconstrucción retrospectiva.
- Evaluación de estrategias de vacunación.
- Análisis matemático y control óptimo.

**La coincidencia con MATLAB deja de ser un requisito para las formulaciones científicas modificadas.** Estas deberán validarse conforme a sus propias ecuaciones, hipótesis, propiedades matemáticas y objetivos científicos.

Las comparaciones con MATLAB se reservarán para migraciones de formulaciones equivalentes o dudas concretas que las justifiquen.

## 6. Conclusión

La migración permitió establecer una base funcional y verificable en Python para los modelos Tr0, Tr4, Tr6 y Tr8. Se comprobó la fidelidad de la parametrización compartida, la equivalencia parcial de Tr0 y la consistencia matemática y reproducibilidad numérica de las formulaciones revisadas.

Las versiones MATLAB y las evidencias de migración se conservarán como referencias históricas, mientras que **el desarrollo, la simulación y la validación científica posteriores se realizarán en Python**, sin exigir equivalencia con formulaciones originales que hayan sido modificadas.

## 7. Ubicación de los archivos
| Fuente principal | Secciones o contenido pertinente |
|---|---|
| [Archivo_docs/migration_fidelity_audit.md](<G:/Mi unidad/4 - Simulación/Python_HPV/Archivo_docs/migration_fidelity_audit.md>) | «Cobertura», «Cambio autorizado de nombres» y «Discrepancias originales preservadas»: alcance y resultados de la parametrización compartida. |
| [Archivo_docs/tr0_migration.md](<G:/Mi unidad/4 - Simulación/Python_HPV/Archivo_docs/tr0_migration.md>) | «Construcción de parámetros y condiciones iniciales», «Integración, escenarios y aleatoriedad» y «Pruebas y alcance real de la equivalencia»: los 14 casos, errores y limitación estocástica. |
| [Archivo_docs/tr0_diagnostics.md](<G:/Mi unidad/4 - Simulación/Python_HPV/Archivo_docs/tr0_diagnostics.md>) | «Referencias y resultados numéricos» y tabla «Qué se verificó y qué permanece pendiente»: `R0`, mortalidad, métricas e incidencia anual. |
| [Archivo_docs/tr4_formulation.md](<G:/Mi unidad/4 - Simulación/Python_HPV/Archivo_docs/tr4_formulation.md>) | «Parámetros y unidades», «Condiciones históricas separadas», «Verificación» y «Primera simulación determinista»: correcciones y ausencia de referencia MATLAB independiente. |
| [Archivo_docs/tr6_formulation.md](<G:/Mi unidad/4 - Simulación/Python_HPV/Archivo_docs/tr6_formulation.md>) | «Ecuaciones propias», «Selección explícita de omega» y «Pruebas y límites de validación». |
| [Archivo_docs/tr8_formulation.md](<G:/Mi unidad/4 - Simulación/Python_HPV/Archivo_docs/tr8_formulation.md>) | «Condiciones iniciales masculinas», «Pruebas y límites de equivalencia» y «Primera simulación determinista». |
| [Archivo_docs/test_separation_2C_2026-11-03/informe.md](<G:/Mi unidad/4 - Simulación/Python_HPV/Archivo_docs/test_separation_2C_2026-11-03/informe.md>) | Secciones 2–6: escenarios, tabla de 49 regresiones, equivalencia Tr6–Tr8 y contratos matemáticos. |
| [Archivo_docs/solve_ivp_lsoda_validation.md](<G:/Mi unidad/4 - Simulación/Python_HPV/Archivo_docs/solve_ivp_lsoda_validation.md>) y [tabla comparativa](<G:/Mi unidad/4 - Simulación/Python_HPV/Archivo_docs/solve_ivp_lsoda_comparison.md>) | «Comparación de las 13 configuraciones» y «Resultado final de las ejecuciones»: diferencias entre interfaces y criterios numéricos. |
| [Archivo_docs/waning_scientific_corrections.md](<G:/Mi unidad/4 - Simulación/Python_HPV/Archivo_docs/waning_scientific_corrections.md>) | «Referencias reales de MATLAB»: ejecución R2021a y alcance limitado a anticuerpos. |