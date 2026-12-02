#!/usr/bin/env python3
"""Experimental Klondike screenshot geometry detector (rank/suit OCR not included)."""
from __future__ import annotations
import argparse, json
from pathlib import Path
import cv2
import numpy as np

def detect(image_path: str) -> dict:
    image = cv2.imread(str(image_path))
    if image is None:
        raise ValueError(f"Cannot read image: {image_path}")
    height, width = image.shape[:2]
    hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
    mask = cv2.inRange(hsv, np.array([0, 0, 130]), np.array([180, 170, 255]))
    count, _, stats, _ = cv2.connectedComponentsWithStats(mask, 8)
    regions = []
    for i in range(1, count):
        x, y, w, h, area = map(int, stats[i])
        if width*.055 <= w <= width*.22 and h >= height*.045 and area >= 900 and h/max(w,1) >= .45:
            regions.append({"x":x,"y":y,"width":w,"height":h,"area":area,"center_x":x+w/2})
    regions.sort(key=lambda r:(r["center_x"],r["y"]))
    groups=[]
    for r in regions:
        found=None
        for g in groups:
            gx0=min(v["x"] for v in g); gx1=max(v["x"]+v["width"] for v in g)
            rx0,rx1=r["x"],r["x"]+r["width"]
            overlap=max(0,min(gx1,rx1)-max(gx0,rx0))
            if overlap >= .35*min(gx1-gx0,rx1-rx0): found=g; break
        if found is None: groups.append([r])
        else: found.append(r)
    stacks=[]
    for g in groups:
        g.sort(key=lambda r:r["y"])
        x0=min(r["x"] for r in g); x1=max(r["x"]+r["width"] for r in g)
        y0=min(r["y"] for r in g); y1=max(r["y"]+r["height"] for r in g)
        stacks.append({"bbox":{"x":x0,"y":y0,"width":x1-x0,"height":y1-y0},
          "card_face_regions":[{k:r[k] for k in ("x","y","width","height")} for r in g],
          "visible_region_count":len(g)})
    stacks.sort(key=lambda s:s["bbox"]["x"])
    return {"image":str(image_path),"image_size":{"width":width,"height":height},
      "detector":"bright-card-components-v1","detected_face_regions":len(regions),"stacks":stacks,
      "tableau_candidates":[s for s in stacks if s["bbox"]["y"]>=height*.32],
      "normalized_stacks":[{"x":round(s["bbox"]["x"]/width,5),"y":round(s["bbox"]["y"]/height,5),
        "width":round(s["bbox"]["width"]/width,5),"height":round(s["bbox"]["height"]/height,5)} for s in stacks],
      "limitations":["Experimental geometry only; rank and suit are not recognized.",
        "Face-down cards are not detected as card faces.","Stack grouping and tableau classification are heuristic.",
        "Validate against manually labelled screenshots before auto-play."]}

def main():
    p=argparse.ArgumentParser(description=__doc__); p.add_argument("image"); p.add_argument("--output")
    a=p.parse_args(); result=detect(a.image); rendered=json.dumps(result,ensure_ascii=False,indent=2)
    if a.output: Path(a.output).write_text(rendered+"\n",encoding="utf-8")
    print(rendered)
if __name__=="__main__": main()
