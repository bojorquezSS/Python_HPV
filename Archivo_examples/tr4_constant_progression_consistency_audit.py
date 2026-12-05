"""Comprobación algebraica previa: no integra trayectorias ni ejecuta optimizadores."""
from hpv.utils.result_paths import resolve_result_path
from dataclasses import replace
from pathlib import Path
import hashlib
import json
import numpy as np
from hpv.models.tr4 import stage2_diagnostics as base
from hpv.models.tr4 import stage2_discrepancy_diagnostics as observations
from hpv.models.tr4 import stage2_constrained_calibration as previous
from hpv.models.tr4.equations import derivatives


# Comprueba que las tasas constantes gobiernan por igual las transferencias y los flujos observacionales.
def run(source,output,root):
    source,output,root=map(Path,(source,output,root))
    if output.exists():
        raise FileExistsError(output)
    config,unused_reference,series,counts,den=observations.load_frozen(source)
    protected=previous.protected_manifest(root,source)
    prior_paths=[root/name for name in ("src/hpv/models/tr4/stage2_constrained_calibration.py",
        "tests/test_tr4_stage2_constrained.py","examples/tr4_stage2_constrained_report.py","docs/tr4_stage2_constrained_calibration.md")]
    prior_paths.extend(p for p in (resolve_result_path(root/"results/tr4_stage2_constrained_calibration", prefer_existing=True)).rglob("*") if p.is_file())
    for path in prior_paths:
        protected[str(path.resolve())]=hashlib.sha256(path.read_bytes()).hexdigest()
    protected.pop(str(Path(__file__).resolve()),None)
    constant_rates={"PL":.2,"PH":.15,"PrC":.3}
    local=replace(series,values={**series.values,**constant_rates})
    rng=np.random.default_rng(20261105)
    errors=[]
    max_balance=0.
    for state_index in range(10):
        state=np.r_[rng.dirichlet(np.ones(6)),rng.dirichlet(np.ones(2))]
        for t in (0.,.5,3.25,7.5,8.):
            p=base.parameters_at(local,t,min(int(t),7),(.1,.2))
            for rate,value in constant_rates.items():
                if getattr(p,rate)!=value:
                    raise AssertionError("A constant rate was interpolated from historical values")
            dx=derivatives(state,p,demography_mode=base.MODE)
            flows=base.incidence_flows(state,p)
            np.testing.assert_allclose(flows[2:],[p.PL*state[2],p.PH*state[3],p.PrC*state[4]],rtol=0,atol=0)
            max_balance=max(max_balance,abs(sum(dx[:6])),abs(sum(dx[6:])))
            for rate,origin,destination,accumulator in (("PL",2,3,2),("PH",3,4,3),("PrC",4,5,4)):
                step=.037
                changed=replace(p,**{rate:getattr(p,rate)+step})
                observed_dx=derivatives(state,changed,demography_mode=base.MODE)-dx
                expected_dx=np.zeros(8)
                expected_dx[origin]=-step*state[origin]
                expected_dx[destination]=step*state[origin]
                observed_q=base.incidence_flows(state,changed)-flows
                expected_q=np.zeros(5)
                expected_q[accumulator]=step*state[origin]
                np.testing.assert_allclose(observed_dx,expected_dx,rtol=1e-12,atol=1e-14)
                np.testing.assert_allclose(observed_q,expected_q,rtol=1e-12,atol=1e-14)
                errors.append([state_index,t,rate,float(max(abs(observed_dx-expected_dx))),float(max(abs(observed_q-expected_q)))])
    if max_balance>1e-12:
        raise AssertionError("Population derivative balance failure")
    for path,digest in protected.items():
        if hashlib.sha256(Path(path).read_bytes()).hexdigest()!=digest:
            raise AssertionError("A previous artifact changed: "+path)
    output.mkdir(parents=True)
    summary={"purpose":"Preimplementation algebraic audit only; no trajectory simulation or optimization",
             "random_seed":20261105,"synthetic_states":10,"times":[0.,.5,3.25,7.5,8.],
             "synthetic_constant_rates":constant_rates,"synthetic_betas":[.1,.2],
             "rate_transfer_checks":len(errors),"max_population_derivative_balance_error":float(max_balance),
             "max_derivative_transfer_error":max(r[3] for r in errors),"max_observation_flow_transfer_error":max(r[4] for r in errors),
             "same_parameter_object_used_for_derivatives_and_flows":True,"historical_files_preserved":len(protected),
             "no_optimization":True,"no_trajectory_integration":True,
             "model_observation_rows":int(np.sum(np.ones((8,4))))-1}
    observations.write_json(output/"consistency_checks.json",summary)
    observations.write_json(output/"preservation_manifest.json",protected)
    base.write_csv(output/"rate_transfer_checks.csv",["synthetic_state","elapsed_t","rate","max_derivative_transfer_error","max_flow_transfer_error"],errors)
    print(json.dumps(summary,indent=2))


if __name__=="__main__":
    import argparse
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source",required=True)
    parser.add_argument("--output",required=True)
    args=parser.parse_args()
    run(args.source,args.output,Path(__file__).resolve().parents[1])
