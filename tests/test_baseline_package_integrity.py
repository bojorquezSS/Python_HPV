"""Historical certification: set HPV_HISTORICAL_TESTS=1 for explicit discovery.

Scientific regressions do not require this archived package or environment.
"""
import os
import json
import unittest
import numpy as np
import tr6_tr8_baseline_support as historical
from tr6_tr8_baseline_support import (BASE, expected_ids, manifest, package_integrity, reference, inside)


class BaselinePackageIntegrityTests(unittest.TestCase):
    def test_scientific_fixtures_equal_originals(self):
        import tr6_tr8_scientific_support as scientific
        self.assertEqual((scientific.BASE/'central_inputs.json').read_bytes(),
                         (BASE/'central_inputs.json').read_bytes())
        for name in {descriptor['scenario'] for descriptor in manifest()['runs']}:
            relative='configurations/'+name+'.json'
            self.assertEqual((scientific.BASE/relative).read_bytes(), (BASE/relative).read_bytes())
        for key in expected_ids():
            for field, values in reference(key).items():
                with self.subTest(reference=key, field=field):
                    np.testing.assert_array_equal(values, scientific.reference(key)[field])

    def test_certified_environment(self):
        status=historical.environment_status()
        self.assertTrue(status['certified'], 'Exact reproduction is NOT certified in this environment; '
                        'all 49 comparisons still run with exact criteria and report observed differences: '+json.dumps(status['differences']))

    def test_all_archived_artifacts_and_49_references(self):
        self.assertEqual(package_integrity(), [])

    def test_coverage_and_reference_formats(self):
        runs=manifest()['runs']
        self.assertEqual(sorted(r['id'] for r in runs),expected_ids())
        self.assertEqual(sum(r['storage']=='external_csv_reference' for r in runs),27)
        self.assertEqual(sum(r['storage']=='owned_npz' for r in runs),22)
        for key in expected_ids():
            with self.subTest(reference=key):
                self.assertFalse(reference(key)['states'].flags.writeable)

    def test_paths_cannot_escape_package(self):
        with self.assertRaises(AssertionError): inside(BASE,'../escape.npz')


def load_tests(loader, tests, pattern):
    return tests if os.environ.get('HPV_HISTORICAL_TESTS') == '1' else unittest.TestSuite()


if __name__=='__main__': unittest.main()
