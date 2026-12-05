"""Orquestación del caso Tr4 y comparación condicional de horizontes."""
from dataclasses import replace
from .observations import from_dataset
from .historical_parameters import reference_parameters, with_betas
from .trajectory import integrate
from .fitting import solve
from .diagnostics import diagnose

CANDIDATE_HORIZONS = (5, 10, 15, 20, 30)

# Construye una predicción Tr4 conservando independiente el optimizador.
def run(dataset, configuration):
    observations = from_dataset(dataset)
    reference = reference_parameters(dataset)
    # Reutiliza parámetros fijos y observaciones en todas las evaluaciones.
    def predict(betas):
        return integrate(configuration, with_betas(reference, betas), observations).cases
    optimizer, invalid = solve(predict, observations, configuration)
    parameters = with_betas(reference, optimizer.x)
    trajectory = integrate(configuration, parameters, observations)
    diagnostics = diagnose(trajectory, configuration, parameters, observations, optimizer)
    return {"configuration": configuration, "observations": observations, "parameters": parameters,
            "optimizer": optimizer, "invalid": invalid, "trajectory": trajectory, "diagnostics": diagnostics}

# Compara escenarios sin interpretar el menor error como año de origen.
def compare(dataset, configuration, horizons=CANDIDATE_HORIZONS):
    return [run(dataset, replace(configuration, horizon=int(h))) for h in horizons]
