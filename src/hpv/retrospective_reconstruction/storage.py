"""Persistencia sin pickle; la recuperación no ejecuta optimización."""
from dataclasses import asdict
from pathlib import Path
import csv
import hashlib
import json
import numpy as np
from .trajectory import Trajectory
from .configuration import COMPARTMENTS
from .observations import INDICATORS

# Serializa tipos NumPy sin permitir valores JSON no finitos.
def write_json(path, value):
    Path(path).write_text(json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False,
        default=lambda x: x.tolist() if isinstance(x, np.ndarray) else x.item()), encoding="utf-8")

# Guarda configuración, resultados, trayectoria y procedencia del escenario.
def save(result, directory, metadata=None):
    root = Path(directory)
    root.mkdir(parents=True, exist_ok=False)
    t, o, opt = result["trajectory"], result["observations"], result["optimizer"]
    write_json(root/"configuration.json", asdict(result["configuration"]))
    write_json(root/"parameters.json", asdict(result["parameters"]))
    write_json(root/"observations.json", asdict(o))
    write_json(root/"diagnostics.json", result["diagnostics"])
    write_json(root/"state_2016.json", dict(zip(COMPARTMENTS, t.state_2016)))
    write_json(root/"fit.json", {"betas": opt.x, "success": bool(opt.success), "status": int(opt.status),
        "message": opt.message, "nfev": opt.nfev, "njev": opt.njev, "cost": opt.cost,
        "weighted_squared_error": float(2*opt.cost), "residuals": opt.fun,
        "optimality": opt.optimality, "active_mask": opt.active_mask,
        "invalid_evaluations": result["invalid"]})
    np.savez_compressed(root/"trajectory.npz", years=t.years, states=t.states,
        cumulative=t.cumulative, index_2016=t.index_2016, scales=t.scales)
    with (root/"trajectory.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["year", *COMPARTMENTS, *["cumulative_normalized_"+j for j in INDICATORS]])
        writer.writerows(np.column_stack([t.years, t.states, t.cumulative]))
    with (root/"comparison.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["indicator", "classification", "target", "simulated", "signed_error", "absolute_error", "relative_error"])
        for name, kind, y, pred in zip(INDICATORS, o.classification, o.targets, t.cases):
            writer.writerow([name, kind, y, pred, pred-y, abs(pred-y), (pred-y)/y])
    sources = [Path(__file__).parents[1]/"models"/model/"equations.py" for model in ("tr4", "tr6", "tr8")]
    hashes = {str(p.relative_to(Path(__file__).parents[1])): hashlib.sha256(p.read_bytes()).hexdigest() for p in sources}
    write_json(root/"manifest.json", {"schema_version": 1, "compartments": COMPARTMENTS,
        "state_units": "normalized quantities; separate initial sex totals equal one",
        "accumulator_units": "normalized events since historical start",
        "count_conversion": "fixed 2016 SICAM populations times annual accumulator differences; no extra division",
        "scope": "Computational exercise; HPV16/SICAM population correspondence unconfirmed",
        "equation_sha256": hashes, "metadata": metadata or {}})
    return root

# Recupera exactamente los arreglos guardados sin recalcular parámetros ni ajustar.
def load(directory):
    root = Path(directory)
    with np.load(root/"trajectory.npz", allow_pickle=False) as z:
        trajectory = Trajectory(z["years"].copy(), z["states"].copy(), z["cumulative"].copy(),
                                int(z["index_2016"]), z["scales"].copy())
    return {"trajectory": trajectory, **{name: json.loads((root/(name+".json")).read_text(encoding="utf-8"))
            for name in ("configuration", "parameters", "observations", "fit", "diagnostics", "manifest", "state_2016")}}
