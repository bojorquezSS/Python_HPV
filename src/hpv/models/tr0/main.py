"""
    SBS - 22/10/2026 - 28/10/2026

    COORDINACIÓN Y EJECUCIÓN DEL MODELO Tr0

    Coordina la parametrización, las CIs, las simulaciones y los diagnósticos del 
    modelo Tr0, permitiendo ejecutar y exportar resultados reproducibles.

    Funciones:
        run(): coordina la ejecución del modelo.
        make_figures(): solicita la generación de figuras.
        export_run(): organiza y guarda los resultados.
        main(): procesa las opciones de ejecución desde la terminal.

    Consideraciones:
        Delega los cálculos científicos, análisis y visualizaciones a otros módulos. 
        Su importación no ejecuta simulaciones, escribe archivos ni modifica las rutas de Python.

    Integración:
        Centraliza la ejecución de Tr0 mediante:
        python -m hpv.models.tr0.main
"""

import argparse                                                     # Interpreta los argumentos de la terminal.
from copy import deepcopy                                           # Conserva copias independientes del estado del generador aleatorio.
import csv                                                          # Exporta tablas numéricas.
from dataclasses import dataclass, fields, is_dataclass, replace    # Define configuraciones y permite inspeccionarlas o crear variantes.
from datetime import datetime, timezone                             # Registra fechas UTC de las ejecuciones.
from enum import Enum                                               # Reconoce opciones enumeradas al serializar resultados.
import hashlib                                                      # Calcula huellas SHA-256 de entradas, resultados y código.
from importlib.metadata import version, PackageNotFoundError        # Consulta las versiones de los paquetes instalados.
import json                                                         # Serializa configuraciones, diagnósticos y manifiestos.
import math                                                         # Comprueba valores finitos antes de exportarlos.
from pathlib import Path                                            # Gestiona rutas de entradas y resultados.
import platform                                                     # Registra la versión de Python.
from typing import Any                                              # Anota resultados de tipos diversos.
from uuid import uuid4                                              # Añade un identificador único a cada ejecución.
import numpy as np                                                  # Gestiona arreglos, incrementos brownianos y generadores aleatorios.

from hpv.data import original_dataset, recalculate                                    # Recupera las entradas centrales y recalcula los parámetros generales.
from .initial_conditions import initial_conditions                                    # Construye los nueve estados iniciales específicos de Tr0.
from .parameters import BetaMode, parameters_2022                                     # Adapta los parámetros centrales según escenario y política beta.
from .simulation import SimulationResult, simulate                                    # Integra las ecuaciones existentes y organiza las trayectorias.
from .diagnostics import Tr0Diagnostics, diagnose_matlab, ensemble_statistics_matlab  # Calcula indicadores originales y estadísticas sin volver a simular.

# Define una configuración cuyos atributos no pueden reasignarse.
@dataclass(frozen=True)
# Agrupa año, escenario, política beta, ruido y opciones de simulación y exportación.
class RunConfig:
    year: int = 2022
    scenario: int = 0
    beta_mode: str = BetaMode.MATLAB_REPRODUCTION.value
    mode: str = "both"
    sigma: float | None = None  # None conserva el valor predeterminado de parameters_2022.
    step: float = 0.1
    duration: float = 25.0
    target_years: float = 1.0
    trajectories: int = 1
    seed: int | None = None  # Semilla efectiva 123 salvo uso de incrementos externos.
    brownian_file: Path | None = None
    figures: bool = True
    formats: tuple[str, ...] = ("png", "pdf", "svg")
    dpi: float = 160
    deterministic_method: str = "lsoda"
    rtol: float = 1e-8
    atol: float = 1e-10
    vaccination_population: str = "quinquenio_15_19"
    coverage_source: str = "scenario"
    demography_mode: str = "original"
    vaccination_formulation: str = "weighted_coverage"

# Genera el contenedor de los resultados de una ejecución.
@dataclass
# Conserva configuración, trayectorias, diagnósticos y trazabilidad de la ejecución.
class Tr0Run:
    config: RunConfig
    selected_general: Any
    initial: Any
    deterministic: SimulationResult | None
    stochastic: tuple[SimulationResult, ...]
    deterministic_diagnostics: Tr0Diagnostics | None
    stochastic_diagnostics: tuple[Tr0Diagnostics, ...]
    statistics: Any
    provenance: dict

# Valida las opciones de ejecución sin modificar los parámetros del modelo.
def _validate(config):
    # Exige un modo de simulación reconocido.
    if config.mode not in ("both", "deterministic", "stochastic"):
        raise ValueError("mode must be both, deterministic or stochastic.")
    BetaMode(config.beta_mode)
    from .equations import validate_demography_mode
    validate_demography_mode(config.demography_mode)
    # Exige un número entero positivo de trayectorias.
    if (isinstance(config.trajectories,bool)
            or not isinstance(config.trajectories,(int,np.integer)) or config.trajectories < 1):
        raise ValueError("trajectories must be a positive integer.")
    # Valida una semilla entera no negativa cuando se proporciona.
    if (config.seed is not None and (isinstance(config.seed,bool)
            or not isinstance(config.seed,(int,np.integer)) or config.seed < 0)):
        raise ValueError("seed must be a nonnegative integer.")
    # Evita combinar incrementos externos con una semilla.
    if config.brownian_file is not None and config.seed is not None:
        raise ValueError("Use seed or brownian_file, not both.")
    # Exige formatos gráficos permitidos y sin duplicados.
    if (not config.formats or len(set(config.formats))!=len(config.formats)
            or set(config.formats)-{"png","pdf","svg"}):
        raise ValueError("Figure formats must be distinct png, pdf and/or svg.")
    # Exige una resolución de exportación positiva y finita.
    if not math.isfinite(config.dpi) or config.dpi <= 0:
        raise ValueError("dpi must be positive and finite.")
    # Exige un año entero sin aceptar booleanos.
    if isinstance(config.year,bool) or not isinstance(config.year,(int,np.integer)):
        raise ValueError("year must be an integer.")
    # La validación de la malla temporal y de la cobertura corresponde a los módulos existentes.

# Carga incrementos brownianos explícitos sin reescalarlos y registra su procedencia.
def _external_increments(config):
    # Utiliza el generador aleatorio cuando no se proporciona un archivo de incrementos.
    if config.brownian_file is None:
        return None,None,None
    path=Path(config.brownian_file)
    # Reconoce el archivo NPZ con incrementos separados por modo.
    if path.suffix.lower()==".npz":
        with np.load(path,allow_pickle=False) as archive:
            deterministic=np.array(archive["deterministic"],dtype=float,copy=True) if "deterministic" in archive else None
            stochastic=np.array(archive["stochastic"],dtype=float,copy=True) if "stochastic" in archive else None
        # Comprueba que el archivo incluya incrementos para la trayectoria determinista.
        if config.mode in ("both","deterministic") and (deterministic is None or deterministic.ndim!=1 or not deterministic.size):
            raise ValueError("Archive requires a nonempty deterministic increment vector for this mode.")
    # Admite incrementos en un arreglo NPY sin objetos serializados.
    elif path.suffix.lower()==".npy":
        values=np.array(np.load(path,allow_pickle=False),dtype=float,copy=True)
        # Interpreta el arreglo como una única trayectoria determinista.
        if config.mode=="deterministic":
            # Exige un vector para los incrementos deterministas.
            if values.ndim!=1:
                raise ValueError("A deterministic .npy input must be one increment vector.")
            deterministic,stochastic=values,None
        # Aplica la alternativa correspondiente a la opción o al formato seleccionado.
        else:
            stochastic=values[None,:] if values.ndim==1 else values
            # Exige una fila de incrementos por trayectoria estocástica.
            if stochastic.ndim!=2:
                raise ValueError("Stochastic .npy increments need (paths,steps) dimensions.")
            # Referencia con sigma=0: incrementos nulos explícitos, sin inferir ruido.
            deterministic=np.zeros(stochastic.shape[1]) if config.mode=="both" else None
    # Aplica la alternativa correspondiente a la opción o al formato seleccionado.
    else:
        raise ValueError("Brownian input must be .npy or an exported .npz archive (allow_pickle=False).")
    # Procesa las trayectorias estocásticas solicitadas.
    if config.mode in ("both","stochastic"):
        # Comprueba que las filas coincidan con el número de trayectorias.
        if stochastic is None or stochastic.ndim!=2 or stochastic.shape[0]!=config.trajectories:
            raise ValueError("Stochastic increment rows must equal the requested trajectories.")
    return deterministic,stochastic,{
        "path":str(path),"sha256":hashlib.sha256(path.read_bytes()).hexdigest(),
        "note":"External dW already includes sqrt(step); no rescaling.",
    }

# Coordina la parametrización central, las condiciones iniciales, la simulación y los diagnósticos.
def run(config: RunConfig = RunConfig()) -> Tr0Run:
    """Calcula, simula y analiza con los módulos existentes, sin exportar ni generar figuras."""
    _validate(config)
    general=recalculate(original_dataset()) # Recalcula desde entradas independientes; no utiliza resultados MAT precalculados.
    selected=general.at_year(config.year)   # Selecciona los parámetros generales del año solicitado.
    # Conserva la restricción del adaptador validado de Tr0 al año 2022.
    if config.year!=2022:
        raise ValueError(
            f"Year {config.year} exists in the general base, but the validated Tr0 adapter "
            "and initial-condition convention support only 2022. No automatic substitution is performed.")
    initial=initial_conditions(general)  # Las ecuaciones reciben las condiciones iniciales propias de Tr0.
    options={"beta_mode":config.beta_mode,"case":config.scenario,"target_years":config.target_years}
    options.update(vaccination_population=config.vaccination_population,
                   coverage_source=config.coverage_source,
                   vaccination_formulation=config.vaccination_formulation)
    # Respeta sigma del adaptador salvo selección explícita del usuario.
    if config.sigma is not None:
        options["sigma"]=config.sigma
    stochastic_parameters=parameters_2022(general,initial,**options)
    deterministic_parameters=replace(stochastic_parameters,sigma=0)  # Crea la referencia determinista sin alterar los parámetros estocásticos.
    det_noise,stoch_noise,input_record=_external_increments(config)
    effective_seed=None if input_record is not None else (123 if config.seed is None else int(config.seed))  # La semilla predeterminada solo se aplica si no hay incrementos externos.
    rng=None if input_record is not None else np.random.default_rng(effective_seed)
    initial_rng_state=None if rng is None else deepcopy(rng.bit_generator.state)
    deterministic=None
    stochastic=[]
    # Conserva el orden de consumo aleatorio: primero la llamada determinista en "both", incluso con sigma=0.
    # Ejecuta primero la referencia con sigma cero cuando corresponde.
    if config.mode in ("both","deterministic"):
        deterministic=simulate(deterministic_parameters,initial,step=config.step,duration=config.duration,
            brownian_increments=det_noise,rng=rng,method=config.deterministic_method,
            rtol=config.rtol,atol=config.atol,demography_mode=config.demography_mode)
    # Procesa las trayectorias estocásticas solicitadas.
    if config.mode in ("both","stochastic"):
        # Simula cada trayectoria con sus incrementos o con el generador compartido.
        for index in range(config.trajectories):
            increments=None if stoch_noise is None else stoch_noise[index]
            stochastic.append(simulate(stochastic_parameters,initial,step=config.step,duration=config.duration,
                                        brownian_increments=increments,rng=rng,
                                        demography_mode=config.demography_mode))
    det_report=None if deterministic is None else diagnose_matlab(deterministic)
    stoch_reports=tuple(diagnose_matlab(path) for path in stochastic)
    statistics=ensemble_statistics_matlab(stochastic) if len(stochastic)>=2 else None  # Exige dos trayectorias para calcular percentiles.
    reference=stochastic[0] if stochastic else deterministic
    provenance={
        "time_interval":[float(reference.t[0]),float(reference.t[-1])],
        "time_step":config.step,"updates":len(reference.t)-1,
        "deterministic_method":config.deterministic_method,"rtol":config.rtol,"atol":config.atol,
        "brownian_export":"brownian_increments.npz",
        "effective_year":config.year,"effective_seed":effective_seed,
        "demography_mode":config.demography_mode,
        "generator":None if rng is None else type(rng.bit_generator).__name__,
        "rng_state_initial":initial_rng_state,
        "rng_state_final":None if rng is None else deepcopy(rng.bit_generator.state),
        "external_increments":input_record,
        "call_order":["deterministic"]*(deterministic is not None)
                     +[f"stochastic_{i+1:04d}" for i in range(len(stochastic))],
        "year_policy":"Tr0 frozen at 2022; no extension to other general-base years.",
        "stochastic_parameters":stochastic_parameters.as_model_parameters(),
        "seed_note":"NumPy seeds do not reproduce MATLAB randn sequences. Exact dW are exported.",
        "interpretation":("Original indicators/formulas; no mathematical corrections."
                          if config.demography_mode == "original" else
                          "Differentiated demographic recruitment; original epidemiological flows and diffusion. "
                          "Population conservation applies to deterministic drift, not stochastic female paths."),
    }
    return Tr0Run(config,selected,initial,deterministic,tuple(stochastic),det_report,
                  stoch_reports,statistics,provenance)

# Genera figuras a partir de trayectorias e indicadores ya calculados.
def make_figures(result: Tr0Run):
    """Solo visualización: los indicadores y las estadísticas ya están calculados."""
    from .plotting import plot_main_matlab,plot_cancer_incidence,plot_stochastic_matlab  # Importa las gráficas solo cuando se solicitan.
    reference=result.stochastic[0] if result.stochastic else result.deterministic
    # Rechaza la generación de figuras si no hay trayectorias.
    if reference is None:
        raise ValueError("No simulated trajectory is available.")
    figures={"reference_"+name:figure for name,figure in plot_main_matlab(reference).items()}
    report=result.deterministic_diagnostics or result.stochastic_diagnostics[0]
    figures["cancer_incidence"]=plot_cancer_incidence(report.cancer_incidence)
    # Añade el análisis estocástico si existen estadísticas y referencia determinista.
    if result.statistics is not None and result.deterministic is not None:
        figures["stochastic_analysis"]=plot_stochastic_matlab(result.statistics,result.deterministic,
            stochastic_parameters=result.stochastic[0].parameters,trajectories=result.stochastic[:20])
    return figures

# Convierte resultados y metadatos a estructuras serializables en JSON.
def _jsonable(value):
    # Serializa los campos de los contenedores de resultados.
    if is_dataclass(value):
        return {field.name:_jsonable(getattr(value,field.name)) for field in fields(value)}
    # Guarda el valor de la opción enumerada.
    if isinstance(value,Enum):
        return value.value
    # Convierte las rutas a texto.
    if isinstance(value,Path):
        return str(value)
    # Convierte recursivamente las claves y valores del diccionario.
    if isinstance(value,dict):
        return {str(key):_jsonable(item) for key,item in value.items()}
    # Convierte los arreglos a listas serializables.
    if isinstance(value,np.ndarray):
        return _jsonable(value.tolist())
    # Convierte los elementos de secuencias de forma recursiva.
    if isinstance(value,(tuple,list)):
        return [_jsonable(item) for item in value]
    # Extrae el escalar Python de un escalar NumPy.
    if isinstance(value,np.generic):
        return _jsonable(value.item())
    # Conserva por separado las partes real e imaginaria.
    if isinstance(value,complex):
        return {"real":_jsonable(value.real),"imag":_jsonable(value.imag)}
    # Representa los valores no finitos mediante cadenas explícitas.
    if isinstance(value,float) and not math.isfinite(value):
        return "NaN" if math.isnan(value) else "Infinity" if value>0 else "-Infinity"
    return value

# Escribe un archivo JSON nuevo sin sobrescribir archivos existentes.
def _write_json(path,value):
    with path.open("x",encoding="utf-8") as stream:
        json.dump(_jsonable(value),stream,ensure_ascii=True,allow_nan=False,indent=2)
        stream.write("\n")

# Exporta columnas alineadas a un archivo CSV nuevo.
def _write_csv(path,header,columns):
    with path.open("x",encoding="utf-8",newline="") as stream:
        writer=csv.writer(stream)
        writer.writerow(header)
        writer.writerows(zip(*columns))

# Exporta una trayectoria, sus parámetros y los diagnósticos de CC.
def _export_path(path,result,diagnostics):
    path.mkdir(exist_ok=False)
    M,_=result.matlab_outputs()
    names=tuple(result.compartments)+("Nf","Nm")
    _write_csv(path/"trajectory.csv",("elapsed_year",)+names,
               (result.t,)+tuple(M[name] for name in names))
    _write_json(path/"diagnostics.json",diagnostics)
    _write_json(path/"parameters.json",result.parameters)
    incidence=diagnostics.cancer_incidence
    _write_csv(path/"cancer_incidence.csv",("elapsed_year","normalized_persons_per_year","cases_per_100k_per_year"),
               (incidence.t,incidence.flow,incidence.flow_100k))
    _write_csv(path/"annual_cancer_cases.csv",("interval_start_elapsed_year","cases_per_100k_initial_women"),
               (incidence.years,incidence.annual_cases_100k))

# Calcula las huellas de los archivos Python para registrar la versión ejecutada.
def _code_hashes():
    package=Path(__file__).resolve().parents[2]
    return {path.relative_to(package).as_posix():hashlib.sha256(path.read_bytes()).hexdigest()
            for path in sorted(package.rglob("*.py"))}

# Exporta los resultados a una carpeta nueva y registra el estado de la exportación.
def export_run(result: Tr0Run, output_dir: Path | str | None = None) -> Path:
    """
    Reserva una carpeta nueva; no reutiliza ni sobrescribe carpetas existentes, aunque estén vacías.

    El manifiesto con status=complete se escribe al final. Si falla la exportación, conserva
    la carpeta nueva con FAILED.json cuando es posible; no modifica las carpetas anteriores.
    """
    # Genera una ruta única si no se proporciona una carpeta de salida.
    if output_dir is None:
        stamp=datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S_%fZ")
        output=Path("results")/"Tr0"/f"run_{stamp}_{uuid4().hex[:8]}"
    # Aplica la alternativa correspondiente a la opción o al formato seleccionado.
    else:
        output=Path(output_dir)
    output.parent.mkdir(parents=True,exist_ok=True)
    output.mkdir(exist_ok=False)  # Reserva la carpeta de forma atómica, sin permitir sobrescritura.
    try:
        _validate(result.config)
        _write_json(output/"configuration.json",{
            "requested":result.config,"provenance":result.provenance,"initial_conditions":result.initial,
            "compartments":(result.deterministic or result.stochastic[0]).compartments,
            "selected_general_year":result.selected_general,
            "units":{"states":"normalized persons","time":"year","brownian_increments":"sqrt(year)",
                     "incidence_rates":"year^-1, MATLAB convention",
                     "beta":"year^-1, explicit Tr0 policy"},
            "serialization":"Nonfinite JSON scalars use NaN/Infinity strings; complex values use real/imag objects.",
        })
        # Exporta la referencia determinista cuando está disponible.
        if result.deterministic is not None:
            _export_path(output/"deterministic",result.deterministic,result.deterministic_diagnostics)
        # Exporta cada trayectoria estocástica junto con su diagnóstico.
        for i,(path,report) in enumerate(zip(result.stochastic,result.stochastic_diagnostics)):
            parent=output/"stochastic"
            parent.mkdir(exist_ok=True)
            _export_path(parent/f"path_{i+1:04d}",path,report)
        # Exporta las estadísticas descriptivas del conjunto de trayectorias.
        if result.statistics is not None:
            stats=result.statistics
            _write_json(output/"ensemble_statistics.json",stats)
            _write_csv(output/"ensemble_statistics.csv",("elapsed_year","Cf_mean","Cf_p025","Cf_p975"),
                       (stats.t,stats.mean,stats.p025,stats.p975))
        det=result.deterministic
        with (output/"brownian_increments.npz").open("xb") as stream:
            np.savez_compressed(stream,
                deterministic=np.array([]) if det is None else det.brownian_increments,
                stochastic=np.empty((0,0)) if not result.stochastic
                    else np.stack([path.brownian_increments for path in result.stochastic]))
        with (output/"trajectories.npz").open("xb") as stream:
            np.savez_compressed(stream,
                deterministic_t=np.array([]) if det is None else det.t,
                deterministic_states=np.empty((0,9)) if det is None else det.states,
                stochastic_t=np.array([]) if not result.stochastic else result.stochastic[0].t,
                stochastic_states=np.empty((0,0,9)) if not result.stochastic
                    else np.stack([path.states for path in result.stochastic]))
        # Genera y exporta figuras solo cuando la configuración lo permite.
        if result.config.figures:
            from hpv.utils.plotting import save_figure  # Reutiliza la exportación general de figuras.
            figure_dir=output/"figures"
            figure_dir.mkdir(exist_ok=False)
            # Exporta cada figura producida por el módulo de visualización.
            for name,figure in make_figures(result).items():
                # Guarda la figura en cada formato solicitado.
                for format in result.config.formats:
                    target=figure_dir/f"{name}.{format}"
                    # Impide sobrescribir un archivo de figura existente.
                    if target.exists():
                        raise FileExistsError(str(target))
                    save_figure(figure,target,dpi=result.config.dpi)
        summary={}
        # Resume los indicadores originales de cada trayectoria.
        for name,path,report in (
                ([("deterministic",det,result.deterministic_diagnostics)] if det is not None else [])
                +[(f"stochastic_{i+1:04d}",path,report)
                  # Exporta cada trayectoria estocástica junto con su diagnóstico.
                  for i,(path,report) in enumerate(zip(result.stochastic,result.stochastic_diagnostics))]):
            summary[name]={"R0_original":report.R0,"death_indicator_original":report.accumulated_deaths,
                           "Cf_final":path.states[-1,4],"samples":len(path.t),
                           "sigma":path.parameters.sigma,"beta_mode":path.parameters.beta_mode.value}
        _write_json(output/"summary.json",summary)
        try:
            package_version=version("hpv-research")
        except PackageNotFoundError:
            package_version="not installed"
        files={path.relative_to(output).as_posix():hashlib.sha256(path.read_bytes()).hexdigest()
               for path in sorted(output.rglob("*")) if path.is_file()}
        _write_json(output/"manifest.json",{
            "status":"complete","created_utc":datetime.now(timezone.utc).isoformat(),
            "environment":{"python":platform.python_version(),"numpy":np.__version__,"hpv_research":package_version,
                           "matplotlib":version("matplotlib") if result.config.figures else None},
            "configuration_file":"configuration.json","files_sha256":files,"code_sha256":_code_hashes(),
            "figure_reference":"First stochastic path when present; otherwise deterministic.",
            "incidence_reference":"Deterministic when present; otherwise first stochastic.",
            "limits":["Only year 2022 has a validated Tr0 adapter.",
                      "MATLAB random path equivalence needs shared dW, not a shared seed.",
                      "Original R0 and If-based death indicator are preserved."],
        })
    except Exception as exc:
        try:
            _write_json(output/"FAILED.json",{"status":"failed","error_type":type(exc).__name__,"error":str(exc)})
        except OSError:
            pass
        raise
    return output

# Define las opciones de terminal para configurar la ejecución de Tr0.
def _parser():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--year",type=int,default=2022,help="Only 2022 currently validated for Tr0.")
    parser.add_argument("--scenario",type=int,choices=range(7),default=0)
    parser.add_argument("--beta-mode",choices=[mode.value for mode in BetaMode],default="matlab_reproduction")
    parser.add_argument("--mode",choices=("both","deterministic","stochastic"),default="both")
    parser.add_argument("--demography-mode",choices=("original", "constant_population_differentiated"),
                        default="original", help="Recruitment balance; female noise is unchanged. Use --mode deterministic for conservation.")
    parser.add_argument("--deterministic-method",choices=("lsoda","rk4","euler_maruyama"),default="lsoda")
    parser.add_argument("--rtol",type=float,default=1e-8)
    parser.add_argument("--atol",type=float,default=1e-10)
    parser.add_argument("--sigma",type=float,default=None,help="Default: original Tr0 value 0.0003.")
    parser.add_argument("--step",type=float,default=.1)
    parser.add_argument("--duration",type=float,default=25)
    parser.add_argument("--target-years",type=float,default=1)
    parser.add_argument("--vaccination-population", choices=("quinquenio_15_19", "poblacion_total"),
                        default="quinquenio_15_19", help="Female population weighting, same criterion as Tr4.")
    parser.add_argument("--coverage-source", choices=("scenario", "historical_2022"), default="scenario",
                        help="Female scenario coverage or historical 2022 coverage (scenario 1); fixed at 2022.")
    parser.add_argument("--vaccination-formulation", choices=("weighted_rate", "weighted_coverage"),
                        default="weighted_coverage", help="Shared vaccination formulation; weighted_rate explicitly replays history.")
    parser.add_argument("--trajectories",type=int,default=1,help="Stochastic path count; N>=2 enables statistics.")
    noise=parser.add_mutually_exclusive_group()  # Permite elegir semilla o incrementos externos, pero no ambos.
    noise.add_argument("--seed",type=int,default=None,help="Default effective NumPy PCG64 seed: 123.")
    noise.add_argument("--brownian-increments",type=Path,default=None,help="Input .npy or exported .npz, already scaled dW.")
    parser.add_argument("--output-dir",type=Path,default=None,help="Must not exist; default creates a unique results/Tr0/run_*.")
    parser.add_argument("--no-figures",action="store_true")
    parser.add_argument("--formats",nargs="+",choices=("png","pdf","svg"),default=("png","pdf","svg"))
    parser.add_argument("--dpi",type=float,default=160)
    return parser

# Interpreta las opciones, ejecuta Tr0 y exporta sus resultados.
def main(argv=None) -> int:
    parser=_parser()
    args=parser.parse_args(argv)
    config=RunConfig(year=args.year,scenario=args.scenario,beta_mode=args.beta_mode,mode=args.mode,
        sigma=args.sigma,deterministic_method=args.deterministic_method,rtol=args.rtol,atol=args.atol,step=args.step,duration=args.duration,target_years=args.target_years,
        trajectories=args.trajectories,seed=args.seed,brownian_file=args.brownian_increments,
        vaccination_population=args.vaccination_population,coverage_source=args.coverage_source,
        vaccination_formulation=args.vaccination_formulation,
        demography_mode=args.demography_mode,
        figures=not args.no_figures,formats=tuple(args.formats),dpi=args.dpi)
    try:
        # Comprueba la carpeta de salida antes de ejecutar simulaciones.
        if args.output_dir is not None and args.output_dir.exists():
            raise FileExistsError(f"Output directory already exists; choose a new path: {args.output_dir}")
        result=run(config)
        output=export_run(result,args.output_dir)
    except (ValueError,OSError,ImportError,RuntimeError) as exc:
        parser.exit(2,f"Tr0: {exc}\n")
    reference=result.stochastic[0] if result.stochastic else result.deterministic
    report=result.stochastic_diagnostics[0] if result.stochastic else result.deterministic_diagnostics
    print(f"Tr0 complete: year={config.year}, scenario={config.scenario}, beta={config.beta_mode}, mode={config.mode}")
    print(f"R0 (original)={report.R0:.16g}; Cf final={reference.states[-1,4]:.16g}")
    print(f"Results: {output}")
    return 0

# Ejecuta la interfaz de terminal únicamente cuando se invoca como programa.
if __name__=="__main__":
    raise SystemExit(main())

# # END # #
