# Tr4: entrega de formulación matemática

Se incluyen los componentes de Tr4, sus pruebas y una primera simulación
determinista RK4 del caso histórico mas fijo cero, con figuras y validación.
No se modifican Tr0, la base centralizada ni MATLAB. Tr6 y Tr8 quedan pendientes.

## Archivos y responsabilidades

- parameters.py: instantánea de las series centrales 2016–2040, adaptación de nombres,
  selección de tasas centrales y evaluación temporal. No contiene datos observados nuevos.
- initial_conditions.py: constructor propio de ocho compartimentos desde las CI centrales.
- equations.py: ocho derivadas y rhs(t, state, series), sin integración.
- simulation.py: integracion RK4 y comprobacion de balances de HPV y CC.
- __init__.py: interfaz pública sin ejecutar cálculos al importar.

Referencia: Matlab/10 - Trs/mod_Tr4HPV.m; composiciones:
Matlab/10 - Trs/main1_modelos_Tr.m. Orden inicial:
Set_CI.m, Set_X0.m y Set_Compartimentos0Mod.m de esa carpeta.
El snapshot de ecuaciones y SHA-256 está en tests/fixtures/tr4.
No se utiliza la base antigua como fuente de parámetros en producción.

## Parámetros y unidades

| Python | MATLAB / entrada central | Unidad conservada |
|---|---|---|
| A_f, A_m | pf.Af, pm.Am | personas normalizadas/año |
| J_d | pf.d = (pf.mfAs - pf.mCAs) + pf.muC | año⁻¹ |
| J_df | pf.df | año⁻¹ |
| J_dm | pm.dm | año⁻¹ |
| PL, PH, PrC | progresión y proyecciones centrales | año⁻¹ según supuesto original |
| gamma_f, gamma_m | pf.gammaf, pm.gammam | año⁻¹ |
| r_I | pf.rL, regresión LSIL → If | año⁻¹ |
| r_L | pf.rH, regresión HSIL → LSIL | año⁻¹ |
| eV | pV.eV | adimensional |
| beta_f, beta_m | calculadas con CI fijas de 2016 o entradas explícitas | año⁻¹ en las ecuaciones |
| k_f | pendiente de escenario explícito | año⁻¹ |

Las ecuaciones utilizan d=J_d, df=J_df y dm=J_dm directamente como tasas
anuales, sin valor absoluto ni normalización adicional por población. La salida
de CC es -d*Cf: muC está incluida una sola vez en pf.d. Af y Am no cambian.

Esta formulación difiere de MATLAB histórico: main1_modelos_Tr.m excluye muC
al reconstruir pf.d y mod_Tr4HPV.m aplica abs(J)/max(N,eps). El snapshot se
conserva como antecedente, sin exigir igualdad con las derivadas corregidas.
Las fuerzas de infección de HPV conservan sus denominadores protegidos.

incidence_f e incidence_m se conservan por separado. El modo predeterminado
beta_mode="explicit" mantiene las llamadas existentes: betas pendientes como None
o valores escalares/vectores suministrados con beta_source. No transforma estos
valores y permite aportar betas de una formulación histórica. Esto no restaura
los egresos antiguos de MATLAB, que fueron corregidos por separado.

El modo optativo beta_mode="tr4_calculated" obtiene los vectores mediante
calculate_beta_for_tr4(general). Rechaza beta_f, beta_m o beta_source simultáneos
para impedir selecciones ambiguas y transformaciones dobles. No utiliza Tr0.
k_f sigue pendiente hasta suministrarse con procedencia; None no equivale a cero.

## Betas anuales de HPV con referencia fija de 2016

Las incidencias proceden de hpv.data: casos femeninos de HPV y poblaciones SICAM;
la incidencia masculina se estima con los factores centrales. Los valores
2016–2023 son históricos procesados y 2024–2040 son proyecciones logísticas,
no observaciones futuras. La parametrización central no se modifica.

Los flujos de nuevas infecciones son:

- F_f = beta_f * (Im/Nm) * [Sf+(1-eV)*Vf].
- F_m = beta_m * [(If+L+H)/Nf] * Sm.

Las CI existentes de Tr4 de 2016 definen denominadores constantes:

- D_f = [Sf0+(1-eV)*Vf0] * Im0/Nm0 = 0.04714249479798738.
- D_m = Sm0 * (If0+L0+H0)/Nf0 = 0.02945076.

Para cada año y=2016,...,2040 se calcula beta_f[y]=incidence_f[y]/D_f y
beta_m[y]=incidence_m[y]/D_m. El resultado contiene dos vectores de 25 tasas en
año⁻¹. Con estados normalizados adimensionales, los flujos se expresan en
cantidades normalizadas por año bajo la convención central de incidencia.

Se validan estados finitos no negativos de 2016, totales positivos normalizados
a uno, eficacia constante entre cero y uno, incidencias finitas no negativas y
denominadores estrictamente positivos. No se sustituyen denominadores por eps.
La referencia, denominadores, eficacia, fórmulas, unidades y procedencia quedan
en metadata["beta_calculation"]. Las CI no se duplican en código de producción.

| Año | beta_f | beta_m |
|---|---:|---:|
| 2016 | 0.025636122369 | 0.060144209631 |
| 2022 | 0.012391069141 | 0.028744644923 |
| 2040 | 0.038090438518 | 0.089356292547 |

Los vectores se calculan antes de integrar y se interpolan linealmente en
2016+t. No se recalculan con el estado instantáneo en rhs(). Las CI actuales son
estimaciones epidemiológicas iniciales provisionales; estas betas no constituyen
una calibración validada de las trayectorias observadas. No se incorpora estimación
de CI por mínimos cuadrados ni recalibración automática.

La igualdad F_f(t,X2016)=incidence_f(t), F_m(t,X2016)=incidence_m(t) se cumple
en el estado de referencia fijo. Sobre una trayectoria X(t), cada flujo queda
multiplicado por D(X(t))/D(X2016), por lo que la igualdad no se impone durante
toda la simulación. La regresión desde L hacia If no es una nueva infección.

Tr4 no utiliza K de anticuerpos, tiempos umbral ni omega; no se importan ni se
crea un valor cero que sugiera una estimación. Esos parámetros se revisarán en Tr6.

## Evaluación temporal

at_time(t) conserva el calendario 2016+t, interpolación lineal con extrapolación
para las series y previous con extrapolación para k_f. Los escalares explícitos
son constantes. Los vectores explícitos deben tener 25 elementos, ordenados
2016–2040. La extrapolación original se conserva sin afirmar que esté validada
fuera de ese intervalo. No se impone continuidad artificial entre 2023 y 2024.

## Condiciones iniciales

Orden: Sf, Vf, If, L, H, Cf, Sm, Im. Año de la base revisada: 2016.
Escala: N0F=N0M=1; cantidades en personas normalizadas, no conteos absolutos.

Vector obtenido de la base central:
[0.9409056042577931, 0.027775595742206824, 0.024, 0.0062832,
 0.0007176, 0.00031800000000000003, 0.95, 0.05]

Sf se construye como N0F-(Vf+If+L+H+Cf); Sm=N0M-Im, igual que Tr4 MATLAB.
Si un escenario central introduce CI_Vm, Tr4 no incorpora ese compartimento
ni resta su valor en Sm. No debe confundirse esta elección de Tr4 con el
problema pendiente de Tr8, que sí contiene Vm.
No se inventan valores ausentes ni se reproducen los ceros silenciosos de Set_X0.
El acceso a un campo requerido ausente falla explícitamente.
La vacunación femenina inicial se conserva; no se aplica la anulación de Tr0.

### Condiciones históricas separadas

La base antigua Matlab/10 - Trs/BD_2016a2040.mat contiene N0F=N0M=100000,
prevIf=0.12, prevIm=0.156, prevLs=0.012296852159557805,
prevHs=0.017755169528578054, prevCC=0.001, prevVf=0.0181415 y prevVm=0.
Set_CI multiplica cada prevalencia por la población correspondiente.
Son antecedentes documentales, no entradas de esta implementación.
No se mezclan con las CI revisadas ni se instala otra parametrización.
El comentario de otro año en los scripts no cambia la identificación 2016
de las condiciones iniciales revisadas.

En Tr8 queda documentado para la entrega futura: Set_CI comprueba n==7 en la
rama de Tr4/Tr6/Tr8, por lo que Sm no descuenta V0M aunque Tr8 incluye Vm.
No se ha implementado ni corregido Tr8 en esta entrega.

## Uso sin simulación

~~~python
from hpv.data import original_dataset, recalculate
from hpv.models.tr4 import adapt_parameters, initial_conditions, rhs

general = recalculate(original_dataset())
initial = initial_conditions(general)
pending = adapt_parameters(general)
assert pending.at_time(0).beta_f is None

# Solo ejemplo sintético de prueba; no calibración epidemiológica.
parameters = adapt_parameters(
    general, beta_f=0.5, beta_m=0.8,
    beta_source="ejemplo sintético, sin calibración",
    k_f=0.1, vaccination_source="tasa explícita de ejemplo",
)
# Formulacion corregida con betas anuales; vacunacion solo ilustrativa.
calculated = adapt_parameters(
    general, beta_mode="tr4_calculated",
    k_f=0.1, vaccination_source="ejemplo sintetico, sin calibracion",
)

dX = rhs(0.0, initial.state, calculated)
~~~

No deben utilizarse los valores sintéticos como propuesta de parametrización.

## Verificación

tests/test_tr4.py verifica balances independientes con fracciones racionales,
tasas centrales en los 25 años enteros, unidades, interpolación y extrapolación,
ausencia de tasas negativas en 2016–2040 y contribución única de muC a CC.
Distingue las tasas directas de la normalización histórica por población y
comprueba que no se aplique valor absoluto. Conserva las pruebas de condiciones
iniciales, entradas y aislamiento. La extrapolación lineal no garantiza
positividad arbitrariamente lejos del calendario.

No se generó una referencia nueva ejecutando MATLAB. El snapshot comprueba
trazabilidad del código fuente; no es una referencia numérica independiente.
Los BD_C*.mat antiguos no validan las nuevas entradas revisadas.
Las derivadas corregidas difieren intencionalmente de MATLAB en los egresos.
Las betas calculadas reconstruyen incidencias en la referencia; no se calibran
trayectorias. La integracion determinista se documenta al final de este archivo.

Las pruebas de beta cubren los 25 valores anuales, referencias 2016/2022/2040,
interpolación y extrapolación, reconstrucción de incidencias con las ecuaciones,
rechazo de referencias e incidencias inválidas, ausencia de recálculo en rhs y
conservación del modo explícito. Los snapshots históricos no se actualizan.

## Escenarios compartidos de vacunacion HPV

adapt_parameters acepta vaccination_schedule= con un VaccinationSchedule de
hpv.utils. Solo utiliza schedule.k_f; la vacunacion masculina no forma parte
de Tr4. Se exige el calendario completo y ordenado 2016-2040, sin rellenar anos
faltantes. Se conserva la seleccion anual por valor previo de k_f y la extension
de los valores extremos fuera del calendario, igual que con una tasa explicita.

~~~python
from hpv.utils import vaccination_schedule
from hpv.models.tr4 import adapt_parameters

# Historia 2016-2023 y caso 4 desde 2024: 48 % femenino, 20 % masculino.
history = vaccination_schedule(scenario="historical_then_fixed", case=4)
parameters_a = adapt_parameters(
    general, beta_mode="tr4_calculated", vaccination_schedule=history,
)

# Cobertura personalizada fija desde 2016; Tr4 utiliza solo la femenina.
fixed = vaccination_schedule(scenario="fixed", female=0.70, male=0.40)
parameters_b = adapt_parameters(
    general, beta_mode="tr4_calculated", vaccination_schedule=fixed,
)
~~~

La utilidad conserva 0.9884 (OFFICIAL) para la cobertura femenina de 2018; ADMIN
0.98 no se selecciona. Su procedencia se copia en los metadatos de Tr4, junto con
el escenario, cobertura femenina y periodo de conversion. No se duplican las
coberturas ni se recalculan tasas dentro del adaptador o de las ecuaciones.

No se permite combinar vaccination_schedule con k_f o vaccination_source.
Las llamadas anteriores con k_f explicita y procedencia siguen funcionando;
sin escenario ni tasa explicita, k_f permanece pendiente. No cambian las betas,
las CI, progresiones ni los supuestos de permanencia en CC hasta el fallecimiento.

## Primera simulacion determinista de HPV y CC

El modulo tr4.simulation recibe parametros y CI ya construidos. simulate utiliza
RK4 compartido en hpv.utils.integration, sin ruido, ajustes, recortes ni
renormalizacion. El horizonte 2016-2040 corresponde a t=0..24, no a 25 anos.
Se separan los pasos que cruzan cambios anuales; la etapa final del intervalo
usa el limite izquierdo de la tasa y el siguiente intervalo usa el nuevo valor.
El selector at_time permanece intacto. validate_result evalua finitud, tolerancia
no negativa de 1e-12 y los residuos algebraicos de ambos balances con derivadas.
Estos residuos no son errores de diferencias finitas ni una cota del error global.

Ejecutar desde la raiz del proyecto:

~~~powershell
.venv/Scripts/python.exe -B examples/tr4_deterministic.py
~~~

El ejemplo ejecuta unicamente historical_then_fixed, case=0, beta calculada,
CI centrales de 2016 y pasos 0.1/0.05. Incluye 0.025 solo como diagnostico de
refinamiento del mismo caso. Exporta CSV, validation.json y cinco figuras PNG/SVG
a docs/tr4_figures, sin sobrescribir resultados existentes. La vacunacion
historica permanece activa hasta 2023; desde 2024 la tasa es cero. Las vacunadas
existentes permanecen en Vf bajo los supuestos del modelo. El caso no equivale
a vacunacion nula desde 2016. No altera la permanencia en CC hasta el fallecimiento.
