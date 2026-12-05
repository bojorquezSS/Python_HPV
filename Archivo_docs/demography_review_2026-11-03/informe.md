# Revisión de la parametrización demográfica de Tr4, Tr6 y Tr8

Fecha: 03/11/2026. Análisis de trazabilidad posterior a la [auditoría del 02/11/2026](../population_audit_2026-11-02/informe.md). No se modificó ninguna implementación, entrada, condición inicial ni resultado anterior. No se ejecutaron modelos, recálculo central, vacunación, pérdida de protección, R0 ni mínimos cuadrados.

## 1. Resultado principal

Af y Am son **flujos de ingreso por edad a los 15 años**, aproximados mediante una quinta parte de la población de 15–19 años y divididos por la población del mismo sexo de 15–49 años del año correspondiente. No son natalidad. Los egresos por edad se aproximan análogamente con el grupo 45–49 años. Ninguna de estas fórmulas impone igualdad entre entrada y salida.

Los 12 vectores de conteos transcritos en Python coinciden exactamente con el script MATLAB actual. La deriva de las trayectorias auditadas se reproduce al descomponer sus flujos demográficos, con discrepancia máxima de 8,68e−18 por año. No se identificó una errata de transcripción que explique los máximos próximos a 7,00 % y 9,90 %. Sí se identifican diferencias entre el significado de población normalizada constante y el tratamiento de denominadores anuales variables, además de aproximaciones epidemiológicas que necesitan revisión.

**Distinción esencial:** la fidelidad al código MATLAB no valida las fuentes originales ni convierte las aproximaciones por grupos quinquenales en flujos exactos de cumpleaños. Tampoco prueba que las ecuaciones sean la transformación exacta de un modelo absoluto a proporciones sobre un denominador variable.

## 2. Alcance, fuentes y método

Se leyó el código vigente de `src/hpv/parameters/demography.py`, su recorrido por `src/hpv/data/` y los adaptadores/ecuaciones de Tr4, Tr6 y Tr8. Se consultó el original `Matlab/9 - Parametrización Revisada/main_BD_ParamRev2016_2040.m` y los originales de modelos en `Matlab/10 - Trs/`.

Para cumplir la restricción de no recalcular ni sustituir los datos originales, los valores anuales se **leyeron** de `tests/fixtures/demography/BD_Rev_2016a2040.mat`; las trayectorias y flujos netos se leyeron de los cuatro CSV de la auditoría anterior. No se llamó a `calculate_demography`, `recalculate` ni `simulate`. Se hicieron operaciones de análisis sobre referencias existentes, sin regenerar bases. Los parámetros leídos producen los mismos flujos netos que los guardados en la auditoría; esta comparación vincula las referencias con las trayectorias analizadas.

Las fuentes documentadas localmente son:

| Datos | Procedencia documentada | Cobertura y límite de trazabilidad |
|---|---|---|
| Poblaciones por sexo/edad y defunciones generales | CONAPO, referencias internas R443 y R444 | Series suministradas 2016–2040; las entradas futuras no son observaciones. No se documenta aquí el proceso que produjo cada proyección ni se verificó el portal original. |
| Defunciones femeninas por CC | INEGI, EDR, referencia R483 | Conteos 2017–2023 de 15–49 y 15 años o más; usados para tasas constantes. |
| Muertes por CC=4967 y prevalencia a cinco años=40434 | GLOBOCAN, referencia R520 | El módulo menciona GLOBOCAN (2024); el MATLAB pide explícitamente revisar referencia y año. Año epidemiológico, población exacta y correspondencia entre numerador y denominador requieren confirmar la ficha original. |

Las etiquetas R443/R444/R483/R520 constan en [demography.py](../../src/hpv/parameters/demography.py#L10), líneas 10–18 y comentarios de cada serie. No se inventan referencias bibliográficas completas ni se interpreta el año de una cita como año de observación. Los metadatos de [provenance.py](../../src/hpv/data/provenance.py#L65), líneas 65–69, distinguen personas y defunciones/año y advierten que los valores futuros son suministrados, no observados.

## 3. Tabla de trazabilidad de los cinco parámetros

Notación: Pz(y)=población del sexo z de 15–49 años en el año y; Qz=P15_19_z; Rz=P45_49_z; Dz=Def_z_15_49; Pf+(y)=Nf_15mas; Df+=Def_f_15mas. w=5 años es la anchura quinquenal, fijada en `COHORT_WIDTH` ([demography.py](../../src/hpv/parameters/demography.py#L31)). Pz y Pf+ son **datos externos anuales**, no los totales endógenos Nf(t),Nm(t) de la simulación.

| Parámetro | Fórmula exacta y componentes | Datos, edades y denominador | Unidades y tratamiento temporal | Referencias verificables |
|---|---|---|---|---|
| Af | (Qf/w)/Pf | Qf: mujeres 15–19; Pf: mujeres 15–49, CONAPO | Qf personas → Qf/w personas/año → fracción/año; 25 valores de 2016–2040 | Python 418; MATLAB 184–247 |
| Am | (Qm/w)/Pm | Qm: hombres 15–19; Pm: hombres 15–49, CONAPO | Igual proceso masculino; flujo normalizado/año; 25 valores | Python 417; MATLAB 112–175 |
| df | Of+mf−mC | Of y mf sobre mujeres 15–49; mC sobre exposición agregada 2017–2023 del mismo grupo etario | año⁻¹; Of,mf anuales y mC constante | Python 426,434,445,455; MATLAB 334,423,546,603 |
| dm | Om+mm | Población y defunciones masculinas 15–49 | año⁻¹; ambos componentes anuales | Python 425,433,454; MATLAB 302,422,601 |
| d | mfAs−mCAs+muC | mfAs,mCAs: mujeres 15+; muC: población diagnosticada aproximada por prevalencia a cinco años | año⁻¹; mfAs anual, mCAs y muC constantes | Python 435,446–447,456; MATLAB 493,555,563–570,605 |

En esta tabla «Python» significa [demography.py](../../src/hpv/parameters/demography.py#L417); «MATLAB» significa [main_BD_ParamRev2016_2040.m](../../../Matlab/9%20-%20Parametrización%20Revisada/main_BD_ParamRev2016_2040.m#L175). Los números remiten al código leído para esta revisión.

### Componentes de egreso

| Componente | Definición y fórmula | Denominador, edades, unidades | Tiempo y procedencia |
|---|---|---|---|
| Of | (Rf/5)/Pf: egreso femenino aproximado al cumplir 50 | Pf de 15–49; Rf personas de 45–49 /5 años → personas/año; cociente año⁻¹ | CONAPO, 25 valores; Python 426, MATLAB 334 |
| Om | (Rm/5)/Pm: egreso masculino aproximado al cumplir 50 | Pm de 15–49; mismo proceso | CONAPO, 25 valores; Python 425, MATLAB 302 |
| mf | Df/Pf: mortalidad general femenina | Defunciones/año divididas por mujeres 15–49 → año⁻¹ | CONAPO, anual; Python 434, MATLAB 423 |
| mm | Dm/Pm: mortalidad general masculina | Defunciones/año divididas por hombres 15–49 → año⁻¹ | CONAPO, anual; Python 433, MATLAB 422 |
| mfAs | Df+/Pf+: mortalidad general femenina 15+ | Defunciones/año divididas por población femenina 15+ → año⁻¹ | CONAPO, anual; Python 435, MATLAB 493 |
| mC | Σ2017–2023 Def_CC_15_49 / Σ2017–2023 Pf | Muertes agregadas / exposición aproximada por suma de siete poblaciones anuales de 15–49 → año⁻¹ | INEGI/CONAPO, constante 2016–2040; Python 445, MATLAB 538,546 |
| mCAs | Σ2017–2023 Def_CC_15mas / Σ2017–2023 Pf+ | Igual construcción para mujeres 15+ → año⁻¹ | INEGI/CONAPO, constante; Python 446, MATLAB 539,555 |
| muC | 4967/40434 | Muertes por año / mujeres vivas diagnosticadas en cinco años → año⁻¹ bajo esa aproximación | GLOBOCAN, constante; Python 355–356,447; MATLAB 563–570 |

mC=0,000039217797426356617; mCAs=0,00008561181029328759; muC=0,1228421625364792 año⁻¹. La prevalencia a cinco años es un **stock de personas**, no personas/año ni un tiempo de cinco años: el código no divide muC por 5. La suma de poblaciones de mC/mCAs representa aproximadamente siete exposiciones anuales; no se vuelve a dividir por siete. Estos cocientes son promedios ponderados por exposición, no medias aritméticas simples de las siete tasas anuales.

## 4. Fórmulas MATLAB y Python y recorrido hasta las EDO

| Campo | MATLAB literal | Python literal |
|---|---|---|
| Am | `(pob.P15_19_m ./ 5) ./ pob.Nm_datos` | `(pob["P15_19_m"] / cohort_width) / pob["Nm_datos"]` |
| Af | `(pob.P15_19_f ./ 5) ./ pob.Nf_datos` | `(pob["P15_19_f"] / cohort_width) / pob["Nf_datos"]` |
| Om/Of | `(pob.P45_49_z ./ 5) ./ pob.Nz_datos` | `(pob["P45_49_z"] / cohort_width) / pob["Nz_datos"]` para cada sexo |
| mm/mf | `pob.Def_z_15_49 ./ pob.Nz_datos` | `pob["Def_z_15_49"] / pob["Nz_datos"]` |
| mfAs | `pob.Def_f_15mas ./ pob.Nf_15mas` | `pob["Def_f_15mas"] / pob["Nf_15mas"]` |
| mC | `sum(pob.Def_CC_15_49)/sum(pob.Nf_15_49_CC)` | `sum(pob["Def_CC_15_49"])/sum(pob["Nf_datos"][1:8])` mediante np.sum |
| mCAs | `sum(pob.Def_CC_15mas)/sum(pob.Nf_15mas_CC)` | `sum(pob["Def_CC_15mas"])/sum(pob["Nf_15mas"][1:8])` mediante np.sum |
| muC | `pob.muertes_CC_GLOBOCAN/pob.prevalencia5_CC` | `data.muertes_CC_GLOBOCAN/data.prevalencia5_CC` |
| dm | `pm.Om+pm.mm` | `pm["Om"]+pm["mm"]` |
| df | `pf.Of+pf.mf-pf.mC` | `pf["Of"]+pf["mf"]-pf["mC"]` |
| d | `(pf.mfAs-pf.mCAs)+pf.muC` | `(pf["mfAs"]-pf["mCAs"])+pf["muC"]` |

Las filas con z son abreviaturas de las dos expresiones por sexo, no variables adicionales del código. MATLAB `(2:8)` y Python `[1:8]` seleccionan ambos 2017–2023; no hay desplazamiento de un año. Python permite configurar anchura, pero su referencia conserva 5; no se cambió aquí. Las series demográficas hasta 2040 están transcritas completas: **no** provienen de las funciones logísticas de HPV de `projections.py`.

El recorrido actual es:

1. [inputs.py:62](../../src/hpv/data/inputs.py#L62) recupera `original_inputs()` y conserva por separado conteos, constantes GLOBOCAN, anchura y ejes.
2. [recalculate.py:60](../../src/hpv/data/recalculate.py#L60) construye `DemographyInputs` y llama al cálculo demográfico, sobre copia de entradas. Se describe este comportamiento sin ejecutarlo en esta revisión.
3. [calculated.py:40](../../src/hpv/data/calculated.py#L40) selecciona el año. Recorre demografía/transmisión/progresión/proyecciones; estas últimas no reemplazan los cinco campos demográficos aquí examinados.
4. Los adaptadores copian Af→A_f, Am→A_m, d→J_d, df→J_df, dm→J_dm: [Tr4:233](../../src/hpv/models/tr4/parameters.py#L233), [Tr6:243](../../src/hpv/models/tr6/parameters.py#L243), [Tr8:250](../../src/hpv/models/tr8/parameters.py#L250).
5. `at_time(t)` usa año=2016+t e interpolación lineal para esos campos: [Tr4:85](../../src/hpv/models/tr4/parameters.py#L85), [Tr6:92](../../src/hpv/models/tr6/parameters.py#L92), [Tr8:93](../../src/hpv/models/tr8/parameters.py#L93). No interpola conteos y luego calcula cocientes: interpola las tasas ya obtenidas. Entre años esos dos procedimientos no son idénticos. No se extrapoló fuera de 2016–2040.
6. Las EDO incorporan A_f y A_m aditivamente y multiplican cada estado por la tasa de salida correspondiente: [Tr4:60](../../src/hpv/models/tr4/equations.py#L60), [Tr6:68](../../src/hpv/models/tr6/equations.py#L68), [Tr8:66](../../src/hpv/models/tr8/equations.py#L66). Cf recibe solo d como egreso.

Los valores de presentación por 100000 y porcentajes se obtienen aparte en [demography.py:483](../../src/hpv/parameters/demography.py#L483). No se usan como entradas a las EDO. No se halló un factor 100000, un redondeo ni una división adicional por población en el recorrido actual que explique la deriva.

**Diferencia respecto al MATLAB de los modelos:** el original `10 - Trs/mod_Tr4HPV.m:76–78` transforma Jd,Jdf,Jdm mediante `abs(J)/N_safe`; las versiones originales Tr6/Tr8 tienen el mismo tratamiento histórico. Python vigente emplea tasas centrales directas, según lo documentado antes de esta revisión. Las fórmulas centrales coinciden, pero el consumo antiguo de sus tasas no equivale al Python actual. Esta diferencia es de formulación, no de transcripción de datos; no se reintrodujo.

## 5. Revisión dimensional y de normalización

Personas y defunciones son conteos; los grupos quinquenales son stocks. Dividir un stock por una anchura de 5 años aproxima un flujo de personas/año. Dividir ese flujo por una población anual da un flujo normalizado/año. Dividir defunciones/año por población produce una tasa per cápita/año. Af/Am y df/dm/d tienen la misma dimensión temporal final, pero cumplen papeles distintos: Af/Am son términos aditivos; las salidas son coeficientes multiplicativos.

El comentario «O y mortalidades no se normalizan» significa que no se aplica otra reducción a la escala de simulación; sus fórmulas **ya dividen por una población**. No son flujos absolutos. N0F=N0M=100000/100000=1 son proporciones adimensionales independientes y no igualan Af con df ni Am con dm.

En cada instante, las EDO son dimensionalmente compatibles con estados adimensionales: tanto Af como df X tienen unidad año⁻¹. El problema potencial es la interpretación del denominador, no una imposibilidad dimensional.

### Denominador variable: transformación exacta que debe distinguirse

Si un estado absoluto Y(t) se expresa como x(t)=Y(t)/P(t), entonces:

\[
\dot x=\frac{\dot Y}{P}-\frac{\dot P}{P}x.
\]

Para un sistema absoluto masculino \(\dot Y_m=B_m-d_mY_m\), la suma normalizada satisface \(\dot N_m=B_m/P_m-d_mN_m-(\dot P_m/P_m)N_m\). Las ecuaciones auditadas tienen los dos primeros términos, sin el último. Por tanto, **no son esa transformación exacta** si los estados se interpretan como proporciones sobre Pm(t) y Af/Am como entradas absolutas divididas por esa misma población variable.

Si la escala fuese fija P(2016), en cambio, el ingreso coherente de ese sistema absoluto sería B(t)/P(2016); el código usa B(t)/P(t). Si se interpreta como un sistema adimensional definido directamente, puede ser una aproximación deliberada, pero entonces N(t) no tiene por qué valer 1 ni reproducir P(t)/P(2016). Esta es una ambigüedad conceptual demostrada por las fórmulas; no autoriza a añadir términos sin decidir antes qué población se representa. Tampoco basta añadir −P'/P para imponer balance: las aproximaciones de cumpleaños y mortalidad no garantizan P'=B−salidas, ni incluyen explícitamente migración.

La población externa de mujeres 15–49 pasa de 33866746 a 36236511; la masculina de 32395433 a 36160048. Son denominadores variables, no 1 ni poblaciones constantes de referencia. Cf además conserva mujeres mayores de 49 años: el total femenino mezcla un sistema de edad activa con un reservorio retenido de CC. Se respeta este supuesto; se debe aclarar su escala y su relación con Pf(t), sin añadir envejecimiento a Cf.

## 6. Tratamiento de mortalidad por CC

En la implementación no aparece una duplicación **literal** de muC: entra una sola vez en d y solo multiplica Cf. No se aplica df a Cf ni se agrega Of a su salida. Esto es coherente con el supuesto de permanencia hasta fallecimiento.

Sin embargo, restar una tasa poblacional media por CC de una mortalidad general poblacional **no obtiene automáticamente** la mortalidad condicional entre mujeres sin CC. Sea C_abs el número de mujeres con CC y P el total: el cociente no CC condicionado sería (D_total−D_CC)/(P−C_abs), mientras que el esquema resta tasas con denominador P y luego las aplica a los estados sin CC. Además mezcla mf anual con mC constante del periodo 2017–2023. En el reservorio CC se aplica mfAs−mCAs, una tasa de fondo de población general 15+, no una tasa medida específicamente entre sobrevivientes con CC.

muC usa un numerador de muertes anuales y un stock de prevalencia limitada a cinco años. Las fallecidas podrían no corresponder exactamente a ese stock; Cf puede acumular mujeres durante más de cinco años. Es una hipótesis de mortalidad efectiva, no una identidad de riesgo de muerte individual ni una probabilidad de cinco años.

Por ello se demuestra que no hay doble suma explícita, pero **no** se puede certificar ausencia de solapamiento u omisión epidemiológica sin verificar qué muertes contiene cada fuente, su año, exposición y diagnóstico. La mezcla de edades en df/d es intencional por el supuesto de CC; su validez cuantitativa debe evaluarse sin reemplazarla automáticamente por una tasa común.

## 7. Comparación anual y contribuciones a la deriva

La [tabla anual completa](annual_comparison.md) presenta los 25 años de cada uno de los cuatro escenarios; los CSV `*_annual.csv` agregan Nf,Nm,Cf y todos los componentes con signo. [annual_parameters.csv](annual_parameters.csv) contiene las series de Af,Am,df,dm,d y sus componentes y denominadores. Todos son análisis de valores guardados, no nuevas simulaciones.

Ejemplo de Tr4/caso 0, flujos normalizados/año:

| Año | Af | df(Nf−Cf)+dCf | Neto F | Am | dm Nm | Neto M |
|---|---:|---:|---:|---:|---:|---:|
| 2016 | 0,033464573 | 0,023470863 | 0,009993710 | 0,036158621 | 0,024763416 | 0,011395205 |
| 2023 | 0,031322792 | 0,026796035 | 0,004526757 | 0,033690164 | 0,026721138 | 0,006969026 |
| 2031 | 0,029025053 | 0,028522035 | 0,000503018 | 0,030898863 | 0,029189835 | 0,001709028 |
| 2032 | 0,028636756 | 0,028853433 | −0,000216678 | 0,030436275 | 0,029860708 | 0,000575567 |
| 2033 | 0,028295584 | 0,029168180 | −0,000872596 | 0,029988137 | 0,030507156 | −0,000519020 |
| 2040 | 0,027038470 | 0,031169198 | −0,004130728 | 0,028416981 | 0,033406369 | −0,004989388 |

Af y Am disminuyen. Of/Om crecen por la composición etaria; df pasa de 0,023437269 a 0,029537294 y dm de 0,024763416 a 0,031013648. d pasa de 0,129079768 a 0,130780909, con máximo intermedio aproximado 0,132824961 en 2021. Las defunciones generales de 2020–2021 están elevadas en los conteos suministrados y aumentan temporalmente el egreso; el código no identifica por causa ese incremento. No se le atribuye aquí una causa externa no verificada.

Los flujos positivos iniciales acumulan población hasta aproximadamente 2031,70 en mujeres y 2032,525 en hombres. Después las salidas superan entradas, pero no eliminan todo lo acumulado antes de 2040. Se obtienen los máximos ya auditados 1,069958785 y 1,098962066 para Tr4. Tr6 y Tr8 conservan casi el mismo total femenino y el mismo masculino. Vacunación y pérdida de protección no aportan directamente al balance; sus efectos femeninos indirectos pasan por Cf.

### Descomposición contable por componente

Con U=Nf−Cf:

\[
\dot N_f=A_f-O_fU-m_fU+m_CU-m_f^*C_f+m_C^*C_f-\mu_CC_f,
\quad \dot N_m=A_m-O_mN_m-m_mN_m.
\]

Integrales 2016–2040 sobre la trayectoria Tr4/0, mediante trapecios de paso 0,025 años, en población normalizada:

| Componente | Contribución acumulada |
|---|---:|
| Af | +0,720043733 |
| −Of U | −0,629870097 |
| −mf U | −0,030336200 |
| +mC U | +0,000986986 |
| −mfAs Cf | −0,000567684 |
| +mCAs Cf | +0,000006728 |
| −muC Cf | −0,009653375 |
| **Neto F** | **+0,050610091** |
| Am | +0,769148065 |
| −Om Nm | −0,588748782 |
| −mm Nm | −0,103248675 |
| **Neto M** | **+0,077150608** |

Esto es una atribución **contable sobre una trayectoria fija**, no una estimación causal de lo que ocurriría cambiando un parámetro: tal cambio también alteraría Cf y los demás estados. `summary.json` incluye las contribuciones de los cuatro escenarios.

Una segunda descomposición separa el desequilibrio evaluado en N=1 de la respuesta al crecimiento:

\[
\dot N_m=(A_m-d_m)-d_m(N_m-1),\qquad
\dot N_f=(A_f-d_f)-d_f(N_f-1)-(d-d_f)C_f.
\]

| Término integrado | Tr4/0 | Tr6/0 y Tr8/0 | Tr8/4 |
|---|---:|---:|---:|
| Af−df, base femenina en N=1 sin CC | +0,091790800 | +0,091790800 | +0,091790800 |
| −df(Nf−1), respuesta del egreso al total | −0,033004746 | −0,033003842 | −0,033004050 |
| −(d−df)Cf, egreso adicional de CC | −0,008175963 | −0,008180272 | −0,008178543 |
| Neto F integrado | +0,050610091 | +0,050606686 | +0,050608207 |
| Am−dm, base masculina en N=1 | +0,123174468 | +0,123174468 | +0,123174468 |
| −dm(Nm−1), respuesta del egreso al total | −0,046023860 | −0,046023860 | −0,046023860 |
| Neto M integrado | +0,077150608 | +0,077150608 | +0,077150608 |

La base neta positiva es el aporte principal demostrado. El mayor egreso de CC **reduce**, no origina con signo positivo, la expansión femenina. En Tr4, la integral hasta 2040 difiere del cambio guardado Nf(2040)−1 en 1,99e−8 y del masculino en 2,26e−8. Reducir la resolución de la cuadratura de 0,025 a 0,05 cambia sus componentes femeninos como máximo 5,05e−8. Son discrepancias de integración de flujos guardados, no una nueva simulación ni una tolerancia de aceptación poblacional.

## 8. Hallazgos demostrados e hipótesis pendientes

| Clasificación | Hallazgo | Implicación |
|---|---|---|
| Demostrado | Coincidencia exacta de los 12 vectores Python/MATLAB y selección temporal CC correcta | No se encontró error de transcripción de esos conteos. No acredita la fuente estadística original. |
| Demostrado | Ingresos y egresos se calculan de manera independiente y su diferencia sobre N=1 no es cero | El balance no impone conservación; las cohortes de entrada y salida son distintas. |
| Demostrado | Denominadores de ingreso y tasas varían anualmente; las EDO no incluyen el término de derivada del denominador | No equivalen a una transformación exacta a proporciones sobre esos denominadores variables. Su interpretación como aproximación adimensional debe decidirse. |
| Demostrado | El supuesto de Cf retenido combina edades distintas en Nf | Nf no representa estrictamente solo 15–49 años. |
| Demostrado | muC figura una sola vez; d no contiene Of ni df adicionales | No hay duplicación algebraica explícita. |
| Pendiente de validación | Q/5 y R/5 como aproximaciones de cumpleaños 15 y 50 | Requiere contrastar estructura por edad simple, supervivencia y migración; no son identidades contables exactas de los datos. |
| Pendiente de validación | Uso de mortalidades generales como riesgos por compartimento y de muC para todo Cf | Se necesitan mortalidad condicional, duración desde diagnóstico y coherencia de fuentes/años. |
| Pendiente de validación | Tasas CC constantes 2017–2023 aplicadas a todo 2016–2040 | Supuesto de estabilidad; no es una proyección CC estimada año a año. |
| No demostrado | Que los conteos originales sean erróneos o que falte una causa estadística concreta de crecimiento | El código y las referencias disponibles no permiten afirmarlo. |

La causa matemática inmediata de la deriva está identificada: integrar un balance abierto con ingresos distintos del egreso ponderado. Su origen científico se reparte entre datos de cohortes no estacionarias y supuestos de parametrización/normalización; no se puede responsabilizar a un error de datos sin validación adicional. La compatibilidad dimensional es correcta; la interpretación como conservación de proporciones exige una definición más precisa.

## 9. Recomendaciones sin implementación

1. Acordar si los estados representan cantidades sobre una referencia fija, proporciones sobre una población anual variable o variables adimensionales de un sistema abierto aproximado. Documentar el papel de Cf retenido bajo la misma escala.
2. Recuperar las fichas de CONAPO R443/R444, INEGI EDR R483 y GLOBOCAN R520: edición, año epidemiológico, grupos etarios, cobertura, definición de prevalencia y exposición. El script original ya marca como pendiente revisar GLOBOCAN.
3. Contrastar los flujos de edades simples con los promedios quinquenales y comprobar si existe una identidad demográfica que incluya migración. Evaluar coherencia con las diferencias anuales de población externa; no imponer que esas diferencias sean cero.
4. Revisar la mortalidad no CC condicional y la mortalidad efectiva de Cf. Mantener el supuesto de permanencia en CC mientras no haya autorización para cambiarlo; no sumar Of a Cf para compensar la deriva.
5. Solo después, comparar una formulación con escala coherente y una eventual compensación de ingresos. Ninguna debe introducirse automáticamente ni calibrarse para forzar N≈1 sin justificación.
6. Antes de mínimos cuadrados, cerrar la decisión de escala y demografía; podría cambiar la interpretación de las observaciones y de las CI estimadas. Evaluar posteriormente sus consecuencias sobre equilibrio y R0, sin recalcularlos en esta etapa.

No se propone un umbral arbitrario ni se afirma que los máximos observados sean aceptables. **Toda modificación de implementación queda pendiente de autorización.**

## 10. Artefactos y verificación

- [annual_comparison.md](annual_comparison.md): comparación anual completa por escenario.
- [annual_parameters.csv](annual_parameters.csv): parámetros guardados, componentes y denominadores.
- `TR4_case_0_annual.csv`, `TR6_case_0_annual.csv`, `TR8_case_0_annual.csv`, `TR8_case_4_annual.csv`: balances y contribuciones anuales.
- [summary.json](summary.json): igualdad de conteos y descomposiciones acumuladas.
- [analyze.py](analyze.py): análisis reproducible, con comentario en español antes de cada función; solo lee fuentes y referencias y escribe en esta carpeta. Rechaza sobrescribir summary.json.
- [integrity.json](integrity.json): SHA-256 y comprobación de conservación del código Python de src, todos los archivos de la auditoría anterior y el MATLAB demográfico consultado.

Comando desde la raíz: `.venv/Scripts/python.exe -B docs/demography_review_2026-11-03/analyze.py`. Para reproducir sin sobrescribir, utilizar una copia de trabajo sin los resultados de esta revisión. Se requieren numpy y scipy del entorno existente. No se ejecutó MATLAB ni se regeneraron sus archivos .mat.
