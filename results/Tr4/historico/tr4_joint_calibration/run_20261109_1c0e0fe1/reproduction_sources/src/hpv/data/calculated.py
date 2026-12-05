"""
    SBS - 21/10/2026-27/10/2026

    ORGANIZACIÓN Y SELECCIÓN ANUAL DE PARÁMETROS HPV

    Define el contenedor de los resultados de la parametrización
    centralizada y permite seleccionar los parámetros generales
    correspondientes a un año específico, incluyendo los parámetros
    femeninos, masculinos, de vacunación y sus metadatos.

    No realiza nuevos cálculos ni simulaciones.

"""

from copy import deepcopy                 # Permite copiar contenidos seleccionados sin compartir sus objetos modificables.
from dataclasses import dataclass, field  # Define el contenedor y permite crear un diccionario predeterminado por instancia.
import numpy as np                        # Permite examinar arreglos y localizar posiciones en los ejes temporales.
from .schema import YearParameters        # Estructura utilizada para devolver una selección anual de parámetros generales.

# Agrupa resultados centrales ya calculados; no ejecuta sus fórmulas ni copia los objetos.
@dataclass
class CalculatedDataset:
    # Almacenar todos los resultados de la parametrización centralizada:
    # Descripción histórica del campo siguiente; la vacunación inicial ahora se almacena en initial_conditions.
    demography: object                           # Resultados demográficos: ingresos, egresos, mortalidad y vacunación inicial.
    transmission: object                         # Incidencias normalizadas, estimación masculina y parámetros asociados.
    progression: object                          # Reconstrucción de cáncer y resultados históricos de progresión/regresión.
    initial_conditions: object                   # Condiciones iniciales centrales de 2016, previas a la adaptación de cada modelo.
    fit: object                                  # Ajuste actual de anticuerpos: coeficientes, K mensuales y amplitudes.
    waning: object                               # Umbrales, tiempos y tasas de pérdida de protección bajo la hipótesis original.
    measured_thresholds: object                  # Referencias y umbrales de las curvas históricas; no implica validación clínica.
    legacy_curves: object                        # Curvas exponenciales construidas con las K históricas.
    linear_curves: dict                          # Arreglos de la variante lineal, organizados por grupo.
    projections: object                          # Históricos, parámetros logísticos y proyecciones hasta 2040.
    metadata: dict = field(default_factory=dict) # Cada instancia obtiene un diccionario vacío nuevo si no se proporciona otro.
    inputs: object = None                        # Entradas utilizadas; comienza sin asignar y se completa en recalculate().


    # Selecciona parámetros generales de un año; no recalcula ni simula estados.
    def at_year(self, year: int) -> YearParameters:
        # Parámetros generales, no un estado simulado. Las CIs disponibles corresponden a 2016.
        # Admite enteros Python/NumPy y rechaza explícitamente los booleanos.
        if isinstance(year,(bool,np.bool_)) or not isinstance(year,(int,np.integer)):
            raise ValueError("year must be an integer calendar year.")
        hits=np.flatnonzero(self.projections.years==year) # Localiza las posiciones del año solicitado en el eje central.
        # Exige una única coincidencia: rechaza años ausentes o repetidos.
        if len(hits)!=1:
            raise ValueError("Available years: 2016–2040.")
        
        # Diccionarios nuevos para los valores seleccionados y sus descripciones.
        groups={}
        meta={}

        # Procesa por separado los grupos femenino y masculino.
        for group in ("pf","pm"):
            values={}
            # Los bloques posteriores pueden reemplazar nombres ya seleccionados.
            for block in ("demography","transmission","progression","projections"):
                obj=getattr(self,block)
                # Si el bloque no tiene este grupo, recorre un diccionario vacío.
                for name,value in getattr(obj,group,{}).items():
                    # Las CIs centrales se tratarán por separado.
                    if name.startswith("CI_"):continue
                    # Trata los arreglos unidimensionales como series temporales.
                    if np.ndim(value)==1:
                        axis=obj.years
                        match=np.flatnonzero(axis==year)
                        # Omite esta serie si no contiene el año solicitado.
                        if not len(match):continue
                        # Extrae la primera coincidencia y la convierte a escalar Python.
                        selected=float(value[int(match[0])])
                    # Copia completos los demás valores, incluidas las constantes escalares.
                    else:selected=deepcopy(value)

                    values[name]=selected          # Guarda o reemplaza el valor bajo su nombre.                   
                    key=f"{block}.{group}.{name}"  # Busca su descripción con la ruta del bloque de procedencia.
                    if key in self.metadata:meta[f"{group}.{name}"]=self.metadata[key]

            groups[group]=values # Conserva el grupo tras recorrer todos los bloques.


                
        groups["pf"]["omegas_anuales"]=self.waning.omegas_annual.copy() # Añade una copia de la matriz anual A16/B16.
        meta["pf.omegas_anuales"]=self.metadata["waning.omegas_annual"] # Reutiliza su descripción central bajo la clave de la selección anual.

        # Incorpora las descripciones de los parámetros comunes de vacuna.
        for name in self.transmission.pV:meta["pV."+name]=self.metadata["transmission.pV."+name]

        # Devuelve los grupos seleccionados y una copia independiente de pV.
        # Incluye condiciones centrales solo si coincide su año; actualmente, 2016.
        return YearParameters(int(year),groups["pf"],groups["pm"],deepcopy(self.transmission.pV),meta,
                              deepcopy(self.initial_conditions) if year==self.initial_conditions.year else None)

# # END # #