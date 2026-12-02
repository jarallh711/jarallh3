import sys, unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"vision"))
from board_detector import detect
class ScreenshotVisionTests(unittest.TestCase):
 def test_all_reference_screenshots_are_readable(self):
  shots=sorted((ROOT/"docs"/"reference-screenshots").glob("*")); self.assertEqual(len(shots),5)
  for shot in shots:
   r=detect(str(shot)); self.assertGreater(r["detected_face_regions"],0,shot.name)
   self.assertEqual(r["image_size"]["height"],1536)
   self.assertIn("rank and suit are not recognized.",r["limitations"][0])
 def test_coordinates_are_normalized(self):
  r=detect(str(ROOT/"docs"/"reference-screenshots"/"screen-01.jpg"))
  for b in r["normalized_stacks"]:
   self.assertGreaterEqual(b["x"],0); self.assertLessEqual(b["x"]+b["width"],1.001)
   self.assertGreaterEqual(b["y"],0); self.assertLessEqual(b["y"]+b["height"],1.001)
if __name__=="__main__": unittest.main()
