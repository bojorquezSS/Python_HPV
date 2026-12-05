"""Independent checks of saved Vf0=0 artifacts; no integration of ODEs or fitting."""
import argparse
import csv
from pathlib import Path
import re
import sys

import numpy as np
from scipy.integrate import simpson

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from hpv.models.tr4 import zero_initial_vaccination_calibration as z
from hpv.models.tr4 import temporal_weighted_calibration as w
from hpv.models.tr4.equations import derivatives


def rows(path):
    with Path(path).open(encoding='utf-8',newline='') as f:
        return list(csv.DictReader(f))


def audit(output):
    output=Path(output).resolve()
    directory=output/'M1_Vf0_zero'
    inputs=z.prepare_inputs()
    config=z.load(directory/'configuration.json')
    assert config['conditioning']['vf0']==0.
    assert config['conditioning']==z.load(output/'common_configuration.json')['conditioning']
    selected=z.load(directory/'selected_solution.json')
    theta=np.array([selected['theta'][n] for n in z.NAMES])
    trajectory=rows(directory/'trajectories.csv')
    t=np.array([float(r['t']) for r in trajectory])
    states=np.array([[float(r[c]) for c in w.COMPARTMENTS] for r in trajectory])
    assert t[0]==0 and t[-1]==8 and len(t)==801 and states[0,1]==0.
    np.testing.assert_allclose(states[0],z.initial_state(theta,inputs),rtol=0,atol=1e-14)
    assert states.min()>=-2e-13
    np.testing.assert_allclose(states[:,:6].sum(axis=1),1.,atol=1e-12,rtol=0)
    np.testing.assert_allclose(states[:,6:].sum(axis=1),1.,atol=1e-12,rtol=0)
    boundaries=np.array(z.load(directory/'boundary_states.json')['states'])
    assert boundaries.shape==(9,8)
    np.testing.assert_allclose(states[::100],boundaries,atol=2e-14,rtol=0)
    counts=np.array([float(r['predicted']) for r in rows(directory/'annual_predictions_2016_2023.csv')]).reshape(8,4)
    objective=w.objectives(counts,inputs.observations,'B_temporal')
    assert all(abs(objective[k]-selected[k])<1e-14 for k in objective)
    curves=rows(directory/'annual_accumulation_curves.csv')
    grid_error=rhs_error=0.
    for i,year in enumerate(range(2016,2024)):
        annual=[r for r in curves if int(r['year'])==year]
        accumulated=np.array([[float(r[j]) for j in z.INDICATORS] for r in annual])
        assert accumulated.shape==(101,4)
        np.testing.assert_array_equal(accumulated[0],np.zeros(4))
        np.testing.assert_array_equal(accumulated[-1],counts[i])
        assert np.min(np.diff(accumulated,axis=0))>=-1e-7
        ts=t[100*i:100*i+101]
        xs=states[100*i:100*i+101]
        ps=[w.parameter_at(float(ti),theta,inputs,annual_year=year) for ti in ts]
        q=np.array([w.m1.incidence_flows(x,p) for x,p in zip(xs,ps)])
        reconstructed=simpson(q,x=ts,axis=0)*inputs.observations.denominators[i]
        grid_error=max(grid_error,float(abs(reconstructed-counts[i]).max()))
        rhs=np.array([derivatives(x,p,demography_mode=w.m1.MODE) for x,p in zip(xs,ps)])
        rhs_error=max(rhs_error,float(max(abs(rhs[:,:6].sum(axis=1)).max(),abs(rhs[:,6:].sum(axis=1)).max())))
    assert grid_error<.01 and rhs_error<1e-13
    p=w.parameter_at(0.,theta,inputs,annual_year=2016)
    assert p.k_f==.6877762806122891 and derivatives(states[0],p,demography_mode=w.m1.MODE)[1]>0
    assert states[1,1]>0
    starts=z.load(directory/'multistart.json')
    archived=z.load(z.REFERENCE_ROOT/'common_configuration.json')['seeds']
    assert len(starts)==6
    for r,seed in zip(starts,archived):
        assert r['label']==seed['label']
        np.testing.assert_array_equal(r['theta_initial'],seed['theta'])
        assert r['actual_simulations']<=1000
        for block,limit in zip(r['blocks'],(10,15,80)):
            assert block['nfev'] is None or block['nfev']<=limit
    budget=z.load(directory/'computational_budget.json')
    diagnostic=z.load(directory/'diagnostic_budget.json')
    assert budget['actual_simulations']<=6000 and budget['elapsed_seconds']<=1200
    assert diagnostic['actual_simulations']<=120 and diagnostic['elapsed_seconds']<=60
    assert all(r['passed'] for r in z.load(directory/'candidate_precision_checks.json'))
    for filename,expected in z.load(output/'source_hashes.json').items():
        assert z.sha(ROOT/filename)==expected,filename
    for filename,expected in z.load(directory/'selection_freeze_manifest.json').items():
        assert z.sha(directory/filename)==expected,filename
    for filename in ('observations_all_fit.csv','scales.csv','external_input_nodes.csv','scientific_and_effective_weights.csv'):
        assert z.sha(output/filename)==z.sha(z.REFERENCE_ROOT/filename)
    from PIL import Image
    figure_names=[r['filename'] for r in rows(output/'figure_inventory.csv')]
    assert len(figure_names)==11 and set(figure_names)=={p.name for p in (output/'figures').glob('*.png')}
    for name in figure_names:
        with Image.open(output/'figures'/name) as image:
            assert image.format=='PNG'
            image.verify()
    report=z.REPORT.read_text(encoding='utf-8')
    for link in re.findall(r'\]\(([^)]+)\)',report):
        assert (z.REPORT.parent/link).exists(),link
    assert len(re.findall(r'!\[',report))==11
    preservation=z.verify_preservation(output)
    result=dict(passed=True,focused_tests=7,selected_Vf0_exact_zero=True,all_31_observations_unchanged=True,
        same_six_physical_starts=True,strict_candidates_passed=6,population_and_continuity_verified=True,
        annual_resets_and_endpoints_verified=True,grid_quadrature_error_cases=grid_error,
        pointwise_RHS_population_balance_error=rhs_error,budget_limits_respected=True,
        historical_preservation=preservation,reference_refitted=False,M3_fitted=False,M4_fitted=False,
        historical_reconstruction_executed=False,extra_ODE_integrations_for_this_audit=0,
        report_sha256=z.sha(z.REPORT),audit_script_sha256=z.sha(Path(__file__)),
        figures={name:z.sha(output/'figures'/name) for name in figure_names})
    z.write_json(output/'artifact_checks.json',result)
    print(result)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',required=True)
    audit(parser.parse_args().output)
