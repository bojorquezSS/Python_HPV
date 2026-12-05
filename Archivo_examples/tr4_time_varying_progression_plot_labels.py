"""Re-export two parameter figures from frozen numbers; no model calls."""
from pathlib import Path
import argparse
import hashlib
import json


def export(output):
    output = Path(output).resolve()
    manifest_path = output/'figure_label_review.json'
    if manifest_path.exists():
        raise FileExistsError('Parameter label review already exported')
    names = ('transmission_coefficients_M1B_M3', 'progression_rates_M1B_M3')
    figure_dir = output/'figures'
    files = [figure_dir/(name+suffix) for name in names for suffix in ('.png', '.pdf')]
    if not all(p.is_file() for p in files):
        raise ValueError('Existing parameter figures required')
    def digest(path):
        return hashlib.sha256(path.read_bytes()).hexdigest()
    originals = {p.name: digest(p) for p in files}
    sources = {model: output/model/'selected_solution.json' for model in ('M1_B_reference','M3')}
    parameters = {model: json.loads(path.read_text(encoding='utf-8'))['theta'] for model,path in sources.items()}
    source_hashes = {model: digest(path) for model,path in sources.items()}

    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    plt.rcParams.update({'font.size':9,'axes.spines.top':False,'axes.spines.right':False})
    colors = {'M1_B_reference':'#777777','M3':'#1967b3'}
    labels = {'M1_B_reference':'M1-B · referencia archivada','M3':'M3 · progresiones por periodo'}
    for kind, keys, title in (
        (names[0], ('beta_f1','beta_m1'), 'M1-B frente a M3 · transmisión por periodos'),
        (names[1], ('PL','PH','PrC'), f"M1-B frente a M3 · progresiones · b2 M3={parameters['M3']['b2']:.6g}")):
        fig,axes = plt.subplots(1,len(keys),figsize=(12 if len(keys)==2 else 15,4.5),layout='constrained')
        for ax,key in zip(axes,keys):
            for model,theta in parameters.items():
                factor = theta['a2'] if key.startswith('beta') else theta.get('b2',1.)
                initial = theta[key]
                ax.step([2016,2019,2024],[initial,initial*factor,initial*factor],where='post',color=colors[model],label=labels[model])
            ax.axvspan(2016,2020,color='#82b0d2',alpha=.10)
            ax.axvspan(2020,2022,color='#999999',alpha=.10)
            ax.axvspan(2022,2024,color='#e7b865',alpha=.14)
            ax.axvline(2019,color='#76509b',linestyle=':',lw=1.2,label='Cambio de parámetros: 2019')
            ax.axvline(2020,color='#888888',linestyle=':',lw=.8)
            ax.axvline(2022,color='#a87516',linestyle=':',lw=.8)
            ax.set(title=key.removesuffix('1') if key.startswith('beta') else key,xlabel='Año',
                   ylabel='Coeficiente (año⁻¹)' if key.startswith('beta') else 'Tasa (año⁻¹)',xlim=(2016,2024),ylim=(0,None))
            ax.grid(alpha=.2)
        handles,legend = axes[0].get_legend_handles_labels()
        fig.legend(handles,legend,loc='outside lower center',ncols=3)
        fig.suptitle(title)
        for suffix in ('.png','.pdf'):
            fig.savefig(figure_dir/(kind+suffix),dpi=170,bbox_inches='tight')
        plt.close(fig)
    assert all(digest(sources[model])==sha for model,sha in source_hashes.items())
    result = dict(reason='Correct inherited parameter-plot headings and identify the shared 2019 parameter change',
                  scope='Saved numbers only; no integration, optimization or scientific changes',
                  source_parameters_unchanged=source_hashes,
                  figures_before=originals,figures_after={p.name:digest(p) for p in files},
                  plotting_source_sha256=digest(Path(__file__)))
    with manifest_path.open('x',encoding='utf-8') as h:
        json.dump(result,h,ensure_ascii=False,indent=2)
    print(json.dumps({'figures_reexported':len(names),'parameters_unchanged':True,'no_model_calls':True}))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',required=True)
    export(parser.parse_args().output)
