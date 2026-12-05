"""Central database: reference equivalence and dependency propagation."""
from copy import deepcopy
from dataclasses import replace
from pathlib import Path
import sys
import unittest
from unittest.mock import patch
import numpy as np
from numpy.testing import assert_array_equal, assert_allclose
from scipy.io import loadmat
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
from hpv.data import original_dataset, recalculate
from hpv.parameters import transmission as t
from hpv.data.provenance import leaves

class CentralizedTests(unittest.TestCase):
 def test_original_equivalence_all_fields(self):
  result=recalculate(original_dataset())
  expected=loadmat(Path(__file__).parent/"fixtures/demography/BD_Rev_2016a2040.mat",simplify_cells=True)
  # Referencia compuesta explícita: parámetros generales históricos y omega corregida de 61 meses.
  expected["pf"]["omegas_anuales"]=12*loadmat(Path(__file__).parent/"fixtures/waning_month61/BD_omegas.mat",simplify_cells=True)["omegas"]
  actual={"pf":{**result.demography.pf,**result.transmission.pf,**result.progression.pf,**result.initial_conditions.pf,**result.projections.pf,"omegas_anuales":result.waning.omegas_annual},
          "pm":{**result.demography.pm,**result.transmission.pm,**result.initial_conditions.pm,**result.projections.pm},"pV":result.transmission.pV}
  # Vista de comparación histórica: las escalas de presentación ya no son campos demográficos.
  actual["pf"]["Af_100mil"]=result.demography.pf["Af"]*1e5
  actual["pm"]["Am_100mil"]=result.demography.pm["Am"]*1e5
  for group,values in actual.items():
   mapped={t.MATLAB_INCIDENCE_NAMES.get(k,k):v for k,v in values.items()}
   self.assertEqual(set(mapped),set(expected[group]))
   for name,value in mapped.items():
    assert_allclose(value,expected[group][name],rtol=1e-13,atol=1e-15)
  for year in range(2016,2041):
   selected=result.at_year(year)
   for group in ("pf","pm"):
    for name in ("incidence_f","incidence_m","PL","PH","PrC"):
     if name in getattr(selected,group):
      assert_allclose(getattr(selected,group)[name],expected[group][t.MATLAB_INCIDENCE_NAMES.get(name,name)][year-2016],rtol=1e-13,atol=1e-15)

 def test_independence_and_no_file_reads(self):
  first,second=original_dataset(),original_dataset()
  before=deepcopy(first)
  with patch("builtins.open",side_effect=AssertionError("I/O")),patch.object(Path,"open",side_effect=AssertionError("I/O")),patch("scipy.io.loadmat",side_effect=AssertionError("MAT")):
   result=recalculate(first)
  for path,value in leaves(first.original_data):
   other=dict(leaves(before.original_data))[path]
   assert_array_equal(value,other)
  first.original_data["sicam"]["casos_HPV_f"][0]=1
  self.assertNotEqual(second.original_data["sicam"]["casos_HPV_f"][0],1)
  self.assertNotEqual(result.transmission.estimated.casos_HPV_m[0],1)
  result.projections.pf["incidence_f"][0]=-1
  self.assertGreater(recalculate(second).projections.pf["incidence_f"][0],0)

 def test_shared_sicam_dependencies_and_forecast(self):
  data=original_dataset();base=recalculate(data)
  data.original_data["sicam"]["casos_HPV_f"]*=2
  changed=recalculate(data)
  assert_allclose(changed.projections.pf["incidence_f"],2*base.projections.pf["incidence_f"])
  assert_allclose(changed.projections.pm["incidence_m"],2*base.projections.pm["incidence_m"])
  assert_allclose(changed.progression.pf["PL"],base.progression.pf["PL"]/2)
  assert_array_equal(changed.progression.pf["PH"],base.progression.pf["PH"])
  data=original_dataset();data.original_data["sicam"]["Pob_F"][0]*=2
  changed=recalculate(data)
  self.assertEqual(changed.progression.reconstructed.casos_CC_2016,2749)
  self.assertEqual(changed.transmission.pf["incidence_f"][0],base.transmission.pf["incidence_f"][0]/2)

 def test_constants_initial_conditions_and_demography(self):
  data=original_dataset();base=recalculate(data)
  data.constants["initial_conditions"]["coverage"]*=0.5
  data.constants["initial_conditions"]["CI_If"]*=2
  data.constants["initial_conditions"]["prevalence_L"]*=2
  data.constants["demography"]["muertes_CC_GLOBOCAN"]*=2
  result=recalculate(data)
  self.assertEqual(result.initial_conditions.pf["CI_Vf"],base.initial_conditions.pf["CI_Vf"]/2)
  self.assertEqual(result.initial_conditions.pf["CI_If"],base.initial_conditions.pf["CI_If"]*2)
  self.assertEqual(result.initial_conditions.pf["CI_L"],base.initial_conditions.pf["CI_L"]*2)
  self.assertEqual(result.demography.pf["muC"],base.demography.pf["muC"]*2)
  self.assertAlmostEqual(sum(result.initial_conditions.CI[:6]),1)

 def test_antibody_branches_and_threshold_variants(self):
  data=original_dataset();base=recalculate(data)
  data.original_data["fit_titers"]["A16"][-1]*=0.5
  changed=recalculate(data)
  self.assertNotEqual(changed.fit.K_monthly["A16"],base.fit.K_monthly["A16"])
  self.assertNotEqual(changed.waning.omegas_annual[0,1],base.waning.omegas_annual[0,1])
  self.assertFalse(np.array_equal(changed.legacy_curves.model["A16"],base.legacy_curves.model["A16"]))
  data=original_dataset();data.constants["legacy_K_monthly"]["A16"]*=2
  changed=recalculate(data)
  assert_array_equal(changed.waning.omegas_annual,base.waning.omegas_annual)
  assert_array_equal(changed.legacy_curves.model["A16"],base.legacy_curves.model["A16"])
  assert_array_equal(changed.linear_curves["A16"],base.linear_curves["A16"])
  data=original_dataset();data.configurations["waning"]["alpha"][0]=0.02
  data.configurations["waning"]["low_factor"]=0.8
  changed=recalculate(data)
  self.assertNotEqual(changed.waning.t_star_months["A16"][0],base.waning.t_star_months["A16"][0])
  assert_allclose(changed.waning.omega_low_monthly["A16"],0.8*changed.waning.omega_monthly["A16"])
  assert_allclose(changed.waning.omega_annual["A16"],12*changed.waning.omega_monthly["A16"])
  assert_allclose(changed.waning.t_star_years["A16"],changed.waning.t_star_months["A16"]/12)

 def test_configuration_and_year_validation(self):
  data=original_dataset();base=recalculate(data)
  data.configurations["midpoint_years"]["PL"]=2030
  changed=recalculate(data)
  assert_array_equal(base.projections.historical.values["PL"],changed.projections.historical.values["PL"])
  self.assertNotEqual(base.at_year(2024).pf["PL"],changed.at_year(2024).pf["PL"])
  for year in (2015,2041,2022.0,True,"2022"):
   with self.assertRaises(ValueError):base.at_year(year)
  self.assertIsNotNone(base.at_year(2016).initial_conditions)
  self.assertIsNone(base.at_year(2022).initial_conditions)
  self.assertNotIn("CI_If",base.at_year(2022).pf)
  selected=base.at_year(2022);selected.pf["omegas_anuales"][0,0]=-1
  self.assertGreater(base.waning.omegas_annual[0,0],0)
  self.assertNotIn("beta_f",base.at_year(2022).pf)

 def test_metadata_coverage_units_and_provenance(self):
  data=original_dataset();result=recalculate(data)
  self.assertEqual(len(data.metadata),sum(len(list(leaves(getattr(data,c)))) for c in ("original_data","constants","configurations")))
  for meta in data.metadata.values():
   self.assertTrue(meta.source);self.assertTrue(meta.units);self.assertTrue(meta.matlab_name)
  checks={"fit.K_monthly.A16":"month^-1","waning.t_star_months.A16":"month",
          "waning.t_star_years.A16":"year","waning.omega_monthly.A16":"month^-1",
          "waning.omega_annual.A16":"year^-1","transmission.pf.incidence_f":"year^-1 (original convention)"}
  for path,units in checks.items():self.assertEqual(result.metadata[path].units,units)
  self.assertEqual(result.metadata["transmission.pf.incidence_f"].matlab_name,"beta_f")
  self.assertEqual(result.metadata["initial_conditions.pf.CI_L"].years,(2016,))
  self.assertEqual(result.at_year(2022).metadata["pf.incidence_f"].units,"year^-1 (original convention)")


 def test_measurement_changes_do_not_overwrite_fit_inputs(self):
  data=original_dataset();base=recalculate(data)
  data.original_data["antibodies"]["GTM"]["A16"][1]*=2
  changed=recalculate(data)
  self.assertEqual(changed.measured_thresholds.alpha1["A16"],2*base.measured_thresholds.alpha1["A16"])
  assert_allclose(changed.legacy_curves.model["A16"],2*base.legacy_curves.model["A16"])
  self.assertEqual(changed.fit.K_monthly["A16"],base.fit.K_monthly["A16"])
  assert_array_equal(changed.waning.omegas_annual,base.waning.omegas_annual)

 def test_metadata_temporal_alignment_and_units_guard(self):
  data=original_dataset()
  key="original_data.fit_titers.A16"
  data.configurations["fit_times"]["t1_months"][-1]=62
  data.metadata[key]=replace(data.metadata[key],source="Scenario measurement supplied by user")
  changed=recalculate(data)
  self.assertEqual(changed.inputs.metadata[key].times[-1],62)
  self.assertEqual(changed.inputs.metadata[key].source,"Scenario measurement supplied by user")
  data.metadata[key]=replace(data.metadata[key],units="other unit")
  with self.assertRaises(ValueError):recalculate(data)
  data=original_dataset();data.original_data["sicam"]["Pob_F"]=np.ones((8,1))
  with self.assertRaises(ValueError):recalculate(data)

 def test_year_2022_matches_all_22_a2_values(self):
  result=recalculate(original_dataset()).at_year(2022)
  expected=loadmat(Path(__file__).parent/"fixtures/demography/BD_Rev_A2.mat",simplify_cells=True)
  aliases={"N0f":"N0F","N0m":"N0M","dC":"d","beta_f":"incidence_f","beta_m":"incidence_m"}
  count=0
  for group in ("pf","pm"):
   for name,value in expected["A2_2022_"+group].items():
    assert_allclose(getattr(result,group)[aliases.get(name,name)],value,rtol=1e-13,atol=1e-15)
    count+=1
  self.assertEqual(count,22)
