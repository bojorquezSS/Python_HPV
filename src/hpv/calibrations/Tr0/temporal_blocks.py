"""Tr0: cuatro periodos, doce coordenadas y quince incidencias observadas.

Solo se leen de Tr4 el calendario, los pesos y las restricciones compatibles.
No se cargan sus tasas, estados seleccionados ni resultados de calibración.
"""
from dataclasses import asdict, replace
from pathlib import Path
from types import SimpleNamespace
import json
import time

import numpy as np
from scipy.optimize import least_squares
from scipy.special import expit, logit
from matplotlib.figure import Figure
from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.ticker import MaxNLocator

from .Tr0_eA import experiment as ea
from .selected_references import ReferenceExperiment, SCIENTIFIC_CONFIGURATION
from .annual_incidence import annual_incidence
from hpv.models.tr0.simulation import simulate_ensemble
from hpv.calibrations.tr4.shared.objectives import residual_from_counts, objectives

NAMES = ('If0', 'Im0', 'Cf0', 'beta_f1', 'beta_m1', 'a2', 'a3', 'a4',
         'prC1', 'b2', 'b3', 'b4')
VERSION = 'Tr0_four_temporal_blocks_12_coordinates_v1'
HYPOTHESIS = ('Los registros anuales SICAM y los flujos epidemiológicos son magnitudes distintas. '
              'HPV+LSIL+HSIL como objetivo de nuevas infecciones de Tr0 es una hipótesis operativa.')


def temporal_structure():
    selected = json.loads(SCIENTIFIC_CONFIGURATION.read_text(encoding='utf-8'))
    blocks = selected['calendar']['parameter_blocks']
    intervals = [(b['start_year'], b['end_year_exclusive']) for b in blocks]
    if intervals != [(2016, 2019), (2019, 2020), (2020, 2022), (2022, 2024)]:
        raise ValueError('Selected Tr4 temporal structure changed; review required.')
    weights = np.array(selected['observation_processing']['temporal_weights'], float)
    if selected['observation_processing']['arm'] != 'B_temporal':
        raise ValueError('Selected weighting arm changed.')
    return dict(source=str(SCIENTIFIC_CONFIGURATION), blocks=blocks,
                tr4_parameter_count=len(selected['parameter_names']), tr0_full_count=15,
                tr0_effective_count=12, observations=15, temporal_weights=weights,
                reduction='beta_f,b = a_b*beta_f1; beta_m,b = a_b*beta_m1; a_1=b_1=1. '
                'prC_b=b_b*prC1. Four direct prC values, not Tr4 HSIL-to-CC rates.',
                selected_calibrated_values_used=False)


class BlockExperiment:
    def __init__(self, experiment_id='Tr0_eA', config=None):
        self.config = config or ea.Config(regularizations=(0.,), vaccination_formulation='weighted_coverage')
        if self.config.vaccination_formulation != 'weighted_coverage' or self.config.regularizations != (0.,):
            raise ValueError('Temporal calibration uses exclusively weighted_coverage and lambda=0.')
        self.structure = temporal_structure()
        self.base = ea.Experiment(self.config) if experiment_id == 'Tr0_eA' else ReferenceExperiment(
            {'Tr0_eB': 'F1', 'Tr0_eC': 'G'}[experiment_id], self.config)
        self.experiment_id = experiment_id
        self.parameters = self.base.parameters
        self.vaccination = self.base.vaccination
        self.annual_observations = ea.observations_annual()
        self.annual_observations['used_in_objective'] = self.annual_observations['observed'].copy()
        a = self.annual_observations
        # Exact selected Tr4 criterion: count residuals / indicator mean count,
        # sqrt(temporal weight / sum observed weights per indicator).
        self.observations = SimpleNamespace(years=ea.YEARS, counts=a['counts'], mask=a['observed'],
            scales=np.nanmean(a['counts'], axis=0), sample_counts=a['observed'].sum(axis=0))
        if self.observations.mask.sum() != 15 or self.observations.mask[0, 1]:
            raise ValueError('Expected 8 infection and 7 CC observations, no CC 2016.')
        self.block_index = np.array([next(i for i, b in enumerate(self.structure['blocks'])
            if b['start_year'] <= y < b['end_year_exclusive']) for y in ea.YEARS])
        self.brownian, self.fine_brownian = self.base.brownian, self.base.fine_brownian
        self._cache_z = None
        self._cache_prediction = None
        self.evaluations = 0

    def decode(self, z):
        """Internal: 3 IC, 1 beta ratio, 4 transmission levels, 4 direct prC.

        Max-normalized common transmission levels enforce ONLY the existing
        Euler positivity ceilings for both sexes. Ratio and all levels are free.
        Reported baseline/multiplier coordinates are a one-to-one reparameterization.
        """
        z = np.asarray(z, float)
        if z.shape != (12,) or not np.isfinite(z).all():
            raise ValueError('Twelve finite internal coordinates required.')
        ci = self.base.decode(np.r_[z[:3], np.zeros(3)])[:3]
        guard = 8*np.finfo(float).eps
        u = np.clip(expit(z[3:]), guard, 1-guard)
        f, m = u[0], 1-u[0]
        level = u[1:5]
        bf = self.base.rate_ceilings[0]*level*f/max(f, m)
        bm = self.base.rate_ceilings[1]*level*m/max(f, m)
        pc = self.base.rate_ceilings[2]*u[5:9]
        return np.r_[ci, bf[0], bm[0], bf[1:]/bf[0], pc[0], pc[1:]/pc[0]]

    def rates(self, theta):
        theta = np.asarray(theta, float)
        if theta.shape != (12,) or not np.isfinite(theta).all() or np.any(theta <= 0):
            raise ValueError('Twelve positive scientific coordinates required.')
        a, b = np.r_[1., theta[5:8]], np.r_[1., theta[9:12]]
        rates = np.c_[theta[3]*a, theta[4]*a, theta[8]*b]
        if np.any(rates >= self.base.rate_ceilings):
            raise ValueError('Rates exceed computational Euler positivity ceilings.')
        return rates

    def encode(self, theta):
        rates = self.rates(theta)
        anchor = np.r_[theta[:3], rates[0]]
        ci = self.base.encode(anchor)[:3]
        normalized = rates[:, :2]/self.base.rate_ceilings[:2]
        ratio = np.log(normalized[0, 0]/normalized[0, 1])
        return np.r_[ci, ratio, logit(normalized.max(axis=1)), logit(rates[:, 2]/self.base.rate_ceilings[2])]

    def model(self, theta):
        rates = self.rates(theta)
        return self.base.model(np.r_[theta[:3], rates[0]])

    def ensemble_batch(self, coordinates, *, refined=False):
        zs = np.atleast_2d(np.asarray(coordinates, float))
        thetas = np.array([self.decode(z) for z in zs])
        rates = np.array([self.rates(theta) for theta in thetas])
        initials = [self.model(theta)[0] for theta in thetas]
        paths = len(self.config.seeds)
        current = np.repeat(np.array([ci.state for ci in initials]), paths, axis=0)
        bank = self.fine_brownian if refined else self.brownian
        dw = np.tile(bank, (len(zs), 1))
        step = self.config.step/(2 if refined else 1)
        n = round(1/step)
        segments, annual_parameters = [], []
        for y, block in enumerate(self.block_index):
            bf, bm, pc = [np.repeat(rates[:, block, j], paths) for j in range(3)]
            p = replace(self.parameters, beta_f=bf, beta_m=bm, prC=pc,
                        kF=float(self.vaccination['kF'][y]), kM=0.)
            segment = simulate_ensemble(p, initials[0], current, step=step,
                brownian_increments=dw[:, y*n:(y+1)*n], demography_mode=ea.MODE)
            current = segment[:, -1]
            segments.append(segment if y == 0 else segment[:, 1:])
            annual_parameters.append(SimpleNamespace(beta_f=bf[:, None], prC=pc[:, None], eV=p.eV))
        states = np.concatenate(segments, axis=1)
        if not np.isfinite(states).all() or states.min() < 0:
            raise ValueError('Nonfinite or negative state; never clipped or renormalized.')
        t = np.arange(8*n+1)*step
        incidence = annual_incidence(t, states, annual_parameters).reshape(len(zs), paths, 8, 2)
        return t, states.reshape(len(zs), paths, 8*n+1, 9), incidence

    def prediction_batch(self, coordinates):
        zs = np.atleast_2d(coordinates)
        _, _, incidence = self.ensemble_batch(zs)
        self.evaluations += len(zs)
        return incidence.mean(axis=1)

    def prediction(self, z):
        if self._cache_z is None or not np.array_equal(z, self._cache_z):
            self._cache_prediction = self.prediction_batch(np.array([z]))[0]
            self._cache_z = np.array(z, copy=True)
        return self._cache_prediction.copy()

    def residual_from_prediction(self, prediction):
        counts = prediction*self.annual_observations['denominators'][:, None]
        return residual_from_counts(counts, self.observations, 'B_temporal', balanced=True)

    def residual(self, z):
        return self.residual_from_prediction(self.prediction(z))

    def jacobian(self, z):
        # Central differences in one ensemble batch. Each candidate receives
        # the EXACT same Brownian bank, with no parameter-dependent randomness.
        h = 1e-4*np.maximum(1., abs(z))
        offsets = np.eye(12)*h
        predictions = self.prediction_batch(np.r_[z[None, :]+offsets, z[None, :]-offsets])
        residuals = np.array([self.residual_from_prediction(p) for p in predictions])
        return ((residuals[:12]-residuals[12:])/(2*h[:, None])).T

    def initializations(self):
        # Initialization uses all observed years, not fitted Tr4 solutions.
        y = np.nanmean(self.annual_observations['normalized'], axis=0)
        p = self.parameters
        pc = (p.gamma_f+p.dF)*y[1]/(y[0]-y[1])
        result = []
        for label, ratio, burden, male, cfactor, growth in (
            ('neutral_ratio_1_16', 1/16, 1., .05, 1., 1.),
            ('neutral_ratio_1', 1., 1., .05, 1., 1.),
            ('neutral_ratio_16', 16., 1., .05, 1., 1.),
            ('lower_initial_burden', 4., .25, .15, .25, 1.1),
            ('higher_initial_burden', .25, 5., .0125, 4., .9),
            ('Tr0_central_initialization_only', None, 1., .05, 1., 1.)):
            ref = self.base.reference.copy()
            ref[0] *= burden
            if self.base.aggregate_domain is not None:
                lo, hi = self.base.aggregate_domain
                ref[0] = lo+(hi-lo)*(.25 if burden < 1 else .75 if burden > 1 else .5)
            ref[1], ref[2] = male, ref[2]*cfactor
            if ratio is not None:
                ref[5] = pc
                sf, sm = 1-ref[0]-ref[2], 1-ref[1]
                product = (pc+p.gamma_f+p.dF)*(p.gamma_m+p.dM)/(sf*sm)
                ref[3:5] = growth*np.sqrt([product*ratio, product/ratio])
            theta = np.r_[ref[:5], np.ones(3), ref[5], np.ones(3)]
            result.append((label, theta))
        return result


def comparison_figure(e, prediction):
    fig = Figure(figsize=(12, 5.8), facecolor='white')
    FigureCanvasAgg(fig)
    axes = fig.subplots(1, 2)
    fig.subplots_adjust(left=.085, right=.98, bottom=.25, top=.78, wspace=.27)
    for j, (ax, title) in enumerate(zip(axes, ('a  HPV + LSIL + HSIL', 'b  CC'))):
        ax.plot(ea.YEARS, prediction[:, j]*1e5, color='#0072B2', lw=2.2, label='Tr0: incidencia anual media')
        mask = e.observations.mask[:, j]
        ax.scatter(ea.YEARS[mask], e.annual_observations['normalized'][mask, j]*1e5,
                   c='black', s=35, zorder=3, label='SICAM: calibración 2016–2023')
        for boundary in (2019, 2020, 2022):
            ax.axvline(boundary-.5, color='#AAAAAA', lw=.7, ls=':')
        ax.set(title=title, xlabel='Año calendario', ylabel='Casos nuevos anuales por 100 000 mujeres',
               xlim=(2015.8, 2023.2), ylim=(0, None), xticks=ea.YEARS)
        ax.yaxis.set_major_locator(MaxNLocator(nbins=5))
        ax.grid(axis='y', color='#DDE2E7', lw=.7)
        for side in ('top', 'right'):
            ax.spines[side].set_visible(False)
    fig.suptitle(f'{e.experiment_id} · calibración por cuatro bloques · 2016–2023',
                 y=.96, fontsize=17, fontweight='bold')
    fig.text(.5, .865, f'{len(e.config.seeds)} trayectorias · σ=0,0003 · weighted_coverage · 15 datos · 12 parámetros · λ=0',
             ha='center', fontsize=10)
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc='lower center', bbox_to_anchor=(.5, .13), ncol=2, frameon=False)
    fig.text(.5, .075, 'Integrales anuales por trayectoria y media posterior. Puntos: registros anuales normalizados.',
             ha='center', fontsize=9, color='#46515C')
    fig.text(.5, .035, 'Hipótesis operativa: HPV+LSIL+HSIL como nuevas infecciones de Tr0. CC 2016 sin observación.',
             ha='center', fontsize=9, color='#46515C')
    return fig


def incidence_rows(e, prediction):
    obs = e.annual_observations
    normalized_residual = np.full((8, 2), np.nan)
    normalized_residual[e.observations.mask] = e.residual_from_prediction(prediction)
    rows = []
    for i, y in enumerate(ea.YEARS):
        for j, flow in enumerate(('q_I', 'q_C')):
            valid = bool(obs['observed'][i, j])
            observed = float(obs['normalized'][i, j]) if valid else None
            model = float(prediction[i, j])
            rows.append(dict(year=int(y), block=int(e.block_index[i]+1), flow=flow,
                start_date=ea.calendar_date(i).isoformat(), end_date=ea.calendar_date(i+1).isoformat(),
                used_in_objective=valid, annual_records=float(obs['counts'][i, j]) if valid else None,
                denominator=float(obs['denominators'][i]), observed_normalized=observed,
                prediction_normalized=model, observed_per_100000=observed*1e5 if valid else None,
                prediction_per_100000=model*1e5, residual_per_100000=(model-observed)*1e5 if valid else None,
                relative_residual=(model-observed)/observed if valid else None,
                weighted_residual=float(normalized_residual[i, j]) if valid else None,
                temporal_weight=float(e.structure['temporal_weights'][i])))
    return rows


def save_rows(path, rows):
    ea.write_csv(path, tuple(rows[0]), [tuple(r.values()) for r in rows])


def execute(experiment_id='Tr0_eA', config=None, output_root=None, progress=print):
    e = BlockExperiment(experiment_id, config)
    root = ea.reserve_run(output_root or Path(f'results/Tr0/calibracion/{experiment_id}'))
    starts = e.initializations()
    ea.write_json(root/'experiment.json', dict(experiment=experiment_id, methodology_version=VERSION,
        config=asdict(e.config), structure=e.structure, start=ea.START.isoformat(), end=ea.END.isoformat(),
        observation_operator='annual_incidence', observation_hypothesis=HYPOTHESIS,
        demography_mode=ea.MODE, sigma=.0003, parameter_names=NAMES,
        scientific_restrictions=dict(majority='If0+Cf0<0.5; Im0<0.5; susceptible by balance',
            zero_initial='Vf0=Vm0=Rf0=Rm0=0', aggregate_domain=e.base.aggregate_domain,
            selected_transfer=getattr(e.base, 'transfer', None)),
        computational_rate_ceilings=e.base.rate_ceilings,
        ceiling_justification='Existing Euler positivity bounds, not clinical intervals; no multiplier priors',
        fixed_parameters={name:getattr(e.parameters,name) for name in ('bF','bM','dF','dM','dc','gamma_f','gamma_m','eV','sigma','kM')},
        objective='Tr4 selected B_temporal J_bal: sum w_y/W_j*((predicted_count-observed_count)/mean_observed_count_j)^2',
        residual_scales_counts=e.observations.scales,
        objective_mask=e.observations.mask, counts=e.observations.counts,
        denominators=e.annual_observations['denominators'], lambda_regularization=0,
        conditional_identifiability='12 parameters vs 15 observations; rank and multistart required; count alone is insufficient',
        optimizer=dict(method='trf', ftol=1e-8, xtol=1e-8, gtol=1e-7,
            max_nfev=e.config.max_nfev, jacobian='batched central differences, h=1e-4*max(1,abs(z))'),
        selection='minimum weighted all-year objective across starts; convergence recorded separately'))
    ea.write_csv(root/'seeds.csv', ('path','seed','generator'), [(i,s,'PCG64') for i,s in enumerate(e.config.seeds)])
    ea.write_csv(root/'initializations.csv', ('start_label',*NAMES), [(label,*theta) for label,theta in starts])
    v=e.vaccination
    ea.write_csv(root/'vaccination_history.csv',('year','coverage_f','population_weight','effective_coverage_f','kF','kM'),
        [(int(y),*[v[n][i] for n in ('coverage_f','population_weight','effective_coverage_f','kF','kM')]) for i,y in enumerate(ea.YEARS)])
    records=[]
    for label,theta in starts:
        progress(f'{experiment_id}: bloque temporal, inicio={label}, 12 parámetros, 15 observaciones.',flush=True)
        initial=e.encode(theta); before=time.perf_counter(); evaluations=e.evaluations
        calls=0
        def fun(z):
            nonlocal calls
            r=e.residual(z);calls+=1
            if calls%25==0:
                progress(f'{experiment_id}/{label}: evaluación {calls}, J={r@r:.8g}',flush=True)
            return r
        result=least_squares(fun,initial,jac=e.jacobian,method='trf',max_nfev=e.config.max_nfev,
            ftol=1e-8,xtol=1e-8,gtol=1e-7)
        residual=e.residual(result.x)
        record=dict(start_label=label,initial_theta=theta,theta=e.decode(result.x),z=result.x,
            objective=float(residual@residual),success=bool(result.success),status=int(result.status),
            termination=result.message,nfev=result.nfev,njev=result.njev,optimality=result.optimality,
            elapsed_seconds=time.perf_counter()-before,point_evaluations=e.evaluations-evaluations,
            jacobian=result.jac)
        records.append(record)
        progress(f'{experiment_id}/{label}: J={record["objective"]:.9g}, convergencia={result.success}, nfev={result.nfev}',flush=True)
    best=min(records,key=lambda r:r['objective'])
    attempts=[dict(start_label=r['start_label'],selected=r is best,success=r['success'],status=r['status'],
        termination=r['termination'],nfev=r['nfev'],njev=r['njev'],objective=r['objective'],
        optimality=r['optimality'],elapsed_seconds=r['elapsed_seconds'],
        **dict(zip(NAMES,r['theta'])), **dict(zip(('initial_'+n for n in NAMES),r['initial_theta']))) for r in records]
    save_rows(root/'optimization_starts.csv',attempts)
    theta=best['theta'];rates=e.rates(theta);initial,parameters=e.model(theta)
    t,ensemble,incidence=e.ensemble_batch(best['z'][None,:]);states=ensemble[0];path_incidence=incidence[0]
    prediction=path_incidence.mean(axis=0);rows=incidence_rows(e,prediction)
    save_rows(root/'annual_observations_predictions.csv',rows)
    save_rows(root/'residuals.csv',[r for r in rows if r['used_in_objective']])
    ea.write_csv(root/'parameters.csv',('parameter','unit','selected_start_initial','adjusted'),
        [(n,'dimensionless' if i<3 or i in (5,6,7,9,10,11) else 'year^-1',best['initial_theta'][i],theta[i]) for i,n in enumerate(NAMES)])
    block_rows=[dict(block=i+1,start_year=b['start_year'],end_year_inclusive=b['end_year_exclusive']-1,
        beta_f=float(rates[i,0]),beta_m=float(rates[i,1]),prC=float(rates[i,2]),
        a=float(np.r_[1.,theta[5:8]][i]),b=float(np.r_[1.,theta[9:12]][i])) for i,b in enumerate(e.structure['blocks'])]
    save_rows(root/'block_parameters.csv',block_rows)
    ea.write_json(root/'initial_conditions.json',asdict(initial))
    pop=ea.population_diagnostics(states,e.brownian,.0003)
    ea.write_json(root/'population_diagnostics.json',pop)
    predicted_counts=prediction*e.annual_observations['denominators'][:,None]
    obj=objectives(predicted_counts,e.observations,'B_temporal')
    indicator=[]
    for j,name in enumerate(('q_I','q_C')):
        rr=[r for r in rows if r['flow']==name and r['used_in_objective']]
        relative=np.array([r['relative_residual'] for r in rr])
        error=np.array([r['residual_per_100000'] for r in rr])
        indicator.append(dict(indicator=name,n=len(rr),weighted_objective=sum(r['weighted_residual']**2 for r in rr),
            rmse_per_100000=float(np.sqrt(np.mean(error**2))),mae_per_100000=float(abs(error).mean()),
            relative_rmse=float(np.sqrt(np.mean(relative**2))),mape_percent=float(abs(relative).mean()*100)))
    save_rows(root/'indicator_metrics.csv',indicator)
    metric=dict(experiment=experiment_id,**obj,lambda_regularization=0,regularization_objective=0,
        success=best['success'],termination=best['termination'],nfev=best['nfev'],njev=best['njev'],
        optimality=best['optimality'],selected_start=best['start_label'],
        converged_starts=sum(r['success'] for r in records),total_starts=len(records),
        theta=theta,indicators=indicator)
    ea.write_json(root/'fit_metrics.json',metric)
    save_rows(root/'metrics.csv',[dict(J_bal=obj['J_bal'],J_raw=obj['J_raw'],J_uniform=obj['J_uniform'],
        success=best['success'],termination=best['termination'],nfev=best['nfev'],optimality=best['optimality'])])
    jac=best['jacobian'];_,s,vt=np.linalg.svd(jac,full_matrices=False)
    norms=np.linalg.norm(jac,axis=0)
    column_scaled=np.divide(jac,norms,out=np.zeros_like(jac),where=norms>0)
    sc=np.linalg.svd(column_scaled,compute_uv=False)
    normalized_s=s/s[0] if s[0] else s
    ea.write_json(root/'identifiability.json',dict(parameter_count=12,observation_count=15,
        nominal_residual_degrees=3,numerical_rank=int(np.linalg.matrix_rank(jac)),singular_values=s,
        relative_singular_values=normalized_s,column_scaled_singular_values=sc,
        condition=float(s[0]/s[-1]) if s[-1]>0 else None,
        normalized_column_cosines=column_scaled.T@column_scaled,
        weak_directions_internal=vt[-3:],jacobian=jac,
        internal_coordinates=['IC_f','IC_m','IC_C','normalized_beta_ratio',
            'transmission_1','transmission_2','transmission_3','transmission_4','prC_1','prC_2','prC_3','prC_4'],
        unique_or_clinical_identification=False,
        interpretation='Local Jacobian rank is descriptive and coordinate dependent. Near-boundary initial states and near-zero singular values can imply practical nonidentifiability. Multistart differences retained.'))
    rt,rx,ri=e.ensemble_batch(best['z'][None,:],refined=True)
    refined=ri[0].mean(axis=0)
    refined_counts=refined*e.annual_observations['denominators'][:,None]
    ea.write_json(root/'numerical_checks.json',dict(step=e.config.step,refined_step=e.config.step/2,
        coupled_brownian=True,refined_objectives=objectives(refined_counts,e.observations,'B_temporal'),
        relative_prediction_change=(refined-prediction)/prediction,
        refined_population=ea.population_diagnostics(rx[0],e.fine_brownian,.0003),
        scientific_acceptance_threshold=None))
    mean=states.mean(axis=0)
    ea.write_csv(root/'trajectory_mean.csv',
        ('elapsed_year','date','Sf','Vf','If','Rf','Cf','Sm','Vm','Im','Rm','Nf','Nm'),
        [(time,ea.calendar_date(time).isoformat(),*x,sum(x[:5]),sum(x[5:])) for time,x in zip(t,mean)])
    with (root/'ensemble.npz').open('xb') as stream:
        np.savez_compressed(stream,t=t,states=states,brownian_increments=e.brownian,
            fine_brownian_increments=e.fine_brownian,annual_incidence_per_path=path_incidence,
            annual_incidence_mean=prediction,refined_t=rt,refined_states=rx[0],
            refined_annual_incidence_per_path=ri[0])
    figures=root/'figuras';figures.mkdir()
    fig=comparison_figure(e,prediction)
    fig.savefig(figures/f'{experiment_id}_bloques_vs_SICAM_2016_2023.png',dpi=240,facecolor='white')
    fig.clear()
    progress(f'{experiment_id}: best={best["start_label"]}, J_bal={obj["J_bal"]:.9g}, results={root}',flush=True)
    return root


def compare_runs(folders, output):
    """Tablas de resultados exclusivamente de esta metodología, sin recalibrar."""
    import csv
    metrics, blocks, annual = [], [], {}
    for folder in map(Path, folders):
        cfg=json.loads((folder/'experiment.json').read_text(encoding='utf-8'))
        if cfg['methodology_version'] != VERSION or cfg['config']['vaccination_formulation'] != 'weighted_coverage':
            raise ValueError('Only the new all-year weighted-coverage block runs are comparable.')
        fit=json.loads((folder/'fit_metrics.json').read_text(encoding='utf-8'))
        pop=json.loads((folder/'population_diagnostics.json').read_text(encoding='utf-8'))
        ident=json.loads((folder/'identifiability.json').read_text(encoding='utf-8'))
        name=cfg['experiment']
        metrics.append(dict(experiment=name,source=str(folder),J_bal=fit['J_bal'],J_uniform=fit['J_uniform'],
            success=fit['success'],termination=fit['termination'],converged_starts=fit['converged_starts'],
            total_starts=fit['total_starts'],jacobian_rank=ident['numerical_rank'],condition=ident['condition'],
            max_abs_Nf_minus_1=pop['max_abs_Nf_minus_1'],max_abs_Nm_minus_1=pop['max_abs_Nm_minus_1'],
            **dict(zip(NAMES,fit['theta'])),
            **{metric+'_'+item['indicator']:item[metric] for item in fit['indicators']
               for metric in ('rmse_per_100000','mape_percent')}))
        with (folder/'block_parameters.csv').open(encoding='utf-8',newline='') as stream:
            blocks.extend(dict(experiment=name,**row) for row in csv.DictReader(stream))
        with (folder/'annual_observations_predictions.csv').open(encoding='utf-8',newline='') as stream:
            for row in csv.DictReader(stream):
                key=(row['year'],row['flow'])
                if key not in annual:
                    annual[key]={k:row[k] for k in ('year','block','flow','used_in_objective','annual_records',
                        'denominator','observed_per_100000')}
                elif annual[key]['observed_per_100000'] != row['observed_per_100000']:
                    raise ValueError('Observation providers differ across runs.')
                annual[key]['prediction_'+name]=row['prediction_per_100000']
                annual[key]['relative_error_'+name]=row['relative_residual']
    output=Path(output)
    save_rows(output/'comparison_metrics.csv',metrics)
    save_rows(output/'comparison_block_parameters.csv',blocks)
    save_rows(output/'comparison_annual_incidence.csv',list(annual.values()))
    return metrics
