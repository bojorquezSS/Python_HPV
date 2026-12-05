"""One-time recovery: retain E1, run E2 once, report frozen results."""
from dataclasses import asdict
from pathlib import Path
from unittest.mock import patch
import argparse
import time

import numpy as np
from numpy.testing import assert_allclose,assert_array_equal

from hpv.models.tr4 import four_transmission_blocks_experiment_E as e


def recover(output):
    output=Path(output).resolve();model=output/'E1'
    assert not (output/'E2').exists() and not (model/'identifiability.json').exists()
    inputs,_=e.prepare_inputs();contract=e.load(output/'execution_contract.json')
    assert contract['conditioning']==asdict(inputs.conditioning) and contract['E2_authorization']==e.E2_AUTHORIZATION
    for a in ('E1','E2'):
        for row,(label,theta) in zip(contract['seeds'][a],e.initializations(a)):
            assert row['label']==label;assert_array_equal(row['theta'],theta)
    name='src/hpv/models/tr4/four_transmission_blocks_experiment_E.py'
    old=output/'execution_recovery_01'/Path(name).name
    assert e.sha(old)==e.load(output/'source_hashes.json')[name]
    corrected=e.ROOT/name
    assert corrected.read_text(encoding='utf-8')==old.read_text(encoding='utf-8').replace(
        'weights,residual_from_counts,objectives=w.weights,w.residual_from_counts,w.objectives',
        'weights,residual_from_counts,objectives=w.weights,w.residual_from_counts,w.objectives\nARMS=m3.ARMS')
    e.write_json(output/'execution_source_revision.json',dict(path=name,original_sha256=e.sha(old),
        corrected_sha256=e.sha(corrected),reason='Define missing ARMS alias used by diagnostic only; search, providers, transforms, data and selection unchanged',
        extra_E1_simulations=0,extra_E1_optimizations=0))
    # Regression test of the diagnostic under an analytic fake forward map; zero real ODE calls.
    started=time.perf_counter();theta=e.initializations('E2')[0][1]
    matrix=np.random.default_rng(20261110).normal(size=(32,12))*50
    def fake(t,inputs,**kwargs):return dict(counts=(1e5+matrix@t).reshape(8,4))
    with patch.object(e,'simulate',side_effect=fake) as spy:
        local=e.focal_identifiability(theta,inputs,'B_temporal',e.m1.Budget(max_simulations=20,seconds=10.),'E2')
    assert spy.call_count==13 and np.array(local['B_temporal']['jacobian_physical']).shape==(31,12)
    center=e.residual_from_counts(np.full((8,4),1e5),inputs.observations,'B_temporal')
    expected=np.column_stack([e.residual_from_counts((1e5+matrix[:,j]).reshape(8,4),inputs.observations,'B_temporal')-center for j in range(12)])
    assert_allclose(local['B_temporal']['jacobian_physical'],expected,rtol=1e-5,atol=1e-8)
    e.write_json(output/'focused_local_jacobian_mock_test.json',dict(passed=True,actual_ODE_integrations=0,
        fake_forward_calls=13,shape=[31,12],analytic_derivatives_verified=True,elapsed_seconds=time.perf_counter()-started))
    preflight=e.load(output/'preflight_budget.json');precision=e.load(model/'candidate_precision_checks.json')
    strict_count=len(precision);assert strict_count==6 and all(v['passed'] for v in precision)
    # Each of six strict trajectories and the first failed-diagnostic center reserved one integration.
    elapsed_known=(model/'numerical_checks.json').stat().st_mtime-(model/'computational_budget.json').stat().st_mtime+preflight['elapsed_seconds']
    e.write_json(model/'identifiability.json',dict(status='incomplete',message='NameError for missing ARMS alias after the first diagnostic center trajectory; no E1 Jacobian retained or repeated',
        local_jacobian_available=False,parameter_names=e.NAMES,substitute='Use six retained candidate trajectories/parameter spread and structural interpretation; not confidence intervals'))
    e.write_json(model/'diagnostic_budget.json',dict(actual_simulations=preflight['actual_simulations']+strict_count+1,
        post_search_simulations=strict_count+1,preflight=preflight,max_simulations=140,max_seconds=60.,
        elapsed_seconds=60.,elapsed_seconds_is_upper_bound=True,elapsed_seconds_known_to_last_export=elapsed_known,
        elapsed_accounting='Exact wall time was not persisted after fatal error. Last completed diagnostic center passed Budget.check; <=60s including preflight is a conservative bound, not measured elapsed time. No further E1 integration.',
        scope='Twelve preflight trajectories (including first test attempt), six strict candidates and one completed center before incomplete Jacobian'))
    candidates=e.load(model/'multistart.json');physical=np.array([v['theta'] for v in candidates if v['theta'] is not None])
    e.write_csv(model/'multistart_parameter_spread.csv',['parameter','minimum','maximum','range'],
        [[name,float(physical[:,j].min()),float(physical[:,j].max()),float(np.ptp(physical[:,j]))] for j,name in enumerate(e.NAMES)])
    e.write_json(model/'selection_freeze_manifest.json',{n:e.sha(model/n) for n in
        ('configuration.json','selected_solution.json','annual_predictions_2016_2023.csv','initial_conditions.csv','numerical_checks.json')})
    charge=dict(actual_simulations=0,elapsed_seconds=0.,tests_passed=True,scope='Shared real-trajectory preflight charged entirely to E1; no repeated real integration')
    e.run_arm(output,'E2',inputs,e.initializations('E2'),charge)
    from hpv.models.tr4.four_transmission_blocks_experiment_E_report import write_report
    write_report(output,e.REPORT)
    e.write_json(output/'preservation_checks.json',e.verify_preservation(output))
    print(dict(event='completed_after_diagnostic_recovery',output=str(output)),flush=True)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--output',required=True);recover(p.parse_args().output)
