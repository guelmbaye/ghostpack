"""Gate 0P harness regression tests; synthetic only, NOT physical validation."""
import tempfile
import unittest
from pathlib import Path
import human_gate
import physical_gate


class Gate0P(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.base = Path(cls.tmp.name)
        human_gate.build_fixtures(cls.base / 'shipment')

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_synthetic_B_photos_still_not_physical_proof(self):
        root = self.base / 'shipment' / 'B' / 'filled_synthetic'
        result = physical_gate.run(root / 'A.png', root / 'B.png', root / 'C.png', capture_source='SYNTHETIC')
        self.assertTrue(result['all_protocol_scenarios_passed'])
        self.assertEqual(result['physical_validation'], 'NOT_RUN')
        self.assertFalse(result['ready_for_gate1'])
        self.assertFalse(result['speed_advantage_proven'])

    def test_two_photos_only_incomplete_protocol(self):
        root = self.base / 'shipment' / 'B' / 'filled_synthetic'
        result = physical_gate.run(root / 'A.png', root / 'B.png', capture_source='SYNTHETIC')
        self.assertFalse(result['all_protocol_scenarios_passed'])
        self.assertEqual(result['scenarios']['AC_missing_marked_page']['status'], 'NOT_RUN')

    def test_wrong_case_detected(self):
        root = self.base / 'shipment' / 'A' / 'filled_synthetic'
        result = physical_gate.run(root / 'A.png', root / 'B.png', root / 'C.png', capture_source='SYNTHETIC')
        self.assertFalse(result['all_protocol_scenarios_passed'])
        self.assertFalse(result['scenarios']['AB_conflict']['passed'])

    def test_independent_baseline_comparison(self):
        root = self.base / 'shipment' / 'B' / 'filled_synthetic'
        baseline = self.base / 'baseline.csv'
        baseline.write_text('page,task,mark\nA,T01,YES\nA,T02,YES\nB,T02,NO\nB,T03,YES\n')
        result = physical_gate.run(root / 'A.png', root / 'B.png', root / 'C.png', manual_csv=baseline, capture_source='SYNTHETIC')
        self.assertTrue(result['baseline']['matches_AB'])
        self.assertEqual(result['baseline']['status'], 'RULES_ORACLE_PARITY_ONLY')
        self.assertFalse(result['speed_advantage_proven'])


if __name__ == '__main__':
    unittest.main()
