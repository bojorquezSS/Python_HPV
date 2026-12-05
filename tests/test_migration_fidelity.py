"""Complete comparison against existing MATLAB references."""
from pathlib import Path
import sys
import unittest
import numpy as np
from numpy.testing import assert_allclose
from scipy.io import loadmat
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
from hpv.parameters import demography as d, transmission as t, progression as p, waning as w, projections as j
FIXTURE=Path(__file__).parent/"fixtures/demography"

class MigrationFidelityTests(unittest.TestCase):
 def test_all_41_fields_and_460_values(self):
  demo,trans,prog=d.calculate_demography(),t.calculate_transmission(),p.calculate_progression()
  ci,wan,proj=p.calculate_initial_conditions(),w.calculate_waning(),j.calculate_projections()
  actual={"pf":{**demo.pf,**trans.pf,**prog.pf,**ci.pf,**proj.pf,"omegas_anuales":wan.omegas_annual},"pm":{**demo.pm,**trans.pm,**ci.pm,**proj.pm},"pV":trans.pV}
  # Vista de referencia sin duplicar campos de presentación en producción.
  actual["pf"]["Af_100mil"]=demo.pf["Af"]*1e5
  actual["pm"]["Am_100mil"]=demo.pm["Am"]*1e5
  reference=loadmat(FIXTURE/"BD_Rev_2016a2040.mat",simplify_cells=True)
  # Solo omega cambia de versión; los MAT históricos permanecen intactos.
  reference["pf"]["omegas_anuales"]=12*loadmat(FIXTURE.parent/"waning_month61/BD_omegas.mat",simplify_cells=True)["omegas"]
  count=0
  for group,values in actual.items():
   mapped={t.MATLAB_INCIDENCE_NAMES.get(k,k):v for k,v in values.items()}
   self.assertEqual(set(mapped),set(reference[group]))
   for name,value in mapped.items():
    with self.subTest(group=group,field=name):
     self.assertEqual(np.shape(value),np.shape(reference[group][name]))
     assert_allclose(value,reference[group][name],rtol=1e-13,atol=1e-15)
     count+=np.size(value)
  self.assertEqual(count,460)

 def test_all_22_a2_values_and_explicit_matlab_adapter(self):
  results=(d.extract_a2_2022(d.calculate_demography()),t.extract_a2_2022(t.calculate_transmission()),p.extract_a2_2022(p.calculate_progression()))
  reference=loadmat(FIXTURE/"BD_Rev_A2.mat",simplify_cells=True)
  count=0
  for group in ("A2_2022_pf","A2_2022_pm"):
   values={}
   for result in results:values.update(result.get(group,{}))
   mapped={t.MATLAB_INCIDENCE_NAMES.get(k,k):v for k,v in values.items()}
   self.assertEqual(set(mapped),set(reference[group]))
   for name,value in mapped.items():
    assert_allclose(value,reference[group][name],rtol=1e-13,atol=1e-15)
    count+=1
  self.assertEqual(count,22)
  result=t.calculate_transmission()
  canonical,legacy=t.extract_a2_2022(result),t.extract_a2_2022_matlab(result)
  self.assertEqual(t.MATLAB_INCIDENCE_NAMES,{"incidence_f":"beta_f","incidence_m":"beta_m"})
  for group,values in canonical.items():
   self.assertEqual({t.MATLAB_INCIDENCE_NAMES.get(k,k):v for k,v in values.items()},legacy[group])
  self.assertNotIn("beta_f",canonical["A2_2022_pf"])

 def test_storage_orientation_is_documented(self):
  raw=loadmat(FIXTURE/"BD_Rev_2016a2040.mat",squeeze_me=False,struct_as_record=False)
  pf,pm=raw["pf"][0,0],raw["pm"][0,0]
  self.assertEqual(pf.Af.shape,(25,1))
  self.assertEqual(pf.beta_f.shape,(1,25))
  self.assertEqual(pm.beta_m.shape,(1,25))
  self.assertEqual(pf.omegas_anuales.shape,(4,3))
  self.assertEqual(d.calculate_demography().pf["Af"].shape,(25,))
  self.assertEqual(j.calculate_projections().pf["incidence_f"].shape,(25,))
