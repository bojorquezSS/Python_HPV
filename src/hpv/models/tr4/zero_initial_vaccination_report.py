"""Frozen-result comparison for Vf0=0; no ODE integration or optimization."""
from pathlib import Path
import csv
import json
import os

import numpy as np
from scipy.integrate import quad, simpson

from . import zero_initial_vaccination_calibration as z
from . import temporal_weighted_calibration as w

ARMS=('M1_B_reference','M1_Vf0_zero')
LABELS={ARMS[0]:'M1-B archivado · Vf0 positivo',ARMS[1]:'M1 temporal nuevo · Vf0=0'}
COLORS={ARMS[0]:'#2864a5',ARMS[1]:'#c54c32'}
INDICATORS=('HPV_f','LSIL','HSIL','CC')
TITLES=('HPV femenino','LSIL','HSIL','CC')
STATES=('Sf','Vf','If','L','H','Cf','Sm','Im')
PERIODS=(('2016-2023',range(2016,2024)),('2016-2019',range(2016,2020)),
    ('2020-2021',range(2020,2022)),('2022-2023',range(2022,2024)),
    ('2016-2018',range(2016,2019)),('2019-2023',range(2019,2024)))


from hpv.calibrations.tr4.shared.reporting.text import read_csv as read_csv


from hpv.calibrations.tr4.shared.reporting.text import table as table


from hpv.calibrations.tr4.shared.reporting.text import n as n



# BEGIN SHARED COMPATIBILITY
from hpv.calibrations.tr4.shared._compat import bind_legacy as _bind_shared_legacy
_bind_shared_legacy(__name__, {'read_csv': ['hpv.calibrations.tr4.shared.reporting.text', 'read_csv'], 'table': ['hpv.calibrations.tr4.shared.reporting.text', 'table'], 'n': ['hpv.calibrations.tr4.shared.reporting.text', 'n']})
# END SHARED COMPATIBILITY

# BEGIN HISTORICAL ORCHESTRATION COMPATIBILITY
from hpv.calibrations.tr4.shared._compat import bind_legacy as _bind_historical_legacy
_bind_historical_legacy(__name__, {'write_report': ('hpv.experiments.tr4.historical.reports.zero_initial_vaccination_report', 'write_report')})
# END HISTORICAL ORCHESTRATION COMPATIBILITY

