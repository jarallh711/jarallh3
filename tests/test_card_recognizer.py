import sys, unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"vision"))
from card_recognizer import detect_cards

class CardRecognitionTests(unittest.TestCase):
    def test_all_reference_images_return_reviewable_candidates(self):
        shots=sorted((ROOT/"docs"/"reference-screenshots").glob("*"))
        self.assertEqual(len(shots),5)
        for shot in shots:
            result=detect_cards(shot)
            self.assertGreater(result["summary"]["candidate_cards"],0,shot.name)
            self.assertTrue(result["summary"]["requires_manual_review"])
            self.assertTrue(all(c["status"]=="needs_review" for c in result["cards"]))

    def test_exact_suit_is_not_guessed(self):
        shot=ROOT/"docs"/"reference-screenshots"/"screen-01.jpg"
        result=detect_cards(shot)
        self.assertTrue(all(c["exact_suit"] is None for c in result["cards"]))

if __name__=="__main__": unittest.main()
