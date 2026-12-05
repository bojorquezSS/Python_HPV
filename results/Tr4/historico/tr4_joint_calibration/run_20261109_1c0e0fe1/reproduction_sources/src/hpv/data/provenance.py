"""

    SBS - 21/10/2026-26/10/2026

    Decide qué descripción corresponde a cada entrada o resultado.

    Genera las descripciones que permiten rastrear las entradas y los resultados hasta sus fuentes locales de MATLAB. 
    Registra nombres, unidades, periodos y referencias mediante objetos Metadata.

    No modifica las ecuaciones ni verifica automáticamente que una fuente respalde científicamente un parámetro.

"""

from dataclasses import fields, is_dataclass # Examinar clases de datos
import numpy as np                           # Importación de NumPy
from .schema import Metadata                 # Importación de Metadata
from hpv.parameters.waning import LEGACY_K_SOURCE

SOURCE9 = "Matlab/9 - Parametrización Revisada/main_BD_ParamRev2016_2040.m" # Fuente/Carpeta de la parametrización revisada
SOURCE4 = "Matlab/4 - Perdida de inmunidad/"                                # Fuente/Carpeta de pérdida de inmunidad

# Registro de discrepancias
# Advertencias generales conservadas durante la migración.
# No se agregan automáticamente a cada metadato ni corrigen los cálculos.
DISCREPANCIES = (
    "Las K del snapshot antiguo se conservan solo para comparaciones explícitas; las curvas centrales usan el ajuste actual.",
    "C16 corregido a 17861 en mediciones y ajuste; la medición final es 61 y el booster B/D es 60.",
    "Las dos asignaciones centrales HPV18 usan B18/D18 tras corregir la transcripción.",
    "Curvas y cruces HPV16 comparten el origen del estudio; se preservan los saltos logísticos 2023–2024.",
    "NumPy vectors are 1-D; MATLAB row/column storage is not reproduced.",
    "Demographic future input values are original supplied projections, not observations.",
)

# Recorre diccionarios y dataclasses; produce parejas (ruta, valor).
# Listas, tuplas y arreglos se entregan completos, sin copiar su contenido.
def leaves(value, prefix=""):
    if is_dataclass(value):
        # Construye un diccionario temporal con los campos y sus valores.
        value = {f.name:getattr(value,f.name) for f in fields(value)}
    if isinstance(value,dict):
        for key,item in value.items():
            # Recorre cada valor, acumulando su ruta sin añadir un punto inicial.
            yield from leaves(item, f"{prefix}.{key}" if prefix else key)
    else:
        # Entrega una hoja y pausa el generador hasta solicitar otro resultado.
        yield prefix,value

# Prepara las descripciones de las entradas de un InputDataset.
def input_metadata(dataset):
    # Diccionario nuevo que recibirá los metadatos de cada entrada.
    result = {}

    # Recorre las tres categorías de entradas, sin incluir los propios metadatos.
    for category in ("original_data","constants","configurations"):

        # Recorre las entradas originales, constantes y configuraciones por su nombre y recorre sus parejas (ruta, valor).
        for path,value in leaves(getattr(dataset,category)):
            # Identifica cada entrada y establece valores provisionales.
            key = category+"."+path

            # Valores iniciales por entrada; las reglas posteriores pueden sustituirlos.
            source, units, years, note = SOURCE9, "1", (), ""

            # Series demográficas: poblaciones, defunciones y periodos.
            if category=="original_data" and path.startswith("demography."):
                name=path.split(".")[-1]
                units = "deaths/year" if name.startswith("Def_") else "persons"
                years=tuple(range(2017,2024)) if name.startswith("Def_CC") else tuple(range(2016,2041))
                note="Original supplied series; future entries are not observed."

            # SICAM y lesiones: distingue poblaciones de casos anuales.
            elif path.startswith(("sicam.","lesions.")):
                units="persons" if "Pob_" in path else "cases/year"
                years=tuple(range(2017,2024)) if path.endswith("casos_CC") else tuple(range(2016,2024))
            
            # Anticuerpos: distingue mediciones originales y datos del ajuste.
            elif path.startswith(("antibodies.","fit_titers.")):
                source=SOURCE4+("BD_param.m" if path.startswith("antibodies.") else "Decaimiento_D_Anticuerpos.m")
                units="EU/mL"
                note="Time correspondence: measurement_times or fit_times; see group A/B/C/D."
            
             # K históricas almacenadas, en meses^-1.
            elif path.startswith("legacy_K_monthly."):
                source=LEGACY_K_SOURCE; units="month^-1"
                note="Referencia histórica no operativa; el recálculo usa K estimada desde las entradas actuales."
            
            # Umbrales naturales de anticuerpos, en EU/mL.
            elif path=="natural_thresholds":
                source=SOURCE4+"CaidaDeAnticuerpos.m";units="EU/mL"
            
            # Tiempos de medición, ajuste y curvas, expresados en meses.
            elif path.startswith(("measurement_times.","fit_times.")) or path=="curve_times_months":
                source=SOURCE4+("BD_param.m" if path.startswith("measurement") else "Decaimiento_D_Anticuerpos.m")
                units="month"
            
            # Configuración de pérdida de protección.
            elif path.startswith("waning."):
                source=SOURCE4+"Decaimiento_D_Anticuerpos.m"
            
            # Ejes y puntos medios expresados como años calendario.
            elif "years" in path: units="calendar_year"
            
            # Parámetros de las proyecciones logísticas.
            elif path.startswith("logistic_settings."):
                units="(dimensionless saturation factor, year^-1 speed)"
            
            # Tasas anuales de recuperación y regresión
            elif path.startswith(("transmission.gamma","progression.")): units="year^-1"
            
            # Anchura de los grupos de edad, expresada en años.
            elif path.endswith("cohort_width"): units="year"
            
            # Defunciones anuales por CC.
            elif path.endswith("muertes_CC_GLOBOCAN"):units="deaths/year"

            # Prevalencia de cinco años expresada como número de personas.
            elif path.endswith("prevalencia5_CC"):units="persons"
            
            # Distingue incidencia anual y prevalencia por 100,000.
            elif path.endswith(("tasa_CC_2016","prevalence_C_100k")):units="cases/100000/year" if "tasa_" in path else "persons/100000"

            # Si ninguna regla coincide, conserva la ruta Python como identificación provisional.
            matlab=path

            # Mensaje predeterminado: no supone que exista una referencia específica para cada entrada.
            references="Not explicitly specified for this item; see source comments."
            
            # Comienza sin tiempos asociados; las reglas de anticuerpos pueden completarlos.
            times=()

            # Correspondencias de las series originales.
            if category=="original_data":
                # Conserva el nombre final de la serie demográfica dentro de la estructura pob de MATLAB.
                if path.startswith("demography."):matlab="pob."+path.split(".")[-1]

                # Las poblaciones y casos de estos grupos proceden de la estructura SICAM.
                elif path.startswith(("sicam.","lesions.")):matlab="SICAM."+path.split(".")[-1]

                # Mediciones de anticuerpos: recupera estructura, grupo y tiempos de medición.
                elif path.startswith("antibodies."):
                    # Elimina el prefijo antibodies; por ejemplo, antibodies.GTM.A16 pasa a GTM.A16.
                    matlab=".".join(path.split(".")[1:])
                    # Obtiene el grupo a partir del último componente de la ruta.
                    group=path.split(".")[-1]
                    # A/B utilizan los tiempos td.m; C/D utilizan td.n.
                    times=tuple(dataset.configurations["measurement_times"]["td"]["m" if group[0] in ("A","B") else "n"])
                    # Conserva la descripción local de procedencia, sin verificar la base externa.
                    references="BD_param.m: Drive/BD/Mias/INSP; GTM and confidence limits calculated there."
                
                # Entradas del ajuste: identifica los títulos anteriores a aplicar logaritmos.
                elif path.startswith("fit_titers."):
                    # Obtiene el grupo y señala su correspondencia con la entrada de lnA en MATLAB.
                    group=path.split(".")[-1];matlab="lnA."+group+" (values before log)"
                    # A/C utilizan t1; B/D utilizan t2, según el ajuste original.
                    times=tuple(dataset.configurations["fit_times"]["t1_months" if group[0] in ("A","C") else "t2_months"])
                    # Registra la hoja de origen mencionada por el script de ajuste.
                    references="Decaimiento_D_Anticuerpos.m: INSP, antibody titles, ABCD - Ln."
            
            # Correspondencias de los valores fijos agrupados en transmission.
            if path.startswith("transmission."):
                # Obtiene el nombre del argumento original de Python.
                n=path.split(".")[-1]
                # Distingue el factor masculino, la eficacia y los parámetros de cada sexo.
                matlab=("SICAM.factor_HPV_m: mean([1.2 1.5])" if n=="male_factors" else ("pV." if n=="eV" else "pm." if n in ("gammam","gammamR","gammamL","CI_Im") else "pf.")+n)
                if n=="CI_If":references="R521"      # Referencia local de la prevalencia inicial femenina.
                if n=="CI_Im":references="R523"      # Referencia local de la prevalencia inicial masculina.
                if n.startswith("CI_"):years=(2016,) # Identifica las CIs centrales como correspondientes a 2016.
            
            # Datos demográficos escalares: el script no identifica explícitamente su año.
            if path.startswith("demography.") and category=="constants":
                matlab="pob."+path.split(".")[-1]
                note="Calendar year not explicitly identified for this constant."
            
            # Tasas de regresión de lesiones y referencia identificada en el original.
            if path.startswith("progression."):matlab="pf."+path.split(".")[-1];references="R451"
            
            # Incidencia de referencia utilizada para reconstruir el conteo de CC de 2016.
            if path=="reconstruction.tasa_CC_2016":matlab="SICAM.tasa_CC_2016";years=(2016,)
            
            # Factores utilizados para construir las CIs de lesiones y CC.
            if path.startswith("initial_conditions.") and path.split(".")[-1] in ("hpv16_L","prevalence_L","hpv16_H","prevalence_H","hpv16_C","prevalence_C_100k"):
                n=path.split(".")[-1]
                # Identifica el factor concreto dentro de cada fórmula MATLAB.
                matlab={"hpv16_L":"pf.CI_L: first factor","prevalence_L":"pf.CI_L: second factor","hpv16_H":"pf.CI_H: first factor","prevalence_H":"pf.CI_H: second factor","hpv16_C":"pf.CI_C: first factor","prevalence_C_100k":"pf.CI_C: second factor"}[n]
                # Distingue referencias de positividad HPV16, prevalencia de CC y lesiones.
                references="R521" if n.startswith("hpv16") else "R520" if n=="prevalence_C_100k" else "R522"
                # Año asignado a la construcción de las CIs centrales.
                years=(2016,)
                
            # Cobertura de 2012 empleada en la vacunación inicial femenina de 2016.
            if path=="initial_conditions.coverage":matlab="pf.CI_Vf: factor 0.83";years=(2012,);references="R521"
            
            # Aproximación de una cohorte anual a partir del grupo quinquenal.
            if path=="demography_assumptions.cohort_width":matlab="pob.f15 / cohort width 5"
            
            # Vacunación masculina inicial definida en la parametrización revisada.
            if path=="initial_conditions.initial_male_vaccinated":matlab="pm.CI_Vm";years=(2016,)
            
            # Prevalencias de infección trasladadas desde transmission, sin cambiar su origen MATLAB.
            if path in ("initial_conditions.CI_If", "initial_conditions.CI_Im"):
                female = path.endswith("CI_If")
                matlab = "pf.CI_If" if female else "pm.CI_Im"
                references = "R521" if female else "R523"
                years = (2016,)

            # Identifica la K histórica de cada grupo.
            if path.startswith("legacy_K_monthly."):matlab="K."+path.split(".")[-1]
            
            # Relaciona los nombres explícitos de Python con t1 y t2 de MATLAB.
            if path.startswith("fit_times."):matlab="t1" if "t1_" in path else "t2"
            
            # Elimina el prefijo Python y recupera el nombre t_peak del original.
            if path.startswith("measurement_times."):matlab=path.removeprefix("measurement_times.").replace("t_peak_months","t_peak")
            
            # Los puntos medios de las cinco proyecciones corresponden al t0 original.
            if path.startswith("midpoint_years."):matlab="t0"
            
            # Umbrales relativos de protección del procedimiento original.
            if path=="waning.alpha":matlab="alpha"
            
            # Factores originales de perturbación de omega.
            if path=="waning.low_factor":matlab="omega_low: factor 0.9"
            if path=="waning.high_factor":matlab="omega_high: factor 1.1"
            
            # Referencias naturales de anticuerpos: conserva orden y referencias locales.
            if path=="natural_thresholds":matlab="protect.Up, protect.Nat, protect.Down";references="R491; R492"
            
            # Precisa el archivo y nombre de la malla temporal de las curvas históricas.
            if path=="curve_times_months":source=SOURCE4+"CaidaDeAnticuerpos.m";matlab="t"
            classification=category

            # Usa inicialmente la categoría de almacenamiento como clasificación.
            classification=category

            # Distingue series suministradas, resúmenes de mediciones y entradas del ajuste.
            # Las demás entradas originales se etiquetan como observadas por descarte.
            if category=="original_data":
                classification="original_supplied_series" if path.startswith("demography.") else "original_measurement_summary" if path.startswith("antibodies.") else "original_fit_data" if path.startswith("fit_titers.") else "observed"
            # Construye la descripción y la guarda bajo la ruta completa de la entrada.
            # Los tiempos actuales se documentan en meses cuando la tupla no está vacía.
            result[key]=Metadata(matlab,source,units,years,classification,note,times,"month" if times else "",references)

    # Devuelve el diccionario completo tras recorrer todas las entradas.
    return result

# Prepara descripciones de los resultados de la parametrización centralizada.
def output_metadata(dataset):
    # Diccionario nuevo que recibirá las descripciones de cada resultado.
    result={}

    # Recorre las parejas (ruta, valor), manteniendo los arreglos como hojas completas.
    for path,value in leaves(dataset):
        # Omite solo una hoja cuya ruta sea exactamente metadata.
        if path=="metadata": continue
        # Obtiene el nombre final; la ruta completa conserva el contexto del resultado.
        name=path.split(".")[-1]
        # Reinicia los valores provisionales; las reglas posteriores los precisan.
        units="1";source=SOURCE9;years=()

        # Reconoce los grupos que contienen series demográficas o series completas proyectadas.
        if path.startswith(("demography.pf.","demography.pm.","projections.pf.","projections.pm.")):
            # Asocia 2016–2040 si el valor es un arreglo unidimensional de 25 elementos.
            # El periodo se supone por la estructura; no se consulta aquí un eje temporal.
            if np.ndim(value)==1 and np.size(value)==25:years=tuple(range(2016,2041))
        
        # Busca nombres relacionados con ajustes, anticuerpos, curvas o pérdida de protección.
        if any(s in path for s in ("omega","K_monthly","t_star","matrices_","antibody","fit.","legacy_curves","linear_curves","measured_thresholds")):
            # Asigna una procedencia general de la carpeta 4; otras reglas pueden precisarla.
            source=SOURCE4+"Decaimiento_D_Anticuerpos.m / CaidaDeAnticuerpos.m"

                # Cantidades expresadas en la escala de 100 000 habitantes.
        if name=="CI_100mil" or name.endswith("_100mil") and name.startswith("N0"):units="persons/100000"

        # Condiciones iniciales y poblaciones nominales normalizadas.
        elif name.startswith(("CI_","N0")) or path.endswith(".CI"):units="normalized persons (dimensionless)"

        # Ingresos poblacionales anuales expresados por 100 000 habitantes.
        elif name in ("Af_100mil","Am_100mil"):units="persons/100000/year"

        # Tasas e incidencias que conservan la convención anual de MATLAB.
        elif name in ("Af","Am","Of","Om","mf","mm","mfAs","mC","mCAs","muC","df","dm","d","PL","PH","PrC","rL","rH","gammaf","gammam","gammamR","gammamL","incidence_f","incidence_m"):
            units="year^-1 (original convention)"

        # Tiempos característicos, cruces y ejes temporales expresados en meses.
        elif "t_star_months" in path or "t_cross_months" in path or name=="t_months":units="month"

        # Tiempos característicos y ejes temporales expresados en años.
        elif "t_star_years" in path or name=="t_years":units="year"

        # Constantes de decaimiento y tasas de pérdida de protección mensuales.
        elif "K_monthly" in path or any(s in path for s in ("omega_monthly","omega_low_monthly","omega_high_monthly","matrices_monthly","omegas_monthly")):units="month^-1"

        # Tasas y matrices de pérdida de protección ya convertidas a unidades anuales.
        elif any(s in path for s in ("omega_annual","omega_low_annual","omega_high_annual","matrices_annual","omegas_annual")):units="year^-1"

        # Títulos de anticuerpos y umbrales utilizados en las curvas.
        elif any(s in path for s in (".A0.",".Ac.",".model.","linear_curves.","measured_thresholds.","legacy_curves.protect.")):units="EU/mL"

        # Incidencias poblacionales expresadas por 100 000 habitantes y año.
        elif ".tasa." in path:units="cases/100000/year"

        # Incidencia de referencia utilizada para reconstruir cáncer de 2016.
        elif name=="tasa_CC_2016":units="cases/100000/year"

        # Conteos de casos; su periodo debe interpretarse junto con los metadatos.
        elif "casos_" in name:units="cases"

        # Años calendario, no duraciones.
        elif name in ("years","year","t0"):units="calendar_year"

        # Repite una condición ya cubierta por la primera regla.
        elif name=="CI_100mil":units="persons/100000"

        # Pareja del ajuste log-lineal: pendiente e intercepto, con unidades diferentes.
        elif path.startswith("fit.p."):units="(month^-1 slope, log(EU/mL) intercept)"

        # Logaritmos de títulos, conservando la convención del procedimiento original.
        elif path.startswith("fit.lnA."):units="log(EU/mL), original logarithm convention"

        # Base y límite de saturación de las series logísticas.
        elif name in ("baseline","K"):units="year^-1 (series units)"

        # Velocidad de la proyección logística según el nombre actual del campo.
        elif name=="r":units="year^-1"

        # Reconoce series históricas de ocho valores en los bloques indicados.
        if np.ndim(value)==1 and np.size(value)==8 and path.startswith(("transmission.","progression.","projections.historical.")):
            years=tuple(range(2016,2024))

        # Reconoce las diecisiete proyecciones anuales de 2024 a 2040.
        if np.ndim(value)==1 and np.size(value)==17 and path.startswith("projections.projected."):
            years=tuple(range(2024,2041))

        # Asocia el bloque de condiciones iniciales centrales con su año de construcción.
        if path.startswith("initial_conditions."):years=(2016,)

        # Las curvas centrales conservan ecuaciones gráficas y consumen K del ajuste actual, no del snapshot.
        if path.startswith("legacy_curves.K_monthly."):source=SOURCE4+"Decaimiento_D_Anticuerpos.m"

        # Identifica la formulación original de la variante lineal.
        if path.startswith("linear_curves."):source=SOURCE4+"f_modeloCaida.m"

        # Identifica el procedimiento original de ajuste exponencial.
        if path.startswith("fit."):source=SOURCE4+"Decaimiento_D_Anticuerpos.m"

        # Identifica el procedimiento que define las referencias y umbrales de las curvas.
        if path.startswith("measured_thresholds.") or path.startswith("legacy_curves.protect."):source=SOURCE4+"CaidaDeAnticuerpos.m"

        # Registra el procedimiento de omega y su conversión a unidades anuales.
        if path.startswith("waning.") and ("annual" in path or "matrices_annual" in path):source=SOURCE4+"Decaimiento_D_Anticuerpos.m; Omega_Anual.m"

        # Conserva los nombres MATLAB de las incidencias; los demás nombres no se traducen.
        # Esta correspondencia no convierte incidencias en coeficientes de transmisión.
        matlab={"incidence_f":"beta_f","incidence_m":"beta_m"}.get(name,name)

        # Construye la descripción y la guarda bajo la ruta completa del resultado.
        # Añade una advertencia cuando el nombre es PL, PH o PrC.
        result[path]=Metadata(matlab,source,units,years,"calculated",
                             "PL/PH/PrC are count ratios used as annual rates in MATLAB." if name in ("PL","PH","PrC") else "")

    # Devuelve las descripciones tras recorrer todos los resultados.
    return result

# # END # #