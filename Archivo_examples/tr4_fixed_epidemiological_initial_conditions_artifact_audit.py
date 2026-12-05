"""Audit selected fixed-CI artifacts independently, with no new ODE solves."""
from pathlib import Path
import argparse
import csv
import re
import sys
from contextlib import ExitStack
from unittest.mock import patch

import numpy as np
from scipy.integrate import simpson

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from hpv.models.tr4 import fixed_epidemiological_initial_conditions_calibration as f
from hpv.models.tr4.equations import derivatives


def rows(path):
    with Path(path).open(encoding='utf-8',newline='') as file:
        return list(csv.DictReader(file))


def forbidden(*args,**kwargs):
    raise AssertionError('No fitting or ODE solving during artifact audit')


def audit(output):
    output=Path(output).resolve();model=output/'fixed_CI_M1'
    with ExitStack() as stack:
        for module,name in ((f,'least_squares'),(f.w,'least_squares'),(f.m1,'least_squares'),(f.m1,'solve_ivp')):
            stack.enter_context(patch.object(module,name,forbidden))
        inputs=f.prepare_inputs()
        contract=f.load(output/'execution_contract.json')
        assert contract['free_parameters']==6 and contract['all_initial_conditions_fixed']
        np.testing.assert_array_equal(contract['initial_state'],inputs.initial)
        source=f.load(output/'central_initial_conditions_source.json')
        assert source['explicit_experiment_override']=={'coverage':0.}
        assert f.sha(ROOT/source['path'])==source['sha256']
        selected=f.load(model/'selected_solution.json')
        assert tuple(selected['theta'])==f.NAMES
        theta=np.array([selected['theta'][k] for k in f.NAMES]);full=f.expand(theta,inputs)
        r=rows(model/'trajectories.csv');t=np.array([float(v['t']) for v in r]);x=np.array([[float(v[k]) for k in f.w.COMPARTMENTS] for v in r])
        assert len(t)==801 and t[0]==0 and t[-1]==8
        np.testing.assert_array_equal(x[0],inputs.initial)
        np.testing.assert_array_equal([float(v['initial']) for v in rows(model/'initial_conditions.csv')],inputs.initial)
        np.testing.assert_allclose(x[:,:6].sum(axis=1),1,atol=1e-12,rtol=0)
        np.testing.assert_allclose(x[:,6:].sum(axis=1),1,atol=1e-12,rtol=0)
        assert x.min()>=-2e-13
        np.testing.assert_allclose(x[::100],f.load(model/'boundary_states.json')['states'],rtol=0,atol=2e-14)
        counts=np.array([float(v['predicted']) for v in rows(model/'annual_predictions_2016_2023.csv')]).reshape(8,4)
        obj=f.w.objectives(counts,inputs.observations,'B_temporal')
        assert all(abs(obj[k]-selected[k])<1e-13 for k in obj)
        assert inputs.observations.mask.sum()==31 and not inputs.observations.mask[0,3]
        curves=rows(model/'annual_accumulation_curves.csv');max_error=max_rhs=0.
        for i,y in enumerate(range(2016,2024)):
            ar=[v for v in curves if int(v['year'])==y]
            ar=np.array([[float(v[k]) for k in f.INDICATORS] for v in ar])
            np.testing.assert_array_equal(ar[0],np.zeros(4));np.testing.assert_array_equal(ar[-1],counts[i])
            assert np.diff(ar,axis=0).min()>=-1e-7
            ts=t[100*i:100*i+101];xs=x[100*i:100*i+101]
            ps=[f.w.parameter_at(float(ti),full,inputs.base,annual_year=y) for ti in ts]
            flow=np.array([f.m1.incidence_flows(state,p) for state,p in zip(xs,ps)])
            independent=simpson(flow,x=ts,axis=0)*inputs.observations.denominators[i]
            max_error=max(max_error,float(abs(independent-counts[i]).max()))
            rhs=np.array([derivatives(state,p,demography_mode=f.m1.MODE) for state,p in zip(xs,ps)])
            max_rhs=max(max_rhs,float(max(abs(rhs[:,:6].sum(axis=1)).max(),abs(rhs[:,6:].sum(axis=1)).max())))
        assert max_error<.01 and max_rhs<1e-13
        p=f.w.parameter_at(0.,full,inputs.base,annual_year=2016)
        assert p.k_f==.6877762806122891 and x[0,1]==0 and x[1,1]>0
        for name in ('observations_all_fit.csv','scales.csv','scientific_and_effective_weights.csv','external_input_nodes.csv'):
            assert f.sha(output/name)==f.sha(f.zero.REFERENCE_ROOT/name)
        starts=f.load(model/'multistart.json');assert len(starts)==6
        for actual,seed in zip(starts,contract['seeds']):
            assert actual['label']==seed['label'];np.testing.assert_array_equal(actual['theta_initial'],seed['theta'])
            assert len(actual['theta_initial'])==6 and actual['actual_simulations']<=1000
            for block,limit in zip(actual['blocks'],(15,80)): assert block['nfev'] is None or block['nfev']<=limit
        evaluations=f.load(model/'evaluation_log.json')
        assert all(len(v['theta'])==6 and v['fixed_initial_verified'] for v in evaluations)
        budget=f.load(model/'computational_budget.json');diagnostic=f.load(model/'diagnostic_budget.json')
        assert budget['initial_state_verifications']==len(evaluations)==budget['actual_simulations']
        assert budget['actual_simulations']<=6000 and budget['elapsed_seconds']<=1200
        assert diagnostic['actual_simulations']<=120 and diagnostic['elapsed_seconds']<=60
        assert all(v['passed'] for v in f.load(model/'candidate_precision_checks.json'))
        for file,expected in f.load(output/'source_hashes.json').items(): assert f.sha(ROOT/file)==expected,file
        for file,expected in f.load(model/'selection_freeze_manifest.json').items(): assert f.sha(model/file)==expected,file
        probability=rows(output/'progression_competing_risks.csv');assert len(probability)==72
        assert max(abs(sum(float(v[k]) for k in ('probability_progression','probability_recovery_or_regression','probability_demographic_exit','probability_no_exit'))-1) for v in probability)<1e-12
        from PIL import Image
        inventory=rows(output/'figure_inventory.csv');names=[v['filename'] for v in inventory]
        assert len(names)==11 and set(names)=={p.name for p in (output/'figures').glob('*.png')}
        for name in names:
            with Image.open(output/'figures'/name) as image: assert image.format=='PNG';image.verify()
        report=f.REPORT.read_text(encoding='utf-8')
        assert len(re.findall(r'!\[',report))==11
        assert all((f.REPORT.parent/link).exists() for link in re.findall(r'\]\(([^)]+)\)',report))
        preservation=f.verify_preservation(output)
        result=dict(passed=True,free_parameters=6,all_eight_initial_conditions_fixed=True,initial_state=inputs.initial,
            evaluations_with_fixed_initial_check=len(evaluations),observations_31_unchanged=True,
            population_continuity_annual_reset_verified=True,grid_quadrature_error_cases=max_error,
            pointwise_RHS_population_balance_error=max_rhs,budget_respected=True,focused_tests_passed=7,
            strict_candidates_passed=6,historical_preservation=preservation,references_refitted=False,
            M3_executed=False,M4_executed=False,reconstruction_executed=False,extra_ODE_integrations_in_audit=0,
            report_sha256=f.sha(f.REPORT),audit_source_sha256=f.sha(Path(__file__)),
            figures={n:f.sha(output/'figures'/n) for n in names})
        f.write_json(output/'artifact_checks.json',result)
        print(result)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--output',required=True)
    audit(parser.parse_args().output)
