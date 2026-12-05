"""Compara las mismas 13 configuraciones sin reemplazar referencias existentes."""
import argparse
import json
from pathlib import Path
import sys
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/"src"),str(ROOT/"tests"),str(ROOT/"docs")]
from test_lsoda_integration import scenario
from validate_lsoda import compare
from hpv.data import recalculate,original_dataset
from hpv.models.tr0.initial_conditions import initial_conditions
from hpv.models.tr0.parameters import parameters_2022
from hpv.models.tr0.simulation import simulate_deterministic


# Construye exactamente los escenarios de la validacion anterior de HPV y CC.
def configurations():
    g=recalculate(original_dataset());initial=initial_conditions(g)
    yield "tr0_case0_fixed",simulate_deterministic,parameters_2022(g,initial,sigma=0),initial,"tr0",0,None
    for name in ("tr4","tr6","tr8"):
        for case in ((0,4) if name=="tr8" else (0,)):
            sim,p,initial=scenario(name,case)
            for mode in ("original","constant_population","constant_population_differentiated"):
                yield f"{name}_case{case}_{mode}",sim.simulate,p,initial,name,case,mode


# Captura trayectorias previas o compara solve_ivp contra la captura inalterada.
def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--capture-odeint",action="store_true")
    args=parser.parse_args()
    baseline=ROOT/"results/odeint_interface_baseline.npz"
    arrays={};rows=[]
    if args.capture_odeint and baseline.exists():
        raise FileExistsError("La captura odeint ya existe; no se reemplaza.")
    previous=None if args.capture_odeint else np.load(baseline,allow_pickle=False)
    for key,run,p,initial,name,case,mode in configurations():
        options={} if mode is None else dict(demography_mode=mode)
        result=run(p,initial,**options)
        if args.capture_odeint:
            arrays[key+"_t"]=result.t
            arrays[key+"_states"]=result.states
            continue
        np.testing.assert_array_equal(result.t,previous[key+"_t"])
        reference=previous[key+"_states"]
        delta=abs(result.states-reference);mask=abs(reference)>1e-8
        row=compare(run,p,initial,name,mode)
        row.update(key=key,case=case,odeint_max_absolute=float(delta.max()),
                   odeint_max_relative_above_1e_8=float((delta[mask]/abs(reference[mask])).max()),
                   odeint_final=reference[-1].tolist(),
                   odeint_final_max_absolute=float(delta[-1].max()))
        if name!="tr0":
            import importlib
            report=importlib.import_module("hpv.models."+name+".simulation").validate_result(result)
            row["balance_residuals"]=[report["max_balance_residual_f"],report["max_balance_residual_m"]]
        rows.append(row)
    if args.capture_odeint:
        np.savez_compressed(baseline,**arrays)
        return
    previous.close()
    import scipy
    output=dict(interface="solve_ivp",method="LSODA",rtol=1e-8,atol=1e-10,
                numpy=np.__version__,scipy=scipy.__version__,relative_floor=1e-8,results=rows)
    (ROOT/"results/solve_ivp_lsoda_validation.json").write_text(json.dumps(output,indent=2),encoding="utf-8")
    lines=["| Modelo/caso | Modo | Max abs vs odeint | Max rel (>1e-8) | Max abs final | Max abs vs RK4 .025 |",
           "|---|---|---:|---:|---:|---:|"]
    for row in rows:
        lines.append(f"| {row['model']}/{row['case']} | {row['demography_mode'] or 'fijo'} | {row['odeint_max_absolute']:.6g} | {row['odeint_max_relative_above_1e_8']:.6g} | {row['odeint_final_max_absolute']:.6g} | {row['comparisons'][-1]['max_absolute']:.6g} |")
    lines.extend(["","Estados finales normalizados solve_ivp (el JSON incluye odeint y valores por 100,000):",""])
    for row in rows:
        lines.append("- "+row['key']+": "+", ".join(f"{k}={v:.10g}" for k,v in zip(row['compartments'],row['final'])))
    (ROOT/"docs/solve_ivp_lsoda_comparison.md").write_text("\n".join(lines)+"\n",encoding="utf-8")


if __name__=="__main__":
    main()
