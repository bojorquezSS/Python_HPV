# Diagnósticos originales de Tr0, sin gráficas

## Entrega y alcance

Se añadieron:
- src/hpv/utils/metrics.py
- src/hpv/models/tr0/diagnostics.py
- tests/test_tr0_diagnostics.py
- tests/fixtures/tr0_diagnostics/manifest.json
- docs/tr0_diagnostics_results.json
- este informe

No se modificaron los módulos anteriores, los originales MATLAB, la base
centralizada, las ecuaciones ni el integrador. Tampoco se creó plotting.py de Tr0.
Las funciones nuevas no leen archivos, dibujan, generan números aleatorios ni
ejecutan simulaciones. El controlador externo utilizado para ejemplos sí genera
trayectorias explícitamente antes de llamar a los diagnósticos.

Los hashes de todos los .py anteriores se congelaron antes de la implementación.
El manifiesto nuevo registra también los hashes de los dos módulos añadidos y
enlaza la captura original B2 existente; no sustituye las referencias previas.

## Funciones implementadas

utils.metrics:
- series_metrics(values, epsilon=eps, value_unit=...): diferencias, razones,
  valores inicial/final y mínimos/máximos.
- SeriesMetrics: resultado con unidades explícitas.

models.tr0.diagnostics:
- compartment_metrics(result): métricas para los nueve compartimentos.
- disease_free_equilibrium_matlab(parameters, initial): DFE original.
- reproduction_number_matlab(parameters, initial): R0 original.
- death_indicator_matlab(t, If, dc, dF): integral original y truncamiento común.
- accumulated_deaths_matlab(result): adaptador de la trayectoria existente.
- cancer_incidence_matlab(result): flujo e integrales anuales originales.
- stochastic_statistics_matlab(CfSim, times): estadísticas de una matriz existente.
- ensemble_statistics_matlab(results): adaptador para resultados ya generados.
- diagnose_matlab(result): composición de indicadores, sin simulaciones internas.

Los sufijos _matlab distinguen expresamente las formulaciones originales.
No se implementaron versiones corregidas.

## Métricas generales

Fuente: B2/F_Paso6_metricas.m.

x0=X[0]; xfin=X[-1]
abs_change=xfin-x0
rel_change=(xfin-x0)/max(x0,eps)
fold=xfin/max(x0,eps)

eps=2.220446049250313e-16 por defecto, equivalente al eps escalar double MATLAB.
Se mantiene el máximo elemento a elemento, no abs(x0).
No hay multiplicación por 100 en rel_change.
El nombre abs_change significa diferencia firmada, no valor absoluto de la diferencia.

Entrada (tiempo,) produce escalares y (tiempo,serie) produce vectores por columna.
Valores inicial/final, diferencias, mínimos y máximos conservan las unidades
de entrada; rel_change y fold son adimensionales.
Una entrada inicial nula o negativa mantiene el denominador epsilon del original.
Por ello pueden obtenerse cocientes enormes; no se regularizan de otra forma.

Se rechazan explícitamente matrices vacías, dimensiones incompatibles, valores
no finitos y epsilon inválido. Esta validación estructural no equivale al manejo
implícito de entradas malformadas de MATLAB. No se omiten NaN silenciosamente.

## DFE y R0

Fuente: B2/F_Paso6_calcular_R0.m. Se opera con un escenario por llamada:

Sf=(bF*N0F)/(kF+dF)
Vf=(kF/dF)*Sf
Sm=(bM*N0M)/(kM+dM)
Vm=(kM/dM)*Sm
Nf=Sf+Vf
Nm=Sm+Vm

R0=sqrt(
 [beta_f*(Sf+(1-eV)*Vf)/(Nm*dM)] *
 [beta_m*(Sm+(1-eV)*Vm)/(Nf*(prC+gamma_f+dF))]
)

Se conserva dM en el denominador masculino, aunque el modelo utiliza
gamma_m+dM en la salida de Im. gamma_m no aparece en esta expresión R0.
No se aplica una corrección automática ni se interpreta ese valor como un R0
revisado científicamente.

DFE tiene unidades de personas normalizadas; R0 es adimensional.
Los compartimentos infectados, recuperados y cáncer del estado DFE se fijan a cero.
Las divisiones singulares conservan inf/nan sin introducir eps en el DFE.
Un radicando negativo admite resultado complejo, como sqrt de MATLAB.

## Indicador denominado muertes acumuladas

Fuente: B2/F_Paso6_muertes_acumuladas.m.

deltaD=trapz(t,(dc-dF)*If)

death_indicator_matlab conserva el truncamiento a la longitud común:
n=min(len(t),numero_filas_If). Integra por columna si recibe varias series.
El adaptador de SimulationResult utiliza exclusivamente su If y sus parámetros.
No usa Cf y no sustituye la fórmula por integral(dc*Cf).

El resultado se mantiene en personas normalizadas, sin multiplicación por 100000.
Un factor negativo o valores negativos de If pueden producir resultados negativos;
no se recortan. Una sola muestra produce integral cero.
Este nombre es el indicador histórico del código, no una validación de su
interpretación como mortalidad por cáncer.

## Incidencia de cáncer

Fuente: B2/Validacion_Incidencia_Tr0.m.

IncCC=prC*If
IncCC_100mil=IncCC*100000

Para cada j=0,...,floor(t_final)-1:
- intervalo cerrado [j,j+1];
- nodos: extremo inicial, muestras estrictamente interiores y extremo final;
- interpolación lineal del flujo a esos nodos;
- CasosCC[j]=trapz(nodos,flujo_interpolado)*100000.

No se suma una fracción de año final. Los años son tiempos transcurridos,
no etiquetas calendario. Un horizonte inferior a un año devuelve integrales vacías.
La extrapolación no se activa: fuera del soporte se devuelve NaN como interp1
por defecto, evitando la extrapolación constante predeterminada de np.interp.

flow: personas normalizadas/año.
flow_100k: casos/100000 mujeres iniciales/año.
annual_cases_100k: casos/100000 mujeres iniciales, integrados en el intervalo.

El script original construía una trayectoria con sigma=0 antes del análisis.
La función Python NO cambia sigma ni ejecuta el modelo: si se desea esa
reproducción, el llamador debe suministrar una trayectoria determinista.
También puede analizar una trayectoria estocástica, identificada como tal.

## Estadísticas estocásticas

Fuente: B2/Analisis_Estocastico_Tr0.m.
La matriz CfSim tiene dimensiones (tiempo,trayectorias).

Media por instante: mean(CfSim,axis=1).
Percentiles: ordenar por fila; para p=0.025 y p=0.975:
pos=1+(N-1)*p; i=floor(pos); a=pos-i;
percentil=(1-a)*ordenado[:,i-1]+a*ordenado[:,i].

Se adapta la indexación desde uno a cero, manteniendo el orden de operaciones.
No se sustituye por una convención diferente de np.percentile.
Son percentiles descriptivos de trayectorias, no intervalos de confianza de la media.

Se conservan:
- negativos=any(CfSim<0,axis=0);
- número de trayectorias negativas;
- porcentaje=100*mean(negativos);
- mínimo global y número de trayectorias.

Al menos dos trayectorias: el original accede a i+1 y no define el caso N=1.
Se lanza un error claro para ese caso, sin inventar un percentil corregido.
El adaptador de SimulationResult exige tiempos, parámetros y condiciones iniciales
iguales; no combina silenciosamente casos de cobertura o políticas beta distintas.

Ninguna función fija semillas, modifica sigma o llama al integrador.

## Referencias y resultados numéricos

De BD_param.mat, caso 0, beta histórica y sigma=0.0003:
- R0=0.0035490984094627906, diferencia con MATLAB guardado: 0.
- deltaD Python=0.0015004989897704191.
- deltaD MATLAB=0.0015004989897704187.
- Error absoluto=4.336808689942018e-19, compatible con orden de suma en cuadratura.
- DFE: Sf=Nf=1.2551011482897825; Sm=Nm=1.3291929863076373; Vf=Vm=0.
- Cf inicial=0.00031800000000000003.
- Cf final=0.0005351233197031343.
- Cambio firmado Cf=0.00021712331970313425.
- Cambio relativo Cf=0.6827777349155164 (no 68.277...).
- Cociente Cf=1.6827777349155164.

Las 20 métricas de extremos disponibles en el .mat se cotejan.
No se infiere una trayectoria nueva desde esos diagnósticos.

Ejemplo determinista, caso 0, sigma=0:
| Indicador original | Beta histórica | Beta calculada Tr0 |
|---|---:|---:|
| R0 | 0.0035490984094627906 | 0.10641711221030065 |
| deltaD normalizado | 0.0015004989897703356 | 0.0015279307389743158 |
| Casos CC/100000 en [0,1] | 928.0230042747577 | 937.7099315856003 |
| Casos CC/100000, suma 25 intervalos | 1143.5133447192286 | 1164.418771179092 |

Estos ejemplos son resultados Python usando las ecuaciones migradas y el
integrador ya validado; no hay una tabla anual MATLAB exportada para cotejarlos.

Ejemplo reproducible de 100 trayectorias Python, caso 0, beta histórica y sigma=0.1:
- Generador NumPy PCG64, seed=123.
- Se consumen primero 250 normales en una llamada determinista, como el orden
  del script MATLAB, pero NO se asume igualdad entre generadores MATLAB/NumPy.
- Cf medio a 25 años: 0.0005357555550460297.
- Percentil 2.5: 0.00017329289554293947.
- Percentil 97.5: 0.0010286362998254825.
- Trayectorias negativas: 0/100; mínimo global: 0.00013361369243913572.
No es prueba de no negatividad ni una comparación estocástica directa con MATLAB.
No se guardaron nuevas trayectorias como referencias de validación.
El resumen completo de los 14 escenarios/políticas está en tr0_diagnostics_results.json.

## Qué se verificó y qué permanece pendiente

| Componente | Referencia independiente | Alcance |
|---|---|---|
| Métricas | 20 valores MATLAB guardados; cálculos Fraction | Igualdad numérica y casos cero/negativos. |
| DFE | Expresiones leídas del MATLAB original, Decimal 80 dígitos | 7 escenarios x 2 políticas; no DFE exportado independiente. |
| R0 | Escalar MATLAB guardado y expresiones Decimal | Error guardado 0; máximo Decimal en 14 casos 1.3877787807814457e-17. |
| Muertes | Escalar MATLAB guardado y cuadratura racional | Fórmula, signo, truncamiento y dimensiones. |
| Incidencia anual | Ejemplo lineal analítico y integración/interpolación Fraction | Se verifican los 25 intervalos de la trayectoria guardada; no tabla MATLAB guardada. |
| Estadísticas | Matrices manuales, referencias racionales y posiciones para N=100 | Media, percentiles y negatividad; no conjunto estocástico MATLAB disponible. |

Sigue pendiente ejecutar/exportar las tablas anuales y el ensemble MATLAB
correspondiente con incrementos compartidos para una comparación directa completa.
No se ejecutó MATLAB en esta entrega ni se validaron bibliografía o interpretación
epidemiológica.

## Compatibilidad y pruebas

Comando:
~~~powershell
.\.venv\Scripts\python.exe -B -m unittest discover -s tests -q
~~~
120 pruebas aprobadas, sin omisiones: 102 anteriores y 18 nuevas.
No se cambiaron las pruebas anteriores.

Se prueba que los diagnósticos:
- no modifican estados, tiempos, parámetros ni el RNG;
- funcionan con el integrador, ecuaciones, RNG y lectura de archivos bloqueados;
- mantienen las unidades y las formas;
- rechazan estructuras vacías/incompatibles y ejes temporales inválidos.

Las diferencias funcionales explícitas son las validaciones de estructura y
la exigencia N>=2, en vez de errores implícitos o resultados malformados.
Las fórmulas originales y sus inconsistencias permanecen.

## Uso

~~~python
from hpv.models.tr0.diagnostics import (
    diagnose_matlab, ensemble_statistics_matlab
)
from hpv.utils.metrics import series_metrics

# result y paths ya fueron obtenidos fuera de los diagnósticos.
report = diagnose_matlab(result)
print(report.R0)
print(report.accumulated_deaths)
print(report.cancer_incidence.annual_cases_100k)
print(report.metrics["Cf"].rel_change)

statistics = ensemble_statistics_matlab(paths)
print(statistics.mean[-1], statistics.p025[-1], statistics.p975[-1])

generic = series_metrics([4, 8, 2], value_unit="persons")
assert generic.abs_change == -2
assert generic.rel_change == -0.5
~~~
