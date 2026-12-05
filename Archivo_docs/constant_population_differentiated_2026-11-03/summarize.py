"""Resume resultados guardados y comprueba integridad; no integra los modelos."""
import csv
import hashlib
import json
from pathlib import Path
import numpy as np

OUT=Path(__file__).resolve().parent
ROOT=OUT.parents[1]
MODES=('original','constant_population','constant_population_differentiated')


# Verifica las salidas y exporta métricas de conservación y estados finales.
def main():
    if (OUT/'conservation_metrics.csv').exists():
        raise FileExistsError('Existing summary outputs will not be overwritten.')
    records=json.loads((OUT/'simulations/comparison.json').read_text(encoding='utf-8'))
    metrics=[]; convergence=[]; final_tables=[]
    for record in records:
        folder=OUT/'simulations'/f"{record['model']}_case_{record['case']}"
        labels=tuple(record['reports']['original']['dt_0.025']['final_state'])
        baseline_rates=np.genfromtxt(folder/'original/effective_demography.csv',delimiter=',',names=True)
        final={}
        for mode in MODES:
            report=record['reports'][mode]
            assert report['configuration']['demography_mode']==mode
            rates=np.genfromtxt(folder/mode/'effective_demography.csv',delimiter=',',names=True)
            for key in ('Af_original','Am_original','d_original','df','dm'):
                assert np.array_equal(rates[key],baseline_rates[key]),key
            if mode=='constant_population_differentiated':
                assert np.array_equal(rates['d_effective'],rates['d_original'])
                states=np.loadtxt(folder/mode/'states_dt_0.05.csv',delimiter=',',skiprows=1)[:,2:]
                nf=states[:,:6].sum(1);nm=states[:,6:].sum(1)
                assert np.max(abs(rates['Af_effective']-(rates['df']*(nf-states[:,5])+rates['d_original']*states[:,5])))<2e-16
                assert np.max(abs(rates['Am_effective']-rates['dm']*nm))<2e-16
            runs=[]
            for h in (.1,.05,.025):
                result=report['dt_'+str(h)]
                assert result['demography_mode']==mode
                a=np.loadtxt(folder/mode/f'states_dt_{h}.csv',delimiter=',',skiprows=1)
                x=a[:,2:];runs.append(x)
                nf=x[:,:6].sum(1);nm=x[:,6:].sum(1)
                negatives=int((x<0).sum());nonfinite=int((~np.isfinite(x)).sum())
                assert negatives==nonfinite==0
                metrics.append(dict(model=record['model'],case=record['case'],mode=mode,step=h,
                    max_change_Nf=float(abs(nf-nf[0]).max()),max_change_Nm=float(abs(nm-nm[0]).max()),
                    max_balance_residual_f=result['max_balance_residual_f'],max_balance_residual_m=result['max_balance_residual_m'],
                    final_Nf=float(nf[-1]),final_Nm=float(nm[-1]),final_Cf=float(x[-1,5]),negatives=negatives,nonfinite=nonfinite))
            final[mode]=runs[-1][-1]
            convergence.append(dict(model=record['model'],case=record['case'],mode=mode,
                difference_0_1_0_05=float(abs(runs[0]-runs[1][::2]).max()),
                difference_0_05_0_025=float(abs(runs[1]-runs[2][::2]).max())))
        final_tables+=['## '+record['model']+' / caso '+str(record['case']),'',
            '| Estado en 2040 | original | constant_population | constant_population_differentiated | D−O | Diferencia relativa absoluta |',
            '|---|---:|---:|---:|---:|---:|']
        for j,label in enumerate(labels):
            o,s,d=(final[m][j] for m in MODES)
            relative=abs(d-o)/abs(o) if o!=0 else (0. if d==0 else np.nan)
            final_tables.append(f'| {label} | {o:.12g} | {s:.12g} | {d:.12g} | {d-o:.6e} | {relative:.6e} |')
        final_tables+=['']
        for regression in ('original_regression','constant_population_regression'):
            assert all(r['max_difference']==0. for r in record[regression].values())
    with (OUT/'conservation_metrics.csv').open('w',encoding='utf-8',newline='') as stream:
        writer=csv.DictWriter(stream,fieldnames=tuple(metrics[0]));writer.writeheader();writer.writerows(metrics)
    with (OUT/'convergence.csv').open('w',encoding='utf-8',newline='') as stream:
        writer=csv.DictWriter(stream,fieldnames=tuple(convergence[0]));writer.writeheader();writer.writerows(convergence)
    (OUT/'final_states.md').write_text('# Estados finales y diferencias\n\nD: diferenciado; O: original. Diferencias relativas expresadas como fracciones.\n\n'+'\n'.join(final_tables),encoding='utf-8')
    table=['# Métricas de conservación','',
        '| Modelo/caso | Modo | h | Máx. cambio abs. Nf | Máx. cambio abs. Nm | residuo F | residuo M | negativos/no finitos |',
        '|---|---|---:|---:|---:|---:|---:|---|']
    table+=['| '+f"{r['model']}/{r['case']} | {r['mode']} | {r['step']} | "+' | '.join(f'{r[k]:.5e}' for k in ('max_change_Nf','max_change_Nm','max_balance_residual_f','max_balance_residual_m'))+' | 0/0 |' for r in metrics]
    (OUT/'conservation_metrics.md').write_text('\n'.join(table)+'\n',encoding='utf-8')
    before=json.loads((OUT/'before_sha256.json').read_text(encoding='utf-8'))
    changed=[name for name,h in before.items() if hashlib.sha256((ROOT/name).read_bytes()).hexdigest()!=h]
    allowed=['src/hpv/models/demography.py','examples/compare_demography_modes.py','tests/test_demography_modes.py']
    for n in (4,6,8):allowed += [f'src/hpv/models/tr{n}/equations.py',f'src/hpv/models/tr{n}/simulation.py',f'examples/tr{n}_deterministic.py']
    assert set(changed)==set(allowed),(changed,allowed)
    summary=dict(checked_files=len(before),changed=changed,unchanged_files=len(before)-len(changed),
                 prior_docs_unchanged=True,Tr0_unchanged=True,central_parameters_unchanged=True)
    (OUT/'integrity.json').write_text(json.dumps(summary,indent=2),encoding='utf-8')
    full=json.loads((OUT/'full_tests.json').read_text(encoding='utf-8'))
    assert full['same_failure_sequence'] and not full['errors']
    differentiated=[r for r in metrics if r['mode']==MODES[-1]]
    print(json.dumps(dict(integrity=summary,max_differentiated_change_f=max(r['max_change_Nf'] for r in differentiated),
        max_differentiated_change_m=max(r['max_change_Nm'] for r in differentiated),
        max_differentiated_residual_f=max(r['max_balance_residual_f'] for r in differentiated),
        max_differentiated_residual_m=max(r['max_balance_residual_m'] for r in differentiated)),indent=2))


if __name__=='__main__':
    main()
