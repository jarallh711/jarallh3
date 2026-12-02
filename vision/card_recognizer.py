#!/usr/bin/env python3
"""Experimental card-corner reader for Klondike screenshots.

Rank OCR uses Tesseract when installed. Suit is estimated from the color and
binary shape of the corner glyph. Every result includes confidence/status;
low-confidence output must be reviewed and must never drive auto-play.
"""
from __future__ import annotations
import argparse, json, shutil
from pathlib import Path
import cv2
import numpy as np

RANKS = set("A23456789TJQK")

def _ocr_rank(crop):
    try:
        import pytesseract
        if shutil.which("tesseract") is None:
            return None, 0.0, "tesseract executable not found"
        gray = cv2.cvtColor(crop, cv2.COLOR_BGR2GRAY) if crop.ndim == 3 else crop
        gray = cv2.resize(gray, None, fx=4, fy=4, interpolation=cv2.INTER_CUBIC)
        gray = cv2.GaussianBlur(gray, (3,3), 0)
        _, bw = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        cfg = "--psm 10 -c tessedit_char_whitelist=A23456789TJQK"
        data = pytesseract.image_to_data(bw, config=cfg, output_type=pytesseract.Output.DICT)
        candidates = []
        for txt, conf in zip(data["text"], data["conf"]):
            txt = txt.strip().upper().replace("10", "T")
            if txt in RANKS:
                candidates.append((txt, max(0.0, float(conf))/100.0))
        if candidates:
            return max(candidates, key=lambda x:x[1])[0], max(candidates,key=lambda x:x[1])[1], None
        raw = pytesseract.image_to_string(bw, config=cfg).strip().upper().replace("10","T")
        raw = next((c for c in raw if c in RANKS), None)
        return raw, (0.35 if raw else 0.0), None
    except ImportError:
        return None, 0.0, "install pytesseract and the Tesseract OCR engine"
    except Exception as exc:
        return None, 0.0, f"OCR error: {type(exc).__name__}"

def _corner_patch(image, box):
    x,y,w,h = box
    # Card corner index: top-left rank/suit area, scaled to card dimensions.
    xa, ya = x + int(.025*w), y + int(.015*h)
    xb, yb = x + int(.34*w), y + int(.27*h)
    xa=max(0,xa); ya=max(0,ya); xb=min(image.shape[1],xb); yb=min(image.shape[0],yb)
    return image[ya:yb, xa:xb]

def _suit_guess(patch):
    if patch.size == 0:
        return None, 0.0, "empty corner crop"
    hsv=cv2.cvtColor(patch,cv2.COLOR_BGR2HSV)
    # Red cards have hue near 0/180; black cards have low value.
    red=((hsv[:,:,0] < 12) | (hsv[:,:,0] > 168)) & (hsv[:,:,1] > 70) & (hsv[:,:,2] > 70)
    dark=(hsv[:,:,2] < 105)
    red_n=int(red.sum()); dark_n=int(dark.sum())
    if max(red_n,dark_n) < 3:
        return None, 0.0, "suit color not clear"
    # Color distinguishes red/black only. Shape classifier is intentionally
    # conservative because small compressed glyphs can confuse heart/diamond
    # and club/spade. Return family, not an invented exact suit.
    if red_n > dark_n:
        return "red-suit", min(.75, red_n/(red_n+dark_n+1)), "heart/diamond requires shape validation"
    return "black-suit", min(.75, dark_n/(red_n+dark_n+1)), "spade/club requires shape validation"

def recognize_card(image, box):
    patch=_corner_patch(image,box)
    rank, rank_conf, rank_note=_ocr_rank(patch)
    family, suit_conf, suit_note=_suit_guess(patch)
    return {
      "bbox":{"x":int(box[0]),"y":int(box[1]),"width":int(box[2]),"height":int(box[3])},
      "rank":rank, "rank_confidence":round(rank_conf,3),
      "suit_family":family, "suit_confidence":round(suit_conf,3),
      "exact_suit":None, "status":"needs_review",
      "notes":[n for n in (rank_note,suit_note) if n]
    }

def detect_cards(path):
    image=cv2.imread(str(path))
    if image is None: raise ValueError(f"Cannot read image: {path}")
    h,w=image.shape[:2]
    hsv=cv2.cvtColor(image,cv2.COLOR_BGR2HSV)
    mask=cv2.inRange(hsv,np.array([0,0,130]),np.array([180,170,255]))
    n,_,stats,_=cv2.connectedComponentsWithStats(mask,8)
    boxes=[]
    for x,y,bw,bh,area in stats[1:]:
        x,y,bw,bh,area=map(int,(x,y,bw,bh,area))
        if w*.055 <= bw <= w*.22 and bh >= h*.045 and area >= 900 and bh/max(bw,1) >= .45:
            boxes.append((x,y,bw,bh))
    boxes.sort(key=lambda b:(b[0],b[1]))
    cards=[recognize_card(image,b) for b in boxes]
    return {
      "image":str(path), "image_size":{"width":w,"height":h},
      "engine":"corner-ocr-prototype-v1",
      "cards":cards,
      "summary":{"candidate_cards":len(cards),
        "rank_read":sum(c["rank"] is not None for c in cards),
        "exact_suit_read":sum(c["exact_suit"] is not None for c in cards),
        "requires_manual_review":True},
      "safety":"Do not use these predictions to execute moves. Exact rank/suit recognition needs labelled validation."
    }

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("image"); ap.add_argument("--output")
    args=ap.parse_args()
    result=detect_cards(args.image)
    out=json.dumps(result,ensure_ascii=False,indent=2)
    if args.output: Path(args.output).write_text(out+"\n",encoding="utf-8")
    print(out)
if __name__=="__main__": main()
