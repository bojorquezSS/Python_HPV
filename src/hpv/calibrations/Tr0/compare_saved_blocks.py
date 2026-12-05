"""Compara exclusivamente los CSV guardados de los tres ajustes por bloques.

No importa ni ejecuta ecuaciones, simuladores, proveedores u optimizadores.
Las rutas identifican las ejecuciones solicitadas, sin búsqueda de otros ajustes.
"""
import argparse
import csv
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

import numpy as np
from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.figure import Figure
from matplotlib.ticker import MaxNLocator

ROOT = Path(__file__).resolve().parents[4]
RUNS = {
    'Tr0_eA': Path('results/Tr0/calibracion/Tr0_eA/run_20261113_163241'),
    'Tr0_eB': Path('results/Tr0/calibracion/Tr0_eB/run_20261113_163242'),
    'Tr0_eC': Path('results/Tr0/calibracion/Tr0_eC/run_20261113_163241'),
}
PERIODS = ('2016–2018', '2019', '2020–2021', '2022–2023')
YEARS = np.arange(2016, 2024)
COLORS = ('#0072B2', '#E69F00', '#D55E00')
LABELS = ('Tr0_eA', 'Tr0_eB: coincide con eA', 'Tr0_eC: sin convergencia')


def read_csv(path):
    with Path(path).open(encoding='utf-8-sig', newline='') as stream:
        return list(csv.DictReader(stream))


def write_csv(path, rows):
    with Path(path).open('x', encoding='utf-8', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=tuple(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def load_saved(project_root=ROOT):
    """Carga resultados originales; diagnósticos locales del CSV ya existente."""
    project_root = Path(project_root)
    diagnostic_path = project_root/RUNS['Tr0_eC']/'comparison_metrics.csv'
    diagnostics = {row['experiment']: row for row in read_csv(diagnostic_path)}
    loaded = {}
    for name, relative in RUNS.items():
        folder = project_root/relative
        parameter_rows = read_csv(folder/'parameters.csv')
        parameters = {r['parameter']: float(r['adjusted']) for r in parameter_rows}
        blocks = read_csv(folder/'block_parameters.csv')
        annual = read_csv(folder/'annual_observations_predictions.csv')
        indicator = {r['indicator']: r for r in read_csv(folder/'indicator_metrics.csv')}
        metrics, = read_csv(folder/'metrics.csv')
        diag = diagnostics[name]
        if Path(diag['source']) != relative or len(parameter_rows) != 12:
            raise ValueError('La procedencia o el número de parámetros no corresponden a las ejecuciones solicitadas.')
        if float(diag['J_bal']) != float(metrics['J_bal']) or diag['success'] != metrics['success']:
            raise ValueError('Diagnósticos y métricas originales incompatibles.')
        for key, value in parameters.items():
            if float(diag[key]) != value:
                raise ValueError('El CSV de diagnóstico pertenece a otros parámetros.')
        for j, block in enumerate(blocks):
            expected = ((2016,2018),(2019,2019),(2020,2021),(2022,2023))[j]
            if (int(block['start_year']), int(block['end_year_inclusive'])) != expected:
                raise ValueError('Bloques temporales incompatibles.')
        if len(blocks) != 4 or len(annual) != 16 or sum(r['used_in_objective']=='True' for r in annual) != 15:
            raise ValueError('Se requieren cuatro bloques y quince observaciones anuales.')
        rows = {(int(r['year']), r['flow']): r for r in annual}
        if rows[2016,'q_C']['observed_per_100000'] or rows[2016,'q_C']['used_in_objective'] != 'False':
            raise ValueError('CC 2016 debe permanecer ausente.')
        initial = dict(If0=parameters['If0'], Im0=parameters['Im0'], Cf0=parameters['Cf0'],
                       Sf0=1-parameters['If0']-parameters['Cf0'], Sm0=1-parameters['Im0'])
        if initial['Sf0'] <= .5 or initial['Sm0'] <= .5:
            raise ValueError('Las condiciones guardadas no cumplen mayoría susceptible.')
        loaded[name] = dict(folder=folder, parameters=parameters, initial=initial,
                            blocks=blocks, annual=rows, indicators=indicator, metrics=metrics, diagnostic=diag)
    first = loaded['Tr0_eA']
    for name, data in loaded.items():
        for key, row in data['annual'].items():
            for field in ('annual_records','denominator','observed_per_100000','used_in_objective'):
                if row[field] != first['annual'][key][field]:
                    raise ValueError('Las observaciones SICAM difieren entre experimentos.')
    if first['parameters'] != loaded['Tr0_eB']['parameters']:
        raise ValueError('eA/eB ya no son idénticos; revisar la leyenda.')
    for key, row in first['annual'].items():
        if row['prediction_per_100000'] != loaded['Tr0_eB']['annual'][key]['prediction_per_100000']:
            raise ValueError('Las predicciones de eA/eB no coinciden.')
    if loaded['Tr0_eC']['metrics']['success'] != 'False':
        raise ValueError('Cambió el estado guardado de eC; revisar su identificación gráfica.')
    return loaded


def parameter_table(data):
    rows = []
    for parameter in ('If0','Im0','Cf0','Sf0','Sm0'):
        rows.append(dict(parameter=parameter, block='', period='Inicio de 2016', unit='proporción',
            role='calculado por balance' if parameter in ('Sf0','Sm0') else 'condición inicial estimada',
            **{name:d['initial'][parameter] for name,d in data.items()}))
    for index, period in enumerate(PERIODS):
        for parameter in ('beta_f','beta_m','prC'):
            rows.append(dict(parameter=parameter, block=index+1, period=period, unit='año^-1',
                role='tasa efectiva; betas con multiplicador común por bloque',
                **{name:float(d['blocks'][index][parameter]) for name,d in data.items()}))
    return rows


def incidence_table(data):
    rows=[]
    for year in YEARS:
        for flow in ('q_I','q_C'):
            original=data['Tr0_eA']['annual'][int(year),flow]
            row={field:original[field] for field in ('year','block','flow','used_in_objective',
                'annual_records','denominator','observed_per_100000')}
            for name,d in data.items():
                annual=d['annual'][int(year),flow]
                row['prediction_'+name]=annual['prediction_per_100000']
                row['relative_error_'+name]=annual['relative_residual']
            rows.append(row)
    return rows


def metrics_table(data):
    rows=[]
    for name,d in data.items():
        m,diag=d['metrics'],d['diagnostic']
        problematic=name=='Tr0_eC'
        rank,condition=int(diag['jacobian_rank']),float(diag['condition'])
        rows.append(dict(experiment=name, source_run=str(RUNS[name]),
            J=float(m['J_bal']),J_uniform=float(m['J_uniform']),
            rmse_infection_per_100000=float(d['indicators']['q_I']['rmse_per_100000']),
            mape_infection_percent=float(d['indicators']['q_I']['mape_percent']),
            rmse_CC_per_100000=float(d['indicators']['q_C']['rmse_per_100000']),
            mape_CC_percent=float(d['indicators']['q_C']['mape_percent']),
            formal_convergence=m['success'],termination=m['termination'],
            effective_parameter_count=len(d['parameters']),observation_count=15,
            jacobian_rank=rank,jacobian_condition=condition,
            identifiability_diagnosis=('Rango 11/12, condicionamiento extremo y solución en fronteras; sin identificación única.'
                if problematic else 'Rango 12/12, muy mal condicionado; rango completo no garantiza identificación práctica ni única.'),
            Cf0=d['initial']['Cf0'],
            scientific_caution=('Candidato seleccionado sin convergencia; Cf0≈0.473 epidemiológicamente problemático. No validado.'
                if problematic else 'Convergencia numérica; no implica validación epidemiológica ni unicidad.'),
            diagnostic_source_csv=str(RUNS['Tr0_eC']/'comparison_metrics.csv')))
    return rows


def line_style(index):
    # eB se dibuja encima: los huecos naranjas dejan visible la línea azul de eA.
    return dict(color=COLORS[index],linewidth=3.8 if index==0 else 2.1,
                linestyle=(0,(5,3)) if index==1 else '-',zorder=2+index,label=LABELS[index])


def make_figure(size, title):
    fig=Figure(figsize=size,facecolor='white')
    FigureCanvasAgg(fig)
    fig.suptitle(title,y=.97,fontsize=17,fontweight='bold')
    return fig


def clean_axis(axis):
    axis.grid(axis='y',color='#DDE2E7',linewidth=.7)
    axis.set_axisbelow(True)
    axis.tick_params(labelsize=10)
    for side in ('top','right'):
        axis.spines[side].set_visible(False)


def figure_incidence(data):
    fig=make_figure((13,6.4),'Tr0: comparación de incidencias anuales · 2016–2023')
    axes=fig.subplots(1,2)
    fig.subplots_adjust(left=.085,right=.98,bottom=.31,top=.81,wspace=.25)
    for j,(ax,flow,title) in enumerate(zip(axes,('q_I','q_C'),('a  HPV + LSIL + HSIL','b  CC'))):
        for index,(name,d) in enumerate(data.items()):
            predicted=[float(d['annual'][int(y),flow]['prediction_per_100000']) for y in YEARS]
            ax.plot(YEARS,predicted,**line_style(index))
        obs=[data['Tr0_eA']['annual'][int(y),flow]['observed_per_100000'] for y in YEARS]
        mask=np.array([bool(value) for value in obs])
        ax.scatter(YEARS[mask],[float(value) for value in obs if value],c='black',s=36,
                   edgecolor='white',linewidth=.6,zorder=6,label='SICAM: observaciones anuales')
        ax.set(title=title,xlabel='Año calendario',ylabel='Casos nuevos anuales por 100 000 mujeres',
               xlim=(2015.8,2023.2),ylim=(0,None),xticks=YEARS)
        ax.yaxis.set_major_locator(MaxNLocator(nbins=5))
        clean_axis(ax)
    fig.text(.5,.875,'Calibración por cuatro bloques · 15 observaciones · vacunación histórica ponderada · σ=0,0003',
             ha='center',fontsize=10,color='#46515C')
    handles,labels=axes[0].get_legend_handles_labels()
    fig.legend(handles,labels,loc='lower center',bbox_to_anchor=(.5,.14),ncol=2,frameon=False,fontsize=10)
    fig.text(.5,.115,'eA y eB coinciden exactamente: naranja discontinuo sobre azul continuo. CC 2016 sin observación.',
             ha='center',fontsize=9,color='#46515C')
    fig.text(.5,.075,'eC: candidato no convergido, Cf0≈0,473; no constituye una calibración validada.',
             ha='center',fontsize=9,color='#A33A2B')
    fig.text(.5,.035,'Hipótesis operativa: HPV+LSIL+HSIL como objetivo del flujo de infección de Tr0; registros y flujos son magnitudes distintas.',
             ha='center',fontsize=9,color='#46515C')
    return fig


def figure_parameters(data):
    fig=make_figure((15,6.2),'Tr0: tasas de transmisión y progresión por bloque temporal')
    axes=fig.subplots(1,3)
    fig.subplots_adjust(left=.07,right=.98,bottom=.31,top=.80,wspace=.29)
    edges=np.array([2016,2019,2020,2022,2024])
    for j,(ax,parameter,title) in enumerate(zip(axes,('beta_f','beta_m','prC'),
            ('a  Transmisión femenina','b  Transmisión masculina','c  Progresión efectiva HPV → CC'))):
        for index,(name,d) in enumerate(data.items()):
            values=np.array([float(row[parameter]) for row in d['blocks']])
            ax.step(edges,np.r_[values,values[-1]],where='post',**line_style(index))
        if j<2:
            ax.set_yscale('log')
        else:
            ax.set_ylim(0,None)
            ax.yaxis.set_major_locator(MaxNLocator(nbins=5))
        symbol=('βf','βm','prC')[j]
        ax.set(title=title,xlabel='Bloque temporal',xlim=(2016,2024),
               ylabel=symbol+' (año⁻¹)'+(' · escala logarítmica' if j<2 else ' · escala lineal'))
        ax.set_xticks((edges[:-1]+edges[1:])/2,PERIODS,rotation=20)
        clean_axis(ax)
    fig.text(.5,.875,'Escalas verticales independientes; las betas usan escala logarítmica para mostrar sus diferencias de magnitud.',
             ha='center',fontsize=10,color='#46515C')
    handles,labels=axes[0].get_legend_handles_labels()
    fig.legend(handles,labels,loc='lower center',bbox_to_anchor=(.5,.15),ncol=3,frameon=False,fontsize=10)
    fig.text(.5,.10,'eA y eB son idénticos: naranja discontinuo sobre azul continuo. La anchura de cada bloque refleja su duración.',
             ha='center',fontsize=9,color='#46515C')
    fig.text(.5,.055,'eC: candidato no convergido, Cf0≈0,473; los valores mostrados no son parámetros epidemiológicamente validados.',
             ha='center',fontsize=9,color='#A33A2B')
    return fig


def execute(output_root=None, project_root=ROOT):
    data=load_saved(project_root)
    parent=Path(output_root) if output_root else Path(project_root)/'results/Tr0/calibracion/vs_es_ABC'
    parent.mkdir(parents=True,exist_ok=True)
    stamp=datetime.now(ZoneInfo('America/Hermosillo')).strftime('run_%Y%m%d_%H%M%S')
    for suffix in range(1000):
        folder=parent/(stamp if suffix==0 else f'{stamp}_{suffix:02d}')
        try:
            folder.mkdir()
            break
        except FileExistsError:
            continue
    else:
        raise FileExistsError('No hay un nombre de ejecución disponible.')
    figures=folder/'figuras';figures.mkdir()
    write_csv(folder/'comparison_parameters.csv',parameter_table(data))
    write_csv(folder/'comparison_incidences.csv',incidence_table(data))
    write_csv(folder/'comparison_metrics.csv',metrics_table(data))
    for name,fig in (('incidencias_Tr0_eA_eB_eC.png',figure_incidence(data)),
                     ('parametros_por_bloque_Tr0_eA_eB_eC.png',figure_parameters(data))):
        fig.savefig(figures/name,dpi=240,facecolor='white')
        fig.clear()
    print(folder)
    return folder


def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output-root',type=Path)
    args=parser.parse_args(argv)
    return execute(args.output_root)


if __name__=='__main__':
    main()
