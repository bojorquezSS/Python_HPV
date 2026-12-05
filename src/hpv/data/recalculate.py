"""
    SBS - 21/10/2026-27/10/2026

    PARAMETRIZACIÓN CENTRALIZADA DEL MODELO HPV

    Coordina el cálculo de los parámetros demográficos y epidemiológicos,
    las CIs, el decaimiento de anticuerpos y la pérdida de protección. 
    Genera proyecciones hasta 2040 y reúne los resultados,
    sus metadatos y las entradas utilizadas en un CalculatedDataset.

"""

# Permite trabajar sobre una copia independiente de las entradas recibidas.
from copy import deepcopy

# Permite crear nuevas descripciones Metadata sustituyendo campos concretos.
from dataclasses import replace

# Importa los cálculos centrales; este archivo coordina sus llamadas.
from hpv.parameters import demography as d, transmission as t, progression as p, waning as w, projections as j

# Constructor central de condiciones iniciales.
from hpv.parameters import initial_conditions as ic

# Contenedor de los resultados de la parametrización centralizada.
from .calculated import CalculatedDataset

# Generadores de descripciones de entradas y resultados.
from .provenance import output_metadata, input_metadata

# Recalcula a partir de las entradas actuales; comienza preparando una copia de trabajo.
def recalculate(inputs):
    # Copia las entradas para no modificar el conjunto recibido.    
    x=deepcopy(inputs)

    # Genera las descripciones esperadas según las reglas actuales de procedencia.
    expected_metadata=input_metadata(x)

    # Obtiene las rutas que deben tener metadatos, sin depender de su orden.
    expected=set(expected_metadata)

    # Comprueba que no falten ni sobren claves en el diccionario de metadatos.
    if set(x.metadata)!=expected:
        raise ValueError("Metadata must cover every input leaf; schema keys cannot be added or removed.")
    
    # Revisa cada descripción recibida frente a la generada.
    for key,meta in expected_metadata.items():
        # Compara etiquetas de unidad; no comprueba ni convierte los valores numéricos.
        if x.metadata[key].units != meta.units:
            raise ValueError(f"Units cannot be reinterpreted without conversion: {key}")
        # Actualiza solo años, tiempos y unidad temporal mediante una nueva instancia.
        x.metadata[key]=replace(x.metadata[key], years=meta.years, times=meta.times, time_unit=meta.time_unit)
    
    # Nombres cortos para los diccionarios de la copia de trabajo; no crea nuevas copias.
    o,c,q=x.original_data,x.constants,x.configurations

    # Descripción histórica del flujo conjunto (la vacunación se calcula abajo en ci):
    # Construye las entradas demográficas y calcula ingresos, salidas y vacunación inicial.
    # ** expande cada diccionario como argumentos por nombre.
    demographic_inputs=d.DemographyInputs(q["demography_years"],q["cc_years"],o["demography"],**c["demography"])
    demo=d.calculate_demography(demographic_inputs,**c["demography_assumptions"])

    # Calcula incidencias desde SICAM y conserva los parámetros asociados; no calibra beta.
    trans=t.calculate_transmission(t.TransmissionObservations(q["historical_years"],**o["sicam"]),**c["transmission"])

    # Calcula progresión y reconstruye CC de 2016 usando las entradas originales compartidas.
    prog=p.calculate_progression(p.ProgressionObservations(
        q["historical_years"],q["cc_years"],o["sicam"]["Pob_F"],o["sicam"]["casos_HPV_f"],
        **o["lesions"],**c["reconstruction"]),**c["progression"])

    # Construye las condiciones centrales de 2016 desde demografía, infección y prevalencias.
    # No utiliza las tasas de prog ni sustituye los constructores propios de cada modelo.
    ci=ic.calculate_initial_conditions(demo, demographic_inputs=demographic_inputs,
                                       cohort_width=c["demography_assumptions"]["cohort_width"],
                                       **c["initial_conditions"])
    
    # Recupera los tiempos de medición de la copia de trabajo; no crea una copia adicional.
    times=q["measurement_times"]

    # Organiza mediciones, límites y tiempos; conserva r=3/t_peak como auxiliar original.
    measurements=w.AntibodyMeasurements(**o["antibodies"],**times,r=w.antibody_rise_rate(times["t_peak_months"]))

    # Ajusta log(títulos) frente al tiempo usando las entradas específicas del ajuste.
    # No utiliza aquí GTM, ICL ni ICH del objeto measurements.
    # A/C incluyen la medición final del mes 61; B/D la excluyen por el booster del mes 60.
    # Los títulos de ajuste y las mediciones gráficas permanecen separados, incluida C16.
    fit=w.fit_exponential_decay(w.AntibodyFitInputs(**q["fit_times"],titers=o["fit_titers"]))

    # Calcula umbrales, tiempos y omega desde el ajuste actual, con variantes y unidades separadas.
    # K describe decaimiento de anticuerpos; omega describe la hipótesis de pérdida de protección.
    wan=w.calculate_waning(fit,**q["waning"])
    
    # Reutiliza los umbrales relativos configurados; no crea una copia adicional.
    relative=q["waning"]["alpha"]

    # Conserva las ecuaciones gráficas originales, pero utiliza K recalculadas del escenario.
    # Sus umbrales se refieren a las mediciones, no a la amplitud del ajuste actual.
    curves=w.legacy_antibody_curves(measurements,fit.K_monthly,q["curve_times_months"],
                                    relative=relative,natural=c["natural_thresholds"])

    # Genera la variante lineal con las mismas K mensuales calculadas, sin sustituir la exponencial.
    # Selecciona la segunda medición para A/B y la primera para C/D.
    linear={g:w.linear_decline_curve(measurements.GTM[g][1 if g[0] in ("A","B") else 0],
                                    fit.K_monthly[g],q["curve_times_months"]) for g in w.GROUPS}
    
    # Reúne copias de las cinco series históricas calculadas de 2016–2023.
    # No son conteos originales ni se recalculan aquí.
    history=j.historical_parameters(trans,prog)

    # Prepara base 2023, límites y velocidades usando las configuraciones actuales.
    # No ajusta estadísticamente los parámetros logísticos.
    params=j.original_logistic_parameters(history,settings=q["logistic_settings"],midpoint_years=q["midpoint_years"])

    # Evalúa 2024–2040 y concatena los históricos sin modificarlos.
    # Conserva la fórmula original, sin imponer continuidad entre 2023 y 2024.
    proj=j.calculate_projections(history,params)

    # Reúne los resultados ya calculados; el constructor no los recalcula ni copia profundamente.
    result=CalculatedDataset(demo,trans,prog,ci,fit,wan,curves.protect,curves,linear,proj)
    # Documenta los bloques de resultados, excluyendo las entradas y los propios metadatos.
    result.metadata=output_metadata({name:getattr(result,name) for name in result.__dataclass_fields__ if name not in ("metadata","inputs")})
    # Conserva la copia de trabajo de las entradas utilizadas, incluidos sus metadatos.
    result.inputs=x

    return result

# # END # #