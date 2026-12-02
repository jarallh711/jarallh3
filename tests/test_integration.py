"""Tests integration invariants and geometry only; does not execute Android bytecode."""
import json, math, unittest, struct, re
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
F=json.loads((ROOT/'tests/fixture.json').read_text()); C=F['cards']
def rnd(x):return math.floor(x+.5)
def cut(height,visible,offset):
    if height<44 or visible<.18*height or offset<0:return None
    remaining=visible-offset
    if remaining<=0:return None
    top=rnd(height*.02);bottom=rnd(height*min(.28,(remaining-2)/height))
    return (top,bottom) if bottom-top>=12 else None
class Integration(unittest.TestCase):
    def test_fixture_uses_actual_short_strip(self):
        h=F['card_height_px']
        for a,b in zip(C,C[1:]):
            v=b['top_y_px']-a['top_y_px'];self.assertLess(v,.49*h)
            for offset in range(5):
                bounds=cut(h,v,offset);self.assertIsNotNone(bounds)
                self.assertLessEqual(a['top_y_px']+offset+bounds[1],b['top_y_px']-2)
    def test_very_short_is_rejected(self):
        self.assertIsNone(cut(140,8,0));self.assertIsNone(cut(140,26,14));self.assertIsNone(cut(140,32,-1))
    def test_full_face_unmodified_path(self):
        m=(ROOT/'patches/CardVision.recognizeAt.smali').read_text()
        self.assertIn('if-nez v7, :overlap_full_face',m);self.assertIn('->recognizeAutomatic(Landroid/graphics/Bitmap;IIIIZ)',m)
        self.assertIn('->recognizeAutomaticExposed(Landroid/graphics/Bitmap;IIIII)',m)
    def test_both_masks_are_bounded(self):
        m=(ROOT/'patches/BundledCardRecognizer.recognizeExposed.smali').read_text()
        self.assertEqual(m.count('add-int/lit8 v8, v8, -2'),2)
        self.assertNotIn('corner$default(',m)
        self.assertIn('if-nez v14, :L009d\n    return-object v12',m)
    def test_previous_report_before_clear(self):
        m=(ROOT/'patches/RoundDiagnostics.reset.smali').read_text()
        self.assertLess(m.index('->previousRoundReport'),m.index('->clear()V'))
        self.assertIn('PREVIOUS ROUND',(ROOT/'patches/RoundDiagnostics.report.smali').read_text())
    def test_four_classes_really_modified(self):
        r=json.loads((ROOT/'source-integration.json').read_text())['modified_classes']
        self.assertEqual(len(r),4)
        for row in r:
            self.assertNotEqual(row['before_sha256'],row['after_sha256'])
            self.assertTrue(row['path'].endswith('.smali'))
        plan=json.loads((ROOT/'patches/plan.json').read_text())
        self.assertEqual(set(plan), {'CardVision','GlyphTemplates','BundledCardRecognizer','RoundDiagnostics'})
if __name__=='__main__':unittest.main()
