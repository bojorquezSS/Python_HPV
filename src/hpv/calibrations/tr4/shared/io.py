"""Shared exact-byte IO; schema variants remain separate."""
import hashlib
import json
from pathlib import Path

def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

sha.__module__ = 'hpv.models.tr4.zero_initial_vaccination_calibration'

def load(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))

load.__module__ = 'hpv.models.tr4.zero_initial_vaccination_calibration'


from hpv.calibrations.tr4._delegation import bind as _bind
__all__ = ('sha', 'load', 'write_json', 'write_csv', '_observations_csv', 'write_m1_json', 'write_m1_csv', '_m1_observations_csv')
__getattr__, __dir__ = _bind(__name__, {
 'write_json': ('hpv.models.tr4.joint_temporal_calibration', 'write_json'),
 'write_csv': ('hpv.models.tr4.joint_temporal_calibration', 'write_csv'),
 '_observations_csv': ('hpv.models.tr4.joint_temporal_calibration', '_observations_csv'),
 'write_m1_json': ('hpv.models.tr4.time_varying_beta_calibration', 'write_json'),
 'write_m1_csv': ('hpv.models.tr4.time_varying_beta_calibration', 'write_csv'),
 '_m1_observations_csv': ('hpv.models.tr4.time_varying_beta_calibration', '_observations_csv')})

import csv
import numpy as np

def write_json(path, value):

    def cast(obj):
        if isinstance(obj, np.ndarray):
            return obj.tolist()
        if isinstance(obj, np.generic):
            return obj.item()
        if isinstance(obj, Path):
            return str(obj)
        raise TypeError(type(obj).__name__)
    with Path(path).open('x', encoding='utf-8') as handle:
        json.dump(value, handle, indent=2, ensure_ascii=False, default=cast, allow_nan=False)

write_json.__module__ = 'hpv.models.tr4.joint_temporal_calibration'

def write_csv(path, names, rows):
    with Path(path).open('x', encoding='utf-8', newline='') as handle:
        writer = csv.writer(handle)
        writer.writerow(names)
        writer.writerows(rows)

write_csv.__module__ = 'hpv.models.tr4.joint_temporal_calibration'

