import sys, json, unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
for sub in ("vision", "solver", "scripts"): sys.path.insert(0, str(ROOT / sub))
import board_reader as br, bridge
from build_glyph_templates import labelled_slots
SH = ROOT / "docs" / "reference-screenshots"

def compare(name, label_name):
    b = br.read_board(SH / name)
    lab = json.loads((ROOT / "docs" / "labels" / label_name).read_text(encoding="utf-8"))
    got = {}
    for col in b["tableau"]:
        for k, c in enumerate(col["face_up"]): got[("tableau", col["column"], k)] = c
    for f in b["foundations"]:
        if f["top"]: got[("foundation", f["slot"])] = f["top"]
    for i, c in enumerate(b["waste"]): got[("waste", i)] = c
    return b, lab, got, labelled_slots(lab)

class Reader(unittest.TestCase):
    def test_structure_matches_labels(self):
        for img, lab in (("screen-01.jpg", "screen-01.json"), ("screen-04.jpeg", "screen-04.json"), ("screen-05.jpg", "screen-05.json")):
            b, label, got, exp = compare(img, lab)
            self.assertEqual([c["face_down"] for c in b["tableau"]], label["face_down"], img)
            self.assertEqual(set(got), set(exp), img)
            self.assertEqual(b["stock_present"], label["stock_present"], img)

    def test_heldout_screen_is_exact(self):
        _, _, got, exp = compare("screen-05.jpg", "screen-05.json")
        for k, (r, s, _) in exp.items():
            self.assertEqual((got[k]["rank"], got[k]["suit"]), (r, s), k)

    def test_every_wrong_card_is_flagged(self):
        _, _, got, exp = compare("screen-04.jpeg", "screen-04.json")
        wrong = [k for k, (r, s, _) in exp.items() if (got[k]["rank"], got[k]["suit"]) != (r, s)]
        self.assertLessEqual(len(wrong), 2)
        for k in wrong: self.assertEqual(got[k]["status"], "needs_review", k)

    def test_dimmed_tutorial_is_refused(self):
        for n in ("screen-02.jpg", "screen-03.jpg"):
            with self.assertRaises(br.BoardReadError): br.read_board(SH / n)

class Bridge(unittest.TestCase):
    def test_fresh_deal_accounting(self):
        p, rep = bridge.reading_to_partial(br.read_board(SH / "screen-05.jpg"))
        self.assertEqual((sum(p.down_counts), p.stock_count, len(p.unknown())), (21, 24, 45))
        self.assertEqual(rep.issues, [])

    def test_corrections_fix_flagged_card(self):
        r = br.read_board(SH / "screen-04.jpeg")
        p, rep = bridge.reading_to_partial(r, corrections={"tableau": {"0:5": "8♣"}})
        self.assertFalse([w for w, _ in rep.needs_review if w == "column 1, card 6"])

if __name__ == "__main__": unittest.main()
