"""Isolated encoding diagnosis; does not change full-suite environment or tests."""
import json
import locale
import os
from pathlib import Path
import subprocess
import sys

OUT=Path(__file__).resolve().parent
ROOT=OUT.parents[1]
code='import sys,locale,json; print(json.dumps(dict(utf8_mode=sys.flags.utf8_mode,stdout_encoding=sys.stdout.encoding,preferred=locale.getpreferredencoding(False))))'
child=subprocess.run([sys.executable,'-B','-c',code],capture_output=True,cwd=ROOT)
summary=dict(parent=dict(utf8_mode=sys.flags.utf8_mode,preferred=locale.getpreferredencoding(False),
                        PYTHONUTF8=os.environ.get('PYTHONUTF8'),PYTHONIOENCODING=os.environ.get('PYTHONIOENCODING')),
             child_default=json.loads(child.stdout))
probe='''import sys,unittest
sys.path.insert(0,'tests')
suite=unittest.defaultTestLoader.loadTestsFromName('test_antibody_comparison.AntibodyComparisonTests.test_cli_overlay_implies_compare_and_prints_table')
result=unittest.TextTestRunner(verbosity=2).run(suite)
raise SystemExit(not result.wasSuccessful())
'''
for name,encoding in [('default',None),('inherited_utf8','1')]:
    env=os.environ.copy()
    if encoding is not None: env['PYTHONUTF8']=encoding
    result=subprocess.run([sys.executable,'-B','-X','utf8','-c',probe],cwd=ROOT,capture_output=True,env=env)
    path=OUT/('encoding_probe_'+name+'.log')
    with path.open('xb') as stream: stream.write(result.stdout+result.stderr)
    summary[name]=dict(exit_code=result.returncode,log=path.name,command=[sys.executable,'-B','-X','utf8','-c',probe],
                       environment_override={'PYTHONUTF8':'1'} if encoding else {})
with (OUT/'encoding_probes.json').open('x',encoding='utf-8') as stream:
    json.dump(summary,stream,indent=2,ensure_ascii=False)
print(json.dumps(summary,ensure_ascii=True))
