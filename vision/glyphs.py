"""Rank / suit glyph classification by template matching.

Templates are built from *manually labelled* reference screenshots
(docs/labels/*.json -> scripts/build_glyph_templates.py -> vision/templates.npz).
Matching is scale-invariant (tight bounding box, resized), so screenshots of other
widths can be read, but accuracy has only been measured on the labelled set -
see tests/test_board_reader.py.
"""
from __future__ import annotations
from pathlib import Path
import cv2
import numpy as np

RANK_SIZE = (20, 28)     # (w, h)
SUIT_SIZE = (24, 24)
RANKS = ("A", "2", "3", "4", "5", "6", "7", "8", "9", "10", "J", "Q", "K")
SUITS = ("clubs", "diamonds", "hearts", "spades")
RED_SUITS = ("diamonds", "hearts")
BLACK_SUITS = ("clubs", "spades")
TEMPLATE_PATH = Path(__file__).resolve().parent / "templates.npz"


def ink_masks(patch_bgr, white=255.0):
    """Return (ink_mask, red_pixels, ink_pixels) for a BGR patch."""
    hsv = cv2.cvtColor(patch_bgr, cv2.COLOR_BGR2HSV)
    h, s, v = (hsv[:, :, i].astype(np.int16) for i in range(3))
    black = (v < 0.45 * white) & (s < 200)
    red = ((h < 12) | (h > 165)) & (s > 90) & (v > 0.35 * white)
    return (black | red), int(red.sum()), int((black | red).sum())


def tight_crop(mask, min_area=8):
    """Crop a binary mask to the union bbox of its sufficiently large components."""
    m8 = mask.astype(np.uint8)
    n, _, stats, _ = cv2.connectedComponentsWithStats(m8, 8)
    boxes = [(x, y, w, h) for x, y, w, h, a in stats[1:] if a >= min_area]
    if not boxes:
        return None
    x0 = min(b[0] for b in boxes); y0 = min(b[1] for b in boxes)
    x1 = max(b[0] + b[2] for b in boxes); y1 = max(b[1] + b[3] for b in boxes)
    return m8[y0:y1, x0:x1]


def feature(mask, size):
    """Normalised glyph image + aspect ratio, or None if empty."""
    crop = tight_crop(mask)
    if crop is None or crop.shape[0] < 5 or crop.shape[1] < 3:
        return None
    aspect = crop.shape[1] / crop.shape[0]
    img = cv2.resize(crop.astype(np.float32), size, interpolation=cv2.INTER_AREA)
    img = cv2.GaussianBlur(img, (3, 3), 0.8)
    return img, float(aspect)


def read_patch(patch_bgr, size, white=255.0):
    mask, red_n, ink_n = ink_masks(patch_bgr, white)
    f = feature(mask, size)
    if f is None:
        return None
    img, aspect = f
    return {"img": img, "aspect": aspect, "red_fraction": red_n / max(ink_n, 1)}


class GlyphClassifier:
    """Variants: "strip" (partly covered by the next card) and "full" (unobstructed)."""

    def __init__(self, path=TEMPLATE_PATH):
        data = np.load(str(path))
        self.rank_t, self.suit_t = {}, {}
        for key in data.files:
            parts = key.split("|")
            if len(parts) == 3:
                kind, label, var = parts
                asp = float(data[key + "|aspect"])
                (self.rank_t if kind == "rank" else self.suit_t).setdefault(label, []).append((data[key], asp))

    @staticmethod
    def _score(dists):
        order = sorted(dists.items(), key=lambda kv: kv[1])
        best, d1 = order[0]
        d2 = order[1][1] if len(order) > 1 else d1 * 2 + 1e-6
        conf = max(0.0, min(1.0, (d2 - d1) / (d2 + 1e-6) * 2.0))
        return best, conf, order

    @staticmethod
    def _dist(g, templates, w_aspect):
        return min(float(np.sqrt(np.mean((g["img"] - t) ** 2))) + w_aspect * abs(g["aspect"] - asp)
                   for t, asp in templates)

    def rank(self, g):
        if g is None:
            return None, 0.0, []
        return self._score({r: self._dist(g, ts, 0.35) for r, ts in self.rank_t.items()})

    def suit(self, g):
        if g is None:
            return None, 0.0, []
        rf = g["red_fraction"]
        cands = RED_SUITS if rf > 0.5 else BLACK_SUITS
        best, conf, order = self._score({s: self._dist(g, self.suit_t[s], 0.3)
                                         for s in cands if s in self.suit_t})
        if 0.2 < rf < 0.8:
            conf *= 0.5
        return best, conf, order
