"""Explicit sample driver. Simulations/diagnostics run HERE, never in plotting.

Run from project root:
  .venv/Scripts/python.exe -B examples/tr0_visualization.py --output-dir results/Tr0/visualizacion_nueva
No export occurs on import or without --output-dir. Optional plotting/test extras
are needed (SciPy only to read the already existing MATLAB snapshot).
"""
import argparse
from dataclasses import asdict
import hashlib
import json
import os
from pathlib import Path
import sys
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"src"))

def build_examples():
    from scipy.io import loadmat
    from hpv.data import original_dataset,recalculate
    from hpv.models.tr0.initial_conditions import initial_conditions,COMPARTMENTS
    from hpv.models.tr0.parameters import parameters_2022,BetaMode
    from hpv.models.tr0.simulation import simulate,SimulationResult
    from hpv.models.tr0.diagnostics import diagnose_matlab,ensemble_statistics_matlab
    from hpv.models.tr0 import plotting as plots
    from hpv.utils.plotting import FigureStyle

    general=recalculate(original_dataset());initial=initial_conditions(general)
    source=ROOT/"tests/fixtures/tr0/BD_param.mat"
    saved=loadmat(source,simplify_cells=True)
    stored=SimulationResult(saved["nM"]["t"],
        np.column_stack([saved["M"][n] for n in COMPARTMENTS]),np.array([]),
        parameters_2022(general,initial),initial)
    cases={i:simulate(parameters_2022(general,initial,case=i,sigma=0),initial,
                      brownian_increments=np.zeros(250)) for i in range(7)}
    calculated=simulate(parameters_2022(general,initial,beta_mode=BetaMode.TR0_CALCULATED,sigma=0),
                         initial,brownian_increments=np.zeros(250))
    # Reproduce the analysis script's call ordering with NumPy PCG64, not MATLAB RNG.
    rng=np.random.default_rng(123)
    deterministic=simulate(parameters_2022(general,initial,sigma=0),initial,rng=rng)
    p_est=parameters_2022(general,initial,sigma=.1)
    paths=[simulate(p_est,initial,rng=rng) for _ in range(100)]
    statistics=ensemble_statistics_matlab(paths)
    incidence=diagnose_matlab(cases[0]).cancer_incidence

    # Original death-figure contribution preparation, OUTSIDE plotting.
    D=[diagnose_matlab(cases[i]).accumulated_deaths for i in (0,1,4,5,6)]
    female=D[0]-D[1];male=D[1]-D[2];extra70=D[2]-D[3];extra90=D[3]-D[4]
    Y=np.array([[female,0,0],[female,male,0],[female,male,extra70],
                [female,male,extra70+extra90]])
    labels=("48/0","48/20","70/40","90/90")
    main=plots.plot_main_matlab(stored)
    compact=FigureStyle(figsize=(12,5),label_size=17,tick_size=11,legend_size=11,title_size=14)
    figures={
        "01_main_both_populations":main["both_populations"],
        "02_main_female_population":main["female_population"],
        "03_main_infected_100k":main["infected_100k"],
        "04_optional_scenario_panels":plots.plot_scenarios_matlab([cases[i] for i in (0,1,4)]),
        "05_optional_death_impact_legacy_limits":plots.plot_death_impact_matlab(Y,labels,scale="per_100k"),
        "06_optional_death_impact_zoom":plots.plot_death_impact_matlab(Y,labels,scale="per_100k",
                                                                     legacy_limits=False,style=compact),
        "07_additional_compartments":plots.plot_compartments(stored,scale="per_100k",style=compact),
        "08_additional_scenarios_Cf":plots.plot_scenario_comparison(cases,"Cf",scale="per_100k",style=compact),
        "09_additional_beta_comparison":plots.plot_beta_comparison(cases[0],calculated,scale="per_100k",
                                            style=FigureStyle(figsize=(15,5),label_size=16,tick_size=11,
                                                              legend_size=12,title_size=14)),
        "10_stochastic_mean_percentiles":plots.plot_stochastic_matlab(statistics,deterministic,
                                                                      stochastic_parameters=p_est),
        "11_additional_stochastic_paths":plots.plot_stochastic_matlab(statistics,deterministic,
                                    stochastic_parameters=p_est,trajectories=paths[:20],scale="per_100k",style=compact),
        "12_additional_cancer_incidence":plots.plot_cancer_incidence(incidence,
                                    style=FigureStyle(figsize=(14,5),label_size=15,tick_size=11,
                                                      legend_size=11,title_size=13)),
    }
    import matplotlib
    metadata={
        "environment":{"python":sys.version.split()[0],"numpy":np.__version__,"matplotlib":matplotlib.__version__},
        "main_source":str(source.relative_to(ROOT)),"main_source_sha256":hashlib.sha256(source.read_bytes()).hexdigest(),
        "main_data":"Saved MATLAB case 0, sigma=.0003, not newly simulated.",
        "scenarios":"Python deterministic Euler, seven independent calls, MATLAB reproduction beta.",
        "beta_comparison":"Both modes, case0, sigma=0, identical initial conditions/time grid.",
        "stochastic":"100 NumPy PCG64 paths, seed123, sigma=.1; 250 normals consumed by deterministic call first.",
        "stochastic_dW_sha256":[hashlib.sha256(path.brownian_increments.tobytes()).hexdigest() for path in paths],
        "stochastic_overlay":"First 20 of 100 paths; summaries use all 100.",
        "death_contributions_Y":Y.tolist(),
        "sample_png_dpi":160,
        "visual_equivalence":"No MATLAB screenshots available; no claim of pixel-equivalent appearance.",
        "figures":list(figures),
    }
    return figures,metadata

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir",type=Path,default=None)
    args=parser.parse_args()
    if args.output_dir is None:
        parser.error("Provide --output-dir explicitly to generate sample artifacts.")
    # Explicit headless example only: reusable plotting code never changes backend.
    os.environ.setdefault("MPLBACKEND","Agg")
    from hpv.utils.plotting import save_figure
    figures,metadata=build_examples()
    args.output_dir.mkdir(parents=True,exist_ok=True)
    metadata["files"]={}
    for name,figure in figures.items():
        for extension in ("png","pdf","svg"):
            path=save_figure(figure,args.output_dir/f"{name}.{extension}",dpi=160)
            metadata["files"][path.name]=hashlib.sha256(path.read_bytes()).hexdigest()
    (args.output_dir/"manifest.json").write_text(json.dumps(metadata,indent=2)+"\n",encoding="utf-8")
    descriptions={
        "01_main_both_populations":"Main MATLAB layout; 250 plotted samples (last point omitted).",
        "02_main_female_population":"Main female plot; all 251 samples.",
        "03_main_infected_100k":"Main infected levels, not incidence, per 100000 initially.",
        "04_optional_scenario_panels":"Optional legacy panel: 0/0, 48/0, 48/20; rate-as-percent titles preserved.",
        "05_optional_death_impact_legacy_limits":"Optional original y limits 0..40000: bars are nearly invisible for these normalized-model data.",
        "06_optional_death_impact_zoom":"Same precomputed contributions, per100000, with explicitly selected automatic y limits.",
        "07_additional_compartments":"Individual levels per100000, saved MATLAB path.",
        "08_additional_scenarios_Cf":"All seven deterministic vaccination scenarios; levels, not incidence.",
        "09_additional_beta_comparison":"Two beta configurations, case0, sigma0; full time grid.",
        "10_stochastic_mean_percentiles":"Source-style stochastic band/mean/reference; summaries computed before plotting.",
        "11_additional_stochastic_paths":"20 paths overlaid; 100-path mean/percentiles, all per100000.",
        "12_additional_cancer_incidence":"Instantaneous rate and annual integrated counts, with separate units.",
    }
    lines=["# Tr0 sample figures","",
           "Python/Matplotlib renders; no MATLAB visual equivalence is claimed.",
           "Original-main plots use the saved MATLAB data. Other data are identified in manifest.json.",
           "Display functions never export implicitly; this explicit example driver created these files.",""]
    for name in figures:
        lines += [f"## {name}","",descriptions[name],"",
                  f"![{name}]({name}.png)","",f"[PDF]({name}.pdf) · [SVG]({name}.svg)",""]
    (args.output_dir/"README.md").write_text("\n".join(lines),encoding="utf-8")
    print(f"Exported {len(figures)} figures in PNG/PDF/SVG to {args.output_dir}")

if __name__=="__main__":
    main()
