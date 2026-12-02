#!/usr/bin/env python3
"""Build vision/templates.npz from manually labelled screenshots.

Default training set: screen-01 only.  screen-04 (near-duplicate) and screen-05
(different deal, different scale) stay held out so tests measure generalisation.
"""
import json, sys, argparse
from pathlib import Path
import cv2
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "vision"))
import board_reader as br   # noqa: E402
import glyphs               # noqa: E402

SUIT_CODE = {"♣": "clubs", "♦": "diamonds", "♥": "hearts", "♠": "spades"}


def parse(code):
    return code[:-1], SUIT_CODE[code[-1]]


def labelled_slots(label):
    """-> dict slot_key -> (rank, suit, variant)"""
    out = {}
    for ci, col in enumerate(label["tableau"]):
        for k, code in enumerate(col):
            r, s = parse(code)
            out[("tableau", ci, k)] = (r, s, "full" if k == len(col) - 1 else "strip")
    for si, code in enumerate(label["foundations"]):
        if code:
            r, s = parse(code)
            out[("foundation", si)] = (r, s, "full")
    for i, code in enumerate(label["waste"]):
        r, s = parse(code)
        out[("waste", i)] = (r, s, "full")
    return out


def collect(names):
    ex_r, ex_s = {}, {}
    for name in names:
        img = cv2.imread(str(ROOT / "docs" / "reference-screenshots" / name))
        label = json.loads((ROOT / "docs" / "labels" / (Path(name).stem + ".json")).read_text(encoding="utf-8"))
        lay, cols, top, slots = br.extract_slots(img)
        for key, (r, s, var) in labelled_slots(label).items():
            if key not in slots:
                raise SystemExit(f"{name}: slot {key} not found by the reader")
            rg, sg = slots[key]["rank_g"], slots[key]["suit_g"]
            ex_r.setdefault((r, var), []).append(rg)
            ex_s.setdefault((s, var), []).append(sg)
    return ex_r, ex_s


def build(names, out):
    ex_r, ex_s = collect(names)
    data = {}
    for (r, var), gs in ex_r.items():
        data[f"rank|{r}|{var}"] = np.mean([g["img"] for g in gs], axis=0)
        data[f"rank|{r}|{var}|aspect"] = np.array(np.mean([g["aspect"] for g in gs]))
    for (s, var), gs in ex_s.items():
        data[f"suit|{s}|{var}"] = np.mean([g["img"] for g in gs], axis=0)
        data[f"suit|{s}|{var}|aspect"] = np.array(np.mean([g["aspect"] for g in gs]))
    np.savez(out, **data)
    return data


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--train", nargs="+", default=["screen-01.jpg"])
    ap.add_argument("--out", default=str(ROOT / "vision" / "templates.npz"))
    a = ap.parse_args()
    d = build(a.train, a.out)
    print(f"wrote {a.out}: {len(d)//2} templates from {a.train}")
