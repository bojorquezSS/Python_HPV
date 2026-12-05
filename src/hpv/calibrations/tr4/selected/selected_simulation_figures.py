"""Figures for one selected simulation; no integration, fitting or report generation."""
import numpy as np
import matplotlib
matplotlib.use('Agg')
from matplotlib import pyplot as plt

from hpv.models.tr4.initial_conditions import COMPARTMENTS


INDICATORS = ('HPV_f', 'LSIL', 'HSIL', 'CC')



def write_figures(output, calibration, result, inputs):
    """Render only the supplied simulation arrays into a new figures directory."""
    folder = output / 'figures'
    folder.mkdir(exist_ok=False)
    products = []

    def save(fig, name):
        try:
            fig.tight_layout()
            fig.savefig(folder / name, dpi=160)
            products.append('figures/' + name)
        finally:
            plt.close(fig)
    fig, axes = plt.subplots(4, 2, figsize=(11, 12), sharex=True)
    for j, (name, ax) in enumerate(zip(COMPARTMENTS, axes.flat)):
        ax.plot(2016 + result['times'], result['states'][:, j])
        ax.set(title=name, ylabel='Fracción de la población', xlabel='Año')
        ax.grid(alpha=0.25)
    fig.suptitle(calibration + ': ocho estados, parámetros archivados')
    save(fig, 'eight_compartments.png')
    fig, axes = plt.subplots(2, 2, figsize=(12, 8))
    obs = inputs.observations
    for j, (name, ax) in enumerate(zip(INDICATORS, axes.flat)):
        mask = obs.mask[:, j]
        ax.plot(obs.years, result['counts'][:, j], 'o-', label=calibration)
        ax.scatter(obs.years[mask], obs.counts[mask, j], marker='x', color='black', label='SICAM')
        ax.set(title=name, xlabel='Año', ylabel='Casos anuales')
        ax.legend()
        ax.grid(alpha=0.25)
    save(fig, 'annual_incidence.png')
    curves = np.asarray(result['annual_curves'])
    for j, name in enumerate(INDICATORS):
        fig, ax = plt.subplots(figsize=(9, 5))
        for year in obs.years:
            rows = curves[curves[:, 0] == year]
            ax.plot(rows[:, 1], rows[:, j + 2], label=str(year))
        ax.set(title=calibration + ': ' + name, xlabel='Mes dentro del año', ylabel='Casos acumulados en el año')
        ax.legend(ncol=2)
        ax.grid(alpha=0.25)
        save(fig, name + '_annual_accumulation.png')
    return products
write_figures.__module__ = 'hpv.models.tr4.selected_simulation_figures'
