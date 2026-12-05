# Primera entrega Tr0: ecuaciones e integración

## Alcance y archivos

Se añadieron únicamente los cinco componentes ejecutables autorizados:
- src/hpv/models/tr0/parameters.py
- src/hpv/models/tr0/initial_conditions.py
- src/hpv/models/tr0/vaccination.py
- src/hpv/models/tr0/equations.py
- src/hpv/models/tr0/simulation.py

Se añadieron los marcadores __init__.py de models y tr0, tests/test_tr0.py,
capturas de referencia en tests/fixtures/tr0 y esta documentación.
No se implementaron diagnostics.py ni plotting.py. No se incorporan L/H,
omega, control óptimo, algoritmos de calibración ni parámetros anuales variables.

La fuente principal es Matlab/2 - A2_267-Mex/B2 - Parametrización revisada.
B1 no participa. Todos los .m y .mat de B2 se copiaron como referencias de prueba,
con rutas y SHA-256 en tests/fixtures/tr0/manifest.json. Los originales son de
sólo lectura. El mismo manifiesto verifica que no cambiaron los módulos de
parameters/ ni data/ existentes. No se ejecutó MATLAB.

## Construcción de parámetros y condiciones iniciales

parameters_2022(general, initial, ...) extrae general.at_year(2022).
Nombres MATLAB conservados en el objeto específico de Tr0:
- bF=Af; bM=Am; dF=df; dM=dm.
- gamma_f=gammaf; gamma_m=gammam; prC=PrC; dc=d.
- eV=pV.eV; incidence_f/incidence_m se conservan por separado.
- sigma=0.3/1000 por defecto, exactamente BD_Mx2022_Rev.m.
- kF/kM proceden del escenario, mediante -log(1-c)/T.

Todos los parámetros generales quedan fijos en 2022 durante la simulación.
Los 25 años son tiempo transcurrido 0–25, no una solicitud de parámetros
generales hasta 2047. No se extiende ni interpola la base centralizada.

El objeto incluye metadatos; as_model_parameters() devuelve el contenedor
genérico ModelParameters, separado de los parámetros generales.

initial_conditions(general) construye el vector exclusivo de Tr0, en orden:
Sf, Vf, If, Rf, Cf, Sm, Vm, Im, Rm.

Reutiliza las prevalencias de infección y el cálculo de CI_C de la base, evitando
duplicar sus datos y fórmulas. No importa el vector general de progresión.
Reinicia vacunación y recuperados a cero, omite L/H y calcula:
S0F=N0F-V0F-I0F-R0F-C0F; S0M=N0M-V0M-I0M-R0M.
Las entradas originales producen:
[0.9756819999999999,0,0.024,0,0.00031800000000000003,0.95,0,0.05,0].
Ambas poblaciones iniciales suman 1.

Son condiciones de inicio de Tr0 usando las prevalencias prescritas originales,
no estados simulados para 2022 ni una estimación temporal nueva de prevalencias.
Modificar estas constantes en la base y recalcular propaga el cambio al constructor.

## Dos políticas beta explícitas

BetaMode.MATLAB_REPRODUCTION (predeterminada):
beta_f=incidence_f=0.0005841459125157296;
beta_m=incidence_m=0.0008465516389037722.

Esto reproduce el principal actual, que imprime las beta revisadas pero no
las asigna a param antes de simular. No se presenta la incidencia como un
coeficiente calibrado: se identifica expresamente la compatibilidad histórica.

BetaMode.TR0_CALCULATED:
beta_f=incidence_f/[S0F*(I0M/N0M)]=0.011974104524132447;
beta_m=incidence_m/[S0M*(I0F/N0F)]=0.03712945784665667.

adjust_beta_for_tr0() es una función independiente. Recibe explícitamente las
condiciones iniciales y no cambia la base general ni la otra política.
Mantiene los denominadores de main_A2.m, sin añadir términos de vacunados.
No se trata de una calibración por optimización.

## Ecuaciones y unidades

equations.py conserva las nueve expresiones de modTr0.m, con el orden y
agrupación de multiplicación/división originales. drift devuelve las nueve
derivadas; diffusion devuelve nueve coeficientes de un único ruido escalar.

Nf=Sf+Vf+If+Rf+Cf; Nm=Sm+Vm+Im+Rm se recalculan desde el estado actual.
El reclutamiento usa bF*N0F y bM*N0M, no las poblaciones actuales.
La salida de cáncer es dc*Cf; no se añade dF*Cf.
El único coeficiente de difusión no nulo es sigma*Cf:
durante el bucle original NfH(n)=Cf(n), pese a su comentario inconsistente.

Estados: personas normalizadas, sin renormalización posterior.
Derivadas: personas normalizadas/año.
b, d, gamma, prC, dc, k y beta siguen las unidades anuales del original;
eV es adimensional. Los incrementos dW tienen unidades de raíz de año.
El código MATLAB no especifica rigurosamente las unidades brownianas de sigma;
los metadatos registran esa ausencia, sin reinterpretarlo científicamente.

## Integración, escenarios y aleatoriedad

simulate(p, initial) usa Euler–Maruyama:
x[n+1]=x[n]+h*drift(x[n])+diffusion(x[n])*dW[n].
Toda la actualización utiliza el estado anterior. El término aleatorio se añade
después de la suma determinista, como en MATLAB.

Predeterminados: h=0.1 años, duración=25, 250 actualizaciones, 251 muestras.
Con sigma=0 se obtiene Euler explícito, no solve_ivp. No hay tolerancias
adaptativas, recortes de negatividad, eventos ni modificación de denominadores.
Los chequeos nuevos son estructurales: formas, valores finitos, denominadores
no nulos y una duración que sea múltiplo del paso.

brownian_increments acepta exactamente un vector de 250 incrementos ya escalados
por sqrt(h). No son normales estándar ni se vuelven a escalar.
Sin ese argumento se generan standard_normal(count)*sqrt(h).
Puede suministrarse un numpy.random.Generator; no se modifica el RNG global.
Incluso con sigma=0 se consumen los normales si no se suministran incrementos,
preservando la conducta del bucle MATLAB. Igual semilla en NumPy y MATLAB no
garantiza los mismos números normales; la comparación entre lenguajes debe
compartir los incrementos completos.

SimulationResult contiene tiempos, estados (251,9), incrementos, parámetros
y condiciones iniciales. matlab_outputs() proporciona copias de M y nM usando
vectores NumPy 1-D, incluida la agrupación original de la suma poblacional final.
No se devuelve NfH, pues el original tampoco lo exporta.

simulate_scenarios() hace siete llamadas separadas, una por escenario.
Se conserva la lista (0,0), (.48,0), (.70,0), (.90,0), (.48,.20), (.70,.40), (.90,.90)
y T=1 por defecto. Puede recibir un diccionario de incrementos por caso.
No utiliza ni generaliza silenciosamente el bucle multicolumna incompleto de
MATLAB. Las trayectorias no comparten arrays mutables.

## Ejemplos

~~~python
import numpy as np
from hpv.data import original_dataset, recalculate
from hpv.models.tr0.initial_conditions import initial_conditions
from hpv.models.tr0.parameters import BetaMode, parameters_2022
from hpv.models.tr0.simulation import simulate, simulate_scenarios

general = recalculate(original_dataset())
initial = initial_conditions(general)

# Referencia determinista con beta histórica de MATLAB.
p = parameters_2022(general, initial, sigma=0, case=0)
reference = simulate(p, initial, brownian_increments=np.zeros(250))

# Variante beta, independiente.
adjusted_p = parameters_2022(
    general, initial, beta_mode=BetaMode.TR0_CALCULATED, sigma=0, case=0
)
adjusted = simulate(adjusted_p, initial, brownian_increments=np.zeros(250))

# Trayectoria estocástica reproducible: guardar estos incrementos al compartir.
dW = np.random.default_rng(123).standard_normal(250)*np.sqrt(0.1)
stochastic_p = parameters_2022(general, initial)  # sigma original 0.0003
stochastic = simulate(stochastic_p, initial, brownian_increments=dW)

all_cases = simulate_scenarios(
    general, sigma=0,
    brownian_increments={case: np.zeros(250) for case in range(7)}
)
M, nM = reference.matlab_outputs()
~~~

## Pruebas y alcance real de la equivalencia

Comando:
~~~powershell
.\.venv\Scripts\python.exe -B -m unittest discover -s tests -q
~~~
Resultado: 86 pruebas aprobadas, sin omisiones (70 anteriores y 16 de Tr0).

1. Parámetros: todos los campos de param del BD_param.mat coinciden.
2. Condiciones iniciales: todos los campos X0 coinciden, con orden explícito.
3. Vacunación: las siete coberturas se extraen de F_Set_EsqVac.m y las tasas se
   contrastan con logaritmos Decimal independientes de producción.
4. Derivadas/actualización: las nueve expresiones se leen literalmente de
   modTr0.m.txt y se evalúan con Decimal de 80 dígitos, sin llamar al integrador
   o a la deriva productivos. Incluye estados con vacunados no nulos.
5. Determinista: se contrastan 14 trayectorias completas (7 casos x 2 políticas),
   cada una con 251 x 9 valores. Error absoluto máximo 1.3322676295501878e-15;
   relativo máximo sobre valores no nulos 3.2341608459064106e-15.
   Tolerancia de prueba: rtol=5e-13, atol=1e-30.
6. Estocástico: dos trayectorias con incrementos explícitos de signo alterno y
   sigma=0.1 frente a las expresiones originales Decimal. Errores absolutos
   máximos 8.881784197001252e-16 y 6.661338147750939e-16.
7. Trayectoria MATLAB guardada: las ocho actualizaciones sin ruido directo se
   cotejan en sus 250 pasos, usando los estados guardados (2 000 valores).
   Error absoluto máximo 0. Esta prueba usa el Cf estocástico guardado para
   calcular Nf; no confunde dicha trayectoria con una simulación determinista.
8. Se prueban propagación de entradas generales, independencia de escenarios,
   escala/consumo del RNG, ausencia de clipping y ejecución sin lecturas .mat.

Limitación: no se ha ejecutado MATLAB nuevamente. La referencia determinista
completa es una evaluación independiente de sus expresiones fuente, no una salida
determinista previamente exportada por MATLAB. BD_param.mat es estocástico,
no guarda dW ni el estado del RNG. No se afirma equivalencia completa de su Cf.
No se infiere dW desde Cf para presentarlo como referencia independiente.
Para cerrar esa comparación se necesitan incrementos y resultados exportados
desde MATLAB en una etapa posterior.

## Comparación preliminar de beta (sigma=0)

Caso 0, cobertura 0/0:
- MATLAB: If(25)=2.908931885544434e-20;
  Im(25)=3.2166972273336914e-18; Cf(25)=0.0005356026158111747.
- Beta calculada: If(25)=2.931607303379188e-19;
  Im(25)=3.789006793028691e-18; Cf(25)=0.0005453516318606289.

Caso 6, cobertura 90/90:
- MATLAB: Cf(25)=0.0005353239279238857.
- Beta calculada: Cf(25)=0.0005395333075682403.

Son resultados de Euler con paso fijo, no validación epidemiológica.
docs/tr0_beta_comparison.csv conserva los 14 casos y sus errores Decimal.
El Cf(25)=0.0005351233197031343 de BD_param.mat no es el valor determinista:
esa base usa sigma=0.0003 y una realización de ruido no guardada.

## Inconsistencias originales documentadas, sin corrección

- R0: el auxiliar original utiliza dM en lugar de gamma_m+dM en su denominador
  masculino. No se implementó ni corrigió ese auxiliar en esta entrega.
- Muertes: el original integra (dc-dF)*If, no dc*Cf. Pendiente de migración.
- Métricas: se preserva el diagnóstico previo de nombres de función/archivo,
  cuatro salidas solicitadas donde existen cinco y códigos [4,41,42,43]
  incompatibles con los siete escenarios actuales. No se migraron aún.
- Figuras: algunas omiten el punto final con 1:n. No hay gráficas nuevas.
- Escenarios: se mantienen las coberturas originales, pero se ejecutan en llamadas
  independientes conforme a la autorización; no se replica el fallo multicolumna.
- NfH: se reproduce Cf en la difusión; el cambio de definición al final no cambia
  el integrador. La agrupación original final de Nf sí se conserva en la salida.
- Beta: la variante calculada no sustituye la referencia MATLAB.
- No se repara negatividad con clipping ni se cambia el modelo probabilístico.

No se modificaron archivos MATLAB ni los módulos de la etapa anterior.
