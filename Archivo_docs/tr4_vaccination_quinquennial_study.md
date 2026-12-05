# Tr4 — Estudio preliminar de vacunación por quinquenio

Fecha: 9 de noviembre de 2026. **Solo diagnóstico aritmético y conceptual.** No se modificaron las ocho ecuaciones, los módulos de vacunación, las tasas, las CI ni los antecedentes. No se ejecutaron simulaciones ODE ni mínimos cuadrados; no se consultó MATLAB ni se incorporaron datos externos.

**Dictamen:** los datos Python permiten calcular el peso demográfico 15–19 y la tasa hipotética w·k. La expresión es dimensionalmente coherente y puede ser una aproximación al flujo total bajo una hipótesis explícita sobre susceptibles por edad. No representa por sí sola vacunación exclusiva del quinquenio, ni conserva automáticamente la interpretación de la cobertura original. Su implementación científica queda pendiente de autorización y justificación.

## 1. Inventario de los datos poblacionales encontrados

Se utilizaron [parameters/demography.py](../src/hpv/parameters/demography.py), `_INPUT_COUNTS` y `original_inputs`: arreglos independientes `numpy.int64`, unidimensionales de 25 años, con eje `years=2016…2040`. Se seleccionaron sus ocho primeros elementos mediante el eje anual, sin extrapolar. `P15_19_f` y `Nf_datos` están rotulados como población femenina 15–19 y total 15–49; las unidades son personas. Ambos tienen la misma procedencia local CONAPO, referencias R443/R444. `hpv.data.inputs.original_dataset` los expone como `original_data.demography`; sus metadatos indican personas y años 2016–2040.

La compatibilidad de sexo, edades, periodo y fuente común está respaldada por los rótulos Python. El contexto es la parametrización mexicana, pero las entradas no incluyen una ficha estructurada independiente de territorio, versión de proyección o fecha exacta del conteo dentro del año. No se verifican esas cuestiones fuera de Python; la compatibilidad documental local no equivale a validar la fuente primaria. Los datos suministrados incluyen proyecciones y no se reclasifican aquí como conteos censales observados.

| Quinquenio | Clave Python | Disponible |
|---|---|---|
| 15-19 | P15_19_f | Sí |
| 20-24 | P20_24_f | No |
| 25-29 | P25_29_f | No |
| 30-34 | P30_34_f | No |
| 35-39 | P35_39_f | No |
| 40-44 | P40_44_f | No |
| 45-49 | P45_49_f | Sí |

Solo se encontraron dos quinquenios femeninos explícitos: 15–19 y 45–49. **Faltan los otros cinco**, por lo que no se puede verificar que los siete pesos sumen uno ni reconstruirlos por reparto uniforme. El residuo total menos los dos grupos disponibles solo determina un agregado 20–44, no sus cinco componentes. Se guarda esa distinción en `available_age_group_checks.csv`; no se atribuyen sus diferencias a redondeo sin tener los siete datos.

Ya existe un cálculo relacionado: `calculate_demography` usa `Af=(P15_19_f/5)/Nf_datos=w/5` para aproximar el ingreso anual al cumplir 15 años. **Af no es w**: el factor cinco convierte el stock quinquenal en una aproximación de cohorte anual. En la calibración con población constante diferenciada, el ingreso efectivo se calcula por balance y no es necesariamente ese Af archivado.

### Denominador usado por Tr4 y por SICAM

Nf_datos es el denominador de la demografía central y la CI vacunal. El Nf del estado de Tr4 está normalizado; no es el conteo de mujeres de CONAPO. En la ruta de calibración diferenciada se conserva Nf=1; además incluye Cf, cuya formulación puede retener mujeres mayores de 49 años. Por eso w se interpreta como una composición demográfica externa aproximada, no una proporción etaria medida dentro de los compartimentos.

**Pob_F de SICAM es diferente:** se usa para normalizar observaciones y convertir incidencias anuales simuladas a casos, no para construir el peso demográfico solicitado. No se reemplazó ningún denominador.

| Año | Nf demográfica | Pob_F SICAM | SICAM/Nf |
|---|---|---|---|
| 2016 | 33866746 | 22604760 | 0.6674618223 |
| 2017 | 34153811 | 22906326 | 0.6706814065 |
| 2018 | 34429935 | 23203138 | 0.6739233751 |
| 2019 | 34689270 | 23485575 | 0.6770270749 |
| 2020 | 34920702 | 23738279 | 0.6797766838 |
| 2021 | 35124131 | 23957350 | 0.6820766612 |
| 2022 | 35326534 | 24168619 | 0.6841491724 |
| 2023 | 35530472 | 24380849 | 0.6861954719 |

Estas series no son intercambiables. Python no aporta una población 15–19 específicamente correspondiente a Pob_F. Usar `P15_19_CONAPO/Pob_F_SICAM` mezclaría universos sin justificarlo. Los rótulos disponibles no resuelven por sí solos si la diferencia corresponde a cobertura institucional u otra delimitación; no se inventa una explicación.

## 2. Tabla anual 2016–2023

Se calcula `w=P15_19_f/Nf_datos`, `k=−ln(1−c)/(1 año)` y, solo para comparación, `k_propuesta=w·k`. Se conserva la serie histórica exacta de [utils/vaccination.py](../src/hpv/utils/vaccination.py), incluida OFFICIAL=0.9884 en 2018 y 0.9921 en 2017, sin recorte.

| Año | P 15–19 | P 15–49 | w 15–19 | Cobertura OMS* (%) | k original (año⁻¹) | w·k propuesta (año⁻¹) |
|---|---|---|---|---|---|---|
| 2016 | 5666681 | 33866746 | 0.167322865917 | 98.3600 | 4.110473944152 | 0.687776280612 |
| 2017 | 5670370 | 34153811 | 0.166024517732 | 99.2100 | 4.840892519509 | 0.803706845946 |
| 2018 | 5665627 | 34429935 | 0.164555262739 | 98.8400 | 4.456750180870 | 0.733381696974 |
| 2019 | 5647119 | 34689270 | 0.162791520260 | 97.0000 | 3.506557897320 | 0.570837890983 |
| 2020 | 5618427 | 34920702 | 0.160891009579 | 11.2200 | 0.119008786582 | 0.019147443822 |
| 2021 | 5589928 | 35124131 | 0.159147795002 | 0.4500 | 0.004510155478 | 0.000717781299 |
| 2022 | 5571193 | 35326534 | 0.157705621503 | 48.0100 | 0.654118793592 | 0.103158210880 |
| 2023 | 5564568 | 35530472 | 0.156613962235 | 57.7500 | 0.861565832185 | 0.134933238705 |

*«OMS» recoge la atribución indicada por la usuaria en esta solicitud. Los metadatos Python conservan la serie indicada por la investigadora y la selección OFFICIAL de 2018, pero no contienen una ficha primaria OMS con edades, denominador o esquema. Este estudio no verifica esa atribución externa ni asume que los porcentajes se midieron en mujeres de 15–19 años.*

[CSV de precisión completa](../results/tr4_vaccination_quinquennial_study/study_20261109/annual_quinquennial_comparison.csv). La tabla Markdown muestra doce decimales para pesos y tasas; los CSV conservan la representación numérica completa.

## 3. Verificación de los cálculos

- Ocho años alineados; ambos conteos estrictamente positivos y P15–19≤P15–49. Todos los pesos están en [0,1].
- w varía de 0.167322865917 en 2016 a 0.156613962235 en 2023, es decir, aproximadamente 16.7323% a 15.6614% del total demográfico.
- Se verificó `Af=w/5` contra la función central existente, sin modificarla; `Vf0=(w2016/5)·0.83` reproduce 0.027775595742207.
- Las tasas originales son idénticas a las archivadas en la configuración de 2A que heredó la calibración constante. No contienen el factor w en esa ruta. El adaptador de Tr4 copia `schedule.k_f`; `stage2_diagnostics.references` también lo copia directamente, y el proveedor constante conserva esos valores. No se detectó ponderación quinquenal previa de k_f.
- Cada tasa propuesta es no negativa, menor que la original y cumple `k_propuesta/k=w`; se contrastó el cálculo con aritmética Decimal de 50 dígitos. Máxima diferencia absoluta: 6.66e-16 año⁻¹.
- No se comprobó una suma de siete pesos inexistentes; se verificó únicamente que la suma de los dos disponibles no excede uno.

Las verificaciones son aserciones del [script independiente](../examples/tr4_vaccination_quinquennial_study.py). No se ejecutó la suite de calibración para evitar llamadas de ajuste ajenas a esta etapa.

## 4. Comparación de tasas originales y ponderadas

La propuesta reduce la tasa en una fracción `1−w`, aproximadamente 83.27–84.34%. Es una consecuencia aritmética, **no evidencia de validez epidemiológica ni de mejor ajuste**. Se conserva año⁻¹ porque w es adimensional. No debe confundirse una tasa con la probabilidad anual ni con el flujo k·Sf.

Existe una diferencia no lineal decisiva. Para un grupo cerrado, tasas constantes un año, sin infección ni demografía:

- Aplicar el riesgo reducido w·k a todo el susceptible agregado implica una fracción vacunada `1−exp(−w·k)=1−(1−c)^w`.
- Tener una fracción fija w de susceptibles elegibles, vacunada con probabilidad c, implica vacunar `w·c` del susceptible total inicial.

| Año | 1−exp(−w·k) | w·c |
|---|---|---|
| 2016 | 0.497307325456 | 0.164578770916 |
| 2017 | 0.552333545894 | 0.164712924042 |
| 2018 | 0.519717927661 | 0.162646421691 |
| 2019 | 0.434948211505 | 0.157907774652 |
| 2020 | 0.018965295928 | 0.018051971275 |
| 2021 | 0.000717523756 | 0.000716165078 |
| 2022 | 0.098015741531 | 0.075714468883 |
| 2023 | 0.126225755959 | 0.090444563191 |

Son contrastes analíticos sin integración ODE y con w congelado dentro del año; no son predicciones de Tr4. En general no coinciden. Para 0<w<1 y c>0, la primera fracción es mayor que la segunda. En 2016 son 0.497307 y 0.164579, respectivamente. La discrepancia aparece porque mantener `Sf15–19≈w·Sf` durante toda la vacunación presupone una redistribución o reposición de la composición susceptible: la vacunación selectiva agotaría preferentemente el grupo elegible real. La aproximación puede coincidir al instante inicial o a primer orden con riesgos pequeños, pero no es una identidad anual, especialmente con coberturas cercanas a uno.

## 5. Interpretación epidemiológica

Si existiera un stock susceptible elegible por edad, el flujo sería `qV_real=k·Sf15–19`. Escribiendo `aS=Sf15–19/Sf`, para Sf>0, se tiene exactamente `qV_real=k·aS·Sf`. Sustituir aS por `w=P15–19/P15–49` requiere que la distribución etaria de susceptibles coincida aproximadamente con la de la población de referencia, en todos los tiempos en que se aplique la aproximación. Con Sf=0, ambos flujos deben ser cero y la razón aS no está definida.

La condición equivale a ausencia de diferencias etarias importantes en la fracción susceptible, bajo denominadores compatibles. **No equivale a conocer Sf15–19:** solo se conoce el tamaño poblacional de esa edad, que incluye susceptibles, vacunadas e infectadas u otros estados. Una población grande en ese quinquenio no determina su número de susceptibles.

Multiplicar la tasa por w conserva la interpretación de k como riesgo del grupo elegible solo si se interpreta el producto como un cierre del **flujo agregado**, con k aún referido a los elegibles. No convierte c en una cobertura equivalente observada sobre el total, ni valida que la cobertura original corresponda a esa edad. Si c proviniera de niñas de 9–11 años, aplicarlo a mujeres actuales de 15–19 cambia grupo, año y elegibilidad; no es una traducción automática de la historia vacunal.

Infección, recuperación, vacunación y demografía cambian tanto Sf como su composición etaria no observada. La vacunación selectiva puede reducir aS por debajo de w; entradas por edad y envejecimiento pueden reponerlo. El Tr4 agregado no calcula esos movimientos por edad, y Af efectivo entra en Sf sin etiqueta etaria. Así, w demográfico conocido no garantiza aS≈w tras el inicio ni cuantifica su error.

No disponer de compartimentos etarios permite usar un cierre aproximado del total, pero **no certificar que las personas vacunadas pertenecen exclusivamente a 15–19**, imponer su disponibilidad real o seguir su agotamiento y recambio. Lo defendible sería describirlo como «flujo agregado aproximado asociado al quinquenio bajo hipótesis de composición susceptible», no como vacunación exclusiva demostrada.

## 6. Limitaciones y relación con Vf0

La CI central usa `(P15–19/5)/P15–49·0.83=(w/5)·0.83`, no `w·0.83`. Divide por cinco para aproximar **una cohorte anual de 15 años** en 2016, con cobertura de 2012 registrada localmente como R521. No representa las cinco edades 15–19 vacunadas en 2016. Supone una distribución uniforme dentro del quinquenio y no reconstruye exhaustivamente supervivencia, infección ni todas las cohortes previas.

La propuesta w·k, en cambio, aproximaría un riesgo continuo sobre las **cinco edades actuales** durante cada año. No se debe introducir el factor 1/5 solo porque figura en Vf0: correspondería a otro objetivo de elegibilidad. Tampoco la propuesta representa retrospectivamente la vacunación de niñas de 9–11: en 2016 esas edades están fuera de Tr4 y su vacunación podría afectar el stock inicial o los ingresos vacunados futuros, según la cohorte y el año. Esos mecanismos requieren historia y un operador específicos que no se construyen aquí.

Riesgos de duplicación:

1. Multiplicar otra vez una k que ya estuviera normalizada al total mediante w duplicaría la ponderación. No ocurre en el calendario histórico inspeccionado, pero sí sería un riesgo en un futuro adaptador si se aplicara el factor en dos lugares.
2. Multiplicar w·k por un Sf15–19 ya seleccionado volvería a contar el peso. La propuesta es k·(w·Sf), no (w·k)·(w·Sf).
3. Vf0 y una tasa posterior no duplican necesariamente el mismo factor: son un stock previo y un flujo futuro distintos. Puede haber doble conteo epidemiológico si las coberturas posteriores incluyen a quienes ya estaban vacunadas o si se confunde revacunación con primera vacunación. Tr4 no conserva la historia vacunal al pasar por infección y recuperación.
4. Introducir un ingreso adicional de cohortes vacunadas además de una tasa agregada sin reconciliar las fuentes podría contar las mismas vacunaciones dos veces.

No se modifica Vf0 ni se sustituye por cero. La CI central es una referencia aproximada distinta de la estimación libre de la calibración. Reducir k no garantiza que desaparezca la solución de frontera Vf0≈0.9956 ni mejora identificabilidad: **no se evaluó ninguna trayectoria o función objetivo nueva**.

También quedan sin resolver los cinco quinquenios faltantes, la diferencia CONAPO/SICAM, la presencia de Cf fuera del rango etario estricto, la definición de cobertura, la historia de dosis y la elegibilidad real. Ninguna de estas limitaciones se corrige solo con una tasa menor.

## 7. Relación con la auditoría de vacunación anterior

La [auditoría previa](tr4_vaccination_scientific_audit.md) encontró flujos conservativos y uso único de eV, pero señaló la aplicación de riesgos al agregado susceptible sin elegibilidad y la insuficiencia de procedencia poblacional de las coberturas. Este estudio añade un peso demográfico calculable con datos existentes; no corrige ni invalida las identidades de aquellos flujos.

La propuesta aborda parcialmente la escala del grupo elegible, pero no identifica susceptibles por edad, no aclara el denominador de la cobertura y no convierte Vf en vacunación acumulada. Tampoco aporta una observación independiente de Vf0 o elimina las compensaciones con transmisión. Se mantienen HPV/CC, eV=0.93 y todos los parámetros tal como estaban; no se traslada esa eficacia al cálculo del peso ni se vuelve a multiplicar por ella la cobertura.

## 8. Recomendación metodológica y decisiones pendientes

**Comprobado:** existen ambos conteos positivos alineados en Python; w se calcula sin datos nuevos; las tasas originales no estaban ponderadas; w·k tiene unidades correctas; Af y Vf0 ya usan pesos relacionados, con una finalidad diferente. Los siete pesos no son verificables y el denominador SICAM no coincide con el demográfico.

**Hipótesis pendiente:** que el grupo elegible real sea 15–19, que c corresponda a ese grupo y periodo, y que su fracción entre susceptibles permanezca próxima a w. Bajo esas hipótesis la fórmula es defendible como aproximación de flujo instantáneo agregado, pero no como reproducción exacta de cobertura anual o vacunación exclusiva.

Se recomienda conservar estos resultados como evaluación preliminar y decidir primero: (1) definición y edades de la cobertura; (2) compatibilidad del universo demográfico con SICAM; (3) justificación o información independiente de la composición susceptible; (4) distinción entre vacunación al ingresar al rango y vacunación de todo el quinquenio. Si esas decisiones respaldaran un cierre agregado, correspondería autorizar y diseñar por separado su evaluación dinámica, explicando su sesgo de composición. **No se implementa esa opción en esta etapa ni se continúa con otra calibración.**

### Reproducibilidad y preservación

Los cálculos están en `annual_quinquennial_comparison.csv`, `age_group_inventory.csv`, `available_age_group_checks.csv`, `denominator_comparison.csv` y `analytic_coverage_contrast.csv`, dentro de [la carpeta nueva](../results/tr4_vaccination_quinquennial_study/study_20261109/). [Verificaciones y metadatos](../results/tr4_vaccination_quinquennial_study/study_20261109/study_checks.json).

Se comprobaron 1653 archivos existentes sin cambios mediante SHA-256 antes de crear este informe. Cero ODE, cero mínimos cuadrados. Presupuesto del diagnóstico: 55.25 segundos, incluidas huellas y cálculos; no hay presupuesto de optimización. Cada función nueva tiene comentario breve en español. No se utilizaron archivos MATLAB para extraer o reconstruir datos; las huellas de preservaci?n pueden incluir fixtures hist?ricos.

Reproducción desde la raíz, indicando dos destinos nuevos que no existan:

```powershell
python -B examples/tr4_vaccination_quinquennial_study.py --output results/tr4_vaccination_quinquennial_study/otra_ejecucion --report docs/otro_estudio_quinquenal.md
```

La protección rechaza sobrescrituras; el script no instala la tasa propuesta en ningún objeto de parámetros de Tr4.

### Cierre de entrega

Los CSV, verificaciones y este informe se guardaron correctamente. La primera ejecuci?n fall? ?nicamente al imprimir la tabla en una consola cp1252, por el car?cter super?ndice de las unidades; se corrigi? la salida final del script sin repetir ni alterar los c?lculos. El manifiesto inicial incluye 1653 archivos, entre ellos el propio script nuevo. La verificaci?n final conserva intactos los otros 1652 antecedentes y registra por separado esta correcci?n del script en `delivery_validation.json`.
