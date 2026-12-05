"""Genera comparaciones reproducibles sin modificar referencias historicas."""
import importlib
import json
from pathlib import Path
import sys
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/"src"),str(ROOT/"tests")]
from test_lsoda_integration import scenario
from hpv.data import recalculate,original_dataset
from hpv.models.tr0.initial_conditions import initial_conditions
from hpv.models.tr0.parameters import parameters_2022
from hpv.models.tr0.simulation import simulate_deterministic


# Compara trayectorias coincidentes, protegiendo errores relativos cerca de cero.
def compare(run,p,initial,name,mode=None):
    options={} if mode is None else dict(demography_mode=mode)
    a=run(p,initial,**options)
    tight=run(p,initial,rtol=1e-10,atol=1e-12,**options)
    tighter=run(p,initial,rtol=1e-12,atol=1e-14,**options)
    rows=[]
    for step in (.1,.05,.025):
        b=run(p,initial,method="rk4",step=step,**options)
        reference=b.states[::int(round(.1/step))]
        delta=abs(a.states-reference)
        mask=abs(reference)>1e-8
        rows.append(dict(step=step,max_absolute=float(delta.max()),
                         max_relative_above_1e_8=float((delta[mask]/abs(reference[mask])).max()),
                         rk4_final=b.states[-1].tolist()))
    totals=np.column_stack((a.states[:,:5].sum(1),a.states[:,5:].sum(1))) if name=="tr0" else np.column_stack((a.states[:,:6].sum(1),a.states[:,6:].sum(1)))
    sex_split=5 if name=="tr0" else 6
    scale=np.array([initial.N0F]*sex_split+[initial.N0M]*(a.states.shape[1]-sex_split))
    return dict(model=name,demography_mode=mode,compartments=list(a.compartments),
                final=a.states[-1].tolist(),final_per_100000=(a.states[-1]/scale*100000).tolist(),
                population_reference=[initial.N0F,initial.N0M],
                finite=bool(np.isfinite(a.states).all()),minimum=float(a.states.min()),
                total_change=abs(totals-totals[0]).max(0).tolist(),
                tolerance_error=float(abs(a.states-tighter.states).max()),
                tight_error=float(abs(tight.states-tighter.states).max()),comparisons=rows)


# Escribe un informe nuevo de validacion para los cuatro modelos y modos vigentes.
def main():
    results=[]
    g=recalculate(original_dataset());initial=initial_conditions(g)
    results.append(compare(simulate_deterministic,parameters_2022(g,initial,sigma=0),initial,"tr0"))
    for name in ("tr4","tr6","tr8"):
        for case in ((0,4) if name=="tr8" else (0,)):
            sim,p,initial=scenario(name,case)
            for mode in ("original","constant_population","constant_population_differentiated"):
                row=compare(sim.simulate,p,initial,name,mode);row["case"]=case
                report=sim.validate_result(sim.simulate(p,initial,demography_mode=mode))
                row["balance_residuals"]=[report["max_balance_residual_f"],report["max_balance_residual_m"]]
                results.append(row)
    import scipy
    output=dict(numpy=np.__version__,scipy=scipy.__version__,rtol=1e-8,atol=1e-10,
                relative_floor=1e-8,results=results)
    (ROOT/"results/lsoda_validation.json").write_text(json.dumps(output,indent=2),encoding="utf-8")
    lines=["| Modelo | Caso | Modo | Max abs (RK4 .025) | Max rel (>1e-8) | Error tolerancia base | Error tolerancia fina |",
           "|---|---|---|---:|---:|---:|---:|"]
    for row in results:
        c=row["comparisons"][-1]
        lines.append(f"| {row['model']} | {row.get('case',0)} | {row['demography_mode'] or 'Tr0 fijo'} | {c['max_absolute']:.6g} | {c['max_relative_above_1e_8']:.6g} | {row['tolerance_error']:.6g} | {row['tight_error']:.6g} |")
    lines.extend(["","Estados finales LSODA (orden original, cantidades normalizadas):",""])
    for row in results:
        lines.append(f"- {row['model']}, caso {row.get('case',0)}, {row['demography_mode']}: "+", ".join(f"{k}={v:.10g}" for k,v in zip(row['compartments'],row['final'])))
    (ROOT/"docs/lsoda_comparison.md").write_text("\n".join(lines)+"\n",encoding="utf-8")


if __name__=="__main__":
    main()
