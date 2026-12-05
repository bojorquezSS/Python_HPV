"""Diagnóstico reproducible; no altera los modelos ni sus entradas."""
import importlib
import json
import hashlib
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from hpv.data import original_dataset, recalculate
from hpv.utils import vaccination_schedule

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent

# Ejecuta los escenarios existentes y separa flujo neto de residuo algebraico.
def main():
    if (OUT/'metrics.json').exists():
        raise FileExistsError('Los resultados existentes no se sobrescriben.')
    tracked = list((ROOT/'src').rglob('*.py')) + list((ROOT/'docs').rglob('*'))
    before = {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest()
              for p in tracked if p.is_file() and OUT not in p.parents}
    general = recalculate(original_dataset())
    records = []
    curves = []
    for model, case, reference in [('tr4',0,'tr4_figures'),('tr6',0,'tr6_figures'),
                                    ('tr8',0,'tr8_figures'),('tr8',4,'tr8_figures/case_4')]:
        module = importlib.import_module('hpv.models.'+model)
        simulation = importlib.import_module('hpv.models.'+model+'.simulation')
        equations = importlib.import_module('hpv.models.'+model+'.equations')
        old = json.loads((ROOT/'docs'/reference/'validation.json').read_text(encoding='utf-8'))
        initial = module.initial_conditions(general)
        schedule = vaccination_schedule(scenario='historical_then_fixed',case=case)
        kwargs = dict(beta_mode=model+'_calculated',vaccination_schedule=schedule)
        if model != 'tr4':
            kwargs['omega_selection'] = module.OmegaSelection(**old['omega_selection'])
        if model == 'tr8':
            kwargs['reference_male_policy'] = initial.male_policy
        parameters = module.adapt_parameters(general,**kwargs)
        runs = [simulation.simulate(parameters,initial,step=h) for h in (.1,.05,.025)]
        fine = runs[-1]
        x = fine.states
        totals = np.column_stack((x[:,:6].sum(axis=1),x[:,6:].sum(axis=1)))
        flux = []
        residual = []
        rates = []
        for t,state in zip(fine.t,x):
            p = parameters.at_time(float(t))
            dx = equations.derivatives(state,p)
            expected = np.array([p.A_f-p.J_df*sum(state[:5])-p.J_d*state[5],
                                 p.A_m-p.J_dm*sum(state[6:])])
            flux.append(expected)
            residual.append(np.array([sum(dx[:6]),sum(dx[6:])])-expected)
            rates.append([p.A_f,p.A_m,p.J_df,p.J_dm,p.J_d,p.A_f-p.J_df,p.A_m-p.J_dm])
        flux,residual,rates = map(np.asarray,(flux,residual,rates))
        label = model.upper()+'_case_'+str(case)
        record = dict(model=model,case=case,reference=reference,
                      omega_selection=old.get('omega_selection'),omega=getattr(parameters.at_time(0),'omega',None),
                      initial_state=dict(zip(fine.compartments,map(float,x[0]))),
                      finite=bool(np.isfinite(x).all()),negative_count=int((x<0).sum()),
                      minimum_by_compartment=dict(zip(fine.compartments,map(float,x.min(axis=0)))),
                      state_convergence=[float(abs(runs[0].states-runs[1].states[::2]).max()),
                                         float(abs(runs[1].states-x[::2]).max())],
                      total_convergence=float(abs(np.column_stack((runs[1].states[:,:6].sum(1),runs[1].states[:,6:].sum(1)))-totals[::2]).max()),
                      rates_min=rates.min(0).tolist(),rates_max=rates.max(0).tolist(),sex={})
        for j,sex in enumerate(('f','m')):
            n = totals[:,j]
            signs = np.sign(flux[:,j]); changes = np.flatnonzero(signs[1:]*signs[:-1]<0)
            record['sex'][sex] = dict(initial=float(n[0]),minimum=float(n.min()),maximum=float(n.max()),
                final=float(n[-1]),max_abs_deviation_one=float(abs(n-1).max()),
                max_relative_change_initial=float((abs(n-n[0])/abs(n[0])).max()),
                net_flux_initial=float(flux[0,j]),net_flux_min=float(flux[:,j].min()),net_flux_max=float(flux[:,j].max()),
                net_flux_final=float(flux[-1,j]),max_identity_residual=float(abs(residual[:,j]).max()),
                turning_years=(2016+fine.t[changes+1]).tolist())
        np.savetxt(OUT/(label+'.csv'),np.column_stack((2016+fine.t,x,totals,totals-1,flux,residual)),
            delimiter=',',header='year,'+','.join(fine.compartments)+',Nf,Nm,delta_f,delta_m,net_f,net_m,residual_f,residual_m',comments='')
        curves.append((label,2016+fine.t,totals))
        records.append(record)
    for deviation in (False,True):
        fig,axes=plt.subplots(2,1,figsize=(10,8),sharex=True,layout='constrained')
        for label,years,totals in curves:
            for j,ax in enumerate(axes):
                ax.plot(years,totals[:,j]-(1 if deviation else 0),label=label)
        for j,ax in enumerate(axes):
            ax.axhline(0 if deviation else 1,color='black',linestyle='--',linewidth=1)
            ax.set_ylabel(('ΔN' if deviation else 'N')+('f' if j==0 else 'm'))
            ax.grid(alpha=.25); ax.legend(fontsize=8)
        axes[-1].set_xlabel('Año')
        for ext in ('png','svg'):
            fig.savefig(OUT/(('deviations' if deviation else 'totals')+'.'+ext),dpi=180)
        plt.close(fig)
    unchanged = all(hashlib.sha256((ROOT/p).read_bytes()).hexdigest()==h for p,h in before.items())
    assert unchanged
    (OUT/'integrity.json').write_text(json.dumps(dict(unchanged=True,sha256=before),indent=2),encoding='utf-8')
    (OUT/'metrics.json').write_text(json.dumps(records,indent=2,ensure_ascii=False),encoding='utf-8')
    print(json.dumps(records,indent=2,ensure_ascii=True))

if __name__ == '__main__':
    main()
