import itertools, tempfile, unittest
from pathlib import Path
from unittest.mock import patch
import cv2, numpy as np
import gp

class Gate0(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp=tempfile.TemporaryDirectory(); cls.root=Path(cls.tmp.name)
        cls.m=gp.generate(cls.root/'demo',case='BLIND-93',demo=True)
        cls.paths={p:cls.root/'demo'/f'{p}.png' for p in 'ABC'}
        cls.read={p:gp.scan(path) for p,path in cls.paths.items()}
    @classmethod
    def tearDownClass(cls): cls.tmp.cleanup()
    def states(self,keys):
        m,obs,sha=gp.restore([self.read[p] for p in keys]); self.assertEqual(m,self.m); return gp.reconcile(m,obs)
    def test_01_optical_conflict(self):
        with patch('gp.model',side_effect=AssertionError('generator accessed during recovery')):
            r=gp.recover([self.paths['A'],self.paths['B']]); self.assertEqual(r['manifest'],self.m); self.assertFalse(r['authorization']); self.assertEqual([r['states'][t]['state'] for t in ('T01','T02','T03')],['DONE','CONFLICT','BLOCKED'])
    def test_02_all_two_of_three(self):
        for keys in itertools.combinations('ABC',2): self.states(keys)
    def test_03_lost_mark_is_unknown(self):
        for keys in ('AC','BC'):
            s=self.states(keys); self.assertEqual(s['T02']['state'],'UNKNOWN_MISSING'); self.assertNotEqual(s['T03']['state'],'DONE')
    def test_04_single_fragment_fails(self):
        with self.assertRaises(ValueError): gp.restore([self.read['A'],self.read['A']])
    def test_05_order_and_duplicates(self):
        expected=self.states('ABC')
        for order in itertools.permutations('ABC'): self.assertEqual(self.states(order+(order[0],)),expected)
    def test_06_conflicting_duplicates(self):
        packet,marks=self.read['A']; other=list(marks); other[1]='NO'; m,obs,_=gp.restore([self.read['A'],(packet,other),self.read['B']]); self.assertEqual(gp.reconcile(m,obs)['T02']['state'],'CONFLICT')
    def test_07_blank_and_double_mark(self):
        p=gp.packets(self.m); a=self.root/'ambig.png'; b=self.root/'blank.png'
        gp.draw_page(self.m,'A',p['A'],{'T01':[0,1]}).save(a); gp.draw_page(self.m,'B',p['B']).save(b)
        r=gp.recover([a,b]); self.assertEqual(r['states']['T01']['state'],'UNCERTAIN'); self.assertEqual(r['states']['T02']['state'],'NOT_RECORDED'); self.assertFalse(r['authorization'])
    def test_08_valid_chain(self):
        p=gp.packets(self.m); a=self.root/'yes-a.png'; b=self.root/'yes-b.png'
        gp.draw_page(self.m,'A',p['A'],{'T01':[0],'T02':[0]}).save(a); gp.draw_page(self.m,'B',p['B'],{'T02':[0],'T03':[0]}).save(b)
        r=gp.recover([a,b]); self.assertTrue(r['authorization']); self.assertTrue(all(t['state']=='DONE' for t in r['states'].values()))
    def test_09_mixed_kits(self):
        other=gp.packets(gp.model('OTHER'))['B']
        with self.assertRaises(ValueError): gp.restore([self.read['A'],(other,['YES']*3)])
    def test_10_tampered_qr(self):
        p=gp.packets(self.m); p['A']['h']='0'*16; a=self.root/'bad.png'; gp.draw_page(self.m,'A',p['A']).save(a)
        r=gp.recover([a,self.paths['B'],self.paths['C']]); self.assertEqual(len(r['rejected_images']),1); self.assertFalse(r['authorization']); self.assertEqual(r['states']['T01']['state'],'UNKNOWN_MISSING')
    def test_11_synthetic_perspective(self):
        img=cv2.imread(str(self.paths['A'])); h,w=img.shape[:2]; src=np.float32([[0,0],[w-1,0],[w-1,h-1],[0,h-1]]); dst=np.float32([[22,35],[w-48,15],[w-16,h-40],[45,h-20]])
        out=cv2.warpPerspective(img,cv2.getPerspectiveTransform(src,dst),(w,h),borderValue=(255,255,255)); p=self.root/'warped.png'; cv2.imwrite(str(p),out); self.assertEqual(gp.scan(p),self.read['A'])
    def test_12_corrupt_reconstructed_model(self):
        packet,marks=self.read['B']; packet=dict(packet); shard=bytearray(gp.un64(packet['s'])); shard[0]^=1; packet['s']=gp.b64(shard); packet['h']=gp.digest(shard)[:16]
        with self.assertRaises((ValueError,gp.zlib.error)): gp.restore([self.read['A'],(packet,marks)])

if __name__=='__main__': unittest.main(verbosity=2)
