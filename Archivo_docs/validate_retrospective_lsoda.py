"""Compara integracion retrospectiva de HPV y CC con betas fijas, sin ajustar."""
from dataclasses import replace
import json
from pathlib import Path
import sys
import numpy as np
from scipy.integrate import simpson

ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/"src")]
from hpv.data import recalculate,original_dataset
from hpv.retrospective_reconstruction import Configuration
from hpv.retrospective_reconstruction.historical_parameters import reference_parameters,with_betas
from hpv.retrospective_reconstruction.observations import from_dataset
from hpv.retrospective_reconstruction.trajectory import integrate
from hpv.retrospective_reconstruction.dynamics import incidence_flows,reduced_derivatives


# Resume errores completos, sin errores relativos indefinidos cerca de cero.
def differences(a,b):
    delta=np.abs(a-b);mask=np.abs(b)>1e-8
    return dict(max_absolute=float(delta.max()),
                max_relative_above_1e_8=float((delta[mask]/np.abs(b[mask])).max()) if mask.any() else None,
                max_absolute_by_component=delta.max(axis=0).tolist())


# Ejecuta un escenario numerico fijo y conserva las trayectorias de ambos metodos.
def compare(config,p,observed):
    base=integrate(config,p,observed)
    tight=integrate(replace(config,rtol=1e-10,atol=1e-12),p,observed)
    reference=integrate(replace(config,rtol=1e-12,atol=1e-14),p,observed)
    repeats=integrate(config,p,observed)
    arrays={"years":base.years,"lsoda_states":base.states,"lsoda_cumulative":base.cumulative,
            "tight_states":tight.states,"tight_cumulative":tight.cumulative,
            "reference_states":reference.states,"reference_cumulative":reference.cumulative}
    rows=[]
    for step in (.1,.05,.025):
        candidate=integrate(replace(config,method="rk4",step=step),p,observed)
        stride=int(round(.1/step))
        matched_states=candidate.states[::stride];matched_cumulative=candidate.cumulative[::stride]
        np.testing.assert_allclose(candidate.years[::stride],base.years,rtol=0,atol=1e-12)
        rows.append(dict(step=step,states=differences(base.states,matched_states),
                         cumulative=differences(base.cumulative,matched_cumulative),
                         cases=differences(base.cases,candidate.cases),
                         rk4_error_against_strict_states=float(abs(matched_states-reference.states).max()),
                         rk4_error_against_strict_cumulative=float(abs(matched_cumulative-reference.cumulative).max()),
                         final_states=candidate.states[-1].tolist(),final_cumulative=candidate.cumulative[-1].tolist(),
                         rk4_cases=candidate.cases.tolist()))
        arrays[f"rk4_h{step}_years"]=candidate.years
        arrays[f"rk4_h{step}_states"]=candidate.states
        arrays[f"rk4_h{step}_cumulative"]=candidate.cumulative
    balances=[]
    for x in base.states:
        dx=reduced_derivatives(x,p)
        balances.append([sum(dx[:5])-(p.A_f-p.J_df*sum(x[:4])-p.J_d*x[4]),
                         sum(dx[5:])-(p.A_m-p.J_dm*sum(x[5:]))])
    fine=integrate(replace(config,step=.025,rtol=1e-12,atol=1e-14),p,observed)
    flows=np.array([incidence_flows(x,p) for x in fine.states])
    quadrature=simpson(flows,x=fine.years,axis=0)
    index=fine.index_2016
    cases_quadrature=simpson(flows[index:],x=fine.years[index:],axis=0)*observed.scales
    result=dict(horizon=config.horizon,beta_f=p.beta_f,beta_m=p.beta_m,
                start_year=float(base.years[0]),end_year=float(base.years[-1]),index_2016=base.index_2016,
                finite=bool(np.isfinite(base.states).all() and np.isfinite(base.cumulative).all()),
                minimum_state=float(base.states.min()),minimum_accumulator=float(base.cumulative.min()),
                minimum_accumulator_increment=float(np.diff(base.cumulative,axis=0).min()),
                reproducible=bool(np.array_equal(base.states,repeats.states) and np.array_equal(base.cumulative,repeats.cumulative)),
                max_balance_residual=np.abs(balances).max(axis=0).tolist(),
                tolerance_state_error=float(abs(base.states-reference.states).max()),
                tight_state_error=float(abs(tight.states-reference.states).max()),
                tolerance_cumulative_error=float(abs(base.cumulative-reference.cumulative).max()),
                tight_cumulative_error=float(abs(tight.cumulative-reference.cumulative).max()),
                tolerance_case_error=float(abs(base.cases-reference.cases).max()),
                tight_case_error=float(abs(tight.cases-reference.cases).max()),
                quadrature_cumulative_error_by_component=abs(quadrature-fine.cumulative[-1]).tolist(),
                quadrature_case_error_by_component=abs(cases_quadrature-fine.cases).tolist(),
                final_states=base.states[-1].tolist(),final_cumulative=base.cumulative[-1].tolist(),
                state_2016=base.state_2016.tolist(),cases=base.cases.tolist(),comparisons=rows)
    return result,arrays


# Genera resultados nuevos de validacion; nunca ejecuta minimos cuadrados.
def main():
    import scipy
    folder=ROOT/"results/retrospective_lsoda_validation"
    folder.mkdir(exist_ok=False)
    dataset=recalculate(original_dataset());p=reference_parameters(dataset);o=from_dataset(dataset)
    scenarios=[(f"h{h}_beta1_1",Configuration(horizon=h,step=.1),p) for h in (5,10,15,20,30)]
    scenarios += [(f"h10_beta{bf}_{bm}",Configuration(step=.1),with_betas(p,(bf,bm)))
                  for bf,bm in ((.3,.5),(2.,3.),(10.,10.),(1e-6,1e-6))]
    results=[]
    for key,config,parameters in scenarios:
        print(key,flush=True)
        row,arrays=compare(config,parameters,o);row["id"]=key
        np.savez_compressed(folder/(key+".npz"),**arrays)
        results.append(row)
    output=dict(method="solve_ivp LSODA",rtol=1e-8,atol=1e-10,relative_floor=1e-8,
                numpy=np.__version__,scipy=scipy.__version__,fixed_candidate_diagnostics=True,
                observations_scales=o.scales.tolist(),results=results)
    (folder/"summary.json").write_text(json.dumps(output,indent=2,allow_nan=False),encoding="utf-8")
    lines=["| Escenario fijo | Max abs estados vs RK4 .025 | Max abs acumuladores vs RK4 .025 | Max abs casos 2016 | Error LSODA estados base / fino | Error LSODA acumuladores base / fino |",
           "|---|---:|---:|---:|---|---|"]
    for row in results:
        c=row['comparisons'][-1]
        lines.append(f"| {row['id']} | {c['states']['max_absolute']:.6g} | {c['cumulative']['max_absolute']:.6g} | {c['cases']['max_absolute']:.6g} | {row['tolerance_state_error']:.6g} / {row['tight_state_error']:.6g} | {row['tolerance_cumulative_error']:.6g} / {row['tight_cumulative_error']:.6g} |")
    (ROOT/"docs/retrospective_lsoda_comparison.md").write_text("\n".join(lines)+"\n",encoding="utf-8")


if __name__=="__main__":
    main()
