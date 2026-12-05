"""Original frozen-report text helpers; no report orchestration."""
from pathlib import Path
import csv

def read_csv(path):
    with Path(path).open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))

read_csv.__module__ = 'hpv.models.tr4.zero_initial_vaccination_report'

def table(header, rows):
    return '\n'.join(['| ' + ' | '.join(header) + ' |', '| ' + ' | '.join(['---'] * len(header)) + ' |', *['| ' + ' | '.join((str(v) for v in row)) + ' |' for row in rows]])

table.__module__ = 'hpv.models.tr4.zero_initial_vaccination_report'

def n(value):
    return f'{float(value):.7g}'

n.__module__ = 'hpv.models.tr4.zero_initial_vaccination_report'

