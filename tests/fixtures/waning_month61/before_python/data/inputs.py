"""
    SBS - 21/10/2026-26/10/2026

    Construye el conjunto de entradas y solicita sus metadatos.
    
    Reúne las entradas originales, los valores de referencia y los
    supuestos definidos en los módulos de hpv.parameters.

    Organiza estos elementos para utilizarlos posteriormente en
    el cálculo de tasas y parámetros de los modelos.

    No realiza el recálculo epidemiológico ni lee archivos de resultados.

    Nombre: → Tipo  → ¿Qué hace? → ¿Qué contiene?
    _keyword_defaults: 
        → Función    
        → Devuelve un diccionario de los valores predeterminados de los argumentos de una función 
          con copias independientes de sus valores.    
    original_data
        → Diccionario 
        → Datos originales, principalmente organizados por año.
        → Los datos originales de las BD
    constants
        → Diccionario
        → Valores y supuestos que se mantienen fijos durante el cálculo.
        → Los valores de referencia y supuestos utilizados en los cálculos
    configurations
        → Diccionario
        → Organiza los periodos de tiempo y las condiciones bajo las cuales se realizarán los cálculos.
        → Los periodos, opciones y condiciones que determinan cómo se realizan los cálculos

    Esquema: 
    Recuperar las entradas definidas en hpv.parameters
                        ↓
    Agrupar datos, entradas fijas y configuraciones
                        ↓
    Construir un objeto InputDataset
                        ↓
    Asignar metadatos de procedencia, unidades y tiempos
                        ↓
    Devolver una copia profunda independiente
"""
from copy import deepcopy                # Crea copias independientes de los datos
from inspect import signature, Parameter # Examinar cómo están definidas otras funciones
import numpy as np                       # Trabajar con vectores y matrices
from hpv.parameters import demography as d, transmission as t, progression as p, waning as w, projections as j
from hpv.parameters import initial_conditions as ic
from .schema import InputDataset
from .provenance import input_metadata


# Examina una función sin ejecutarla y devuelve un diccionario
# con copias independientes de los valores predeterminados
# de sus argumentos que deben proporcionarse por nombre.
def _keyword_defaults(function):
    return {name: deepcopy(parameter.default)
            for name, parameter in signature(function).parameters.items()
            if parameter.kind == Parameter.KEYWORD_ONLY and parameter.default is not Parameter.empty}

# Construye el conjunto centralizado de entradas.
# -> InputDataset indica el tipo de objeto que se espera devolver.
def original_dataset() -> InputDataset:
    # Recupera las entradas originales de demografía,
    # transmisión de HPV y progresión de lesiones.
    demo, trans, prog = d.original_inputs(), t.original_observations(), p.original_observations()
    
    # Recupera las mediciones de anticuerpos y los datos necesarios para ajustar su decaimiento.
    # fit contiene entradas del ajuste, no resultados calculados.
    measured, fit = w.original_measurements(), w.original_fit_inputs()

    # Los arreglos se referencian desde los objetos recuperados, 
    # sin copiarlos en este bloque.
    original_data = {
        # Poblaciones y defunciones; incluye series futuras suministradas.
        "demography": demo.pob,
        
        # Poblaciones SICAM y casos femeninos de HPV, correspondientes a 2016–2023.
        "sicam": {"Pob_F": trans.Pob_F, "Pob_M": trans.Pob_M, "casos_HPV_f": trans.casos_HPV_f},
        
        # Recupera cada atributo por su nombre: LSIL/HSIL de 2016–2023 y CC de 2017–2023.
        "lesions": {name: getattr(prog,name) for name in ("casos_LSIL","casos_HSIL","casos_CC")},
        
        # Mediciones centrales y límites disponibles de los ocho grupos de anticuerpos.
        "antibodies": {name: getattr(measured,name) for name in ("GTM","ICL","ICH")},
        
        # Tiempos específicos utilizados para ajustar el decaimiento exponencial de los anticuerpos, expresados en meses.
        "fit_titers": fit.titers,
    }
    
    # Entradas fijas(constantes) del procedimiento: datos escalares, supuestos y parámetros de referencia.
    initial_defaults = _keyword_defaults(ic.calculate_initial_conditions)
    # Conteos y anchura se pasan desde el escenario; no se duplican como supuestos iniciales.
    initial_defaults.pop("demographic_inputs")
    initial_defaults.pop("cohort_width")
    constants = {
        # Datos GLOBOCAN utilizados para aproximar muC; revisar año y población de referencia.
        "demography": {"muertes_CC_GLOBOCAN": demo.muertes_CC_GLOBOCAN, "prevalencia5_CC": demo.prevalencia5_CC},
        
        # Anchura compartida: una sola configuración para demografía y condiciones iniciales.
        "demography_assumptions": _keyword_defaults(d.calculate_demography),

        # Descripción histórica: las prevalencias iniciales se trasladaron a initial_conditions.
        # Recupera supuestos de estimación masculina, recuperación, prevalencias iniciales y eficacia.
        # Examina los valores predeterminados; no ejecuta calculate_transmission.
        "transmission": _keyword_defaults(t.calculate_transmission),

        # Tasas de regresión LSIL -> infección y HSIL -> LSIL; no contiene PL, PH ni PrC.
        "progression": _keyword_defaults(p.calculate_progression),

        # Incidencia de referencia para reconstruir los casos de cáncer de 2016.
        "reconstruction": {"tasa_CC_2016": prog.tasa_CC_2016},

        # Cobertura inicial, anchura de cohortes y vacunación masculina inicial.
        # La anchura se toma de demography_assumptions; no se duplica en este bloque.
        # Proporciones y prevalencias utilizadas para construir las condiciones iniciales revisadas.
        "initial_conditions": initial_defaults,
        
        # K históricas mensuales para las curvas originales; distintas del ajuste actual que produce omega.
        "legacy_K_monthly": w.legacy_decay_rates_monthly(),
        
        # Selecciona la tupla (superior, referencia, inferior), en EU/mL, para las curvas históricas.
        # NOTA: Una tupla es una secuencia ordenada cuyos elementos no pueden reemplazarse individualmente.
        "natural_thresholds": _keyword_defaults(w.measured_protection_thresholds)["natural"],
    }

    # Reúne ejes temporales y decisiones que controlan cómo se realizan los cálculos.
    # Se organiza los periodos de tiempo y las condiciones bajo las cuales se realizarán los cálculos.
    configurations = {
        # Años asociados a demografía, series de CC e históricos de SICAM.
        "demography_years": demo.years, "cc_years": demo.cc_years, "historical_years": trans.years,

        # Tiempos originales de medición y referencia del pico, expresados en meses.
        "measurement_times": {"td": measured.td, "tf": measured.tf, "t_peak_months": measured.t_peak_months},

        # Tiempos originales de medición y referencia del pico, expresados en meses.
        "fit_times": {"t1_months": fit.t1_months, "t2_months": fit.t2_months},
        
        # Recupera umbrales relativos y factores de perturbación; convierte alpha en arreglo numérico.
        # ** incorpora las entradas del diccionario; la definición posterior reemplaza alpha.
        "waning": {**_keyword_defaults(w.calculate_waning), "alpha": np.array(_keyword_defaults(w.calculate_waning)["alpha"], dtype=float)},

        # Malla mensual: Rango de meses que va de [7 a 150]; también interviene en la variante lineal.
        "curve_times_months": np.arange(7,151,dtype=float),

        # Copia los factores de saturación y velocidades logísticas originales, sin ajustarlos.
        "logistic_settings": deepcopy(j._ORIGINAL_SETTINGS),

        # Asigna el año original del punto medio a cada una de las cinco series proyectadas.
        "midpoint_years": {name: j.ORIGINAL_MIDPOINT_YEAR for name in j.SERIES_NAMES},
    }

    # Reúne entradas, constantes y configuraciones en un objeto; los metadatos comienzan vacíos.
    result = InputDataset(original_data, constants, configurations, {})

    # Genera descripciones de procedencia, unidades y tiempos; no valida científicamente las entradas.
    result.metadata = input_metadata(result)

    # Devuelve una copia profunda independiente, sin hacer inmutable el resultado.
    return deepcopy(result)

# # END # #