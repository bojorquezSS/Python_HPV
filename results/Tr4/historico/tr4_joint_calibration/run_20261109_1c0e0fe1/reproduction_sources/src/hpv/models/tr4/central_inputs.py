"""Vista central necesaria para Tr4, sin ejecutar ajustes de anticuerpos ni de transmisión."""
from copy import deepcopy
from dataclasses import dataclass, field
import numpy as np
from hpv.data import original_dataset
from hpv.data.schema import YearParameters
from hpv.parameters import demography as d, transmission as t, progression as p, projections as j, initial_conditions as ic


@dataclass
class Tr4CentralInputs:
    demography: object
    transmission: object
    progression: object
    initial_conditions: object
    projections: object
    inputs: object
    metadata: dict = field(default_factory=dict)

    # Selecciona los mismos bloques centrales que requiere Tr4 sin construir el bloque de waning.
    def at_year(self,year):
        if isinstance(year,(bool,np.bool_)) or not isinstance(year,(int,np.integer)) or year not in self.projections.years:
            raise ValueError("Available years: 2016-2040.")
        groups={}
        for group in ("pf","pm"):
            values={}
            for block in (self.demography,self.transmission,self.progression,self.projections):
                for name,value in getattr(block,group,{}).items():
                    if name.startswith("CI_"):
                        continue
                    if np.ndim(value)==1:
                        hits=np.flatnonzero(block.years==year)
                        if not len(hits):
                            continue
                        value=float(value[int(hits[0])])
                    values[name]=deepcopy(value)
            groups[group]=values
        return YearParameters(int(year),groups['pf'],groups['pm'],deepcopy(self.transmission.pV),{},
                              deepcopy(self.initial_conditions) if year==self.initial_conditions.year else None)


# Reutiliza constructores centrales sin alterar fórmulas y omite los ajustes ajenos a Tr4.
def central_inputs(inputs=None):
    x=deepcopy(original_dataset() if inputs is None else inputs)
    o,c,q=x.original_data,x.constants,x.configurations
    demographic=d.DemographyInputs(q['demography_years'],q['cc_years'],o['demography'],**c['demography'])
    demo=d.calculate_demography(demographic,**c['demography_assumptions'])
    trans=t.calculate_transmission(t.TransmissionObservations(q['historical_years'],**o['sicam']),**c['transmission'])
    prog=p.calculate_progression(p.ProgressionObservations(q['historical_years'],q['cc_years'],o['sicam']['Pob_F'],
        o['sicam']['casos_HPV_f'],**o['lesions'],**c['reconstruction']),**c['progression'])
    ci=ic.calculate_initial_conditions(demo,demographic_inputs=demographic,
        cohort_width=c['demography_assumptions']['cohort_width'],**c['initial_conditions'])
    history=j.historical_parameters(trans,prog)
    projection=j.calculate_projections(history,j.original_logistic_parameters(history,
        settings=q['logistic_settings'],midpoint_years=q['midpoint_years']))
    return Tr4CentralInputs(demo,trans,prog,ci,projection,x,
                           {'source':'Existing central constructors; antibody/waning fits not required by Tr4.'})
