import tempfile
import unittest
from pathlib import Path

from gate0c_compare import compare

ROOT=Path(__file__).resolve().parent

class Gate0CComparison(unittest.TestCase):
    def inputs(self, kind):
        return (ROOT/'shipment'/kind/'filled_synthetic'/'A.png',
                ROOT/'shipment'/kind/'filled_synthetic'/'B.png',
                ROOT/'manual_baseline'/f'{kind}.csv')

    def test_conflict_same_outcome_but_not_competitive_advantage(self):
        r=compare(*self.inputs('B'),expected_case='ORD-1042-CONFLICT')
        self.assertTrue(r['passed'])
        self.assertFalse(r['competitive_advantage_proven'])
        self.assertFalse(r['time_comparison_valid'])
        self.assertEqual(r['automatic']['states']['T02'],'CONFLICT')

    def test_positive_benchmark_parity(self):
        r=compare(*self.inputs('A_prime'),expected_case='ORD-1042-RESTORED')
        self.assertTrue(r['same_outcome'])
        self.assertEqual(r['automatic']['status'],'DISPATCH_ALLOWED')

    def test_new_clean_kit_synthetic_round_trip(self):
        from human_gate import generate_kit, recover_images
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            marks={"A":{"T01":[0],"T02":[0]},"B":{"T02":[0],"T03":[0]},"C":{}}
            generate_kit(root,'ORD-1043-CLEAN',marks)
            yes=recover_images([root/'A.png',root/'B.png'])
            self.assertEqual(yes['case'],'ORD-1043-CLEAN')
            self.assertEqual(yes['status'],'DISPATCH_ALLOWED')
            missing=recover_images([root/'A.png',root/'C.png'])
            self.assertEqual(missing['status'],'DISPATCH_BLOCKED')
            self.assertEqual(missing['states']['T02'],'UNKNOWN_MISSING')

    def test_timing_calculates_but_does_not_claim_competitor_win(self):
        r=compare(*self.inputs('B'),ghost_total_seconds=42,manual_total_seconds=60,
                  ghost_steps=3,manual_steps=6)
        self.assertEqual(r['time_reduction_percent'],30.0)
        self.assertEqual(r['step_reduction_percent'],50.0)
        self.assertFalse(r['competitive_advantage_proven'])

    def test_wrong_manual_observations_flag_disagreement(self):
        with tempfile.TemporaryDirectory() as tmp:
            bad=Path(tmp)/'manual.csv'
            bad.write_text('page,task,mark\nA,T01,YES\nA,T02,YES\nB,T02,YES\nB,T03,YES\n')
            a,b,_=self.inputs('B')
            r=compare(a,b,bad)
            self.assertFalse(r['passed'])
            self.assertFalse(r['same_outcome'])

    def test_wrong_case_rejected(self):
        r=compare(*self.inputs('B'),expected_case='WRONG')
        self.assertFalse(r['passed'])
        self.assertFalse(r['automatic']['valid_decode'])

    def test_zero_time_refused(self):
        with self.assertRaises(ValueError):
            compare(*self.inputs('B'),manual_total_seconds=0)

if __name__=='__main__': unittest.main()
