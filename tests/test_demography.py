from source_lineage import assert_current_matlab_reference
"""Equivalencia con archivos MATLAB existentes; no ejecuta MATLAB."""
from decimal import Decimal, ROUND_HALF_UP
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

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from hpv.parameters.demography import (
    calculate_demography, extract_a2_2022, original_inputs, presentation_values,
)

FIXTURE = Path(__file__).parent / "fixtures" / "demography"
RTOL = 1e-13
ATOL = 1e-15

class DemographyEquivalenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.reference = loadmat(FIXTURE / "BD_Rev_2016a2040.mat", simplify_cells=True)
        cls.a2 = loadmat(FIXTURE / "BD_Rev_A2.mat", simplify_cells=True)
        cls.source = (FIXTURE / "main_BD_ParamRev2016_2040.m.txt").read_text(encoding="utf-8-sig")

    def test_reference_file_integrity(self):
        manifest = json.loads((FIXTURE / "manifest.json").read_text(encoding="utf-8"))
        for name, record in manifest["files"].items():
            with self.subTest(file=name):
                raw = (FIXTURE / name).read_bytes()
                self.assertEqual(len(raw), record["bytes"])
                self.assertEqual(hashlib.sha256(raw).hexdigest(), record["sha256"])

    def test_reference_matches_current_matlab_files_when_available(self):
        """Detect stale fixtures on this workspace without requiring MATLAB."""
        manifest = json.loads((FIXTURE / "manifest.json").read_text(encoding="utf-8"))
        originals = [Path(record.get("workspace_source", record["source"])) for record in manifest["files"].values()]
        if not all(path.is_file() for path in originals):
            self.skipTest("Original workspace absent; fixture integrity is tested separately.")
        for name, record in manifest["files"].items():
            with self.subTest(file=name):
                digest = hashlib.sha256(Path(record.get("workspace_source", record["source"])).read_bytes()).hexdigest()
                assert_current_matlab_reference(self,Path(record.get("workspace_source", record["source"])),record["sha256"])

    def test_supplied_counts_are_used_without_reference_file_access(self):
        """Changing denominators must recalculate rates, without reading .mat."""
        baseline = calculate_demography()
        data = original_inputs()
        for name in ("Nf_datos", "Nm_datos", "Nf_15mas"):
            data.pob[name] *= 2
        with (
            patch("builtins.open", side_effect=AssertionError("Unexpected file read")),
            patch.object(Path, "open", side_effect=AssertionError("Unexpected file read")),
            patch("scipy.io.loadmat", side_effect=AssertionError("Unexpected MAT read")),
        ):
            changed = calculate_demography(data)
        for group, names in (
            ("pf", ("Af", "Of", "mf", "mfAs", "mC", "mCAs", "df")),
            ("pm", ("Am", "Om", "mm", "dm")),
        ):
            for name in names:
                with self.subTest(parameter=group + "." + name):
                    assert_allclose(getattr(changed, group)[name],
                                    getattr(baseline, group)[name] / 2,
                                    rtol=RTOL, atol=ATOL)
        assert_allclose(changed.pf["d"],
                        (baseline.pf["d"] - baseline.pf["muC"]) / 2 + baseline.pf["muC"],
                        rtol=RTOL, atol=ATOL)
        self.assertEqual(changed.pf["muC"], baseline.pf["muC"])

    def test_all_input_counts_match_matlab_source(self):
        data = original_inputs()
        assert_array_equal(data.years, np.arange(2016, 2041))
        assert_array_equal(data.cc_years, np.arange(2017, 2024))
        for name, values in data.pob.items():
            with self.subTest(input=name):
                match = re.search(r"pob\." + name + r"\s*=\s*\[(.*?)\];", self.source, re.S)
                self.assertIsNotNone(match)
                without_comments = re.sub(r"%[^\n]*", "", match.group(1))
                expected = [int(token) for token in re.findall(r"\d+", without_comments)]
                assert_array_equal(values, expected)
                self.assertEqual(values.shape, (7 if name.startswith("Def_CC_") else 25,))
        for name in ("muertes_CC_GLOBOCAN", "prevalencia5_CC"):
            match = re.search(r"pob\." + name + r"\s*=\s*(\d+)\s*;", self.source)
            self.assertEqual(getattr(data, name), int(match.group(1)))

    def test_all_female_parameters_against_saved_matlab(self):
        result = calculate_demography()
        self.assertEqual(set(result.pf), {
            "N0F_100mil", "N0F", "Af", "Of", "mf", "mfAs",
            "mC", "mCAs", "muC", "df", "d",
        })
        for name, value in result.pf.items():
            with self.subTest(parameter="pf." + name):
                expected = self.reference["pf"][name]
                self.assertEqual(np.shape(value), np.shape(expected))
                assert_allclose(value, expected, rtol=RTOL, atol=ATOL)

    def test_all_male_parameters_against_saved_matlab(self):
        result = calculate_demography()
        self.assertEqual(set(result.pm), {
            "N0M_100mil", "N0M", "Am", "Om", "mm", "dm",
        })
        for name, value in result.pm.items():
            with self.subTest(parameter="pm." + name):
                expected = self.reference["pm"][name]
                self.assertEqual(np.shape(value), np.shape(expected))
                assert_allclose(value, expected, rtol=RTOL, atol=ATOL)

    def test_a2_demographic_extraction_against_saved_matlab(self):
        for group, values in extract_a2_2022(calculate_demography()).items():
            for name, value in values.items():
                with self.subTest(parameter=group + "." + name):
                    assert_allclose(value, self.a2[group][name], rtol=RTOL, atol=ATOL)

    def test_presentation_against_independently_rounded_matlab_values(self):
        mapping = {
            "Af_100mil": ("pf", "Af", 1e5),
            "Am_100mil": ("pm", "Am", 1e5),
            "Of_100mil": ("pf", "Of", 1e5),
            "Om_100mil": ("pm", "Om", 1e5),
            "mm_100mil": ("pm", "mm", 1e5),
            "mf_100mil": ("pf", "mf", 1e5),
            "mfAs_100mil": ("pf", "mfAs", 1e5),
            "mC_100mil": ("pf", "mC", 1e5),
            "mCAs_100mil": ("pf", "mCAs", 1e5),
            "muC_porcentaje": ("pf", "muC", 100),
            "dm_tesis": ("pm", "dm", 100),
            "df_tesis": ("pf", "df", 100),
            "d_tesis": ("pf", "d", 100),
        }
        result = calculate_demography()
        before = {g: {k: np.array(v, copy=True) for k, v in getattr(result, g).items()}
                  for g in ("pf", "pm")}
        presentation = presentation_values(result)
        self.assertEqual(set(presentation), set(mapping))
        for name, (group, field, scale) in mapping.items():
            values = np.asarray(self.reference[group][field]) * scale
            expected = np.array([
                float(Decimal(str(float(v))).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))
                for v in values.reshape(-1)
            ]).reshape(values.shape)
            with self.subTest(presentation=name):
                assert_allclose(presentation[name], expected, rtol=0, atol=1e-12)
        for group, values in before.items():
            for key, value in values.items():
                assert_array_equal(getattr(result, group)[key], value)

    def test_repeated_calls_do_not_share_or_mutate_inputs(self):
        first, second = original_inputs(), original_inputs()
        expected = {k: v.copy() for k, v in first.pob.items()}
        calculate_demography(first)
        for key, value in expected.items():
            assert_array_equal(first.pob[key], value)
        first.pob["Nf_datos"][0] = 0
        self.assertNotEqual(second.pob["Nf_datos"][0], 0)
        a, b = calculate_demography(), calculate_demography()
        a.pf["Af"][0] = 0
        self.assertNotEqual(b.pf["Af"][0], 0)

    def test_rejects_wrong_time_axis_or_broadcasting(self):
        data = original_inputs()
        data.cc_years[0] = 2016
        with self.assertRaises(ValueError):
            calculate_demography(data)
        data = original_inputs()
        data.years = data.years[:-1]
        with self.assertRaises(ValueError):
            calculate_demography(data)
        data = original_inputs()
        data.pob["Nf_datos"] = data.pob["Nf_datos"][:, None]
        with self.assertRaises(ValueError):
            calculate_demography(data)

if __name__ == "__main__":
    unittest.main()
