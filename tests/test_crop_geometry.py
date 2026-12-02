"""Offline check of overlap geometry; does not execute Android recognizer."""
import json
from pathlib import Path
from unittest import TestCase, main

DATA = json.loads(Path(__file__).with_name("fixture.json").read_text())

def legacy_bottom(y, h):
    return y + round(0.28 * h)

def bounded_bottom(y, h, next_y, margin=2):
    return min(legacy_bottom(y, h), next_y - margin)

class OverlapGeometry(TestCase):
    def test_legacy_crop_crosses_annotated_boundary(self):
        rows = DATA["cards"]
        h = DATA["card_height_px"]
        for a, b in zip(rows, rows[1:]):
            with self.subTest(card=a["rank"]+a["suit"]):
                self.assertGreater(legacy_bottom(a["top_y_px"], h), b["top_y_px"])

    def test_bounded_crop_stays_inside_visible_strip(self):
        rows = DATA["cards"]
        h = DATA["card_height_px"]
        for a, b in zip(rows, rows[1:]):
            y, next_y = a["top_y_px"], b["top_y_px"]
            with self.subTest(card=a["rank"]+a["suit"]):
                bottom = bounded_bottom(y, h, next_y)
                self.assertLess(bottom, next_y)
                self.assertGreaterEqual(bottom - y, 12)

if __name__ == "__main__":
    main()
