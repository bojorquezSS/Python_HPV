"""Propagación del ajuste HPV de 61 meses; referencias antiguas preservadas."""
from copy import deepcopy
from dataclasses import asdict
import hashlib
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

import numpy as np
from numpy.testing import assert_array_equal, assert_allclose
from scipy.io import loadmat

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"src"))
from hpv.data import original_dataset,recalculate
from hpv.parameters import waning as w
from hpv.visualization.antibodies import prepare_data,export_run
FIXTURE=ROOT/"tests/fixtures/waning_month61"


class WaningRecalculationTests(unittest.TestCase):
    # Asegura una sola estimación de K y su reutilización en omega y curvas centrales.
    def test_central_reuses_one_fit_for_all_branches(self):
        inputs=original_dataset()
        with patch.object(w,"fit_exponential_decay",wraps=w.fit_exponential_decay) as fit_call:
            with patch.object(w,"legacy_antibody_curves",wraps=w.legacy_antibody_curves) as curves_call:
                result=recalculate(inputs)
        self.assertEqual(fit_call.call_count,1)
        self.assertIs(curves_call.call_args.args[1],result.fit.K_monthly)
        for g in w.GROUPS:
            self.assertEqual(result.legacy_curves.K_monthly[g],result.fit.K_monthly[g])
            peak=result.inputs.original_data["antibodies"]["GTM"][g][1 if g[0] in ("A","B") else 0]
            assert_array_equal(result.linear_curves[g],w.linear_decline_curve(peak,result.fit.K_monthly[g],result.inputs.configurations["curve_times_months"]))

    # Los resultados almacenados antiguos no alimentan ningún cálculo predeterminado.
    def test_archived_k_do_not_affect_current_results(self):
        inputs=original_dataset();base=recalculate(inputs)
        for g in w.GROUPS:inputs.constants["legacy_K_monthly"][g]*=100
        with patch.object(w,"legacy_decay_rates_monthly",side_effect=AssertionError("K antigua operativa")):
            changed=recalculate(inputs)
            plotted=prepare_data()
            direct=w.legacy_antibody_curves()
        self.assertEqual(plotted.k_source,"recalculated")
        for g in w.GROUPS:
            assert_array_equal(changed.legacy_curves.model[g],base.legacy_curves.model[g])
            assert_array_equal(changed.linear_curves[g],base.linear_curves[g])
            assert_array_equal(changed.waning.omega_annual[g],base.waning.omega_annual[g])
            self.assertEqual(direct.K_monthly[g],base.fit.K_monthly[g])

    # Cambiar una entrada de ajuste debe propagarse hasta ambas curvas y omega.
    def test_fit_input_changes_propagate_end_to_end(self):
        inputs=original_dataset();base=recalculate(inputs)
        inputs.original_data["fit_titers"]["A16"][-1]*=.5
        current=recalculate(inputs)
        self.assertNotEqual(current.fit.K_monthly["A16"],base.fit.K_monthly["A16"])
        self.assertNotEqual(current.fit.A0["A16"],base.fit.A0["A16"])
        for attr in ("Ac","t_star_months","omega_annual"):
            self.assertFalse(np.array_equal(getattr(current.waning,attr)["A16"],getattr(base.waning,attr)["A16"]))
        self.assertFalse(np.array_equal(current.legacy_curves.model["A16"],base.legacy_curves.model["A16"]))
        self.assertFalse(np.array_equal(current.linear_curves["A16"],base.linear_curves["A16"]))
        assert_array_equal(current.legacy_curves.model["B16"],base.legacy_curves.model["B16"])

    # Medición gráfica y título de ajuste siguen siendo entradas distintas, incluida C16.
    def test_measurements_and_fit_titers_remain_separate(self):
        inputs=original_dataset();base=recalculate(inputs)
        inputs.original_data["antibodies"]["GTM"]["A16"][1]*=2
        changed=recalculate(inputs)
        self.assertEqual(changed.fit.K_monthly["A16"],base.fit.K_monthly["A16"])
        self.assertEqual(changed.fit.A0["A16"],base.fit.A0["A16"])
        assert_array_equal(changed.legacy_curves.model["A16"],2*base.legacy_curves.model["A16"])
        self.assertEqual(inputs.original_data["antibodies"]["GTM"]["C16"][0],17861)
        self.assertEqual(inputs.original_data["fit_titers"]["C16"][0],17861)

    # Contrasta curvas y K centrales con los MAT nuevos usados solo como referencia.
    def test_current_curves_against_versioned_matlab_outputs(self):
        result=recalculate(original_dataset())
        bd=loadmat(FIXTURE.parent/"waning_scientific_20261028/BD_params.mat",simplify_cells=True)
        for g in w.GROUPS:
            adult=g[0] in ("A","B")
            peak=bd["GTM"][g][1 if adult else 0]
            t=result.legacy_curves.t_months-bd["t_peak"]
            assert_allclose(result.legacy_curves.model[g],peak*np.exp(-bd["K"][g]*t),rtol=1e-12,atol=1e-10)
        assert_allclose(result.waning.omegas_monthly,loadmat(FIXTURE/"BD_omegas.mat",simplify_cells=True)["omegas"],rtol=1e-12,atol=1e-14)

    # Las nuevas referencias y todos los snapshots anteriores mantienen su integridad.
    def test_old_and_new_snapshots_are_not_overwritten(self):
        old=json.loads((FIXTURE/"audit_before.json").read_text(encoding="utf-8"))
        for name,digest in old["historical_fixture_sha256"].items():
            self.assertEqual(hashlib.sha256((ROOT/name).read_bytes()).hexdigest(),digest,name)
        current=json.loads((FIXTURE/"manifest.json").read_text(encoding="utf-8"))
        for name,record in current["files"].items():
            self.assertEqual(hashlib.sha256((FIXTURE/name).read_bytes()).hexdigest(),record["sha256"],name)

    # El origen y las unidades distinguen el ajuste operativo de la referencia archivada.
    def test_metadata_records_current_k_origin(self):
        inputs=original_dataset();result=recalculate(inputs)
        self.assertIn("snapshot",inputs.metadata["constants.legacy_K_monthly.A16"].source)
        meta=result.metadata["legacy_curves.K_monthly.A16"]
        self.assertIn("Decaimiento_D_Anticuerpos.m",meta.source)
        self.assertEqual(meta.units,"month^-1")
        self.assertEqual(result.metadata["waning.omega_annual.A16"].units,"year^-1")

    # Comprueba exportación recalculada por defecto y comparación histórica explícita.
    def test_new_default_and_historical_export_options(self):
        with tempfile.TemporaryDirectory() as directory:
            current=export_run(output=directory,dpi=40)
            old=export_run(output=directory,k_source="historical",dpi=40)
            both=export_run(output=directory,k_source="both",compare=True,overlay=True,dpi=40)
            self.assertTrue((current/"caida_A16_K-recalculated.png").is_file())
            self.assertTrue((old/"caida_A16_K-historical.png").is_file())
            self.assertTrue((both/"comparison.csv").is_file())
            self.assertEqual(len(list(both.glob("*.png"))),3)

    # Verifica que solo se modifican los módulos autorizados y no los modelos HPV.
    def test_other_production_modules_are_unchanged(self):
        old=json.loads((FIXTURE/"audit_before.json").read_text(encoding="utf-8"))
        allowed={"src/hpv/parameters/waning.py","src/hpv/data/inputs.py","src/hpv/data/recalculate.py","src/hpv/data/provenance.py","src/hpv/visualization/antibodies.py","src/hpv/models/tr6/parameters.py","src/hpv/models/tr8/parameters.py"}
        for name,digest in old["before_python_sha256"].items():
            if name not in allowed:
                with self.subTest(point="M17.a",path=name):
                    self.assertEqual(hashlib.sha256((ROOT/name).read_bytes()).hexdigest(),digest,name)
