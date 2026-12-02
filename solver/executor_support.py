"""Support for the Android executor: tap coordinates for a move and post-move verification.

Nothing here taps.  The Android side asks for ``move_targets`` (pixel points on the
screenshot it just captured), shows them to the user, taps only after approval, then
re-captures and calls ``verify_after_move``.
"""
from __future__ import annotations
try:
    from search import PartialState, _apply_visible, _reveals, suit, cname
    from bridge import FOUNDATION_SLOT_SUITS
    from game_state import SUITS
except ImportError:                       # pragma: no cover
    from .search import PartialState, _apply_visible, _reveals, suit, cname
    from .bridge import FOUNDATION_SLOT_SUITS
    from .game_state import SUITS


def _centre(b): return [b[0] + b[2] / 2, b[1] + b[3] / 2]


def move_targets(reading: dict, move: tuple, partial: PartialState):
    """-> {"from": [x, y], "to": [x, y]} in screenshot pixels (valid for *this* screenshot only)."""
    lay, xs = reading["layout"], reading["columns_x"]
    w, ch = lay["card_w"], lay["card_h"]
    slot_c = lambda col: [xs[col] + w / 2, lay["tableau_y"] + ch / 2]
    top_row_y = lay["top_y"] + ch / 2
    def col_top(c):
        ups = reading["tableau"][c]["face_up"]
        return _centre(ups[-1]["bbox"]) if ups else slot_c(c)
    t = move[0]
    if t == "t2t":
        _, src, k, dst = move
        return {"from": _centre(reading["tableau"][src]["face_up"][k]["bbox"]), "to": col_top(dst)}
    if t == "t2f":
        c = partial.up[move[1]][-1]
        slot = FOUNDATION_SLOT_SUITS.index(SUITS[suit(c)])
        return {"from": col_top(move[1]), "to": [xs[slot] + w / 2, top_row_y]}
    if t in ("w2t", "w2f"):
        src = _centre(reading["waste"][-1]["bbox"])
        if t == "w2t":
            return {"from": src, "to": col_top(move[1])}
        c = partial.waste_visible[-1]
        slot = FOUNDATION_SLOT_SUITS.index(SUITS[suit(c)])
        return {"from": src, "to": [xs[slot] + w / 2, top_row_y]}
    stock = [xs[6] + w / 2, top_row_y]            # draw / recycle: single tap on the stock slot
    return {"from": stock, "to": stock}


def verify_after_move(before: PartialState, move: tuple, after: PartialState, ref_state):
    """Compare the freshly read board with what the move should have produced.
    ref_state: any sample of ``before`` (only visible cards are used). Returns (ok, reason)."""
    t = move[0]
    if t in ("draw", "recycle"):
        same = (after.up == before.up and after.found == before.found and after.down_counts == before.down_counts)
        if not same:
            return False, "tableau/foundation changed unexpectedly"
        if t == "draw" and after.waste_visible == before.waste_visible:
            return False, "waste did not change after the draw"
        return True, ""
    if not _reveals(ref_state, move):
        exp = _apply_visible(before, move, ref_state)
        ok = (exp.up == after.up and exp.found == after.found and exp.down_counts == after.down_counts
              and exp.waste_visible == after.waste_visible)
        return ok, "" if ok else "board differs from the expected result"
    src = move[1]
    if after.down_counts[src] != before.down_counts[src] - 1:
        return False, f"column {src + 1}: face-down count did not drop by one"
    for c in range(7):
        if c != src and (after.down_counts[c] != before.down_counts[c]):
            return False, f"column {c + 1}: unexpected face-down change"
    return True, ""
