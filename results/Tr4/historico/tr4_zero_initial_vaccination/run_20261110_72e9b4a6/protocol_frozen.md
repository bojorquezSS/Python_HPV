# Tr4: revisión del contrato con vacunación inicial nula

Fecha: 10 de noviembre de 2026. Estado: **revisión científica; implementación y calibración pendientes de autorización separada**.

## 1. Decisión y alcance

La decisión de la investigadora para una futura calibración retrospectiva es **Vf(2016)=0 al inicio del año**. La vacunación empieza durante 2016 mediante la tasa anual ya autorizada. Antes de 2016 se establece kf=0.

Esta decisión cambia una condición científica inicial, no las ocho ecuaciones de Tr4 ni el calendario de vacunación de 2016–2023. La primera referencia es M1-B temporal, con nueve parámetros; M3 se mantiene como comparación histórica, sin reajuste. Las CI estimables deben volver a estimarse junto con transmisión y progresiones: los valores óptimos archivados no se convierten en CI obligatorias del nuevo experimento.

La implementación actual todavía contiene y utiliza Vf0=0.027775595742206824. **No se ha cambiado ese valor en código, configuraciones, pruebas ni archivos históricos.** El contrato corregido de este documento es prospectivo; no describe cómo se realizaron M1-B y M3.

Se hicieron lecturas de código y archivos archivados, búsqueda textual y aritmética del estado inicial. **No se importaron módulos del modelo para ejecutarlos, ni se realizaron simulaciones, optimizaciones, calibraciones o pruebas que integren ecuaciones. No se generaron figuras nuevas.** El único archivo creado en esta tarea es este informe.

## 2. Auditoría de procedencia y propagación de Vf0

### 2.1 De dónde procede el valor

El valor no procede de una estimación de M1-B o M3. La función central `calculate_initial_conditions` construye:

\[
V_{f0}^{central}=\frac{P15\_19_f(2016)/5}{Nf_{datos}(2016)}\,0.83
=0.027775595742206824.
\]

`COVERAGE_2012=0.83` se interpreta en los comentarios históricos como cobertura completa en 2012 de una cohorte que alcanza 15 años en 2016, con referencia local R521. La división por cinco aproxima una sola edad a partir del quinquenio. Se trata de un **stock inicial de vacunadas previas**, diferente del flujo anual posterior de vacunación `k_eff·Sf`. La fórmula y su referencia se conservan como procedencia histórica, sin declararlas una medición exacta de prevalencia vacunal de toda la población.

Existe además una segunda vía: el número completo está escrito como valor predeterminado de `Conditioning.vf0` tanto en `joint_temporal_calibration.py` como en `time_varying_beta_calibration.py`. A su vez, `joint_temporal_calibration.prepare_inputs` vuelve a calcularlo desde los datos demográficos y `constants['initial_conditions']['coverage']`. Por ello, **cambiar sólo uno de los valores predeterminados no garantiza un experimento con Vf0=0**.

### 2.2 Definiciones y consumidores activos

Las ubicaciones siguientes distinguen origen, valor predeterminado, configuración efectiva y consumo. Las coincidencias repetidas de un mismo estado en CSV o copias de procedencia se agrupan por familia; no representan estimaciones adicionales.

| Capa | Archivo o ubicación | Uso y consecuencia para una implementación futura |
|---|---|---|
| Supuesto central | [`parameters/initial_conditions.py`](../src/hpv/parameters/initial_conditions.py), líneas 38, 54, 80–93 | Define cobertura preliminar, calcula vaccinated_f y publica CI_Vf; los susceptibles centrales descuentan ese stock |
| Entrada centralizada | [`data/inputs.py`](../src/hpv/data/inputs.py), bloque initial_defaults | Recupera los predeterminados de la función central y los incorpora a constants.initial_conditions |
| Recálculo central | [`data/recalculate.py`](../src/hpv/data/recalculate.py), llamada a calculate_initial_conditions | Propaga esos supuestos a CalculatedDataset.initial_conditions; cambiar globalmente la cobertura afectaría consumidores ajenos al nuevo contraste |
| Trazabilidad | [`data/provenance.py`](../src/hpv/data/provenance.py), registro de initial_conditions.coverage | Conserva el origen 0.83/R521/2012; no es una autorización para reinterpretar los experimentos anteriores |
| Adaptador de Tr4 | [`tr4/initial_conditions.py`](../src/hpv/models/tr4/initial_conditions.py), initial_conditions | Lee CI_Vf central, forma los ocho estados y obtiene Sf por balance |
| Simulación general | [`tr4/simulation.py`](../src/hpv/models/tr4/simulation.py), simulate | Recibe un objeto de CI; utiliza su estado inicial sin forzar Vf=0. No es el calibrador M1-B |
| Betas centrales derivadas | [`tr4/parameters.py`](../src/hpv/models/tr4/parameters.py), calculate_beta_for_tr4 | Usa el estado central, incluido Vf, para cocientes derivados de incidencias. **Esta vía no debe convertirse en la fuente de betas del nuevo ajuste** |
| Calibrador M0 | [`joint_temporal_calibration.py`](../src/hpv/models/tr4/joint_temporal_calibration.py), Conditioning, prepare_inputs, initial_state, encode/decode | Valor predeterminado y recálculo explícito; interviene en el balance y la parametrización del simplex |
| Calibrador M1 | [`time_varying_beta_calibration.py`](../src/hpv/models/tr4/time_varying_beta_calibration.py), Conditioning e initial_state/encode/decode | Duplica el predeterminado; reutiliza prepare_inputs de M0 y transmite el condicionante a estados, integración y diagnósticos |
| M1 ponderado A/B | [`temporal_weighted_calibration.py`](../src/hpv/models/tr4/temporal_weighted_calibration.py), prepare_inputs, simulate, Evaluator | Hereda old.conditioning desde M0; entrega el mismo condicionante a los dos proveedores temporales y a los nueve parámetros de M1 |
| M3 | [`time_varying_progression_calibration.py`](../src/hpv/models/tr4/time_varying_progression_calibration.py), prepare_inputs e initial_state | Reutiliza las entradas ponderadas y el estado de M1. Sus verificaciones de contrato y copias de referencia contienen el condicionante anterior; no se alteran |
| Otras etapas Tr4 | stage2_diagnostics.py, stage2_discrepancy_diagnostics.py, stage2_pl_calibration.py, stage2_joint_least_squares.py y stage2_constrained_calibration.py | Utilizan referencias centrales o configuraciones congeladas. Algunas fijan Vf, otras exploran CI; no todas estimaron el mismo vector ni fijaron el mismo stock |
| Calibración de once parámetros | constant_progression_calibration.py | Vf0 figura entre los parámetros libres; la referencia central puede aparecer como semilla o evaluación, sin ser necesariamente el valor seleccionado |
| Consumidores compartidos | tr6/initial_conditions.py, tr8/initial_conditions.py y sus cálculos de betas | Leen las CI centrales. Este alcance compartido es una razón para no cambiar defaults o cobertura global como atajo para el nuevo experimento |

El estado y los condicionantes se propagan también a los informes `joint_temporal_report.py`, `time_varying_beta_report.py`, `temporal_weighted_report.py`, `time_varying_progression_report.py` y a sus exportaciones. Los ejemplos `tr4_vaccination_quinquennial_study.py`, `tr4_vaccination_population_validation.py`, `tr4_vaccination_scientific_audit.py` y los informes de etapas 2 consumen referencias centrales o archivadas. Las auditorías de artefactos M0/M1/A-B/M3 y `audit_tr4_epidemiological_plausibility.py` comparan resultados con esos contratos; no deben actualizarse para hacer que un resultado antiguo aparente haber usado cero.

Las pruebas `test_progression.py`, `test_initial_conditions_reorganization.py`, `test_centralized_data.py`, `test_tr4_joint_temporal_calibration.py`, `test_tr4_constant_progression.py` y `test_tr6.py` verifican distintas partes de estas rutas. Los árboles `tests/fixtures/**/before*`, los snapshots y los informes de migración conservan implementaciones antiguas. Son evidencia y regresiones históricas, no puntos que deban reemplazarse en bloque.

**Conclusión de implementación, todavía sin ejecutar:** el experimento nuevo necesita una entrada explícita de condicionamiento con vf0=0 que llegue coherentemente a todas sus funciones. No basta con cambiar el campo del archivo final, restar Vf de una curva guardada, editar sólo Conditioning o sustituir globalmente la cobertura central por cero. También debe impedirse la reutilización de cachés de otro condicionamiento.

### 2.3 Experimentos y archivos dependientes

| Familia histórica | Dependencia identificada | Tratamiento |
|---|---|---|
| `results/tr4_joint_calibration/run_20261109_1c0e0fe1/` | M0 con Vf0 condicionado; aparece en configuración, CI, estado inicial denso y diagnósticos | Conservar original y documentos congelados |
| `results/tr4_time_varying_beta/run_20261109_96a35f13/` | Primer M1 con el mismo stock condicionado; también figura en selected_solution, copias de protocolo e informes | No relabelar como vacunación inicial nula |
| `results/tr4_temporal_weighted_calibration/run_20261109_76b69df2/` | common_configuration y ambos brazos A_uniform/B_temporal heredan el stock; configurations, initial_conditions, trajectories, boundary_states y scientific_diagnostics lo conservan | **B_temporal es la referencia principal** de esta revisión; A_uniform no es el nuevo control |
| `results/tr4_time_varying_progression/run_20261109_5a73c9e1/` | M3, execution_contract y copia M1_B_reference contienen el mismo condicionante | Conservar M3 y su referencia; no reajustarlos |
| `results/tr4_stage2_initial_conditions`, `tr4_stage2_discrepancy`, `tr4_stage2_pl_calibration`, `tr4_stage2_joint_least_squares`, `tr4_stage2_constrained_calibration` | El valor central aparece como referencia o stock fijo según el diseño de cada etapa | No afirmar que toda CI de estas familias fue libre ni que toda solución utilizó exactamente esa referencia |
| `results/tr4_constant_progression_calibration/run_20261105/` y auditorías vacúnales | Referencias y evaluaciones previas contienen el valor, pero Vf fue estimable en el experimento de once parámetros | Distinguir referencia de solución seleccionada |
| `results/tr4_vaccination_quinquennial_study/study_20261109/`, `tr4_vaccination_population_selector/validation_20261109/` y auditorías de plausibilidad | Estudios, validaciones y tablas derivados de esas entradas o de estados congelados | Conservar su significado y procedencia |
| `docs/tr4_figures`, validaciones centrales, `constant_population*` y `baseline_tr6_tr8_2026-11-03` | Exportaciones y configuraciones de simulaciones con las CI de su momento | No modificar imágenes, snapshots, copias de fuentes o resultados de Tr6/Tr8 |

Los protocolos y documentos anteriores, incluido el [análisis de reconstrucción histórica](tr4_historical_reconstruction_feasibility.md), contienen el valor como descripción de lo realizado o como blanco entonces considerado. No se sobrescriben. La decisión nueva resuelve el problema de Vf para un estado de enlace **futuro** con cero; no convierte retrospectivamente los estados viejos en resultados de ese contrato.

La inspección es de código y artefactos textuales. No se ejecutaron ejemplos ni se cargaron simulaciones binarias para producir trayectorias nuevas. Una coincidencia textual en un archivo de referencia no se interpreta como prueba de que su solución seleccionada mantuviera fijo Vf.

## 3. Contrato corregido de condiciones iniciales y calendario

### 3.1 Estado de 2016 y parámetros estimables

La familia candidata sigue siendo M1 con **nueve parámetros**:

\[
\theta=(I_{f0},L_0,H_0,\beta_{f,1},\beta_{m,1},a_2,P_L,P_H,P_{rC}).
\]

El estado nuevo deberá construirse como

\[
x_0^{nuevo}(\theta)=
(1-C_{f0}-I_{f0}-L_0-H_0,\ 0,\ I_{f0},L_0,H_0,C_{f0},\ 1-I_{m0},I_{m0}).
\]

| Componente | Condición del contrato propuesto |
|---|---|
| Vf0 | Fijado científicamente en cero; no estimable |
| If0, L0, H0 | Estimables conjuntamente; no fijados a óptimos archivados ni a referencias bibliográficas |
| Cf0 | Conserva inicialmente su condición externa, con referencia común 0.000318 |
| Im0 | Conserva inicialmente su condición externa, con referencia común 0.05 |
| Sf0, Sm0 | Derivados por balance; no se estiman como coordenadas independientes |

Cf0 e Im0 se mantienen para aislar el cambio vacunal, **por su condición de referencias externas del contrato comparado**, no porque un óptimo archivado los haya demostrado. Su incertidumbre permanece. Liberarlos o cambiarlos en este contraste introduciría otra modificación científica y, en el primer caso, nuevos parámetros; queda fuera de esta propuesta.

Se exige no negatividad, `If0+L0+H0≤1−Cf0`, balances por sexo y tasas/factor no negativos. La masa disponible para distribuir entre Sf, If, L y H cambia de `R_antiguo=0.9719064042577932` a `R_nuevo=0.999682`. Es una consecuencia necesaria del balance al retirar Vf, no un relajamiento adicional elegido después del ajuste.

La transmisión mantiene los bloques 2016–2018 y 2019–2023, con `beta_f,2=a2·beta_f,1` y `beta_m,2=a2·beta_m,1`. PL, PH y PrC permanecen constantes en el periodo, pero estimables. No se añade b2 ni otro parámetro de M3.

### 3.2 Inicio exacto de vacunación

Con t=0 al inicio de 2016:

\[
k_f(t)=0\quad(t<0),\qquad
k_f(t)=k_{eff,2016}\quad(0\le t<1),
\]

y los años siguientes usan sus nodos archivados, con el extremo de integración anual evaluado con el parámetro del propio año. Para el calibrador, t<0 queda fuera del horizonte de integración; declarar kf=0 allí no autoriza una reconstrucción ni la extrapolación de otras tasas.

La inspección de `time_varying_beta_calibration.simulate` verifica el orden actual: primero construye el estado, después inicia el bucle anual; para 2016 integra de `start=0` a `end=1`, con cuatro acumuladores inicialmente nulos, y suministra `year_index=0` al proveedor de parámetros. No hay una integración previa de vacunación que prepare el estado inicial. **El calendario de integración ya comienza en 2016; el stock previo procede de la fórmula de CI, no de un desplazamiento del primer intervalo.**

Los nodos que se conservarán son:

| Año | k_eff, años⁻¹ |
|---|---:|
| 2016 | 0.6877762806122891 |
| 2017 | 0.8037068459460981 |
| 2018 | 0.7333816969736046 |
| 2019 | 0.5708378909834572 |
| 2020 | 0.01914744382202518 |
| 2021 | 0.0007177812994202886 |
| 2022 | 0.10315821087998037 |
| 2023 | 0.13493323870478027 |

La ponderación quinquenal sigue aplicándose una sola vez. La eficacia 0.93 interviene en infección residual desde Vf, sin volver a multiplicar por ella el calendario. Se mantienen los cierres demográficos de los proveedores 2016–2021 y 2022–2023, incluido el cierre de 2021; esos nombres técnicos no constituyen una partición estadística.

En el nuevo estado `Vf(0)=0`, pero

\[
V_f'(0^+)=k_{eff,2016}S_f(0)>0
\]

si Sf0>0. El stock aumenta de forma continua durante el año; no se aplica una cobertura completa, un pulso ni una corrección retroactiva en t=0.

## 4. Consecuencias: lo demostrado y lo pendiente

### 4.1 Comparación algebraica con los demás valores congelados

Sean `v*=0.027775595742206824` y `E0=Sf0+(1−eV)Vf0`. Para estudiar sólo el instante inicial, manteniendo If0/L0/H0/Cf0/Im0, betas y todas las tasas iguales, se obtiene:

\[
\Delta S_{f0}=v^*,\qquad
\Delta E_0=e_Vv^*=0.025831304040252346,
\]
\[
\Delta q_f(0)=\lambda_f(0)e_Vv^*,\qquad
\lambda_f(0)=\beta_{f,1}I_{m0}/N_{m0}.
\]

La fuerza inicial lambda_f no cambia en este contraste; cambia la cantidad femenina expuesta a esa fuerza. Tampoco cambian inicialmente lambda_m ni qL, qH y qC bajo los demás valores congelados.

Como ejemplo **puramente algebraico** usando M1-B archivado:

| Magnitud inicial | Valor archivado | Si sólo se retira Vf y se cierra Sf |
|---|---:|---:|
| Vf0 | 0.027775595742206824 | 0 |
| Sf0 | 0.9695223280906203 | 0.9972979238328271 |
| E0 | 0.9714666197925748 | 0.9972979238328271 |
| Cambio relativo de qf(0) | Referencia | +2.6590 % |

La diferencia absoluta de qf(0) es `0.000013539410152900879` por año en fracción femenina. No es una diferencia anual de casos: no se integra ni se multiplica un flujo instantáneo como si fuera constante durante el año. La columna derecha **no es un resultado de la futura calibración**.

Para la misma comparación inicial, definiendo `aV=(1−eV)lambda_f+df`, se obtiene

\[
\Delta V_f'(0)=(k_{eff,2016}+a_V(0))v^*>0.
\]

Se empieza con menos vacunadas y una derivada de entrada neta mayor, porque hay más susceptibles y no existe aún salida desde Vf. Esto no demuestra en qué año se aproximarán las curvas ni cuál será el máximo posterior de Vf.

### 4.2 Al volver a estimar las CI y tasas

En la comparación final, If0, L0 y H0 podrán cambiar. Con Cf0 conservado:

\[
S_{f0}^{B}-S_{f0}^{A}=v^*-
[(I_{f0}^{B}-I_{f0}^{A})+(L_0^{B}-L_0^{A})+(H_0^{B}-H_0^{A})].
\]

Por tanto, el aumento de Sf y del flujo de infección demostrado con los demás valores congelados no obliga a que el óptimo nuevo presente ese mismo aumento. Además, betas, a2 y progresiones volverán a estimarse.

Ya en el instante inicial hay una compensación posible: con las otras CI e Im0 iguales, mantener qf(0) requeriría `beta_f,1^nuevo=beta_f,1^antiguo·E0_antiguo/E0_nuevo`. Es una identidad de ese instante, **no una estimación ni una regla para fijar beta_f**, y no mantiene automáticamente las incidencias de los ocho años. Beta_m y las progresiones pueden compensar después cambios en reservorios y tiempos; no se predice el signo de sus cambios.

| Consecuencia | Estado de evidencia |
|---|---|
| Vf inicial cero, aumento compensatorio de Sf con otras CI iguales y conservación | Demostrado algebraicamente |
| Mayor susceptibilidad efectiva e infección instantánea con betas/Im0 y otras CI iguales | Demostrado algebraicamente |
| Inicio de acumulación en Vf durante 2016 | Demostrado por la ecuación y la tasa positiva, si Sf0>0 |
| Tamaño de Vf posterior, máximo o reducción respecto de >90 % | Requiere integrar la parametrización que se decida evaluar |
| Mejor ajuste anual, menor J_bal o mejor forma temporal | Requiere una nueva calibración autorizada; no hay garantía de mejora |
| Desaparición de If0≈0, reducción de beta_m o de PrC | No demostrado; requiere estimación y revisión científica |
| Mejor identificación de los nueve parámetros | No demostrado; cambiar un condicionante no crea observaciones independientes |
| Compatibilidad completa con una historia predominantemente susceptible | Sigue abierta; sólo se elimina la incompatibilidad vacunal descrita antes |

No se propone restar v* de todas las curvas de Vf ni corregir las predicciones archivadas a mano. El acoplamiento de los ocho estados impide inferir trayectorias nuevas a partir de esa operación.

## 5. Diseño estadístico que permanece fijo

Ambos miembros de la comparación futura utilizan las **mismas 31 observaciones femeninas** de 2016–2023: ocho de HPV femenino, ocho de LSIL, ocho de HSIL y siete de CC. CC 2016 permanece ausente; se excluyen los datos masculinos sintéticos. Se mantiene el supuesto científico HPV16 y las incertidumbres documentales sobre definición de caso y genotipo.

\[
\widehat C_{j,y}=Pob_F(y)\int_y^{y+1}q_j(t)dt,
\quad(q_f,q_L,q_H,q_C)=
(\beta_f I_m/N_m[S_f+(1-e_V)V_f],P_LI_f,P_HL,P_{rC}H).
\]

Los acumuladores se reinician en cero cada año; los ocho estados son continuos durante todo 2016–2023, sin reinicialización en 2019 ni 2022. El cierre de 2023 no incorpora observaciones de 2024.

Se conservan los pesos `w=(1,1,1,1,0.3,0.3,1.5,1.5)` y las escalas archivadas, sin recalcularlas con las predicciones:

| Indicador | Observaciones | Escala s_j, casos | Suma de pesos W_j |
|---|---:|---:|---:|
| HPV femenino | 8 | 17180.125 | 7.6 |
| LSIL | 8 | 27568.5 | 7.6 |
| HSIL | 8 | 4144.875 | 7.6 |
| CC | 7 | 3156.8571428571427 | 6.6 |

\[
r_{j,y}=\sqrt{w_y/W_j}\,
\frac{\widehat C_{j,y}-C_{j,y}^{SICAM}}{s_j},
\qquad J_{bal}=\sum_{j,y\in O_j}r_{j,y}^2.
\]

J_bal sigue siendo el objetivo principal, con exactamente 31 residuos y pérdida lineal. J_raw conserva carácter descriptivo, sin sustituir el criterio de selección. No se añaden residuos de prevalencia, penalizaciones clínicas, tendencias, priors, tratamientos de detección ni correcciones de los conteos. Los pesos no son probabilidades de registro ni medidas de subregistro.

LSODA, `constant_population_differentiated`, `quinquenio_15_19`, los ocho términos epidemiológicos, eV=0.93, gamma_f=0.72, gamma_m=1.36, r_I=0.32, r_L=0.22 y todos los nodos externos permanecen iguales. Se conserva la ventana y los cierres de mortalidad del experimento de referencia.

**Todos los años forman parte del ajuste descriptivo. No existe validación temporal independiente en 2022–2023.** La futura comparación no debe recuperar etiquetas de entrenamiento/validación de M0 o del primer M1 como si conservara esa partición.

## 6. Significado de las CI y referencia femenina del 2.4 %

| Estado | Interpretación que debe conservarse |
|---|---|
| If | Infección femenina sin pertenecer a L/H ni Cf; estado excluyente de los otros compartimentos |
| L | Mujeres con LSIL asociada a HPV16 en la interpretación autorizada |
| H | Mujeres con HSIL asociada a HPV16 |
| Cf | Mujeres con CC en la definición de Tr4, con la salida particular por mortalidad; no equivale a casos nuevos anuales |
| Im | Infección masculina; su prevalencia no se obtiene como una proporción sintética de casos femeninos |

El reservorio femenino utilizado para transmisión masculina es `Bf=If+L+H`, no sólo If. Pero que Bf sea un reservorio de transmisión no demuestra que toda medición de prevalencia HPV corresponda exactamente a Bf.

Para asignar la referencia preliminar de 2.4 % hacen falta la ficha completa R521, fecha y población de muestreo, edades, país, método, genotipo y el denominador: todas las mujeres, mujeres tamizadas, citologías normales o positivas; además, inclusión o exclusión de LSIL, HSIL y CC y significado de positividad actual frente a antecedente. Si se refiere a infección sin lesiones en el mismo universo, podría informar If. Si incluye infección entre mujeres con L/H, podría informar una agregación; la contribución de CC dependerá también de la definición de positividad. No corresponde sumar compartimentos automáticamente ni duplicar personas.

**No se fija If0=0.024 ni se añade un residuo para forzarlo.** Ese número puede mantenerse como una referencia incierta y como parte de una de las semillas físicas ya archivadas, sin que ello lo convierta en observación exacta.

### Cómo advertir If0 prácticamente nulo sin imponer una cota posterior

La evaluación futura debe registrar, antes de aceptar una interpretación epidemiológica:

1. If0 con precisión completa, su condición de cero exacto o positivo, la distancia a la frontera y su relación con las tolerancias absolutas de los estados. Estar por debajo de atol es una advertencia numérica, no un intervalo de incertidumbre ni un umbral clínico.
2. La fracción If0/(If0+L0+H0), cuando el denominador sea positivo, y las tres CI separadas. Esto permite reconocer una solución donde casi toda la infección femenina inicial se ubica en lesiones.
3. Las entradas iniciales `qf(0)` y `r_I·L0`, la pérdida `PL+gamma_f+df` y el ajuste de LSIL 2016. Evita interpretar If0≈0 como ausencia de capacidad de generar infección o lesiones.
4. La recurrencia de soluciones de frontera entre los seis inicios y las compensaciones CI–PL, L0–PH, H0–PrC y beta_f–beta_m, usando únicamente diagnósticos que se autoricen para la ejecución futura.

Si persiste If0≈0, se documentará como resultado condicionado y señal científica pendiente. No se impondrá después un mínimo de prevalencia, no se eliminarán semillas por ese motivo y no se fijará beta_m para producir una solución única. Un criterio clínico cuantitativo nuevo requeriría evidencia compatible y aprobación **antes** de otro experimento.

## 7. Comparación futura reproducible

Para evitar confundir las letras con los brazos históricos A_uniform/B_temporal, se usarán etiquetas explícitas:

| Elemento | A_ref_Vfpositivo | B_propuesto_Vf0 |
|---|---|---|
| Identidad | M1-B temporal archivado | Nuevo experimento M1 temporal, todavía no ejecutado |
| Vf0 | 0.027775595742206824 | 0 |
| Parámetros libres | Los nueve de M1, ya estimados | Los mismos nueve, estimables nuevamente |
| Datos, escalas, pesos y objetivo | Los 31 datos y J_bal temporal | Exactamente iguales |
| Ecuaciones, entradas, restricciones y método | Contrato de la ejecución archivada | Mismo contrato salvo Vf y sus consecuencias obligatorias en balance/transformación |
| Interpretación estadística | Ajuste descriptivo | Ajuste descriptivo |

**A_ref no es A_uniform.** La referencia es exclusivamente `B_temporal` del directorio `run_20261109_76b69df2`. M3 queda como comparación histórica adicional; no se ejecuta una nueva calibración M3 ni se elige entre M1/M3 usando el resultado de este contraste.

### 7.1 Entradas, semillas y coordenadas

La fuente de semillas es el archivo congelado [common_configuration.json](../results/tr4_temporal_weighted_calibration/run_20261109_76b69df2/common_configuration.json), con SHA-256:

`d3fee2c520f76955511e78074c7c2afc285daa9f9c41e2c74c1f6fb16b9375dc`.

Se propone reutilizar sus seis vectores físicos completos y etiquetas: `M0_embedded`, `historical_M1_provisional`, `bibliographic_CI_numeric_rates`, `independent_1`, `independent_2` e `independent_3`. La semilla aleatoria registrada es 20261110. Leer los vectores congelados es más preciso que reconstruirlos desde otros óptimos que pudieran haber cambiado. No se añade un séptimo inicio con el mejor M1-B ni se eligen semillas después de ver el resultado nuevo.

Se conservan los valores iniciales **físicos** de los nueve parámetros. Las coordenadas de simplex deben volver a calcularse con R_nuevo; copiar las coordenadas internas viejas cambiaría las CI físicas. La validación, codificación, decodificación, perturbaciones locales y construcción del estado deben recibir el mismo condicionamiento nuevo. Se necesitan evaluadores y cachés separados para evitar que una predicción con Vf positivo se devuelva como si fuera de Vf cero.

### 7.2 Métodos y presupuesto propuestos

Como referencia de igualdad experimental, se propone conservar el presupuesto y controles del M1-B archivado: seis inicios; bloques de CI, tasas y conjunto con 10/15/80 evaluaciones; 1000 integraciones máximas por inicio y 6000 por experimento; 1200 segundos de búsqueda; diagnóstico adicional hasta 120 integraciones y 60 segundos. **Esta propuesta no constituye autorización actual para consumir ese presupuesto.**

Se conservarían `least_squares(method='trf', loss='linear')`, las transformaciones y escalas numéricas, diferencias finitas y tolerancias del M1-B de referencia; LSODA con rtol=1e-9/atol=1e-12 durante búsqueda, max_step=0.2 años y comprobación estricta a 1e-11/1e-14. El optimizador archivado utiliza ftol=1e-7, xtol=1e-7 y gtol=1e-6. No se trasladan presupuestos o dimensiones de M3 al nuevo M1.

Debe registrarse si cada inicio termina por convergencia, agotamiento de evaluaciones, integraciones, tiempo o fallo numérico. El criterio archivado privilegia candidatos admisibles y comprobados con convergencia conjunta, después menor J_bal, y distingue candidatos provisionales. Ese orden numérico no implica aceptación epidemiológica ni prueba de óptimo global.

A_ref se conserva sin reajustar. Una comprobación futura, breve y autorizada, podría reproducir sus predicciones con sus parámetros y condicionamiento originales para comprobar la implementación; no sería otro ajuste del control. Si para reproducirlo hiciera falta cambiar software o algoritmo, la diferencia debe documentarse y revisarse antes de interpretar el contraste como idéntico salvo Vf0.

### 7.3 Comprobaciones previstas, no ejecutadas

- Igualdad exacta de observaciones, máscara CC 2016, escalas, pesos, denominadores y nodos externos; 31 residuos y el mismo J_bal.
- Construcción del estado con Vf0=0 y balances exactos; ausencia de sobrescritura por referencias centrales o defaults internos. Transmisión explícita del condicionamiento a estados, parámetros, integración y diagnósticos.
- Primer intervalo [2016,2017] con el k_eff de 2016; ausencia de preintegración, pulso o vacunación aplicada al stock inicial.
- Continuidad de los ocho estados en cambios de año y de betas; positividad y conservación durante la solución; reinicio sólo de acumuladores anuales.
- Coherencia entre los parámetros de las derivadas y los flujos; verificación independiente de las integrales anuales y precisión estricta del candidato congelado.
- Preservación mediante huellas de M1-B, M3, ecuaciones, datos y calendarios; escritura exclusiva en un directorio nuevo identificado como Vf0 cero.

### 7.4 Resultados a comparar cuando exista autorización

La entrega futura deberá mostrar ambos valores de Vf0 explícitamente, los nueve parámetros, las ocho CI y sus estados estimado/condicionado/balance. También J_bal global y por indicador/periodo, J_raw descriptivo, errores en casos, trayectorias anuales y cambios de dirección, acumulados intranuales, ocho estados, fuerzas de infección y probabilidades de progresión con riesgos competitivos.

Se contrastarán If0 próximo a cero, magnitudes masculinas, tasas de progresión, a2 y máximo de Vf. Se conservarán los resultados por inicio, causas de terminación, versiones y configuraciones completas. No se elegirán restricciones nuevas a partir de errores anuales que ya formen parte del ajuste.

La diferencia entre óptimos A_ref y B_propuesto es el efecto del **cambio de condición inicial permitiendo reestimación conjunta** bajo este procedimiento exploratorio. No es un efecto causal de una campaña real ni una comparación con todos los parámetros restantes congelados. La dependencia de mínimos locales y presupuesto limita esa atribución; no se afirmará que una diferencia de J prueba superioridad biológica.

## 8. Plausibilidad, identificabilidad y enlace histórico

La corrección hace coherentes `kf=0` antes de 2016, `Vf(t0)=0` y `Vf(2016)=0` en una historia continua. Elimina la incompatibilidad exacta de alcanzar un stock vacunal positivo sin fuente. **No demuestra que una semilla histórica pequeña alcance simultáneamente If/L/H/Cf/Im ni valida las CI futuras.** El significado de t0, las tasas anteriores y las incertidumbres de enlace siguen pendientes de revisión separada.

También permanecen pendientes la interpretación de los registros frente a flujos biológicos, la comparabilidad de denominadores, la atribución HPV16, el reservorio masculino no observado, la composición de las lesiones y los condicionantes de recuperación/regresión/mortalidad. El calendario autorizado sigue actuando de forma agregada sobre Sf: fijar Vf0=0 no resuelve la diferencia entre una cobertura de cohorte y una tasa homogénea ni garantiza una cobertura poblacional posterior plausible.

Las betas pueden compensar el cambio de susceptibilidad; If0 y PL pueden compensar entradas a LSIL; H0 y PrC pueden sostener entradas a CC parecidas; el factor a2 puede absorber cambios de dinámica o de observación sin identificarlos causalmente. Las 31 observaciones y sus pesos no se incrementan al modificar Vf0. Convergencia, mejora de J o desaparición de un borde no demostrarían por sí solas identificación ni plausibilidad.

## 9. Recomendaciones para la autorización posterior

1. Revisar y aprobar este contrato como un **M1 temporal de nueve parámetros con Vf0=0**, manteniendo Cf0/Im0 como los condicionantes externos comunes y las tres CI femeninas libres. No aprobar simultáneamente M3, otros parámetros o restricciones de prevalencia.
2. Autorizar por separado una implementación aislada que deje intactos los defaults, las rutas centrales y los resultados anteriores. Comprobar que la preparación de entradas no vuelve a introducir el stock previo.
3. Confirmar las seis semillas físicas archivadas, el mismo procedimiento numérico y un presupuesto explícito antes de ejecutar. Definir también qué comprobaciones que requieran integración quedan incluidas en ese presupuesto.
4. Mantener preespecificado J_bal y el diseño descriptivo. No incorporar 2.4 % como dato adicional ni corregir detección mediante factores arbitrarios.
5. Acordar que puede existir un candidato numéricamente mejor sin aceptación epidemiológica. La revisión debe poder concluir que persisten If0≈0, transmisión masculina o progresión problemáticas sin reparar después el resultado con límites inventados.

**Conclusión:** la condición científica nueva está definida y sus efectos iniciales son deducibles. El contrato de calibración puede prepararse manteniendo todo lo demás igual, pero la implementación efectiva y cualquier resultado nuevo siguen pendientes de autorización. M1-B y M3 continúan siendo, inequívocamente, resultados históricos con Vf0 positivo.

## 10. Archivos y verificación de esta revisión

Además de las fuentes enlazadas, se consultaron [scales.csv](../results/tr4_temporal_weighted_calibration/run_20261109_76b69df2/scales.csv), [external_input_nodes.csv](../results/tr4_temporal_weighted_calibration/run_20261109_76b69df2/external_input_nodes.csv), las CI y soluciones archivadas de M1-B/M3, el [protocolo ponderado](tr4_temporal_weighted_calibration_protocol.md) y la [auditoría de plausibilidad](tr4_epidemiological_plausibility.md).

La revisión de integridad se apoya en el inventario previo de 260 archivos de fuentes y resultados M1-B/M3; sus huellas permanecen iguales. No se interpreta ese inventario acotado como una verificación de todos los archivos del proyecto. Los ejemplos y tests de calibración no se ejecutaron.

Ruta completa del producto de esta tarea:

`G:\Mi unidad\4 - Simulación\Python_HPV\docs\tr4_zero_initial_vaccination_review.md`

**Figuras nuevas: ninguna.** No hay carpeta nueva de imágenes ni archivos PNG generados. Se detiene el trabajo en la revisión documental, antes de implementar o calibrar.
