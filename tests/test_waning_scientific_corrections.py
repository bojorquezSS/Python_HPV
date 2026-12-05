"""Equivalencia MATLAB y correcciones científicas autorizadas de anticuerpos HPV."""
from copy import deepcopy
import ast
import hashlib
import json
from pathlib import Path
import sys
import types
import unittest

import numpy as np
from numpy.testing import assert_array_equal,assert_allclose
from scipy.io import loadmat

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"src"))
from hpv.parameters import waning as w
from hpv.data import original_dataset,recalculate
from hpv.visualization.antibodies import prepare_data,plot_antibodies
FIXTURE=ROOT/"tests/fixtures/waning_scientific_20261028"


# Ejecuta en memoria la función anterior con el mismo ajuste para aislar cambios de asignación.
def previous_waning(fit):
    module=types.ModuleType("_previous_waning_scientific")
    sys.modules[module.__name__]=module
    try:
        exec(compile((FIXTURE/"before/python/parameters/waning.py").read_bytes(),"previous_waning","exec"),module.__dict__)
        return module.calculate_waning(fit)
    finally:
        del sys.modules[module.__name__]


class WaningScientificCorrectionsTests(unittest.TestCase):
    # Compara K, A0, umbrales, tiempos y omega contra una ejecución real de MATLAB.
    def test_all_fit_and_protection_outputs_against_matlab(self):
        reference=loadmat(FIXTURE/"fit_reference.mat",simplify_cells=True)
        fit=w.fit_exponential_decay();wan=w.calculate_waning(fit)
        for g in w.GROUPS:
            pairs=((fit.p[g],reference["p"][g]),(fit.K_monthly[g],reference["K"][g]),
                   (fit.A0[g],reference["A0"][g]),(wan.Ac[g],reference["Ac"][g]),
                   (wan.t_star_months[g],reference["t_star"][g]),(wan.omega_monthly[g],reference["omega"][g]),
                   (wan.omega_low_monthly[g],reference["omega_low"][g]),(wan.omega_high_monthly[g],reference["omega_high"][g]))
            for actual,expected in pairs:
                assert_allclose(actual,expected,rtol=1e-12,atol=1e-12)
            assert_allclose(wan.omega_annual[g],12*np.asarray(reference["omega"][g]),rtol=1e-12)
        for name in wan.matrices_monthly:
            assert_allclose(wan.matrices_monthly[name],reference[name],rtol=1e-12,atol=1e-14)

    # Limita la modificación de datos al primer título de ajuste C16.
    def test_only_c16_fit_input_changes(self):
        source=ast.parse((FIXTURE/"before/python/parameters/waning.py").read_bytes())
        for name in ("_GTM","_ICL","_ICH","_FIT_TITERS","_LEGACY_K_MONTHLY"):
            node=next(n for n in source.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id==name for t in n.targets))
            old=ast.literal_eval(node.value);current=getattr(w,name)
            if name=="_FIT_TITERS":
                self.assertEqual(old["C16"][0],17891)
                old["C16"]=(17861,*old["C16"][1:])
            self.assertEqual(old,current)
        measured=w.original_measurements()
        self.assertEqual((measured.GTM["C16"][0],measured.ICL["C16"][0],measured.ICH["C16"][0]),(17861,16351,19511))
        assert_array_equal(w.original_fit_inputs().t1_months,[7,21,48,61])
        assert_array_equal(w.original_fit_inputs().t2_months,[7,21,48])

    # Aísla las dos correcciones de celdas utilizando exactamente las mismas K.
    def test_only_two_matrix_cells_change_for_same_fit(self):
        fit=w.fit_exponential_decay();old=previous_waning(fit);new=w.calculate_waning(fit)
        for name in new.matrices_monthly:
            expected=old.matrices_monthly[name].copy()
            if name=="Omega_Mujeres_HPV18":expected[2,1]=new.omega_monthly["B18"][0]
            if name=="Omega_Ninnas_HPV18":expected[2,1]=new.omega_monthly["D18"][0]
            assert_array_equal(new.matrices_monthly[name],expected)

    # Verifica el calendario común y todas las curvas contra expresiones ejecutadas en MATLAB.
    def test_all_curves_match_matlab_in_study_calendar(self):
        reference=loadmat(FIXTURE/"curves_reference.mat",simplify_cells=True)
        data=prepare_data();curves=data.curves
        assert_array_equal(curves.t_months,reference["t"])
        for g in w.GROUPS:
            assert_allclose(curves.model[g],reference["model"][g],rtol=1e-12,atol=1e-10)
            peak=data.measurements.GTM[g][1 if g[0] in ("A","B") else 0]
            self.assertEqual(curves.model[g][0],peak)
        assert_array_equal(data.measurements.td["m"],[0,7,21,48,61])
        assert_array_equal(data.measurements.td["n"],[7,21,48,61])

    # Comprueba que cada marcador existente resuelva exactamente su ecuación de umbral.
    def test_existing_hpv16_markers_cross_their_threshold(self):
        measurements=w.original_measurements();fit=w.fit_exponential_decay()
        data=w.legacy_antibody_curves(measurements,fit.K_monthly)
        reference=loadmat(FIXTURE/"curves_reference.mat",simplify_cells=True)
        for g in ("A16","B16","C16","D16"):
            month=data.t_cross_months[g]
            peak=measurements.GTM[g][1 if g[0] in ("A","B") else 0]
            threshold=data.protect.alpha1[g]
            assert_allclose(peak*np.exp(-fit.K_monthly[g]*(month-7)),threshold,rtol=1e-12,atol=1e-10)
            assert_allclose(month,reference["t_cross"][g],rtol=1e-12)
        self.assertEqual(set(data.t_cross_months),set(w.GROUPS))

    # Verifica que la gráfica C16 muestre la curva corregida y el mismo marcador calculado.
    def test_plot_uses_corrected_curve_and_crossing(self):
        data=prepare_data()
        ax=plot_antibodies(data,"C16").axes[0]
        curve=next(line for line in ax.lines if line.get_gid()=="antibody_curve")
        cross=next(line for line in ax.lines if line.get_gid()=="crossing")
        assert_array_equal(curve.get_ydata(),data.curves.model["C16"])
        self.assertEqual(cross.get_xdata()[0],data.curves.t_cross_months["C16"])
        self.assertEqual(curve.get_ydata()[0],17861)

    # Las dos fuentes de selección de omega coinciden para Tr6 y Tr8 en HPV18.
    def test_tr6_tr8_group_and_matrix_selection_agree(self):
        from hpv.models.tr6.parameters import OmegaSelection as S6,select_omega as f6
        from hpv.models.tr8.parameters import OmegaSelection as S8,select_omega as f8
        general=recalculate(original_dataset())
        for selection,select in ((S6,f6),(S8,f8)):
            for group in ("B18","D18"):
                for alpha in (.01,.05):
                    for variant in ("low","central","high"):
                        direct,_=select(general,selection(group,alpha,variant,"group"))
                        matrix,meta=select(general,selection(group,alpha,variant,"matlab_matrix"))
                        self.assertEqual(matrix,direct)
                        self.assertEqual(meta.units,"year^-1")

    # Verifica la selección autorizada del 1 % y conserva los snapshots anteriores.
    def test_confirmed_hpv18_lines_and_historical_snapshots_are_unchanged(self):
        old=(FIXTURE/"before/matlab/CaidaDeAnticuerpos.m").read_text(encoding="utf-8-sig")
        new=(ROOT.parent/"Matlab/4 - Perdida de inmunidad/CaidaDeAnticuerpos.m").read_text(encoding="utf-8-sig")
        self.assertNotIn("protect.alpha.",new)
        for group in ("A18","B18","C18","D18"):
            self.assertIn("/ protect.alpha1."+group,new)
        audit=json.loads((FIXTURE/"audit_before.json").read_text(encoding="utf-8"))
        for name,digest in audit["historical_fixtures"].items():
            self.assertEqual(hashlib.sha256((ROOT/name).read_bytes()).hexdigest(),digest,name)

    # Mantiene intactas las ecuaciones epidemiológicas y los constructores específicos de modelos.
    def test_epidemiological_equations_and_initial_conditions_unchanged(self):
        audit=json.loads((FIXTURE/"audit_before.json").read_text(encoding="utf-8"))
        for name,digest in audit["python_before"].items():
            if name.startswith("src/hpv/models/") and name.endswith(("/equations.py","/initial_conditions.py")):
                self.assertEqual(hashlib.sha256((ROOT/name).read_bytes()).hexdigest(),digest,name)
