# Cierre de la migracion determinista a LSODA

Fecha: 05/11/2026, America/Hermosillo. **Etapa funcional y numerica cerrada**, por aceptacion expresa del usuario. Este registro es documental: no introduce cambios cientificos ni modifica produccion, pruebas, minimos cuadrados, MATLAB, hashes o snapshots. Se conservan todos los resultados anteriores. No se repitieron pruebas ni simulaciones.

## Decision vigente y rutas confirmadas

Se registra `scipy.integrate.solve_ivp(method="LSODA")` como integrador determinista predeterminado de Tr0, Tr4, Tr6 y Tr8. El backend comun es [integrate_ode](../../src/hpv/utils/integration.py): tolerancias configurables, reinicios anuales, extremos por la izquierda y comprobacion de `sol.success`.

| Ruta publica | Valor predeterminado vigente |
|---|---|
| Tr4/Tr6/Tr8: `simulation.simulate` | LSODA |
| Tr0: `simulation.simulate_deterministic`, `main.RunConfig` y CLI determinista | LSODA; requiere sigma=0 |
| Tr0: API historica `simulation.simulate` y `simulate_scenarios` | Euler-Maruyama, incluso si se proporciona sigma=0; compatibilidad conservada |
| Alternativa determinista explicita `method="rk4"` | RK4 de referencia disponible |
| Tr0 estocastico | Euler-Maruyama; consumo aleatorio conservado |

Para nuevas simulaciones deterministas de Tr0 se utiliza `simulate_deterministic` o el controlador determinista. Esta decision no cambia silenciosamente las API historicas.

## Validacion funcional aceptada

Se adopta el [informe solve_ivp](../solve_ivp_lsoda_validation.md): 13 configuraciones, diferencia maxima frente a odeint de **8.23e-9** y **1.21e-9** en estados finales. Las pruebas focalizadas registran 110 metodos: 109 aprobados y una asercion historica de identidad. La suite general posterior a los cambios registra **603 pruebas, 77 entradas de fallo historico y cero errores**, sin fallos funcionales identificados. La suite general conserva el estado FAILED; el cierre funcional no lo transforma en exito historico.

## Clasificacion de las 77 aserciones

Se revisaron sus mensajes efectivos y los informes CP1, CP2 y el diagnostico historico final. [Anexo individual](classification_77.md) y [registro con los 77 identificadores originales](classification_77.json).

| Origen determinado | Entradas | Disposicion |
|---|---:|---|
| Tecnico/documental explicado (T) | 13 | Conservar diferencias y aserciones; no modificar referencias |
| Cientifico documentado, aprobacion pendiente (C) | 2 | Mantener la reserva cientifica previa |
| Delta historico completo no demostrado (U) | 62 | Auditoria de trazabilidad pendiente; no inferir equivalencia ni defecto |

Los 13 T incluyen tres aserciones de catalogo por la adaptacion aceptada de la referencia determinista de Tr0, dos endpoints de auditoria desplazados por LSODA, tres pares de docstrings, dos AST que incluyen documentacion, dos aserciones sobre el mismo cambio documental MATLAB demografico y la preservacion literal de comentarios.

Los dos C son **#17: parametros de Tr6 (C3, J_d/muC, beta y escenarios)** y **#45: script MATLAB de anticuerpos HPV18**. Las decisiones anteriores los documentan, pero mantienen pendiente su aprobacion cientifica. La aceptacion de LSODA autoriza su migracion numerica y no concede aprobacion retroactiva a esos cambios. Por ello no se los etiqueta como cambios cientificos legitimados de forma definitiva. C1/C2 de recalculate/provenance tambien conservan sus reservas previas: no son las condiciones efectivamente fallidas de estas dos filas.

En los 62 U hay etapas posteriores conocidas y legitimas, incluida la migracion tecnica LSODA y los modos demograficos previamente documentados; eso no reconstruye todo el salto desde una fuente historica ausente. La legitimidad de una etapa concreta y la identidad del archivo completo son proposiciones distintas. Los estados A/C/E originales permanecen intactos: esta tabla clasifica 77 aserciones, no reemplaza la auditoria de los 28 contenidos E ni reabre la migracion MATLAB-Python ya aceptada.

## Continuacion de Tr4: preparada la base, frontera identificada

La base determinista validada esta preparada para continuar el trabajo de reconstruccion y ajuste. **La ruta retrospectiva existente no ha migrado a LSODA y no queda certificada como ajuste cientifico definitivo.** Se conserva una demostracion previa de minimos cuadrados, sin ejecutarla ni modificarla.

La ruta que todavia usa RK4 por defecto es [retrospective_reconstruction/trajectory.py](../../src/hpv/retrospective_reconstruction/trajectory.py): `integrate` llama directamente a `rk4_step`, con `Configuration.step=0.05`. Integra siete estados reducidos y cinco acumuladores en las mismas etapas; no llama al `simulate` determinista de Tr4.

Sus consumidores son [horizons.py](../../src/hpv/retrospective_reconstruction/horizons.py) (`run`, `compare` y la prediccion inyectada al ajuste), [diagnostics.py](../../src/hpv/retrospective_reconstruction/diagnostics.py) (refinamiento y sensibilidad) y [el ejemplo retrospectivo](../../examples/tr4_retrospective_least_squares.py). El optimizador [fitting.py](../../src/hpv/retrospective_reconstruction/fitting.py) es independiente del integrador mediante `predict`; por esa cadena actualmente evalua RK4. **No se modifico ninguno de esos archivos.**

Antes de una futura conexion a LSODA habra que definir explicitamente su interfaz para estados/acumuladores y anos calendario, y el tratamiento de `RuntimeError` del solver (el objetivo actual captura ValueError, FloatingPointError y OverflowError). Tambien requieren decision metodologica sus hipotesis demostrativas: parametros constantes de 2016, vacunacion nula provisional y semilla sintetica. No se resuelven en este cierre.

Se confirmo por lectura de metadatos que la instalacion declara solo extras test/plotting y SciPy opcional, mientras `pyproject.toml` declara reconstruction y SciPy obligatoria. Esa desalineacion tecnica ya documentada no impidio las validaciones existentes, pero limita afirmar reproducibilidad de una instalacion limpia. No se reinstalo ni regenero metadata.

**Entrega de cierre:** solo este informe y los dos anexos nuevos. Quedan separados el cierre funcional aceptado, la auditoria historica pendiente y las decisiones futuras del ejercicio retrospectivo de Tr4.
