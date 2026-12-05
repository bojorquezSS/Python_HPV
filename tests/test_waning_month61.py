"""Corrección temporal HPV a 61 meses, sin reemplazar snapshots de 60 meses."""
from copy import deepcopy
from decimal import Decimal, localcontext
from pathlib import Path
import sys
import unittest

import numpy as np
from numpy.testing import assert_array_equal, assert_allclose
from scipy.io import loadmat

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"src"))
from hpv.parameters import waning as w
from hpv.data import original_dataset,recalculate


# Obtiene una referencia escalar independiente de NumPy para el ajuste log-lineal.
def decimal_reference(times,titers):
    with localcontext() as ctx:
        ctx.prec=80
        x=[Decimal(str(t)) for t in times]
        y=[Decimal(str(v)).ln() for v in titers]
        mx,my=sum(x)/len(x),sum(y)/len(y)
        slope=sum((a-mx)*(b-my) for a,b in zip(x,y))/sum((a-mx)**2 for a in x)
        intercept=my-slope*mx
        k=-slope
        a0=intercept.exp()
        t=[-(Decimal(a).ln())/k for a in ("0.01","0.05")]
        return {"p":[float(slope),float(intercept)],"K":float(k),"A0":float(a0),
                "Ac":[float(a0*Decimal(a)) for a in ("0.01","0.05")],
                "times":[float(v) for v in t],"omega":[float(1/v) for v in t],
                "annual":[float(12/v) for v in t]}


class WaningMonth61Tests(unittest.TestCase):
    # Conserva los calendarios experimentales y utiliza C16 corregido en el ajuste.
    def test_inputs_only_change_final_fit_time(self):
        measured=w.original_measurements();data=w.original_fit_inputs()
        assert_array_equal(data.t1_months,[7,21,48,61])
        assert_array_equal(data.t2_months,[7,21,48])
        assert_array_equal(measured.td["m"],[0,7,21,48,61])
        assert_array_equal(measured.td["n"],[7,21,48,61])
        self.assertEqual(measured.GTM["C16"][0],17861)
        self.assertEqual(data.titers["C16"][0],17861)

    # Verifica K, A0, umbrales, tiempos y omega para los ocho grupos.
    def test_all_outputs_against_decimal_reference(self):
        data=w.original_fit_inputs();fit=w.fit_exponential_decay(data);wan=w.calculate_waning(fit)
        for g in w.GROUPS:
            times=data.t1_months if g[0] in ("A","C") else data.t2_months
            reference=decimal_reference(times,data.titers[g])
            for actual,expected in ((fit.p[g],reference["p"]),(fit.K_monthly[g],reference["K"]),
                                    (fit.A0[g],reference["A0"]),(wan.Ac[g],reference["Ac"]),
                                    (wan.t_star_months[g],reference["times"]),
                                    (wan.omega_monthly[g],reference["omega"]),
                                    (wan.omega_annual[g],reference["annual"])):
                assert_allclose(actual,expected,rtol=1e-12,atol=1e-14)
            assert_allclose(wan.t_star_years[g],wan.t_star_months[g]/12)
            assert_allclose(wan.omega_annual[g],12*wan.omega_monthly[g])

    # Distingue la versión anterior de 60 meses y limita los cambios a A/C.
    def test_previous_60_month_inputs_remain_reproducible(self):
        corrected=w.original_fit_inputs()
        previous=deepcopy(corrected);previous.t1_months[-1]=60
        old,new=w.fit_exponential_decay(previous),w.fit_exponential_decay(corrected)
        for g in w.GROUPS:
            if g[0] in ("A","C"):
                self.assertLess(new.K_monthly[g],old.K_monthly[g])
                self.assertLess(new.A0[g],old.A0[g])
            else:
                self.assertEqual(new.K_monthly[g],old.K_monthly[g])
                self.assertEqual(new.A0[g],old.A0[g])

    # Comprueba la propagación a la base central y a la selección explícita de omega.
    def test_recalculation_and_model_omega_propagate(self):
        from hpv.models.tr6.parameters import OmegaSelection as Select6, select_omega as omega6
        from hpv.models.tr8.parameters import OmegaSelection as Select8, select_omega as omega8
        inputs=original_dataset()
        assert_array_equal(inputs.configurations["fit_times"]["t1_months"],[7,21,48,61])
        old_inputs=deepcopy(inputs);old_inputs.configurations["fit_times"]["t1_months"][-1]=60
        old,new=recalculate(old_inputs),recalculate(inputs)
        for choose,select in ((Select6,omega6),(Select8,omega8)):
            for group in ("A16","A18","C16","C18"):
                selection=choose(group,.01,"central","group")
                before,_=select(old,selection);after,meta=select(new,selection)
                self.assertLess(after,before)
                self.assertEqual(meta.units,"year^-1")
                self.assertEqual(after,new.waning.omega_annual[group][0])
            for group in ("B16","B18","D16","D18"):
                selection=choose(group,.05,"central","group")
                self.assertEqual(select(old,selection)[0],select(new,selection)[0])
        self.assertEqual(new.at_year(2022).pf["omegas_anuales"][0,1],new.waning.omega_annual["A16"][0])

    # Comprueba que las dos celdas corregidas correspondan a sus grupos HPV18.
    def test_hpv18_matrix_cells_use_their_own_genotype(self):
        wan=w.calculate_waning()
        self.assertEqual(wan.matrices_annual["Omega_Mujeres_HPV18"][2,1],wan.omega_annual["B18"][0])
        self.assertEqual(wan.matrices_annual["Omega_Ninnas_HPV18"][2,1],wan.omega_annual["D18"][0])

    # Comprueba las curvas recalculadas sin cambiar la selección histórica predeterminada.
    def test_recalculated_visualization_uses_corrected_fit(self):
        from hpv.visualization.antibodies import prepare_data
        data=prepare_data(k_source="recalculated");fit=w.fit_exponential_decay()
        for g in w.GROUPS:
            self.assertEqual(data.curves.K_monthly[g],fit.K_monthly[g])
            adult=g[0] in ("A","B")
            peak=data.measurements.GTM[g][1 if adult else 0]
            time=data.curves.t_months-7
            assert_array_equal(data.curves.model[g],peak*np.exp(-fit.K_monthly[g]*time))
        self.assertEqual(data.measurements.td["m"][-1],61)

    # Contrasta con resultados MATLAB corregidos y versionados, sin sobrescribir bases.
    def test_current_matlab_results_when_available(self):
        folder=ROOT/"tests/fixtures/waning_scientific_20261028"
        if not (folder/"k_8Grupos.mat").is_file():
            self.skipTest("No están disponibles las bases MATLAB actuales.")
        fit=w.fit_exponential_decay();wan=w.calculate_waning(fit)
        rates=loadmat(folder/"k_8Grupos.mat",simplify_cells=True)["K"]
        for g in w.GROUPS:
            assert_allclose(fit.K_monthly[g],rates[g],rtol=1e-12,atol=1e-14)
        assert_allclose(wan.omegas_monthly,loadmat(folder/"BD_omegas.mat",simplify_cells=True)["omegas"],rtol=1e-12,atol=1e-14)
