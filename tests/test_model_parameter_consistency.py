"""Auditoria cruzada de parametros centralizados de HPV y CC, sin simulaciones nuevas."""
import unittest
import numpy as np
from numpy.testing import assert_allclose,assert_array_equal
from hpv.data import original_dataset,recalculate
from hpv.models.tr4 import parameters as p4
from hpv.models.tr6 import parameters as p6
from hpv.models.tr8 import parameters as p8
from hpv.utils import vaccination_schedule


class ModelParameterConsistencyTests(unittest.TestCase):
    # Recupera la unica base central de HPV y CC para la auditoria cruzada.
    @classmethod
    def setUpClass(cls):
        cls.g=recalculate(original_dataset())
        cls.modules=(p4,p6,p8)
        cls.modes=("tr4_calculated","tr6_calculated","tr8_calculated")

    # Compara todos los parametros comunes, unidades y betas anuales contra la base HPV y CC.
    def test_shared_parameters_central_values_and_temporal_consistency(self):
        adapted=[m.adapt_parameters(self.g,beta_mode=mode) for m,mode in zip(self.modules,self.modes)]
        names=("A_f","A_m","J_d","J_df","J_dm","PL","PH","PrC","gamma_f","gamma_m","r_I","r_L","eV","beta_f","beta_m")
        for t in np.arange(0,24.5,.5):
            values=[a.at_time(float(t)) for a in adapted]
            for name in names:
                assert_allclose([getattr(v,name) for v in values],getattr(values[0],name),rtol=0,atol=0)
            if t==int(t):
                y=self.g.at_year(2016+int(t))
                expected={"A_f":y.pf["Af"],"A_m":y.pm["Am"],"J_d":y.pf["d"],
                          "J_df":y.pf["df"],"J_dm":y.pm["dm"],"PL":y.pf["PL"],
                          "PH":y.pf["PH"],"PrC":y.pf["PrC"],"gamma_f":y.pf["gammaf"],
                          "gamma_m":y.pm["gammam"],"r_I":y.pf["rL"],"r_L":y.pf["rH"],"eV":y.pV["eV"]}
                for name,value in expected.items():
                    for selected in values:self.assertAlmostEqual(getattr(selected,name),value)
        for module,a in zip(self.modules,adapted):
            for name in names:
                expected="dimensionless" if name=="eV" else "normalized persons/year" if name in ("A_f","A_m") else "year^-1"
                self.assertEqual(a.metadata["units"][name],expected)
            self.assertEqual(module.adapt_parameters(self.g).metadata["beta_mode"],"explicit")
            assert_array_equal(a.incidence_f,self.g.projections.pf["incidence_f"])
            assert_array_equal(a.incidence_m,self.g.projections.pm["incidence_m"])

    # Contrasta los escenarios compartidos y sus limites anuales en los tres modelos HPV.
    def test_shared_vaccination_alignment_across_models(self):
        for scenario in ("historical_then_fixed","fixed"):
            schedule=vaccination_schedule(scenario=scenario,female=.63,male=.27,target_years=2)
            adapted=[m.adapt_parameters(self.g,vaccination_schedule=schedule) for m in self.modules]
            for t in (0,1,2,7,7.999,8,8.5,24):
                index=min(int(t),24)
                for a in adapted:self.assertEqual(a.at_time(t).k_f,schedule.k_f[index])
                self.assertEqual(adapted[2].at_time(t).k_m,schedule.k_m[index])
            self.assertNotIn("k_m",adapted[0].values);self.assertNotIn("k_m",adapted[1].values)
            if scenario=="historical_then_fixed":
                assert_array_equal(schedule.coverage_f[:8],[.9836,.9921,.9884,.97,.1122,.0045,.4801,.5775])
                assert_array_equal(schedule.coverage_m[:8],np.zeros(8))
            for module in self.modules:
                with self.assertRaises(ValueError):
                    module.adapt_parameters(self.g,vaccination_schedule=schedule,k_f=0)

    # Comprueba que omega siga pendiente por defecto y conserve seleccion y unidades centrales.
    def test_omega_pending_default_and_shared_selection_provenance(self):
        for module in (p6,p8):
            a=module.adapt_parameters(self.g)
            self.assertIsNone(a.at_time(0).omega)
            self.assertIsNone(a.omega_selection)
        for source in ("group","matlab_matrix"):
            for variant in ("low","central","high"):
                values=[]
                for module in (p6,p8):
                    selection=module.OmegaSelection("B16",.01,variant,source)
                    a=module.adapt_parameters(self.g,omega_selection=selection)
                    value,metadata=module.select_omega(self.g,selection)
                    self.assertEqual(a.at_time(0).omega,value)
                    self.assertEqual(a.at_time(24).omega,value)
                    self.assertEqual(a.metadata["omega"],metadata)
                    self.assertEqual(metadata.units,"year^-1")
                    for detail in ("group=B16","alpha=0.01","variant="+variant,"source="+source):
                        self.assertIn(detail,metadata.notes)
                    if source=="group":
                        expected=getattr(self.g.waning,{"low":"omega_low_annual","central":"omega_annual","high":"omega_high_annual"}[variant])["B16"][0]
                        self.assertEqual(value,expected)
                    values.append(value)
                self.assertEqual(values[0],values[1])
