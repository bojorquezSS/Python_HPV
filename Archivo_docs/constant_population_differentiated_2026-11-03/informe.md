# Tercer modo demográfico: constant_population_differentiated

Fecha: 03/11/2026. Se incorporó `constant_population_differentiated` a Tr4, Tr6 y Tr8. Los modos `original` y `constant_population` conservan exactamente sus trayectorias anteriores. `original` continúa siendo el valor predeterminado.

La nueva formulación conserva población mediante ingresos compensatorios y mantiene las tasas originales df, dm y d, incluido el egreso diferenciado de CC. No se modificaron Tr0, datos centrales, parámetros originales, CI, vacunación, omega ni los resultados anteriores. No se implementaron mínimos cuadrados, control óptimo ni nuevos cálculos de R0.

## 1. Tres formulaciones independientes

Definiciones comunes:

\[
N_f=S_f+V_f+I_f+L+H+C_f.
\]

Tr4 y Tr6 usan Nm=Sm+Im; Tr8 usa Nm=Sm+Vm+Im. Los estados femeninos sin CC suman Nf−Cf.

Las tasas originales siguen siendo df=Of+mf−mC, dm=Om+mm y d=(mfAs−mCAs)+muC. Se obtienen de la parametrización central existente, sin sustituirla por otra estimación.

| Modo | Ingreso femenino efectivo | Ingreso masculino efectivo | Egreso efectivo de Cf |
|---|---|---|---|
| original | Af original | Am original | d |
| constant_population | df Nf | dm Nm | df |
| constant_population_differentiated | df(Nf−Cf)+d Cf | dm Nm | d |

En `original`:

\[
\dot N_f=A_f-d_f(N_f-C_f)-dC_f,\qquad \dot N_m=A_m-d_mN_m.
\]

En `constant_population`:

\[
\dot N_f=d_fN_f-d_fN_f=0,\qquad \dot N_m=d_mN_m-d_mN_m=0.
\]

En `constant_population_differentiated`:

\[
\begin{aligned}
\dot N_f&=\underbrace{d_f(N_f-C_f)+dC_f}_{A_{f,eff}}-d_f(N_f-C_f)-dC_f=0,\\
\dot N_m&=\underbrace{d_mN_m}_{A_{m,eff}}-d_mN_m=0.
\end{aligned}
\]

El modo nuevo conserva cada total inicial, incluso si es distinto de 1. No impone N=1 por recortes ni normalización posterior. La conservación exacta tampoco produce oscilaciones reales: las pequeñas variaciones numéricas son de redondeo.

La ecuación de CC en el nuevo modo es exactamente la original:

\[
\dot C_f=PrC\,H-dC_f.
\]

No se agrega Of ni df a Cf. Las mujeres permanecen en este compartimento según el supuesto original, incluso después de los 49 años. La vacunación, la recuperación, la progresión, las regresiones y la pérdida de protección mantienen sus flujos y cancelaciones internas.

## 2. Implementación

La función [effective_demography](../../src/hpv/models/demography.py) conserva su interfaz previa y añade `Cf` como argumento opcional por nombre. El tercer modo exige que se proporcione Cf; omitirlo produce ValueError, evitando una compensación incompleta silenciosa. Los otros dos modos no cambian sus operaciones.

Los tres módulos de ecuaciones entregan a esa función los totales y Cf del **estado actual**. Sus módulos de simulación ya propagan el modo a las evaluaciones de RHS, incluidas las etapas intermedias de RK4. No se almacenan entradas calculadas solo a partir de las CI. Las validaciones y los CSV de demografía efectiva también reciben Cf del estado correspondiente.

No se duplicaron modelos ni se añadieron campos a las series centrales. Los parámetros originales permanecen separados del modo seleccionado y de los valores efectivos. La selección se registra en `SimulationResult.demography_mode`, en `validation.json`, en sus validaciones por paso y en la configuración de cada ejemplo. Los resultados se organizan por modelo, caso y modo.

Los ejemplos reconocen automáticamente las tres opciones mediante el selector compartido. Ejemplo de Tr8 con vacunación masculina:

```powershell
.venv/Scripts/python.exe -B examples/tr8_deterministic.py --demography-mode constant_population_differentiated --case 4 --omega-group A16 --omega-alpha 0.01 --omega-variant central --omega-source group --output docs/my_tr8_differentiated
```

Para Tr4 no se requieren argumentos de omega; Tr6 conserva los cuatro criterios explícitos. Cambiar el argumento a `original` o `constant_population` selecciona esos modos. Omitirlo selecciona `original`. Los destinos deben estar vacíos o no existir; no se sobrescriben ejecuciones anteriores.

La comparación sistemática se ejecutó con:

```powershell
.venv/Scripts/python.exe -B examples/compare_demography_modes.py --output docs/constant_population_differentiated_2026-11-03/simulations
```

Para repetir, usar otro destino: esta carpeta ya contiene resultados.

## 3. Escenarios y conservación

Se conservaron los cuatro escenarios anteriores: Tr4/0, Tr6/0, Tr8/0 y Tr8/4. Todos abarcan 2016–2040 y usan las CI centrales, el calendario `historical_then_fixed` y los modos de beta calculada existentes. Tr6/Tr8 mantienen omega A16, alpha=0,01, central, group (0,10302999672324445 año⁻¹). No se modificó ninguna tasa de vacunación, transmisión, progresión o pérdida de protección.

Se ejecutaron los tres modos con h=0,1, 0,05 y 0,025 años: **36 simulaciones principales**. El ejemplo Tr8/0 conserva además la comprobación de reducción dinámica a Tr6.

| Verificación | Resultado |
|---|---|
| Regresión de original | Diferencia máxima de estados 0,0 en los cuatro escenarios y tres pasos |
| Regresión de constant_population | Diferencia máxima de estados 0,0 contra la comparación anterior, en los cuatro escenarios y tres pasos |
| Nuevo modo: máximo cambio femenino respecto al total inicial | 1,887379141862766e−15 |
| Nuevo modo: máximo cambio masculino respecto al total inicial | 1,5543122344752192e−15 |
| Nuevo modo: máximo residuo algebraico femenino | 1,0223010047001602e−15 |
| Nuevo modo: máximo residuo algebraico masculino | 5,453536927602087e−17 |
| Estados almacenados negativos / no finitos | 0 / 0 en las 36 simulaciones |

Los residuos se calculan como suma de derivadas menos el balance demográfico esperado. En el nuevo modo ese balance es cero algebraicamente; su evaluación en coma flotante puede tener redondeo. Las pruebas verifican también directamente la suma de derivadas, la igualdad exacta de df,dm,d con los valores originales y el uso del Cf de cada subpaso. No se adopta una tolerancia porcentual poblacional ni se interpretan residuos algebraicos como error global del integrador.

Las [métricas completas](conservation_metrics.md) y [CSV](conservation_metrics.csv) incluyen todos los pasos y modos. [convergence.csv](convergence.csv) muestra que la diferencia máxima entre compartimentos disminuye aproximadamente de 1,10e−4–1,20e−4 a 5,83e−6–6,30e−6 al refinar h=0,1/0,05 a h=0,05/0,025 en los modos conservativos. La conservación de los totales a nivel de redondeo no implica que cada compartimento sea independiente del paso.

En el modo abierto permanecen los máximos próximos a 1,06996 y 1,09896 y los totales finales aproximados 1,05061 y 1,07715. Ambos modos conservativos mantienen los totales iniciales en 1. Las trayectorias de HPV y CC siguen pudiendo cambiar: no hay conservación de cada compartimento individual.

## 4. Comparación de Cf en 2040

Valores normalizados, h=0,025 años:

| Modelo/caso | original | constant_population | constant_population_differentiated |
|---|---:|---:|---:|
| Tr4/0 | 0,00135335862679 | 0,00720985774760 | 0,00135325148227 |
| Tr6/0 | 0,00135543850809 | 0,00721541210695 | 0,00135536781743 |
| Tr8/0 | 0,00135543850809 | 0,00721541210695 | 0,00135536781743 |
| Tr8/4 | 0,00135355731608 | 0,00721207069115 | 0,00135350615053 |

Cf del nuevo modo difiere del original en aproximadamente −1,07e−7, −7,07e−8, −7,07e−8 y −5,12e−8, respectivamente. Sus diferencias relativas absolutas son aproximadamente 7,92e−5, 5,22e−5, 5,22e−5 y 3,78e−5 como fracciones (no porcentajes).

Mantener d evita el aumento de Cf que produce sustituirlo por df en la variante simplificada; las curvas original y diferenciada son casi superpuestas en las figuras. No son exactamente iguales: el reclutamiento compensatorio cambia los susceptibles, la transmisión acoplada y la entrada futura a CC. Esta cercanía en los escenarios evaluados no demuestra superioridad epidemiológica ni garantiza cercanía en otros escenarios.

![Cf en Tr4](simulations/tr4_case_0/cancer.png)

![Cf en Tr6](simulations/tr6_case_0/cancer.png)

![Cf en Tr8 caso 0](simulations/tr8_case_0/cancer.png)

![Cf en Tr8 caso 4](simulations/tr8_case_4/cancer.png)

## 5. Otros compartimentos y diferencias exportadas

Los [estados finales completos](final_states.md) permiten comparar todos los compartimentos. Ejemplos del nuevo modo frente a `original`, al finalizar 2040:

- Tr4/0: Sf disminuye 0,022913; Vf disminuye 0,027697. If,L,H difieren en cantidades absolutas menores que 7e−9; Im disminuye aproximadamente 4,77e−8.
- Tr6/0 y Tr8/0: Sf disminuye aproximadamente 0,045837 y Vf 0,004770; los estados compartidos coinciden entre ambos modelos porque no hay vacunación masculina en el caso 0. Vm permanece cero en Tr8/0.
- Tr8/4: Sf disminuye aproximadamente 0,004622; Vf 0,045986; Sm 0,022900 y Vm 0,054251. Im disminuye aproximadamente 1,16e−8. La diferencia relativa de Im ronda 1,52 %, aunque su cantidad absoluta final es muy pequeña; esto ilustra por qué se exportan ambas clases de diferencia.

Estas son diferencias entre trayectorias con distintas entradas demográficas, no efectos de cambios en vacunas o parámetros epidemiológicos. Respecto a la variante simplificada, conservar d reduce Cf y deja una distribución distinta de los estados restantes. Las tasas de egreso masculino son iguales en ambos modos conservativos, pero la distribución Sm/Vm/Im puede diferir por la transmisión acoplada al estado femenino.

Cada carpeta de escenario contiene:

| Archivo | Contenido |
|---|---|
| `<modo>/states_dt_0.1.csv`, `states_dt_0.05.csv`, `states_dt_0.025.csv` | Todos los compartimentos en los tres pasos |
| `<modo>/population_totals.csv` | Nf,Nm y desviaciones respecto a Nf0,Nm0, con h=0,025 |
| `<modo>/effective_demography.csv` | Af,Am,d originales; df,dm; Af,Am,d efectivos, con h=0,05 |
| `<modo>/parameters.csv` | Parámetros de transmisión, vacunación y pérdida de protección exportados por cada ejemplo |
| `final_values.csv` | Valores finales de cada estado y de los totales por modo |
| `pairwise_final.csv` | Diferencias finales firmadas, absolutas y relativas entre cada par de modos |
| `<comparado>_minus_<referencia>.csv` | Diferencias de todos los estados y totales en cada fecha, con h=0,025 |
| `totals.png/svg`, `deviations.png/svg` | Totales y cambios respecto al inicio |
| `compartments.png/svg`, `all_compartments.png/svg` | Comparación de estados principales y de todos los compartimentos |
| `cancer.png/svg`, `effective_demography.png/svg` | Cf y series de los cinco parámetros efectivos solicitados |

La diferencia relativa es valor absoluto de la diferencia dividido por valor absoluto de la referencia. Si ambos valores son cero se registra 0 por convención. Si la referencia es cero y el comparado no, se marca como no definida (`relative_defined=0` y NaN en series; celda relativa vacía en el CSV final). No se introduce epsilon para fabricar una razón. Los NaN de estas comparaciones no son estados no finitos de las simulaciones.

![Totales Tr8 caso 4](simulations/tr8_case_4/totals.png)

![Desviaciones Tr8 caso 4](simulations/tr8_case_4/deviations.png)

![Todos los compartimentos Tr8 caso 4](simulations/tr8_case_4/all_compartments.png)

Las figuras y CSV equivalentes se encuentran en las carpetas [Tr4/0](simulations/tr4_case_0/), [Tr6/0](simulations/tr6_case_0/), [Tr8/0](simulations/tr8_case_0/) y [Tr8/4](simulations/tr8_case_4/).

## 6. Pruebas y clasificación de fallos

Antes de modificar código se ejecutó la suite completa: **348 pruebas, 26 fallos y 0 errores**. Después del cambio: **354 pruebas, 26 fallos y 0 errores**. La secuencia completa de identificadores de fallo es idéntica, sin fallos nuevos ni resueltos. Los registros están en [baseline_tests.log](baseline_tests.log), [full_tests.log](full_tests.log) y sus JSON correspondientes.

Los fallos previos incluyen discrepancias de referencias MATLAB, hashes históricos, comentarios y AST de utilidades. No se modificaron pruebas históricas para aprobarlos. Esta comparación de identificadores no convierte la suite general en aprobada; conserva explícitamente sus limitaciones previas.

Las pruebas focalizadas pasaron: **32 pruebas, 0 fallos y 0 errores**, incluyendo siete pruebas previas de modos, seis nuevas y 19 pruebas existentes de simulación. [focused_tests.log](focused_tests.log) y [focused_tests.json](focused_tests.json) guardan el resultado.

Las seis pruebas nuevas verifican tasas originales e ingresos ponderados, ecuación intacta de Cf, cancelación de transferencias, rechazo de Cf ausente, conservación con totales no unitarios, Cf variable en subpasos RK4, selección CLI, regresión exacta de ambos modos anteriores en todos los escenarios y pasos, finitud, no negatividad, metadatos y definición de diferencias relativas con referencia cero.

Se actualizó únicamente la prueba de linaje del selector anterior para comprobar una cadena de revisión explícita: huella anterior → nueva huella, sin reemplazar el registro previo. El nuevo registro se guarda en `tests/fixtures/constant_population_differentiated/source_lineage.json`. No se relajaron las comprobaciones de estados ni se cambiaron archivos de referencia.

Comandos de reproducción focalizada, desde la raíz:

```powershell
.venv/Scripts/python.exe -B -m unittest discover -s tests -p test_demography_differentiated.py -v
.venv/Scripts/python.exe -B -m unittest discover -s tests -p test_demography_modes.py -v
.venv/Scripts/python.exe -B -m unittest discover -s tests -p "test_tr*_simulation.py" -v
.venv/Scripts/python.exe -B -m unittest discover -s tests -v
```

## 7. Archivos modificados, creados e integridad

Se modificaron 12 archivos existentes:

- `src/hpv/models/demography.py`: tercer modo y argumento Cf.
- `src/hpv/models/tr4/equations.py`, `tr6/equations.py`, `tr8/equations.py`: entrega del Cf actual a la función compartida.
- Los tres `simulation.py`: Cf actual en el balance de validación.
- `examples/tr4_deterministic.py`, `tr6_deterministic.py`, `tr8_deterministic.py`: Cf actual en la exportación demográfica.
- `examples/compare_demography_modes.py`: ejecución y comparación de los tres modos.
- `tests/test_demography_modes.py`: cadena de linaje autorizada, preservando la prueba anterior.

Se crearon `tests/test_demography_differentiated.py`, el registro nuevo de linaje y esta carpeta de informe, métricas, registros y simulaciones. `summarize.py` resume los resultados guardados y verifica integridad; rechaza sobrescribir sus salidas.

Se compararon las huellas de **627 archivos existentes**: únicamente cambiaron los 12 enumerados; **615 permanecieron intactos**. [before_sha256.json](before_sha256.json) y [integrity.json](integrity.json) documentan la comprobación. Tr0, datos centrales, parámetros, constructores de CI, adaptadores y todos los documentos, resultados y fixtures anteriores permanecen intactos. Los archivos nuevos no sustituyen comparaciones anteriores.

## 8. Interpretación epidemiológica y tareas pendientes

El nuevo modo mantiene la mortalidad diferenciada de CC y su permanencia después de 49 años, pero transforma el ingreso en un mecanismo de reemplazo instantáneo. Af efectivo aumenta cuando aumenta el egreso ponderado de CC; no debe interpretarse como el flujo observado de mujeres que cumplen 15 años. El ingreso masculino es igualmente compensatorio.

Conservar Nf no resuelve su mezcla original de edades: los estados femeninos sin CC y Cf no representan necesariamente el mismo intervalo etario. También siguen pendientes la validez de tasas poblacionales como riesgos por compartimento, la exposición de GLOBOCAN y la coherencia de la escala normalizada. La conservación matemática no acredita superioridad epidemiológica de un modo.

Antes de mínimos cuadrados deben fijarse el modo, la escala de observaciones y la interpretación de Cf y sus defunciones. Antes de estudiar equilibrio y R0 habrá que distinguir coeficientes congelados de trayectorias no autónomas y revisar las derivadas del ingreso dependiente del estado. La igualdad de tasas de egreso con `original` no garantiza igualdad del equilibrio o R0: el mecanismo de reclutamiento cambió. No se calculó R0 ni se implementó reconstrucción retrospectiva o control óptimo.
