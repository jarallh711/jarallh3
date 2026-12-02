import sys, random, unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
for sub in ("vision", "solver"): sys.path.insert(0, str(ROOT / sub))
import board_reader as br, bridge, search as S, executor_support as X

class Executor(unittest.TestCase):
    def setUp(self):
        self.r = br.read_board(ROOT / "docs/reference-screenshots/screen-05.jpg")
        self.p, _ = bridge.reading_to_partial(self.r)
        self.ref = self.p.sample(random.Random(0))

    def test_targets_inside_image(self):
        t = X.move_targets(self.r, ("t2f", 3), self.p)
        W, H = self.r["image_size"]["width"], self.r["image_size"]["height"]
        for x, y in (t["from"], t["to"]):
            self.assertTrue(0 <= x <= W and 0 <= y <= H)

    def test_verify_reveal_and_failure(self):
        after = S.PartialState([list(u) for u in self.p.up], list(self.p.down_counts), (0, 0, 0, 1), [], 0, self.p.stock_count, 3)
        after.down_counts[3] -= 1; after.up[3] = [5]
        self.assertTrue(X.verify_after_move(self.p, ("t2f", 3), after, self.ref)[0])
        self.assertFalse(X.verify_after_move(self.p, ("t2f", 3), self.p, self.ref)[0])

if __name__ == "__main__": unittest.main()
