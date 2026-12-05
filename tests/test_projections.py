from source_lineage import assert_source_hash, assert_current_matlab_reference
"""Proyecciones: MATLAB existente y referencia logística Decimal independiente."""
from copy import deepcopy
from dataclasses import replace
from decimal import Decimal, localcontext
import hashlib
import json
from pathlib import Path
import re
import sys
import unittest
from unittest.mock import patch

import numpy as np
from numpy.testing import assert_allclose, assert_array_equal
from scipy.io import loadmat

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
from hpv.parameters.transmission import calculate_transmission
from hpv.parameters.progression import calculate_progression
from hpv.parameters.projections import (
    SERIES_NAMES,historical_parameters,original_logistic_parameters,
    calculate_projections,logistic_projection,
)

FIXTURE = Path(__file__).parent/"fixtures/demography"
PROJECTIONS_FIXTURE = Path(__file__).parent/"fixtures/projections"
MATLAB_NAMES = {"incidence_f": "beta_f", "incidence_m": "beta_m", "PL": "PL", "PH": "PH", "PrC": "PrC"}
RTOL = 1e-13
ATOL = 1e-15

def source_settings(source):
    """Lee únicamente constantes de las expresiones MATLAB, sin usar el módulo."""
    settings = {}
    for name,rate in (("incidence_f","r_beta"),("incidence_m","r_beta"),
                      ("PL","r_PL"),("PH","r_PH"),("PrC","r_PrC")):
        factor = re.search(r"K_"+MATLAB_NAMES[name]+r"\s*=\s*([\d.]+)\s*\*\s*max\(",source).group(1)
        speed = re.search(r"\b"+rate+r"\s*=\s*([\d.]+)\s*;",source).group(1)
        midpoint = re.search(r"\bt0\s*=\s*(\d+)\s*;",source).group(1)
        settings[name] = (factor,speed,midpoint)
    return settings

def decimal_projection_reference(history,settings):
    """Decimal de 80 dígitos: no llama a funciones de proyección de producción."""
    result = {}
    with localcontext() as ctx:
        ctx.prec = 80
        for name,values in history.items():
            factor,r,t0 = (Decimal(s) for s in settings[name])
            baseline = Decimal.from_float(float(values[-1]))
            K = factor*Decimal.from_float(float(max(values)))
            forecast = []
            for year in range(2024,2041):
                exponent = (-r*(Decimal(year)-t0)).exp()
                forecast.append(float(baseline+(K-baseline)/(Decimal(1)+exponent)))
            result[name] = np.array(forecast)
    return result

class ProjectionEquivalenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.reference = loadmat(FIXTURE/"BD_Rev_2016a2040.mat",simplify_cells=True)
        cls.source = (FIXTURE/"main_BD_ParamRev2016_2040.m.txt").read_text(encoding="utf-8-sig")
        cls.full = {
            name:cls.reference["pm" if name=="incidence_m" else "pf"][MATLAB_NAMES[name]]
            for name in SERIES_NAMES
        }
        cls.history = {name:values[:8] for name,values in cls.full.items()}
        cls.settings = source_settings(cls.source)
        cls.decimal_future = decimal_projection_reference(cls.history,cls.settings)

    def test_earlier_module_hashes_and_matlab_references_remain_unchanged(self):
        manifest = json.loads((PROJECTIONS_FIXTURE/"manifest.json").read_text(encoding="utf-8"))
        for name,digest in manifest["unchanged_modules"].items():
            path = Path(__file__).resolve().parents[1]/"src/hpv/parameters"/name
            with self.subTest(module=name):
                change = manifest.get("authorized_module_changes", {}).get(name)
                if change:
                    self.assertEqual(change["previous_sha256"], digest)
                    audit = json.loads((Path(__file__).parent / "fixtures/incidence_rename/manifest.json").read_text(encoding="utf-8"))
                    self.assertEqual(change["current_sha256"], audit["modules"][name]["after_sha256"])
                    digest = change["current_sha256"]
                ledger = json.loads((Path(__file__).parent / "fixtures/centralized/module_changes.json").read_text(encoding="utf-8"))
                if name in ledger:
                    self.assertEqual(digest, ledger[name]["before"])
                    digest = ledger[name]["after"]
                utilities = json.loads((Path(__file__).parent / "fixtures/utils/manifest.json").read_text(encoding="utf-8"))
                relative = "src/hpv/parameters/" + name
                if relative in utilities["python"]:
                    change = utilities["python"][relative]
                    self.assertEqual(digest, change["before_sha256"])
                    digest = change["after_sha256"]
                assert_source_hash(self,path,digest)
        source_manifest = json.loads((FIXTURE/"manifest.json").read_text(encoding="utf-8"))
        for name,record in source_manifest["files"].items():
            self.assertEqual(hashlib.sha256((FIXTURE/name).read_bytes()).hexdigest(),record["sha256"])
        if all(Path(r.get("workspace_source", r["source"])).is_file() for r in source_manifest["files"].values()):
            for record in source_manifest["files"].values():
                assert_current_matlab_reference(self,Path(record.get("workspace_source", record["source"])),record["sha256"])

    def test_all_historical_values_match_existing_modules_and_matlab_exactly(self):
        trans,prog = calculate_transmission(),calculate_progression()
        history = historical_parameters(trans,prog)
        assert_array_equal(history.years,np.arange(2016,2024))
        expected = {"incidence_f":trans.pf["incidence_f"],"incidence_m":trans.pm["incidence_m"],
                    **{name:prog.pf[name] for name in ("PL","PH","PrC")}}
        self.assertEqual(set(history.values),set(SERIES_NAMES))
        for name in SERIES_NAMES:
            with self.subTest(series=name):
                assert_array_equal(history.values[name],expected[name])
                assert_array_equal(history.values[name],self.history[name])

    def test_all_logistic_parameters_follow_original_source(self):
        parameters = original_logistic_parameters()
        self.assertEqual(set(parameters),set(SERIES_NAMES))
        for name,p in parameters.items():
            factor,r,t0 = self.settings[name]
            with self.subTest(series=name):
                self.assertEqual(p.baseline,self.history[name][-1])
                self.assertEqual(p.saturation_factor,float(factor))
                self.assertEqual(p.K,float(factor)*max(self.history[name]))
                self.assertEqual(p.r,float(r))
                self.assertEqual(p.t0,float(t0))

    def test_all_125_combined_values_against_matlab(self):
        result = calculate_projections()
        assert_array_equal(result.years,np.arange(2016,2041))
        self.assertEqual(set(result.pf),{"incidence_f","PL","PH","PrC"})
        self.assertEqual(set(result.pm),{"incidence_m"})
        for name,expected in self.full.items():
            actual = result.pm[name] if name=="incidence_m" else result.pf[name]
            with self.subTest(series=name):
                self.assertEqual(actual.shape,(25,))
                assert_allclose(actual,expected,rtol=RTOL,atol=ATOL)

    def test_all_85_projected_values_against_matlab_and_independent_decimal(self):
        result = calculate_projections()
        assert_array_equal(result.projected.years,np.arange(2024,2041))
        for name in SERIES_NAMES:
            with self.subTest(series=name):
                self.assertEqual(result.projected.values[name].shape,(17,))
                assert_allclose(result.projected.values[name],self.full[name][8:],
                                rtol=RTOL,atol=ATOL)
                assert_allclose(result.projected.values[name],self.decimal_future[name],
                                rtol=RTOL,atol=ATOL)

    def test_boundary_preserves_original_2023_2024_jumps_without_reanchoring(self):
        result = calculate_projections()
        for name in SERIES_NAMES:
            complete = result.pm[name] if name=="incidence_m" else result.pf[name]
            with self.subTest(series=name):
                self.assertEqual(complete[7],result.historical.values[name][-1])
                self.assertEqual(complete[8],result.projected.values[name][0])
                # All five original series jump; do not force equality at the join.
                self.assertNotEqual(complete[7],complete[8])
                assert_allclose(complete[8]-complete[7],self.full[name][8]-self.full[name][7],
                                rtol=RTOL,atol=ATOL)
                assert_array_equal(complete[:8],self.history[name])
                assert_array_equal(complete[8:],result.projected.values[name])

    def test_midpoint_is_2028_halfway_between_baseline_and_limit(self):
        result = calculate_projections()
        for name,p in result.parameters.items():
            with self.subTest(series=name):
                at_midpoint = logistic_projection(np.array([2028]),p)[0]
                assert_allclose(at_midpoint,(p.baseline+p.K)/2,rtol=RTOL,atol=ATOL)
                self.assertEqual(at_midpoint,result.projected.values[name][4])

    def test_supplied_history_and_parameters_recalculate_without_file_access(self):
        baseline = calculate_projections()
        history = historical_parameters()
        history.values["incidence_f"] *= 2
        with (
            patch("builtins.open",side_effect=AssertionError("Unexpected file read")),
            patch.object(Path,"open",side_effect=AssertionError("Unexpected file read")),
            patch("scipy.io.loadmat",side_effect=AssertionError("Unexpected MAT read")),
        ):
            changed = calculate_projections(history)
        assert_allclose(changed.pf["incidence_f"],2*baseline.pf["incidence_f"],rtol=RTOL,atol=ATOL)
        self.assertEqual(changed.parameters["incidence_f"].K,2*baseline.parameters["incidence_f"].K)
        for name in ("incidence_m","PL","PH","PrC"):
            assert_array_equal(changed.projected.values[name],baseline.projected.values[name])
        parameters = original_logistic_parameters()
        parameters["PL"] = replace(parameters["PL"],t0=2030)
        configured = calculate_projections(parameters=parameters)
        p = parameters["PL"]
        assert_allclose(configured.projected.values["PL"][6],(p.baseline+p.K)/2,
                        rtol=RTOL,atol=ATOL)
        assert_array_equal(configured.historical.values["PL"],self.history["PL"])

    def test_inputs_and_historical_projected_combined_arrays_are_independent(self):
        trans,prog = calculate_transmission(),calculate_progression()
        before_t,before_p = deepcopy(trans),deepcopy(prog)
        history = historical_parameters(trans,prog)
        before_h = deepcopy(history)
        params = original_logistic_parameters(history)
        result = calculate_projections(history,params)
        for name in SERIES_NAMES:
            assert_array_equal(history.values[name],before_h.values[name])
        for original,before in ((trans,before_t),(prog,before_p)):
            for key,value in before.pf.items():
                assert_array_equal(original.pf[key],value)
        for key,value in before_t.pm.items():
            assert_array_equal(trans.pm[key],value)
        history.values["incidence_f"][0] = -1
        self.assertGreater(result.historical.values["incidence_f"][0],0)
        params.pop("incidence_f")
        self.assertIn("incidence_f",result.parameters)
        result.historical.values["PL"][0] = -1
        self.assertGreater(result.pf["PL"][0],0)
        result.projected.values["PL"][0] = -1
        self.assertGreater(result.pf["PL"][8],0)
        self.assertGreater(calculate_projections().projected.values["PL"][0],0)

    def test_invalid_axes_shapes_and_missing_fields_cannot_silently_align(self):
        history = historical_parameters()
        history.years[0] = 2015
        with self.assertRaises(ValueError):
            calculate_projections(history)
        for name in SERIES_NAMES:
            history = historical_parameters()
            history.values[name] = history.values[name][:,None]
            with self.subTest(series=name),self.assertRaises(ValueError):
                calculate_projections(history)
        history = historical_parameters()
        history.values.pop("PH")
        with self.assertRaises(ValueError):
            calculate_projections(history)
        parameters = original_logistic_parameters()
        parameters.pop("PH")
        with self.assertRaises(ValueError):
            calculate_projections(parameters=parameters)

if __name__ == "__main__":
    unittest.main()
