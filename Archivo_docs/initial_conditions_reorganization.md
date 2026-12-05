# Traslado de condiciones iniciales centrales (27/10/2026)

## Alcance

hpv.parameters.initial_conditions contiene InitialConditions,
calculate_initial_conditions() y las fórmulas centrales de 2016:
CI_Vf, CI_Vm, CI_If, CI_Im, CI_L, CI_H, CI_C, susceptibles, orden del
vector CI y presentación CI_100mil. Se conservan operaciones, constantes,
referencias y comentarios originales; las menciones históricas de ubicación
se acompañan de notas de alcance actual. No se revisan hipótesis científicas.

demography calcula resultados demográficos; progression conserva
reconstrucción y tasas; transmission conserva incidencias y
recuperación/eficacia. Af_100mil y Am_100mil permanecen en presentación,
según la reorganización anterior del usuario.

## Entradas y dependencias

- original_dataset() recupera los valores predeterminados de la nueva función.
- constants["initial_conditions"] concentra cobertura, vacunación masculina,
  prevalencias de infección y factores de lesiones/cáncer.
- constants["demography_assumptions"]["cohort_width"] es la única
  configuración de anchura, compartida con el constructor central.
- recalculate() construye una vez DemographyInputs con los conteos actuales.
  Pasa ese objeto y los resultados demográficos al constructor central.
  No vuelve a cargar los datos originales para calcular vacunación.
- El módulo nuevo depende de demography y utils.numerics, no de hpv.data ni
  de adaptadores de modelos. No se genera un ciclo de importaciones.
- Los cuatro constructores de condiciones iniciales específicos de modelos
  permanecen intactos; Tr0 conserva su propia vacunación inicial nula y
  Tr8 sus dos políticas masculinas explícitas.

## Compatibilidad y uso

Las importaciones históricas desde progression siguen disponibles:
ProgressionInitialConditions es alias de InitialConditions;
calculate_initial_conditions es la misma función reexportada.
La llamada sin argumentos conserva los resultados originales.

Al suministrar resultados demográficos debe proporcionarse también
demographic_inputs=... con los conteos del escenario. La antigua llamada
posicional (demography, transmission) debe actualizarse: la infección es
ahora entrada explícita CI_If=..., CI_Im=...; no se infieren conteos ni
se recargan entradas originales silenciosamente.

Los escenarios en memoria que se construyan manualmente deben utilizar
las nuevas rutas de constants y regenerar sus metadatos. No se implementó
una migración de esquemas de escenarios guardados.

## Evidencia y registros históricos

tests/fixtures/initial_conditions_reorganization/ conserva:

- Copias exactas previas de los seis módulos centrales afectados.
- before_outputs.npz: 6 222 arreglos de seis escenarios antes del traslado,
  incluidos los estados de cuatro modelos y la selección anual 2016–2040.
  Es evidencia de regresión Python, no una referencia MATLAB independiente.
- manifest.json: hashes previos y del archivo de resultados de regresión.
- source_lineage.json: suplemento de linaje que conserva hashes históricos,
  el estado previo de este workspace y los posteriores al traslado. Todos
  los manifiestos anteriores permanecen intactos; sus hashes se verifican.

Las pruebas existentes siguen comparando contra los MAT históricos:
460 valores generales y 22 valores A2, además de las pruebas por módulo.
En esas vistas de prueba se reconstruyen únicamente las escalas Af/Am por
100 000; no se vuelven a insertar en resultados demográficos ni se utiliza
la presentación redondeada como parámetro.

Antes del traslado la suite de 205 pruebas tenía 19 fallos y dos errores
por expectativas de presentación y controles de hashes de fuentes editadas.
Las pruebas se actualizan a la separación actual sin reemplazar referencias.

## Pendiente explícito

El script MATLAB de trabajo 9 - Parametrización Revisada/main_BD_ParamRev2016_2040.m
ya difería del snapshot histórico antes de este trabajo:

- Histórico: 9fbf82174343751089e2e53b5fab78d06ff39f02e4dc3f7f24f4e3dbc8e86209
- Workspace: 4e3ae6b00e1a9f43212e5b6a82299ffb32eccd9580dd84bb9e52e3b03d10c613

Las comprobaciones redundantes de identidad con ese script se señalan como
omitidas explícitamente; la integridad de los snapshots y los MAT sigue
verificándose. Esto no certifica la equivalencia del script actual con ese
snapshot ni sustituye una ejecución nueva de MATLAB. Las discrepancias
científicas previamente documentadas permanecen sin corrección.
