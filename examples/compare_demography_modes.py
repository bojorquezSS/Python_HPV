"""Comparación reproducible de tres modos; conserva los resultados anteriores."""
import argparse
from contextlib import redirect_stdout
import importlib.util
import json
from itertools import combinations
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from hpv.models.demography import DEMOGRAPHY_MODES
from hpv.utils.result_paths import resolve_result_path

ROOT=Path(__file__).resolve().parents[1]


# Calcula diferencias relativas con referencia explícita y detecta divisiones no definidas.
def differences(reference, compared):
    delta=compared-reference
    defined=(reference!=0) | (compared==0)
    relative=np.full_like(delta,np.nan,dtype=float)
    np.divide(np.abs(delta),np.abs(reference),out=relative,where=reference!=0)
    relative[(reference==0)&(compared==0)]=0.
    return delta,np.abs(delta),relative,defined


# Exporta comparaciones de todos los estados, totales, desviaciones y tasas efectivas.
def export_comparisons(scenario,data,compartments):
    modes=tuple(data)
    years=data[modes[0]][:,1]
    labels=tuple(compartments)+('Nf','Nm')
    values={}
    fig,axes=plt.subplots(3,3,figsize=(15,10),sharex=True,layout='constrained')
    deviations,daxes=plt.subplots(2,1,figsize=(11,7),sharex=True,layout='constrained')
    cancer,cax=plt.subplots(figsize=(11,5),layout='constrained')
    rates,raxes=plt.subplots(3,2,figsize=(14,10),sharex=True,layout='constrained')
    rate_names=('Af_effective','Am_effective','df','dm','d_effective')
    for mode in modes:
        states=data[mode][:,2:]
        totals=np.column_stack((states[:,:6].sum(1),states[:,6:].sum(1)))
        values[mode]=np.column_stack((states,totals))
        np.savetxt(scenario/mode/'population_totals.csv',np.column_stack((years,totals,totals-totals[0])),
                   delimiter=',',header='year,Nf,Nm,delta_Nf_initial,delta_Nm_initial',comments='')
        for j,(ax,label) in enumerate(zip(axes.flat,compartments)):
            ax.plot(years,states[:,j],label=mode);ax.set_title(label)
        for j,ax in enumerate(daxes):ax.plot(years,totals[:,j]-totals[0,j],label=mode)
        cax.plot(years,states[:,5],label=mode)
        series=np.genfromtxt(scenario/mode/'effective_demography.csv',delimiter=',',names=True)
        for ax,name in zip(raxes.flat,rate_names):
            ax.plot(series['year'],series[name],label=mode);ax.set_title(name)
    for ax in list(axes.flat)[:len(compartments)]+list(daxes)+[cax]+list(raxes.flat)[:5]:
        ax.grid(alpha=.2);ax.legend(fontsize=6);ax.set_xlabel('Año')
    for ax in list(axes.flat)[len(compartments):]+list(raxes.flat)[5:]:ax.set_visible(False)
    for j,ax in enumerate(daxes):ax.set_ylabel('ΔNf' if j==0 else 'ΔNm');ax.axhline(0,color='black',linestyle='--',linewidth=.8)
    cax.set_ylabel('Cf');cax.set_title('HPV y CC: comparación del compartimento Cf')
    for figure,name in ((fig,'all_compartments'),(deviations,'deviations'),(cancer,'cancer'),(rates,'effective_demography')):
        for extension in ('png','svg'):figure.savefig(scenario/(name+'.'+extension),dpi=180)
        plt.close(figure)
    # Guarda nombres de modos sin perder el tipo numérico de las columnas exportadas.
    import csv
    with (scenario/'final_values.csv').open('w',encoding='utf-8',newline='') as stream:
        writer=csv.writer(stream);writer.writerow(('mode',)+labels)
        for mode in modes:writer.writerow((mode,)+tuple(values[mode][-1]))
    pairs=[]
    with (scenario/'pairwise_final.csv').open('w',encoding='utf-8',newline='') as stream:
        writer=csv.writer(stream)
        writer.writerow(('reference_mode','compared_mode','variable','reference_final','compared_final','signed_difference','absolute_difference','relative_difference','relative_defined'))
        for reference,compared in combinations(modes,2):
            delta,absolute,relative,defined=differences(values[reference],values[compared])
            header=('year,'+','.join(prefix+label for prefix in ('delta_','absolute_','relative_','relative_defined_') for label in labels))
            np.savetxt(scenario/(compared+'_minus_'+reference+'.csv'),
                       np.column_stack((years,delta,absolute,relative,defined)),delimiter=',',header=header,comments='')
            for j,label in enumerate(labels):
                writer.writerow((reference,compared,label,values[reference][-1,j],values[compared][-1,j],
                                 delta[-1,j],absolute[-1,j],relative[-1,j] if defined[-1,j] else '',bool(defined[-1,j])))
            pairs.append(dict(reference_mode=reference,compared_mode=compared,
                              max_absolute_difference=dict(zip(labels,map(float,absolute.max(0)))),
                              undefined_relative_entries=int((~defined).sum())))
    return pairs


# Ejecuta los ejemplos existentes y compara los tres modos sin reemplazar referencias.
def run(output):
    output=Path(output)
    if output.exists() and any(output.iterdir()):
        raise FileExistsError('Output folder must be empty; previous results will not be overwritten.')
    output.mkdir(parents=True,exist_ok=True)
    records=[]
    for n,case in ((4,0),(6,0),(8,0),(8,4)):
        spec=importlib.util.spec_from_file_location(f'example_tr{n}',ROOT/f'examples/tr{n}_deterministic.py')
        example=importlib.util.module_from_spec(spec); spec.loader.exec_module(example)
        options={}
        if n!=4:options['omega_selection']=example.OmegaSelection('A16',.01,'central','group')
        if n==8:options['case']=case
        data={}
        reports={}
        scenario=output/f'tr{n}_case_{case}'
        for mode in DEMOGRAPHY_MODES:
            directory=scenario/mode
            # Registra toda la salida del ejemplo en su propio directorio de comparación.
            with (output/f'tr{n}_case_{case}_{mode}.log').open('w',encoding='utf-8') as log,redirect_stdout(log):
                report=example.run(directory,demography_mode=mode,**options)
            reports[mode]=report
            data[mode]=np.loadtxt(directory/'states_dt_0.025.csv',delimiter=',',skiprows=1)
        fig,axes=plt.subplots(2,1,figsize=(10,7),sharex=True,layout='constrained')
        fig2,axs=plt.subplots(2,3,figsize=(13,7),sharex=True,layout='constrained')
        labels=('If','L','H','Cf','Im','Vf')
        indices=(2,3,4,5,8 if n==8 else 7,1)
        for mode,array in data.items():
            years=array[:,1]; states=array[:,2:]
            for j,total in enumerate((states[:,:6].sum(1),states[:,6:].sum(1))):
                axes[j].plot(years,total,label=mode)
            for ax,index,label in zip(axs.flat,indices,labels):
                ax.plot(years,states[:,index],label=mode); ax.set_title(label)
        for j,ax in enumerate(axes):
            ax.axhline(1,color='black',linestyle='--',linewidth=.8)
            ax.set_ylabel('Nf' if j==0 else 'Nm'); ax.legend(); ax.grid(alpha=.2)
        axes[-1].set_xlabel('Año')
        for ax in axs.flat:ax.set_xlabel('Año');ax.grid(alpha=.2);ax.legend(fontsize=8)
        for extension in ('png','svg'):
            fig.savefig(scenario/('totals.'+extension),dpi=180)
            fig2.savefig(scenario/('compartments.'+extension),dpi=180)
        plt.close(fig);plt.close(fig2)
        compartment_names=tuple(reports['original']['dt_0.025']['final_state'])
        pairwise=export_comparisons(scenario,data,compartment_names)
        comparison={}
        oldfolder=resolve_result_path(f'docs/tr{n}_figures',root=ROOT)
        if case:oldfolder=oldfolder/'case_4'
        for step in (.1,.05,.025):
            actual=np.loadtxt(scenario/'original'/f'states_dt_{step}.csv',delimiter=',',skiprows=1)
            old=oldfolder/f'states_dt_{step}.csv'
            if old.exists():
                previous=np.loadtxt(old,delimiter=',',skiprows=1)[:,2:]
            else:
                old=ROOT/f'docs/population_audit_2026-11-02/TR{n}_case_{case}.csv'
                previous=np.loadtxt(old,delimiter=',',skiprows=1)[:,1:actual.shape[1]-1]
            difference=float(abs(actual[:,2:]-previous).max())
            if difference!=0:raise AssertionError('Original trajectories changed: '+str(old))
            comparison[str(step)]=dict(reference=str(old.relative_to(ROOT)),max_difference=difference)
        fixed=data['constant_population'][:,2:]
        original=data['original'][:,2:]
        constant_regression={}
        for step in (.1,.05,.025):
            previous_path=ROOT/'docs/constant_population_2026-11-03/simulations'/f'tr{n}_case_{case}'/'constant_population'/f'states_dt_{step}.csv'
            previous=np.loadtxt(previous_path,delimiter=',',skiprows=1)
            actual=np.loadtxt(scenario/'constant_population'/f'states_dt_{step}.csv',delimiter=',',skiprows=1)
            difference=float(abs(actual-previous).max())
            if difference!=0:raise AssertionError('constant_population trajectories changed: '+str(previous_path))
            constant_regression[str(step)]=dict(reference=str(previous_path.relative_to(ROOT)),max_difference=difference)
        records.append(dict(model=f'tr{n}',case=case,original_regression=comparison,
                            constant_population_regression=constant_regression,pairwise=pairwise,
                            final_difference_by_compartment=(fixed[-1]-original[-1]).tolist(),
                            reports=reports))
    (output/'comparison.json').write_text(json.dumps(records,indent=2,ensure_ascii=False),encoding='utf-8')
    print('Comparación completada:',output)
    return records


# Selecciona un destino nuevo para la comparación sin sobrescribir resultados previos.
def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--output',type=Path,required=True)
    run(parser.parse_args().output)


if __name__=='__main__':
    main()
