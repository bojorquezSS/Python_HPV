"""Ejecuta las 49 pruebas existentes en proceso limpio y registra sus métricas."""
import json
import argparse
from pathlib import Path
import sys
import time
import unittest

OUT=Path(__file__).resolve().parent
ROOT=OUT.parents[1]


# Reutiliza métodos existentes; no copia ni genera referencias congeladas.
def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--report',type=Path,default=OUT/'regression_results.json')
    args=parser.parse_args()
    sys.path.insert(0,str(ROOT/'tests'))
    import test_tr6_tr8_current_baseline as existing
    support=existing.support
    keys=support.expected_ids()
    if len(keys)!=49 or len(set(keys))!=49:
        raise ValueError('La matriz existente no conserva los 49 identificadores')
    environment=support.environment_status()
    suite=unittest.TestSuite(existing.CurrentBaselineTests('test_regression_'+key) for key in keys)
    start=time.perf_counter()
    result=unittest.TextTestRunner(verbosity=2,failfast=False).run(suite)
    metrics={key:dict(support.RUN_METRICS.get(key,{})) for key in keys}
    report=dict(tests=result.testsRun, failures=[dict(id=t.id(),traceback=text) for t,text in result.failures],
        errors=[dict(id=t.id(),traceback=text) for t,text in result.errors],
        skips=[dict(id=t.id(),reason=reason) for t,reason in result.skipped],
        passed=result.testsRun-len(result.failures)-len(result.errors)-len(result.skipped),
        elapsed_seconds=time.perf_counter()-start,environment=environment,runs=metrics,
        current_origins=support.assert_current_origins(),all_exact=all(m.get('exact') is True for m in metrics.values()),
        baseline_modified=False,reference_regenerated=False)
    with args.report.open('x',encoding='utf-8') as stream:
        json.dump(report,stream,ensure_ascii=True,indent=2,allow_nan=False)
    return int(not result.wasSuccessful() or result.testsRun!=49)


if __name__=='__main__':
    raise SystemExit(main())
