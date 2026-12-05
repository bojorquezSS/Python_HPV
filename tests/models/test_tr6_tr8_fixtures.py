"""Scientific fixture coverage and boundaries, independent of archived packages."""
import sys
import os
import unittest
import numpy as np
import tr6_tr8_scientific_support as support


class ScientificFixtureTests(unittest.TestCase):
    def test_all_49_references_and_seven_configurations(self):
        keys = support.expected_ids()
        self.assertEqual(len(keys), 49)
        self.assertEqual(sorted(p.stem for p in (support.BASE/'simulations').glob('*.npz')), keys)
        names = {support.descriptor(key)['scenario'] for key in keys}
        self.assertEqual(len(names), 7)
        for name in names:
            support.scenario(name)  # Exact current CI, parameters, vaccination and input comparisons.
        for key in keys:
            with self.subTest(reference=key):
                self.assertFalse(support.reference(key)['states'].flags.writeable)

    def test_tr4_additional_references(self):
        for mode in support.MODES[:2]:
            for step in support.STEPS:
                with self.subTest(mode=mode, step=step):
                    states = support.demographic_reference(4, 0, mode, step)
                    self.assertEqual(states.shape, (int(round(24/step))+1, 8))
                    self.assertFalse(states.flags.writeable)

    def test_invalid_reference_and_escape_rejected(self):
        for key in ('missing', '../escape', support.run_id('tr6_case0', 'unknown', .1)):
            with self.assertRaises(AssertionError):
                support.reference(key)
        with self.assertRaises(AssertionError):
            support.inside(support.BASE, '../escape.npz')

    def test_metadata_consistent_and_no_historical_helpers(self):
        for key in support.expected_ids():
            descriptor = support.descriptor(key)
            self.assertIn(descriptor['demography_mode'], support.MODES)
            self.assertEqual(descriptor['duration_years'], 24.)
            self.assertEqual(descriptor['compartments'], support.ORDERS[descriptor['model']])
        # The guarded runner starts fresh, so science must not import its old package reader.
        if os.environ.get('HPV_SCIENTIFIC_TEST_GUARD') == '1':
            self.assertNotIn('tr6_tr8_baseline_support', sys.modules)

    @unittest.skipUnless(os.environ.get('HPV_SCIENTIFIC_TEST_GUARD') == '1',
                         'Run through run_tr6_tr8_scientific_tests.py to enforce filesystem guards')
    def test_documentation_guard_rejects_reads_and_metadata(self):
        for name in ('docs', 'docs_Anterior', 'audits'):
            path = support.ROOT/name/'forbidden_probe.json'
            with self.subTest(folder=name):
                with self.assertRaisesRegex(AssertionError, 'historical documentation'):
                    path.read_bytes()
                with self.assertRaisesRegex(AssertionError, 'historical documentation'):
                    path.stat()
                with self.assertRaisesRegex(AssertionError, 'historical documentation'):
                    path.resolve()


if __name__ == '__main__':
    unittest.main()
