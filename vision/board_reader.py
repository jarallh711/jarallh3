#!/usr/bin/env python3
"""Screenshot -> structured board reading (geometry + per-card glyph reading).

Pipeline
  1. adaptive card masks (white faces / teal backs; works on dimmed tutorial shots)
  2. layout: top band (foundations, waste fan, stock) and tableau band, 7-column grid
  3. per column: count face-down stripes, segment face-up strips by rank-glyph rows
  4. per card: rank + exact suit via glyph templates (vision/glyphs.py)

Every card carries confidences and a status.  Output feeds solver/bridge.py.
This is still an experimental reader: validate against labelled screenshots
(tests/test_board_reader.py) before letting anything drive taps.
"""
from __future__ import annotations
import argparse, json, sys
from pathlib import Path
import cv2
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import glyphs  # noqa: E402

CARD_ASPECT = 1.445          # height / width measured on the reference game
GRID_COLS = 7


class BoardReadError(ValueError):
    """The screenshot cannot be read reliably (overlay, unknown layout...)."""


# --------------------------------------------------------------------- masks
class Masks:
    def __init__(self, img):
        self.img = img
        self.hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
        h, s, v = (self.hsv[:, :, i].astype(np.int16) for i in range(3))
        H, W = v.shape
        band = (slice(int(.25 * H), int(.75 * H)), slice(0, W))
        low_s = s[band] < 40
        vv = v[band][low_s]
        # brightest "paper white" level; ~254 normally, ~128 on dimmed tutorial shots
        self.white = float(np.percentile(vv, 97)) if vv.size > 200 else 255.0
        # tutorial / dialog overlays dim part of the board: gray "paper" pixels appear
        b = (slice(int(.25 * H), int(.8 * H)), slice(0, W))
        sb, vb = s[b], v[b]
        white_n = int(((sb < 40) & (vb >= 215)).sum())
        gray_n = int(((sb < 40) & (vb >= 95) & (vb <= 165)).sum())
        self.overlay_ratio = gray_n / max(white_n, 1)
        self.overlay = self.overlay_ratio > 0.3
        self.dim = self.white < 200 or self.overlay
        face = (s <= 70) & (v >= 0.6 * self.white)
        back = (h >= 88) & (h <= 108) & (s >= 150) & (v >= 0.45 * self.white)
        self.face, self.back = face, back
        self.card = face | back
        # vertical closing fills the big centre pip so a card reads as one solid run
        k = max(15, int(0.11 * W))
        self.card_closed = cv2.morphologyEx(self.card.astype(np.uint8), cv2.MORPH_CLOSE,
                                            np.ones((k, 1), np.uint8)).astype(bool)
        # ink: black glyphs or red glyphs, relative to the white level
        black = v < 0.45 * self.white
        red = ((h < 12) | (h > 165)) & (s > 90) & (v > 0.35 * self.white)
        self.black, self.red = black, red
        self.ink = black | red


def _runs(flags, min_len=1, max_gap=0):
    """Runs of True in a 1-D boolean array -> list of (start, end_inclusive)."""
    idx = np.flatnonzero(flags)
    if idx.size == 0:
        return []
    out, s, p = [], int(idx[0]), int(idx[0])
    for i in idx[1:]:
        i = int(i)
        if i - p > max_gap + 1:
            if p - s + 1 >= min_len:
                out.append((s, p))
            s = i
        p = i
    if p - s + 1 >= min_len:
        out.append((s, p))
    return out


# -------------------------------------------------------------------- layout
def find_layout(m: Masks):
    if m.overlay:
        raise BoardReadError("dimmed overlay detected (tutorial/dialog); close it and take a fresh screenshot "
                             "/ تم اكتشاف طبقة تعتيم (شرح أو نافذة)، أغلقها والتقط لقطة جديدة")
    H, W = m.card.shape
    occ = m.card.sum(axis=1) / W
    rows = occ > 0.03
    rows[: int(.2 * H)] = False
    runs = _runs(rows, min_len=20, max_gap=12)
    if len(runs) < 2:
        raise ValueError("could not find top band and tableau band")
    top, tab = runs[0], runs[1]

    # card width/left edges: scan several rows below the rounded corners
    runs_all = []
    for r in range(tab[0] + 10, min(tab[0] + 50, H)):
        for a, b in _runs(m.card_closed[r], min_len=int(.05 * W), max_gap=3):
            runs_all.append((a, b))
    if not runs_all:
        raise BoardReadError("no tableau columns detected")
    w = float(np.percentile([b - a + 1 for a, b in runs_all], 85))
    cand = sorted(a for a, b in runs_all if (b - a + 1) >= 0.9 * w)
    lefts = []
    for a in cand:
        if lefts and a - lefts[-1][-1] <= 6:
            lefts[-1].append(a)
        else:
            lefts.append([a])
    lefts = [float(np.median(g)) for g in lefts]
    if len(lefts) >= 2:
        diffs = sorted(b - a for a, b in zip(lefts, lefts[1:]))
        ok = [d for d in diffs if d >= .95 * w]
        pitch = float(min(ok)) if ok else 1.07 * w
    else:
        pitch = 1.07 * w
    x_sym = (W - (GRID_COLS - 1) * pitch - w) / 2.0
    est = []
    for a in lefts:
        k = int(round((a - x_sym) / pitch))
        est.append(a - k * pitch)
    x0 = float(np.median(est)) if est else x_sym
    card_h = w * CARD_ASPECT
    return {
        "width": W, "height": H,
        "card_w": w, "card_h": card_h, "pitch": pitch, "x0": x0,
        "top_y": float(top[0]), "tableau_y": float(tab[0]),
        "tableau_bottom": float(tab[1]),
        "columns_x": [x0 + i * pitch for i in range(GRID_COLS)],
        "dim_overlay": m.dim,
    }


# ---------------------------------------------------------------- tableau
def _ink_rows(m: Masks, x0, x1, y0, y1):
    sub = m.ink[y0:y1, x0:x1]
    return sub.sum(axis=1)


def read_column(m: Masks, lay, col):
    """Return dict(n_down, strips=[(top_y,vis_h)], y_end) for one column."""
    W = lay["width"]; w = lay["card_w"]; ch = lay["card_h"]
    x = int(round(lay["columns_x"][col]))
    xa, xb = max(0, x + int(.08 * w)), min(W, x + int(.92 * w))
    y_start = int(lay["tableau_y"]) - 2
    H = m.card.shape[0]
    frac = m.card_closed[y_start:H, xa:xb].mean(axis=1)
    present = frac > 0.45
    runs = _runs(present, min_len=6, max_gap=10)
    if not runs or runs[0][0] > 12:
        return {"x": x, "empty": True, "n_down": 0, "strips": [], "y_end": None}
    y_end = y_start + runs[0][1]
    # face-down stripes: teal rows
    teal = m.back[y_start:y_end + 1, xa:xb].mean(axis=1) > 0.5
    stripes = _runs(teal, min_len=3, max_gap=1)
    n_down = len(stripes)
    up_start = y_start + (stripes[-1][1] + 1 if stripes else 0)
    # skip the light border between last stripe and first face-up card
    # face-up strips: rank glyph rows in the left band
    rx0, rx1 = x + int(.05 * w), x + int(.38 * w)
    rows = _ink_rows(m, rx0, rx1, up_start, y_end + 1) >= 2
    clusters = _runs(rows, min_len=6, max_gap=3)
    last_top = y_end - ch
    clusters = [(a + up_start, b + up_start) for a, b in clusters
                if a + up_start < last_top + 0.28 * ch]
    return {"x": x, "empty": False, "n_down": n_down, "stripe_rows": [(a + y_start, b + y_start) for a, b in stripes],
            "up_start": up_start, "y_end": y_end, "last_top": last_top,
            "rank_clusters": clusters}


def read_tableau(m: Masks, lay):
    cols = []
    for c in range(GRID_COLS):
        info = read_column(m, lay, c)
        cards = []
        if not info["empty"]:
            cl = info["rank_clusters"]
            for i, (a, b) in enumerate(cl):
                # glyph rows a..b; card top is a few pixels above the glyph
                cards.append({"glyph_rows": (a, b)})
            info["n_up"] = len(cl)
        else:
            info["n_up"] = 0
        info["cards"] = cards
        cols.append(info)
    return cols


# ------------------------------------------------------------------ top band
def _present_cols(m: Masks, y0, y1, x0, x1, frac=0.6):
    x0, x1 = max(0, int(x0)), min(m.card.shape[1], int(x1))
    return m.card[int(y0):int(y1), x0:x1].mean(axis=0) > frac


def read_top_band(m: Masks, lay):
    w = lay["card_w"]; ch = lay["card_h"]
    y0 = int(lay["top_y"])
    ya, yb = y0 + 6, y0 + int(ch) - 6
    found = []
    for k in range(4):
        x = int(round(lay["columns_x"][k]))
        pres = _present_cols(m, ya, yb, x + .1 * w, x + .9 * w)
        found.append({"slot": k, "x": x, "present": bool(pres.mean() > 0.6)})
    stock_x = int(round(lay["columns_x"][6]))
    sp = _present_cols(m, ya, yb, stock_x + .1 * w, stock_x + .9 * w, 0.5)
    sback = m.back[ya:yb, int(stock_x + .1 * w):int(stock_x + .9 * w)].mean()
    stock_present = bool(sp.mean() > 0.5 and sback > 0.25)
    # waste fan: grid columns 4..5 (+ a little left of col 4 for the fan overhang)
    wx0 = lay["columns_x"][3] + w + 4
    wx1 = lay["columns_x"][6] - .02 * w
    pres = _present_cols(m, ya, yb, wx0, wx1, 0.6)
    wr = _runs(pres, min_len=int(.25 * w), max_gap=int(.1 * w))
    waste = None
    if wr:
        a, b = int(wx0) + wr[0][0], int(wx0) + wr[-1][1]
        waste = {"x0": a, "x1": b}
    return {"foundation_slots": found, "stock_present": stock_present, "waste_span": waste,
            "y": y0, "card_h": ch}


# ------------------------------------------------------------ glyph patches
def _rank_patch(m: Masks, lay, card_left, a, b):
    w = lay["card_w"]
    x0, x1 = int(card_left + .04 * w), int(card_left + .40 * w)
    return m.img[max(0, a - 2):b + 3, x0:x1]


def _suit_patch_topright(m: Masks, lay, card_left, a, b):
    w = lay["card_w"]
    x0, x1 = int(card_left + .52 * w), int(card_left + .98 * w)
    return m.img[max(0, a - 5):b + 6, x0:x1]


def _suit_patch_bottomleft(m: Masks, lay, card_left, top_y):
    w, ch = lay["card_w"], lay["card_h"]
    x0, x1 = int(card_left + .04 * w), int(card_left + .38 * w)
    return m.img[int(top_y + .72 * ch):int(top_y + ch - 4), x0:x1]


def _first_cluster_rows(m: Masks, lay, card_left, top_y):
    """Rows of the rank glyph of a full card whose top-left is (card_left, top_y)."""
    w, ch = lay["card_w"], lay["card_h"]
    x0, x1 = int(card_left + .05 * w), int(card_left + .38 * w)
    y0, y1 = int(top_y + 3), int(top_y + .30 * ch)
    rows = m.ink[y0:y1, x0:x1].sum(axis=1) >= 2
    cl = _runs(rows, min_len=6, max_gap=3)
    return (cl[0][0] + y0, cl[0][1] + y0) if cl else None


def extract_slots(img):
    """Locate every card corner and return glyph features per slot.

    Returns (layout, masks, slots) where slots maps
      ("tableau", col, k) / ("foundation", slot) / ("waste", i)  ->  dict(rank_g, suit_g, bbox)
    plus structural info (face-down counts, stock presence)."""
    m = Masks(img)
    lay = find_layout(m)
    cols = read_tableau(m, lay)
    top = read_top_band(m, lay)
    w, ch = lay["card_w"], lay["card_h"]
    slots = {}

    for ci, info in enumerate(cols):
        if info["empty"]:
            continue
        x = lay["columns_x"][ci]
        for k, (a, b) in enumerate(info["rank_clusters"]):
            rg = glyphs.read_patch(_rank_patch(m, lay, x, a, b), glyphs.RANK_SIZE, m.white)
            sg = glyphs.read_patch(_suit_patch_topright(m, lay, x, a, b), glyphs.SUIT_SIZE, m.white)
            slots[("tableau", ci, k)] = {"rank_g": rg, "suit_g": sg,
                                         "bbox": [int(x), int(a - 6), int(w), int(b - a + 12)]}

    for fs in top["foundation_slots"]:
        if not fs["present"]:
            continue
        x = fs["x"]
        rows = _first_cluster_rows(m, lay, x, top["y"])
        if rows is None:
            continue
        a, b = rows
        rg = glyphs.read_patch(_rank_patch(m, lay, x, a, b), glyphs.RANK_SIZE, m.white)
        sg = glyphs.read_patch(_suit_patch_topright(m, lay, x, a, b), glyphs.SUIT_SIZE, m.white)
        slots[("foundation", fs["slot"])] = {"rank_g": rg, "suit_g": sg,
                                             "bbox": [int(x), int(top["y"]), int(w), int(ch)]}

    ws = top["waste_span"]
    if ws:
        top_left = ws["x1"] - w + 1
        y0, y1 = int(top["y"] + 4), int(top["y"] + .27 * ch)
        xa, xb = int(ws["x0"]), int(top_left + .45 * w)
        colink = m.ink[y0:y1, xa:xb].sum(axis=0) >= 2
        cl = _runs(colink, min_len=int(.08 * w), max_gap=int(.09 * w))
        for i, (a, b) in enumerate(cl):
            gx0, gx1 = a + xa, b + xa
            card_left = gx0 - .045 * w
            rows = m.ink[y0:y1, gx0:gx1 + 1].sum(axis=1) >= 1
            rr = _runs(rows, min_len=5, max_gap=3)
            if not rr:
                continue
            ra, rb = rr[0][0] + y0, rr[-1][1] + y0
            rpatch = m.img[max(0, ra - 2):rb + 3, max(0, gx0 - 3):gx1 + 4]
            rg = glyphs.read_patch(rpatch, glyphs.RANK_SIZE, m.white)
            sg = glyphs.read_patch(_suit_patch_bottomleft(m, lay, card_left, top["y"]),
                                   glyphs.SUIT_SIZE, m.white)
            slots[("waste", i)] = {"rank_g": rg, "suit_g": sg,
                                   "bbox": [int(card_left), int(top["y"]), int(w), int(ch)]}
    return lay, cols, top, slots


# -------------------------------------------------------------------- reader
REVIEW_RANK_CONF = 0.12
REVIEW_SUIT_CONF = 0.12


def _card(clf, g_rank, g_suit, bbox):
    r, rc, _ = clf.rank(g_rank)
    s, sc, _ = clf.suit(g_suit)
    ok = r is not None and s is not None and rc >= REVIEW_RANK_CONF and sc >= REVIEW_SUIT_CONF
    return {"rank": r, "suit": s, "rank_confidence": round(rc, 3), "suit_confidence": round(sc, 3),
            "bbox": bbox, "status": "ok" if ok else "needs_review"}


def read_board(path, classifier=None):
    img = cv2.imread(str(path))
    if img is None:
        raise BoardReadError(f"cannot read image: {path}")
    clf = classifier or glyphs.GlyphClassifier()
    lay, cols, top, slots = extract_slots(img)
    issues = []

    tableau = []
    for ci, info in enumerate(cols):
        ups = [_card(clf, slots[("tableau", ci, k)]["rank_g"], slots[("tableau", ci, k)]["suit_g"],
                     slots[("tableau", ci, k)]["bbox"]) for k in range(info["n_up"])]
        tableau.append({"column": ci, "face_down": info["n_down"], "face_up": ups})

    foundations = []
    for fs in top["foundation_slots"]:
        key = ("foundation", fs["slot"])
        foundations.append({"slot": fs["slot"],
                            "top": _card(clf, slots[key]["rank_g"], slots[key]["suit_g"], slots[key]["bbox"])
                            if key in slots else None})

    waste = []
    i = 0
    while ("waste", i) in slots:
        s = slots[("waste", i)]
        waste.append(_card(clf, s["rank_g"], s["suit_g"], s["bbox"]))
        i += 1

    return {
        "image": str(path),
        "image_size": {"width": lay["width"], "height": lay["height"]},
        "layout": {k: (round(v, 1) if isinstance(v, float) else v) for k, v in lay.items() if k != "columns_x"},
        "columns_x": [round(x, 1) for x in lay["columns_x"]],
        "tableau": tableau,
        "foundations": foundations,
        "waste": waste,                      # left -> right, last = top card
        "stock_present": top["stock_present"],
        "issues": issues,
    }


def main():
    ap = argparse.ArgumentParser(description="Read a Klondike screenshot into a structured board")
    ap.add_argument("image"); ap.add_argument("--output")
    a = ap.parse_args()
    out = json.dumps(read_board(a.image), ensure_ascii=False, indent=2, default=str)
    if a.output:
        Path(a.output).write_text(out + "\n", encoding="utf-8")
    print(out)


if __name__ == "__main__":
    main()
