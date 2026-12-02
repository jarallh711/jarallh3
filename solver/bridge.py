"""Bridge: screenshot reading (vision/board_reader.py) -> PartialState (solver/search.py).

The reader reports what is visible.  Everything it cannot see (face-down cards,
stock, cards under the visible waste fan) stays *unknown* - nothing is guessed.
Consistency checks run before any plan is produced:
  * duplicate / impossible cards, face-up runs that are not alternating descending,
  * 52 = visible + hidden slots,
  * low-confidence glyph readings (status needs_review) block planning unless the
    caller explicitly accepts them or supplies corrections.
"""
from __future__ import annotations
import json
from dataclasses import dataclass, field
from pathlib import Path

try:
    from search import PartialState, cid, cname, val, suit
    from game_state import SUITS, RANKS
except ImportError:                       # pragma: no cover
    from .search import PartialState, cid, cname, val, suit
    from .game_state import SUITS, RANKS

SYMBOL = {"♣": "clubs", "♦": "diamonds", "♥": "hearts", "♠": "spades"}
FOUNDATION_SLOT_SUITS = ("clubs", "spades", "hearts", "diamonds")   # order of the placeholders in this app


def parse_code(code: str):
    """'10♠' -> ('10', 'spades')"""
    return code[:-1].upper(), SYMBOL[code[-1]]


@dataclass
class BridgeReport:
    issues: list = field(default_factory=list)
    needs_review: list = field(default_factory=list)      # [(where, text)]
    notes: list = field(default_factory=list)

    @property
    def reliable(self):
        return not self.issues and not self.needs_review

    def to_dict(self):
        return {"reliable": self.reliable, "issues": self.issues,
                "needs_review": [{"where": w, "reading": t} for w, t in self.needs_review],
                "notes": self.notes}


def apply_corrections(reading: dict, corrections: dict | None):
    """corrections = {"tableau": {"col:idx": "8♣"}, "waste": {"i": "9♦"}, "foundation": {"slot": "2♣"},
                      "face_down": {"col": n}}   (all indices 0-based)"""
    if not corrections:
        return reading
    def mk(code):
        r, s = parse_code(code)
        return {"rank": r, "suit": s, "rank_confidence": 1.0, "suit_confidence": 1.0, "status": "ok", "corrected": True}
    for key, code in corrections.get("tableau", {}).items():
        c, i = map(int, key.split(":"))
        reading["tableau"][c]["face_up"][i].update(mk(code))
    for key, code in corrections.get("waste", {}).items():
        reading["waste"][int(key)].update(mk(code))
    for key, code in corrections.get("foundation", {}).items():
        f = reading["foundations"][int(key)]
        f["top"] = (f["top"] or {}) | mk(code)
    for key, n in corrections.get("face_down", {}).items():
        reading["tableau"][int(key)]["face_down"] = int(n)
    return reading


def reading_to_partial(reading: dict, draw_count=3, waste_total=None, corrections=None):
    reading = apply_corrections(json.loads(json.dumps(reading)), corrections)
    rep = BridgeReport()

    def card_id(c, where):
        if c["status"] != "ok":
            rep.needs_review.append((where, f"{c['rank']}/{c['suit']} (rank {c['rank_confidence']}, suit {c['suit_confidence']})"))
        if c["rank"] is None or c["suit"] is None:
            rep.issues.append(f"{where}: unreadable card")
            return None
        return cid(c["rank"], c["suit"])

    up, down = [], []
    for col in reading["tableau"]:
        ids = []
        for k, c in enumerate(col["face_up"]):
            x = card_id(c, f"column {col['column'] + 1}, card {k + 1}")
            if x is not None:
                ids.append(x)
        up.append(ids); down.append(col["face_down"])

    found = [0, 0, 0, 0]
    for f in reading["foundations"]:
        c = f["top"]
        if not c:
            continue
        x = card_id(c, f"foundation slot {f['slot'] + 1}")
        if x is None:
            continue
        s = suit(x)
        if SUITS[s] != FOUNDATION_SLOT_SUITS[f["slot"]]:
            rep.issues.append(f"foundation slot {f['slot'] + 1} holds {SUITS[s]}, expected {FOUNDATION_SLOT_SUITS[f['slot']]}")
        if found[s]:
            rep.issues.append(f"two foundation piles read as {SUITS[s]}")
        found[s] = val(x)

    waste_vis = []
    for i, c in enumerate(reading["waste"]):
        x = card_id(c, f"waste card {i + 1}")
        if x is not None:
            waste_vis.append(x)

    p = PartialState(up, down, tuple(found), waste_vis, 0, 0, draw_count)
    unknown, hidden_tab = len(p.unknown()), sum(down)
    rem = unknown - hidden_tab
    if rem < 0:
        rep.issues.append(f"more face-down cards ({hidden_tab}) than unseen cards ({unknown})")
        rem = 0
    if reading["stock_present"]:
        wh = max(0, (waste_total or 0) - len(waste_vis)) if waste_total else 0
        wh = min(wh, rem)
        p.waste_hidden, p.stock_count = wh, rem - wh
        if waste_total is None and waste_vis:
            rep.notes.append("stock present and waste fan visible: assumed no hidden cards under the fan "
                             "(pass --waste-total N if more cards were drawn)")
    else:
        p.waste_hidden, p.stock_count = rem, 0
        if rem:
            rep.notes.append(f"stock empty: {rem} unseen cards assumed to lie under the visible waste fan")
    rep.issues.extend(p.check())
    return p, rep


def partial_summary(p: PartialState):
    return {"face_down": p.down_counts, "face_up": [[cname(c) for c in u] for u in p.up],
            "foundation_counts": dict(zip(SUITS, p.found)),
            "waste_visible": [cname(c) for c in p.waste_visible],
            "waste_hidden": p.waste_hidden, "stock": p.stock_count,
            "unseen_cards": len(p.unknown())}
