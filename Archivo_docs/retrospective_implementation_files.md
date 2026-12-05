# Archivos de la implementación retrospectiva

Resumen por archivo creado o modificado. Las ecuaciones y la parametrización central permanecen intactas.

| Archivo | Responsabilidad |
|---|---|
| `pyproject.toml` | Añade el extra opcional `reconstruction` con SciPy y Matplotlib. |
| `src/hpv/retrospective_reconstruction/__init__.py` | Exporta configuración, ejecución, comparación, persistencia y adaptación de estados. |
| `configuration.py` | Valida horizonte, paso, CI, cotas, pesos y políticas explícitas. La versión inicial solo ajusta dos betas. |
| `observations.py` | Recupera objetivos y escalas SICAM de la base central, conservando las clasificaciones. |
| `historical_parameters.py` | Extrae las tasas de 2016 y sustituye betas sin recurrir a las CI provisionales. |
| `adapters.py` | Inserta vacunados cero para obtener estados compatibles con Tr4, Tr6 y Tr8. |
| `dynamics.py` | Reutiliza las derivadas Tr4 y calcula los cinco flujos observables. |
| `trajectory.py` | Integra siete estados y cinco acumuladores mediante RK4 compartido; rechaza negatividad. |
| `objective.py` | Calcula residuos relativos ponderados y consistencia masculina derivada. |
| `fitting.py` | Ejecuta mínimos cuadrados con un predictor inyectable independiente de Tr4. |
| `horizons.py` | Construye el predictor Tr4 y compara horizontes configurados. |
| `diagnostics.py` | Comprueba balances, refinamiento y sensibilidad local respecto de las betas. |
| `storage.py` | Guarda y recupera JSON, CSV y NPZ sin repetir el ajuste ni usar pickle. |
| `examples/tr4_retrospective_least_squares.py` | Genera ejecuciones, sensibilidades, gráficas y el reporte con resultados reales. |
| `tests/test_retrospective_reconstruction.py` | Verifica acumuladores analíticos, residuos, reducción, balances, refinamiento y persistencia. |
| `docs/tr4_retrospective_least_squares.md` | Reporte generado para clase, con cifras, figuras, límites y preguntas para el asesor. |
| `docs/retrospective_implementation_files.md` | Este resumen. |
| `results/retrospective_reconstruction/<run_id>/` | Entradas centrales, resultados por horizonte, sensibilidades y comparación. |

Los nombres cortos de los archivos del módulo en esta tabla se refieren a
`src/hpv/retrospective_reconstruction/`.

## Verificación ejecutada

- 5 pruebas nuevas de reconstrucción: correctas.
- 19 pruebas existentes de simulación Tr4, Tr6 y Tr8: correctas.
- 3 pruebas existentes de consistencia de parámetros: correctas.

Comandos desde la raíz, usando el entorno Python del proyecto:

```text
python -B -m unittest discover -s tests -p test_retrospective_reconstruction.py -v
python -B -m unittest discover -s tests -p "test_tr*_simulation.py" -v
python -B -m unittest discover -s tests -p test_model_parameter_consistency.py -v
python -B examples/tr4_retrospective_least_squares.py --all-horizons
```

No se afirma haber ejecutado la suite completa del repositorio.
