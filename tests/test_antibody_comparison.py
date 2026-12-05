"""Comparación numérica de variantes HPV; no supone una K verdadera."""
from copy import deepcopy
import csv
import json
import math
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

import numpy as np
from numpy.testing import assert_allclose, assert_array_equal

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/"src"))
from hpv.parameters import waning as w
from hpv.visualization.antibodies import (
    prepare_data, compare_antibody_curves, format_comparison, plot_comparison, export_run,
)


# Construye dos curvas pequeñas con diferencias conocidas para verificar las fórmulas.
def explicit_pair():
    historical=prepare_data(k_source="historical")
    recalculated=prepare_data(k_source="recalculated")
    for data in (historical,recalculated):
        data.curves.t_months=np.array([7.,8.,9.])
    for g in w.GROUPS:
        historical.curves.K_monthly[g]=.1
        recalculated.curves.K_monthly[g]=.15
        historical.curves.model[g]=np.array([1.,2.,3.])
        recalculated.curves.model[g]=np.array([2.,0.,7.])
    return historical,recalculated


class AntibodyComparisonTests(unittest.TestCase):
    # Comprueba métricas con aritmética escalar y curvas explícitas.
    def test_metrics_from_known_arrays(self):
        rows=compare_antibody_curves(*explicit_pair())
        self.assertEqual([r["group"] for r in rows],list(w.GROUPS))
        for row in rows:
            self.assertAlmostEqual(row["K_absolute_error_month_inverse"],.05)
            self.assertAlmostEqual(row["K_relative_error_percent"],50)
            self.assertAlmostEqual(row["curve_mae_EU_per_mL"],7/3)
            self.assertAlmostEqual(row["curve_rmse_EU_per_mL"],math.sqrt(7))
            self.assertEqual(row["curve_max_absolute_difference_EU_per_mL"],4)
            self.assertEqual(row["max_difference_month"],9)
            self.assertEqual(row["evaluation_points"],3)

    # Verifica los ocho grupos reales mediante una suma escalar independiente.
    def test_actual_groups_with_scalar_reference(self):
        a,b=prepare_data(k_source="historical"),prepare_data(k_source="recalculated")
        for row in compare_antibody_curves(a,b):
            g=row["group"]
            differences=[abs(float(x)-float(y)) for x,y in zip(a.curves.model[g],b.curves.model[g])]
            self.assertAlmostEqual(row["curve_mae_EU_per_mL"],math.fsum(differences)/len(differences))
            self.assertAlmostEqual(row["curve_rmse_EU_per_mL"],math.sqrt(math.fsum(x*x for x in differences)/len(differences)))
            self.assertEqual(row["max_difference_month"],a.curves.t_months[differences.index(max(differences))])
            self.assertEqual(row["evaluation_points"],144)

    # Conserva el primer mes muestreado cuando hay empates en el máximo.
    def test_tie_and_identical_curves(self):
        a,b=explicit_pair()
        for g in w.GROUPS:
            b.curves.K_monthly[g]=a.curves.K_monthly[g]
            b.curves.model[g]=a.curves.model[g].copy()
        for row in compare_antibody_curves(a,b):
            self.assertEqual(row["max_difference_month"],7)
            self.assertEqual(row["curve_mae_EU_per_mL"],0)
            self.assertEqual(row["curve_rmse_EU_per_mL"],0)
            self.assertEqual(row["K_relative_error_percent"],0)
        b.curves.model["A16"]+=np.array([2.,0.,2.])
        self.assertEqual(compare_antibody_curves(a,b)[0]["max_difference_month"],7)

    # Declara indefinido el porcentaje si la K histórica es cero, sin usar epsilon.
    def test_zero_reference_k_is_undefined(self):
        a,b=explicit_pair()
        a.curves.K_monthly["A16"]=0
        rows=compare_antibody_curves(a,b)
        self.assertIsNone(rows[0]["K_relative_error_percent"])
        self.assertIn("n/d",format_comparison(rows))

    # Rechaza mallas distintas, desordenadas o vacías sin interpolar.
    def test_time_grid_must_match_exactly(self):
        for times in (np.array([7.,8.,10.]),np.array([9.,8.,7.]),np.array([]),np.array([7.,8.,np.nan])):
            a,b=explicit_pair();b.curves.t_months=times
            with self.subTest(times=times),self.assertRaises(ValueError):
                compare_antibody_curves(a,b)

    # Impide atribuir a K diferencias originadas por datos o configuraciones distintos.
    def test_different_measurements_workflow_or_sources_are_rejected(self):
        a,b=explicit_pair()
        b.measurements.GTM["A16"][1]+=1
        with self.assertRaisesRegex(ValueError,"experimentales"):compare_antibody_curves(a,b)
        with self.assertRaises(ValueError):compare_antibody_curves(prepare_data(k_source="historical"),prepare_data(k_source="recalculated",workflow="auto-compat"))
        with self.assertRaises(ValueError):compare_antibody_curves(prepare_data(k_source="historical"),prepare_data(k_source="historical"))
        measured=w.original_measurements();measured.t_peak_months=8
        with self.assertRaisesRegex(ValueError,"origen temporal"):
            compare_antibody_curves(prepare_data(k_source="historical"),prepare_data(k_source="recalculated",measurements=measured))

    # Rechaza curvas o K no finitas y dimensiones incompatibles.
    def test_invalid_curve_or_parameter_is_rejected(self):
        for bad in (np.array([1.,np.inf,3.]),np.array([1.,2.])):
            a,b=explicit_pair();b.curves.model["A16"]=bad
            with self.assertRaises(ValueError):compare_antibody_curves(a,b)
        a,b=explicit_pair();b.curves.K_monthly["A16"]=np.nan
        with self.assertRaises(ValueError):compare_antibody_curves(a,b)

    # Verifica que la superposición recibe curvas existentes y no recalcula parámetros.
    def test_overlay_uses_input_arrays_and_explicit_labels(self):
        a,b=prepare_data(k_source="historical"),prepare_data(k_source="recalculated")
        before=deepcopy((a,b))
        with patch("hpv.parameters.waning.fit_exponential_decay",side_effect=AssertionError("recalculation")):
            fig=plot_comparison(a,b,"A16")
            compare_antibody_curves(a,b)
        ax=fig.axes[0]
        self.assertEqual(ax.get_xlabel(),"Tiempo (meses)")
        self.assertEqual(ax.get_yscale(),"log")
        for data,line in zip((a,b),ax.lines):
            assert_array_equal(line.get_xdata(),data.curves.t_months)
            assert_array_equal(line.get_ydata(),data.curves.model["A16"])
            self.assertIn(f'{data.curves.K_monthly["A16"]:.8f}',line.get_label())
        self.assertIn("histórica",ax.lines[0].get_label())
        self.assertIn("recalculada",ax.lines[1].get_label())
        for current,old in zip((a,b),before):
            for g in w.GROUPS:assert_array_equal(current.curves.model[g],old.curves.model[g])

    # Exporta siempre ocho filas, aunque solo se solicite una figura.
    def test_csv_all_groups_and_overlay_preserve_existing_exports(self):
        with tempfile.TemporaryDirectory() as directory:
            run=export_run(groups=("A16",),compare=True,overlay=True,output=directory,dpi=60)
            with (run/"comparison.csv").open(newline="",encoding="utf-8") as handle:
                rows=list(csv.DictReader(handle))
            self.assertEqual([r["group"] for r in rows],list(w.GROUPS))
            self.assertEqual(len(list(run.glob("*.png"))),2)
            self.assertTrue((run/"caida_A16_K-comparison.png").is_file())
            self.assertTrue((run/"caida_A16_K-recalculated.png").is_file())
            self.assertTrue((run/"curves.csv").is_file())
            config=json.loads((run/"configuration.json").read_text(encoding="utf-8"))
            self.assertEqual(config["comparison"]["curve_units"],"EU/mL")
            self.assertEqual(config["comparison"]["groups"],list(w.GROUPS))
            self.assertEqual(config["k_source"] if "k_source" in config else config["datasets"][0]["k_source"],"recalculated")
            self.assertEqual(float(rows[0]["K_relative_error_percent"]),compare_antibody_curves(prepare_data(k_source="historical"),prepare_data(k_source="recalculated"))[0]["K_relative_error_percent"])

    # Mantiene el horizonte independiente del modo Auto de compatibilidad.
    def test_auto_comparison_uses_54_points(self):
        a=prepare_data(k_source="historical",workflow="auto-compat")
        b=prepare_data(k_source="recalculated",workflow="auto-compat")
        for row in compare_antibody_curves(a,b):
            self.assertEqual(row["evaluation_points"],54)
            self.assertEqual(row["start_month"],7)
            self.assertEqual(row["end_month"],60)

    # Comprueba la nueva opción de terminal sin alterar la selección histórica por defecto.
    def test_cli_overlay_implies_compare_and_prints_table(self):
        with tempfile.TemporaryDirectory() as directory:
            result=subprocess.run([sys.executable,"-B","-m","hpv.visualization.antibodies","--overlay","--dpi","50","--output",directory],
                                  cwd=ROOT,capture_output=True,text=True,timeout=60)
            self.assertEqual(result.returncode,0,result.stderr)
            self.assertIn("Err.K[%]",result.stdout)
            self.assertIn("D18",result.stdout)
            self.assertEqual(len(list(Path(directory).glob("run_*/comparison.csv"))),1)
