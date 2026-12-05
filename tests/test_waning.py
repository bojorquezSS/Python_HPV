from source_lineage import assert_source_hash, assert_current_matlab_reference
"""Referencias independientes: MATLAB almacenado y regresión Decimal de 80 dígitos."""
from copy import deepcopy
from decimal import Decimal, localcontext
import hashlib
import json
import math
from pathlib import Path
import re
import sys
import unittest
from unittest.mock import patch

import numpy as np
from numpy.testing import assert_allclose, assert_array_equal
from scipy.io import loadmat

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from hpv.parameters.waning import (
    GROUPS, original_measurements, original_fit_inputs, legacy_decay_rates_monthly,
    fit_exponential_decay, calculate_waning, exponential_curve,
    months_to_years, monthly_to_annual_rate, measured_protection_thresholds,
    legacy_antibody_curves, linear_decline_curve,
)

FIXTURE = Path(__file__).parent / "fixtures" / "waning"
DEMOGRAPHY_FIXTURE = Path(__file__).parent / "fixtures" / "demography"
RTOL = 1e-12
ATOL = 1e-14

def independent_reference(source):
    """OLS en Decimal, sin NumPy polyfit ni funciones del módulo migrado."""
    results = {}
    with localcontext() as ctx:
        ctx.prec = 80
        for g, raw in re.findall(r"lnA\.(\w+)\s*=\s*log\(\[(.*?)\]\)", source):
            values = [Decimal(token) for token in raw.split()]
            times = [Decimal(n) for n in ([7,21,48,60] if len(values) == 4 else [7,21,48])]
            y = [v.ln() for v in values]
            mx, my = sum(times)/len(times), sum(y)/len(y)
            slope = sum((x-mx)*(z-my) for x,z in zip(times,y)) / sum((x-mx)**2 for x in times)
            intercept = my - slope * mx
            K = -slope
            a0 = intercept.exp()
            alpha = (Decimal("0.01"), Decimal("0.05"))
            times_star = [-a.ln()/K for a in alpha]
            omega = [1/t for t in times_star]
            results[g] = {
                "p": [float(slope),float(intercept)], "K":float(K), "A0":float(a0),
                "Ac":[float(a*a0) for a in alpha],
                "time":[float(t) for t in times_star],
                "time_year":[float(t/12) for t in times_star],
                "omega":[float(w) for w in omega],
                "low":[float(Decimal("0.9")*w) for w in omega],
                "high":[float(Decimal("1.1")*w) for w in omega],
                "annual":[float(12*w) for w in omega],
                "low_annual":[float(12*Decimal("0.9")*w) for w in omega],
                "high_annual":[float(12*Decimal("1.1")*w) for w in omega],
            }
    return results

class WaningEquivalenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.fit_source = (FIXTURE.parent/"waning_scientific_20261028/Decaimiento_D_Anticuerpos.m").read_text(encoding="utf-8-sig")
        cls.measurement_source = (FIXTURE/"matlab4/BD_param.m.txt").read_text(encoding="utf-8-sig")
        cls.reference = json.loads((FIXTURE.parent/"waning_scientific_20261028/decimal_reference.json").read_text(encoding="utf-8"))["groups"]
        cls.bd = loadmat(FIXTURE/"matlab4/BD_params.mat",simplify_cells=True)
        cls.legacy = loadmat(FIXTURE/"matlab4/k_8Grupos.mat",simplify_cells=True)["K"]
        cls.omegas4 = loadmat(FIXTURE/"matlab4/BD_omegas.mat",simplify_cells=True)["omegas"]
        cls.omegas9 = loadmat(FIXTURE/"matlab9/BD_omegas.mat",simplify_cells=True)["omegas"]
        cls.revised = loadmat(DEMOGRAPHY_FIXTURE/"BD_Rev_2016a2040.mat",simplify_cells=True)

    def test_snapshot_integrity_and_earlier_modules_unchanged(self):
        manifest = json.loads((FIXTURE/"manifest.json").read_text(encoding="utf-8"))
        for name,record in manifest["files"].items():
            with self.subTest(file=name):
                raw = (FIXTURE/name).read_bytes()
                self.assertEqual(len(raw),record["bytes"])
                self.assertEqual(hashlib.sha256(raw).hexdigest(),record["sha256"])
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

    def test_current_matlab_sources_match_snapshots_when_available(self):
        manifest = json.loads((FIXTURE.parent/"waning_scientific_20261028/manifest.json").read_text(encoding="utf-8"))
        if not all(Path(r.get("workspace_source", r["source"])).is_file() for r in manifest["files"].values()):
            self.skipTest("Original workspace absent; snapshots tested separately.")
        for name,record in manifest["files"].items():
            with self.subTest(file=name):
                self.assertEqual(hashlib.sha256(Path(record.get("workspace_source", record["source"])).read_bytes()).hexdigest(),
                                 record["sha256"])

    def test_all_measurements_limits_and_times_against_matlab(self):
        measured = original_measurements()
        for key in ("GTM","ICL","ICH"):
            for g in GROUPS:
                with self.subTest(structure=key,group=g):
                    assert_array_equal(getattr(measured,key)[g],self.bd[key][g])
                    raw = re.search(re.escape(key+"."+g)+r"\s*=\s*\[(.*?)\];",
                                    self.measurement_source,re.S).group(1)
                    assert_array_equal(getattr(measured,key)[g],[int(x) for x in raw.split()])
        for key in ("td","tf"):
            for sex in ("m","n"):
                assert_array_equal(getattr(measured,key)[sex],self.bd[key][sex])
        self.assertEqual(measured.t_peak_months,self.bd["t_peak"])
        self.assertEqual(measured.r,self.bd["r"])

    def test_fit_inputs_match_source_without_merging_measurement_differences(self):
        data = original_fit_inputs()
        for g in GROUPS:
            raw = re.search(re.escape("lnA."+g)+r"\s*=\s*log\(\[(.*?)\]\)",self.fit_source,re.S).group(1)
            assert_array_equal(data.titers[g],[int(x) for x in raw.split()])
        assert_array_equal(data.t1_months,[7,21,48,61])
        assert_array_equal(data.t2_months,[7,21,48])
        measured = original_measurements()
        self.assertEqual(measured.GTM["C16"][0],17861)
        self.assertEqual(data.titers["C16"][0],17861)
        self.assertEqual(measured.td["n"][-1],61)
        self.assertEqual(data.t1_months[-1],61)

    def test_all_fitted_coefficients_against_independent_decimal_ols(self):
        fit = fit_exponential_decay()
        for g in GROUPS:
            with self.subTest(group=g):
                ref = self.reference[g]
                assert_allclose(fit.p[g],ref["p"],rtol=RTOL,atol=ATOL)
                assert_allclose(fit.K_monthly[g],ref["K"],rtol=RTOL,atol=ATOL)
                assert_allclose(fit.A0[g],ref["A0"],rtol=RTOL,atol=ATOL)
                raw = re.search(re.escape("lnA."+g)+r"\s*=\s*log\(\[(.*?)\]\)",
                                self.fit_source,re.S).group(1)
                assert_allclose(fit.lnA[g],[math.log(int(v)) for v in raw.split()],
                                rtol=RTOL,atol=ATOL)

    def test_all_threshold_times_omegas_variants_and_units_against_decimal(self):
        result = calculate_waning()
        assert_array_equal(result.alpha,[0.01,0.05])
        names = {
            "Ac":"Ac","t_star_months":"time","t_star_years":"time_year",
            "omega_monthly":"omega","omega_low_monthly":"low","omega_high_monthly":"high",
            "omega_annual":"annual","omega_low_annual":"low_annual","omega_high_annual":"high_annual",
        }
        for attr,key in names.items():
            for g in GROUPS:
                with self.subTest(quantity=attr,group=g):
                    assert_allclose(getattr(result,attr)[g],self.reference[g][key],
                                    rtol=RTOL,atol=ATOL)
        assert_allclose(months_to_years([12,24,150]),[1,2,12.5],rtol=0,atol=0)
        assert_allclose(monthly_to_annual_rate([1,2,0.5]),[12,24,6],rtol=0,atol=0)

    def test_all_scenario_matrix_cells_follow_corrected_matlab_source(self):
        result = calculate_waning()
        for name,actual in result.matrices_monthly.items():
            raw = re.search(re.escape(name)+r"\s*=\s*\[(.*?)\];",self.fit_source,re.S).group(1)
            clean = re.sub(r"%[^\n]*","",raw)
            tokens = re.findall(r"(omega_low|omega_high|omega)\.(\w+)\(([12])\)",clean)
            self.assertEqual(len(tokens),12)
            keys = {"omega_low":"low","omega_high":"high","omega":"omega"}
            expected = np.array([self.reference[g][keys[k]][int(i)-1]
                                 for k,g,i in tokens]).reshape(4,3)
            with self.subTest(matrix=name):
                assert_allclose(actual,expected,rtol=RTOL,atol=ATOL)
                assert_allclose(result.matrices_annual[name],expected*12,rtol=RTOL,atol=ATOL)
        self.assertEqual(result.matrices_monthly["Omega_Mujeres_HPV18"][2,1],
                         result.omega_monthly["B18"][0])
        self.assertEqual(result.matrices_monthly["Omega_Ninnas_HPV18"][2,1],
                         result.omega_monthly["D18"][0])

    def test_selected_omega_matches_matlab4_matlab9_and_revised_annual_values(self):
        # Reproduce explícitamente la versión de 60 meses de las referencias antiguas.
        historical_inputs = original_fit_inputs()
        historical_inputs.t1_months[-1] = 60
        result = calculate_waning(fit_exponential_decay(historical_inputs))
        self.assertEqual(self.omegas4.shape,(4,3))
        assert_array_equal(self.omegas4,self.omegas9)
        self.assertEqual((FIXTURE/"matlab4/BD_omegas.mat").read_bytes(),
                         (FIXTURE/"matlab9/BD_omegas.mat").read_bytes())
        assert_allclose(result.omegas_monthly,self.omegas4,rtol=RTOL,atol=ATOL)
        assert_allclose(result.omegas_annual,self.revised["pf"]["omegas_anuales"],
                        rtol=RTOL,atol=ATOL)
        assert_allclose(result.omegas_monthly,result.matrices_monthly["Omega_Mujeres_HPV16"],
                        rtol=0,atol=0)

    def test_legacy_stored_k_are_preserved_and_not_misrepresented_as_current_fit(self):
        rates = legacy_decay_rates_monthly()
        current = fit_exponential_decay()
        for g in GROUPS:
            with self.subTest(group=g):
                self.assertEqual(rates[g],self.legacy[g])
                self.assertEqual(rates[g],self.bd["K"][g])
                self.assertFalse(np.isclose(rates[g],current.K_monthly[g],rtol=RTOL,atol=ATOL))

    def test_fitted_exponential_uses_a0_not_the_measured_peak(self):
        fit = fit_exponential_decay()
        times = np.array([0,7,21,48,60,150],dtype=float)
        for g in GROUPS:
            ref = self.reference[g]
            expected = [ref["A0"]*math.exp(-ref["K"]*float(t)) for t in times]
            with self.subTest(group=g):
                assert_allclose(exponential_curve(fit.A0[g],fit.K_monthly[g],times),
                                expected,rtol=RTOL,atol=ATOL)

    def test_measured_thresholds_use_first_two_gtm_and_not_fitted_a0(self):
        thresholds = measured_protection_thresholds()
        self.assertEqual((thresholds.Down,thresholds.Nat,thresholds.Up),(7,14.6,64))
        for g in GROUPS:
            peak = max(self.bd["GTM"][g][:2])
            self.assertEqual(thresholds.alpha1[g],0.01*peak)
            self.assertEqual(thresholds.alpha5[g],0.05*peak)
        fitted = calculate_waning()
        self.assertNotEqual(thresholds.alpha1["A16"],fitted.Ac["A16"][0])

    def test_all_legacy_curve_points_and_crossing_times_against_matlab_inputs(self):
        result = legacy_antibody_curves(K_monthly=legacy_decay_rates_monthly())
        assert_array_equal(result.t_months,np.arange(7,151))
        assert_allclose(result.t_years,np.arange(7,151)/12,rtol=0,atol=0)
        for g in GROUPS:
            k = self.legacy[g]
            baseline = g[0] in ("A","B")
            peak = float(self.bd["GTM"][g][1 if baseline else 0])
            expected = [peak*math.exp(-k*(float(t)-7))
                        for t in result.t_months]
            with self.subTest(group=g):
                assert_allclose(result.model[g],expected,rtol=RTOL,atol=ATOL)
        self.assertEqual(set(result.t_cross_months),set(GROUPS))
        for g,value in result.t_cross_months.items():
            peak = float(self.bd["GTM"][g][1 if g[0] in ("A","B") else 0])
            threshold = 0.01*max(self.bd["GTM"][g][:2])
            expected = 7 + (1/self.legacy[g])*math.log(peak/threshold)
            assert_allclose(value,expected,rtol=RTOL,atol=ATOL)
        # C/D no tienen medición basal; P corresponde al mes 7 del estudio.
        self.assertEqual(result.model["C16"][0],self.bd["GTM"]["C16"][0])

    def test_linear_variant_stays_separate_from_the_exponential(self):
        times = np.array([7,21,48,61,150],dtype=float)
        for g in GROUPS:
            peak = float(self.bd["GTM"][g][1 if g[0] in ("A","B") else 0])
            k = self.legacy[g]
            final = peak*math.exp(-k*(150-7))
            expected = [peak+(final-peak)*(float(t)-7)/(150-7) for t in times]
            actual = linear_decline_curve(peak,k,times)
            with self.subTest(group=g):
                assert_allclose(actual,expected,rtol=RTOL,atol=ATOL)
                self.assertFalse(np.allclose(actual,exponential_curve(peak,k,times-7)))

    def test_runtime_recalculates_without_reading_reference_files(self):
        baseline = fit_exponential_decay()
        data = original_fit_inputs()
        data.titers["A16"] *= 2
        with (
            patch("builtins.open",side_effect=AssertionError("Unexpected file read")),
            patch.object(Path,"open",side_effect=AssertionError("Unexpected file read")),
            patch("scipy.io.loadmat",side_effect=AssertionError("Unexpected MAT read")),
        ):
            fit = fit_exponential_decay(data)
            result = calculate_waning(fit)
            legacy_antibody_curves()
            original_measurements()
        assert_allclose(fit.K_monthly["A16"],baseline.K_monthly["A16"],rtol=RTOL,atol=ATOL)
        assert_allclose(fit.A0["A16"],2*baseline.A0["A16"],rtol=RTOL,atol=ATOL)
        assert_allclose(result.omega_monthly["A16"],self.reference["A16"]["omega"],rtol=RTOL,atol=ATOL)
        changed = deepcopy(baseline)
        changed.K_monthly["A16"] *= 2
        adjusted = calculate_waning(changed)
        assert_allclose(adjusted.t_star_months["A16"],
                        np.array(self.reference["A16"]["time"])/2,rtol=RTOL,atol=ATOL)

    def test_inputs_results_and_legacy_rates_are_not_shared(self):
        data, measured = original_fit_inputs(),original_measurements()
        before = deepcopy(data)
        fit_exponential_decay(data)
        for g in GROUPS:
            assert_array_equal(data.titers[g],before.titers[g])
        data.titers["C16"][0] = 0
        self.assertNotEqual(original_fit_inputs().titers["C16"][0],0)
        measured.GTM["A16"][0] = 0
        self.assertNotEqual(original_measurements().GTM["A16"][0],0)
        rates = legacy_decay_rates_monthly()
        rates["A16"] = 0
        self.assertNotEqual(legacy_decay_rates_monthly()["A16"],0)
        result = calculate_waning()
        result.omegas_monthly[0,0] = 0
        self.assertNotEqual(result.matrices_monthly["Omega_Mujeres_HPV16"][0,0],0)

    def test_shape_errors_do_not_silently_change_the_fit(self):
        data = original_fit_inputs()
        data.titers["A16"] = data.titers["A16"][:,None]
        with self.assertRaises(ValueError):
            fit_exponential_decay(data)
        with self.assertRaises(ValueError):
            legacy_antibody_curves(t_months=np.ones((2,2)))

if __name__ == "__main__":
    unittest.main()
