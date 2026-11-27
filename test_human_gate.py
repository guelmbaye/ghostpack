import itertools
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import gp
import human_gate as human
import oracle_shipment as oracle

class Gate0Human(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp=tempfile.TemporaryDirectory()
        cls.root=Path(cls.temp.name)
        human.build_fixtures(cls.root)
    @classmethod
    def tearDownClass(cls): cls.temp.cleanup()
    def images(self,case, pages='AB'):
        return [self.root/case/'filled_synthetic'/f'{p}.png' for p in pages]
    def test_01_human_conflict_is_blocked(self):
        r=human.recover_images(self.images('B'))
        self.assertEqual(r['status'],'DISPATCH_BLOCKED')
        self.assertEqual(r['reason'],'STOCK_CONFLICT')
        self.assertEqual(r['states'],{'T01':'DONE','T02':'CONFLICT','T03':'BLOCKED'})
    def test_02_aba_recovers_to_original(self):
        decisions=[human.recover_images(self.images(c))['status'] for c in ('A','B','A_prime')]
        self.assertEqual(decisions,['DISPATCH_ALLOWED','DISPATCH_BLOCKED','DISPATCH_ALLOWED'])
    def test_03_recovery_cannot_access_generator(self):
        with patch('gp.model',side_effect=AssertionError('generator invoked')):
            with patch('human_gate.shipment_model',side_effect=AssertionError('new model invoked')):
                r=human.recover_images(self.images('B'))
        self.assertEqual(r['states']['T02'],'CONFLICT')
    def test_04_incomplete_paper_refuses_to_guess(self):
        r=human.recover_images(self.images('B','AC'))
        self.assertEqual(r['states']['T02'],'UNKNOWN_MISSING')
        self.assertEqual(r['status'],'DISPATCH_BLOCKED')
    def test_05_single_page_does_not_count_as_reconstruction(self):
        with self.assertRaises(ValueError): human.recover_images(self.images('B','A'))
    def test_06_all_two_of_three_rebuild_model(self):
        for pages in ('AB','AC','BC'):
            m,_,_=gp.restore([gp.scan(f) for f in self.images('B',pages)])
            self.assertEqual(m['scenario'],'SHIPMENT_OUTAGE')
    def test_07_cross_case_page_mix_rejected(self):
        with self.assertRaises(ValueError):human.recover_images([self.images('A','A')[0],self.images('B','B')[0]])
    def test_08_all_81_decisions_match_independent_oracle(self):
        for seq in itertools.product(('YES','NO','BLANK'),repeat=4):
            vals=gp.reconcile(human.shipment_model('BATCH'),{'A':{(seq[0],seq[1],'BLANK')},'B':{(seq[2],seq[3],'BLANK')}})
            self.assertEqual({k:v['state'] for k,v in vals.items()},oracle.decide(*seq))

if __name__=='__main__':unittest.main(verbosity=2)
