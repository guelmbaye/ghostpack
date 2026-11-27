"""Gate 0P camera-mark regression tests. Synthetic tests plus optional real photos.

The optional photo test uses independently supplied files, does not assert the
photos' provenance, and cannot establish competitive advantage.
"""
from pathlib import Path
import tempfile
import unittest
from PIL import ImageDraw
import gp
import human_gate
import physical_gate

class OpticalMarkFix(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.root = Path(cls.tmp.name)
        cls.manifest = human_gate.shipment_model('CAMERA-TEST-01')
        cls.packet = gp.packets(cls.manifest)['A']
    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def sheet(self, marks=(), name='sheet.png'):
        im = gp.draw_page(self.manifest, 'A', self.packet)
        d = ImageDraw.Draw(im)
        for x, y, width, tone in marks:
            d.line([(x-13,y-7),(x-2,y+10),(x+14,y-17)], fill=(tone,)*3, width=width)
        f = self.root/name
        im.save(f)
        return gp.scan(f)[1]

    def test_thin_pen_checks_are_not_discarded(self):
        marks = self.sheet([(gp.MARK_X[0],gp.MARK_Y[0],3,45),
                            (gp.MARK_X[0],gp.MARK_Y[1],3,45)], 'thin.png')
        self.assertEqual(marks[:2], ['YES','YES'])

    def test_empty_checkbox_is_not_positive(self):
        marks = self.sheet(name='empty.png')
        self.assertEqual(marks[:2], ['BLANK','BLANK'])

    def test_double_checkbox_does_not_authorize(self):
        marks = self.sheet([(gp.MARK_X[0],gp.MARK_Y[0],4,35),
                            (gp.MARK_X[1],gp.MARK_Y[0],4,35)], 'double.png')
        self.assertEqual(marks[0], 'AMBIGUOUS')

    def test_sparse_noise_is_not_an_action(self):
        im = gp.draw_page(self.manifest, 'A', self.packet)
        d = ImageDraw.Draw(im)
        x,y=gp.MARK_X[0],gp.MARK_Y[0]
        for dx,dy in [(0,0),(8,-8),(-7,7)]:
            d.rectangle((x+dx,y+dy,x+dx+1,y+dy+1),fill='black')
        p=self.root/'noise.png';im.save(p)
        marks=gp.scan(p)[1]
        self.assertNotIn(marks[0], ('YES','NO'))

    def test_parity_page_text_does_not_count_as_a_decision(self):
        im = gp.draw_page(self.manifest,'C',gp.packets(self.manifest)['C'])
        p=self.root/'parity.png';im.save(p)
        # Unused row pixels can contain footer/description text. The restored
        # manifest, not the raw pixels, decides which rows carry observations.
        parity_reading = gp.scan(p)
        obs = {'A':{('YES','YES','BLANK')},'B':{('NO','YES','BLANK')},
               'C':{tuple(parity_reading[1])}}
        states=gp.reconcile(self.manifest,obs)
        self.assertEqual(states['T02']['state'],'CONFLICT')
        self.assertEqual(states['T03']['state'],'BLOCKED')

    def test_original_camera_photos_when_available(self):
        root=Path('physical')
        paths=[root/f'{name}.jpg' for name in 'ABC']
        if not all(p.is_file() for p in paths):
            self.skipTest('Original paper-camera files not present under physical/; optional validation')
        report=physical_gate.run(*paths,capture_source='PHYSICAL_PAPER_CAMERA')
        self.assertTrue(report['all_protocol_scenarios_passed'],report['scenarios'])
        self.assertFalse(report['ready_for_gate1'])

if __name__=='__main__':
    unittest.main(verbosity=2)
