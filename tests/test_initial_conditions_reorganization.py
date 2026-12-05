"""Regresión de traslado de CI: comparación previa, MATLAB y escenarios actuales."""
from collections import Counter
from copy import deepcopy
from dataclasses import fields
import hashlib
import io
import json
from pathlib import Path
import subprocess
import sys
import tokenize
import unittest
from unittest.mock import patch

import numpy as np
from numpy.testing import assert_array_equal

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from hpv.data import original_dataset, recalculate
from hpv.data.provenance import leaves
from hpv.parameters import initial_conditions as ic, progression as p, demography as d

FIXTURE = ROOT / "tests/fixtures/initial_conditions_reorganization"


def numerical_results(general):
    result = {}
    for field in fields(general):
        if field.name in ("metadata", "inputs"):
            continue
        for key,value in leaves(getattr(general,field.name),field.name):
            array = np.asarray(value)
            if array.dtype.kind in "biufc":
                result[key] = array
    from hpv.models.tr0.initial_conditions import initial_conditions as ci0
    from hpv.models.tr4.initial_conditions import initial_conditions as ci4
    from hpv.models.tr6.initial_conditions import initial_conditions as ci6
    from hpv.models.tr8.initial_conditions import initial_conditions as ci8
    for name,builder in (("tr0",ci0),("tr4",ci4),("tr6",ci6)):
        result["models/"+name] = builder(general).state
    result["models/tr8_original"] = ci8(general).state
    result["models/tr8_consistent"] = ci8(general,male_policy="population_consistent").state
    for year in range(2016,2041):
        selected = general.at_year(year)
        for group in ("pf","pm","pV"):
            for name,value in getattr(selected,group).items():
                result[f"year/{year}/{group}/{name}"] = np.asarray(value)
    return result


class InitialConditionsReorganizationTests(unittest.TestCase):
    def test_unaffected_arrays_remain_identical_after_authorized_waning_revision(self):
        aliases = {
            "demography.pf.CI_Vf":"initial_conditions.pf.CI_Vf",
            "demography.pm.CI_Vm":"initial_conditions.pm.CI_Vm",
            "transmission.pf.CI_If":"initial_conditions.pf.CI_If",
            "transmission.pm.CI_Im":"initial_conditions.pm.CI_Im",
        }
        with np.load(FIXTURE/"before_outputs.npz",allow_pickle=False) as before:
            count = 0
            compared = 0
            for scenario in ("original","demographic_counts","cohort","coverage","infection","lesions"):
                data = original_dataset()
                c = data.constants["initial_conditions"]
                if scenario == "demographic_counts":
                    data.original_data["demography"]["Nf_datos"] *= 2
                    data.original_data["demography"]["P15_19_f"][0] *= 3
                elif scenario == "cohort":
                    data.constants["demography_assumptions"]["cohort_width"] = 4
                elif scenario == "coverage":
                    c["coverage"] = .41
                elif scenario == "infection":
                    c.update(CI_If=.03,CI_Im=.06,initial_male_vaccinated=.1)
                elif scenario == "lesions":
                    c["prevalence_L"] *= 1.5
                actual = numerical_results(recalculate(data))
                expected_keys = [key for key in before.files if key.startswith(scenario+"/")]
                # Los cuatro cruces HPV18 son salidas nuevas; el snapshot anterior se conserva intacto.
                added = {"legacy_curves.t_cross_months."+g for g in ("A18","B18","C18","D18")}
                self.assertTrue(added <= set(actual))
                self.assertEqual(set(actual)-added,{aliases.get(k.split("/",1)[1],k.split("/",1)[1]) for k in expected_keys})
                for key in expected_keys:
                    path = key.split("/",1)[1]
                    # Los resultados de anticuerpos tienen ahora referencias propias de 61 meses.
                    revised = path.startswith(("fit.","waning.","legacy_curves.","linear_curves.")) or (
                        path.startswith("year/") and path.endswith("/omegas_anuales"))
                    if not revised:
                        with self.subTest(scenario=scenario,result=path):
                            assert_array_equal(actual[aliases.get(path,path)],before[key])
                        compared += 1
                    count += 1
            self.assertEqual(count,6222)
            self.assertGreater(compared,1000)

    def test_aliases_are_single_implementation(self):
        self.assertIs(p.calculate_initial_conditions,ic.calculate_initial_conditions)
        self.assertIs(p.ProgressionInitialConditions,ic.InitialConditions)
        self.assertIs(ic.ProgressionInitialConditions,ic.InitialConditions)

    def test_no_duplicate_ci_in_demography_or_transmission(self):
        general = recalculate(original_dataset())
        for block in (general.demography,general.transmission):
            for group in (block.pf,block.pm):
                self.assertFalse(any(name.startswith("CI_") for name in group))
        self.assertNotIn("Af_100mil",general.demography.pf)
        self.assertNotIn("Am_100mil",general.demography.pm)
        self.assertIn("Af_100mil",d.presentation_values(general.demography))
        self.assertIn("Am_100mil",d.presentation_values(general.demography))

    def test_current_counts_and_single_shared_cohort_width(self):
        data = original_dataset()
        self.assertNotIn("cohort_width",data.constants["initial_conditions"])
        data.original_data["demography"]["P15_19_f"][0] *= 2
        data.original_data["demography"]["Nf_datos"] *= 2
        data.constants["demography_assumptions"]["cohort_width"] = 4
        data.constants["initial_conditions"]["coverage"] = .4
        before = deepcopy(data)
        with patch("hpv.parameters.initial_conditions.original_inputs",side_effect=AssertionError("Original inputs reloaded")), patch("hpv.parameters.demography.original_inputs",side_effect=AssertionError("Original inputs reloaded")):
            result = recalculate(data)
        counts = data.original_data["demography"]
        expected = (counts["P15_19_f"][0]/4/counts["Nf_datos"][0])*.4
        self.assertEqual(result.initial_conditions.pf["CI_Vf"],expected)
        for key,value in leaves(data.original_data):
            assert_array_equal(value,dict(leaves(before.original_data))[key])

    def test_supplied_demography_requires_current_counts(self):
        with self.assertRaisesRegex(ValueError,"demographic_inputs"):
            ic.calculate_initial_conditions(d.calculate_demography())

    def test_metadata_preserves_matlab_names_units_references(self):
        data = original_dataset()
        expected = {"CI_If":("pf.CI_If","R521",(2016,)),
                    "CI_Im":("pm.CI_Im","R523",(2016,)),
                    "coverage":("pf.CI_Vf: factor 0.83","R521",(2012,)),
                    "initial_male_vaccinated":("pm.CI_Vm",None,(2016,))}
        for name,(matlab,ref,years) in expected.items():
            meta=data.metadata["constants.initial_conditions."+name]
            self.assertEqual(meta.matlab_name,matlab)
            self.assertEqual(meta.units,"1")
            self.assertEqual(meta.years,years)
            if ref:self.assertEqual(meta.references,ref)
        self.assertEqual(data.metadata["constants.demography_assumptions.cohort_width"].units,"year")
        result = recalculate(data)
        self.assertEqual(result.initial_conditions.year,2016)
        self.assertIsNotNone(result.at_year(2016).initial_conditions)
        self.assertIsNone(result.at_year(2022).initial_conditions)

    def test_all_associated_comments_preserved_verbatim(self):
        def comments(text):
            return Counter(t.string for t in tokenize.generate_tokens(io.StringIO(text).readline) if t.type==tokenize.COMMENT)
        old,new=Counter(),Counter()
        for name in ("demography","transmission","progression"):
            old += comments((FIXTURE/f"before/parameters_{name}.py.txt").read_text(encoding="utf-8"))
            new += comments((ROOT/f"src/hpv/parameters/{name}.py").read_text(encoding="utf-8"))
        new += comments((ROOT/"src/hpv/parameters/initial_conditions.py").read_text(encoding="utf-8"))
        self.assertFalse(old-new)

    def test_all_model_files_unchanged(self):
        manifest=json.loads((FIXTURE/"manifest.json").read_text(encoding="utf-8"))
        for name,digest in manifest["before_python_sha256"].items():
            if name.startswith("src/hpv/models/"):
                with self.subTest(point="M03.a",path=name):
                    self.assertEqual(hashlib.sha256((ROOT/name).read_bytes()).hexdigest(),digest,name)

    def test_baseline_integrity(self):
        manifest=json.loads((FIXTURE/"manifest.json").read_text(encoding="utf-8"))
        self.assertEqual(hashlib.sha256((FIXTURE/"before_outputs.npz").read_bytes()).hexdigest(),manifest["baseline_npz_sha256"])
        for name in ("demography","transmission","progression"):
            original=FIXTURE/f"before/parameters_{name}.py.txt"
            self.assertEqual(hashlib.sha256(original.read_bytes()).hexdigest(),manifest["before_python_sha256"][f"src/hpv/parameters/{name}.py"])

    def test_historical_manifests_preserved_and_new_source_hashes(self):
        ledger=json.loads((FIXTURE/"source_lineage.json").read_text(encoding="utf-8"))
        for path,digest in ledger["historical_manifests"].items():
            self.assertEqual(hashlib.sha256((ROOT/path).read_bytes()).hexdigest(),digest,path)
        for path,record in ledger["python"].items():
            self.assertEqual(hashlib.sha256((ROOT/path).read_bytes()).hexdigest(),record["after_sha256"],path)

        for path,digest in ledger["new_python"].items():
            self.assertEqual(hashlib.sha256((ROOT/path).read_bytes()).hexdigest(),digest,path)

    def test_fresh_import_orders_do_not_create_cycles(self):
        for order in (("initial_conditions","progression","demography"),("demography","progression","initial_conditions"),("progression","initial_conditions","demography")):
            script="import sys;sys.path.insert(0,sys.argv[1]);"
            script += ";".join("import hpv.parameters."+name for name in order)
            script += ";from hpv.data import recalculate,original_dataset;assert recalculate(original_dataset()).initial_conditions.CI.shape==(9,)"
            process=subprocess.run([sys.executable,"-B","-c",script,str(ROOT/"src")],capture_output=True,text=True,timeout=60)
            self.assertEqual(process.returncode,0,process.stderr)
