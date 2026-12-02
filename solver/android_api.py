"""Entry points called from Kotlin through Chaquopy (strings/lists/dicts only)."""
import random, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
for sub in ("solver", "vision"):
    sys.path.insert(0, str(ROOT / sub))
import board_reader as br, bridge, search as S, executor_support as X   # noqa: E402

_last = {}


def next_move(path, draw=3, waste_total=None):
    try:
        reading = br.read_board(path)
    except br.BoardReadError as e:
        return {"status": "error", "message": str(e)}
    p, rep = bridge.reading_to_partial(reading, draw, waste_total)
    if not rep.reliable:
        return {"status": "blocked", "message": "قراءة غير موثوقة: " + "; ".join(
            rep.issues + [w for w, _ in rep.needs_review])}
    res = S.plan_partial(p, samples=12, node_limit=3000, max_steps=1)
    if not res["plan"]:
        return {"status": "none", "message": "لا توجد حركة مقترحة"}
    mv = res["plan"][0]; ref = p.sample(random.Random(0))
    _last.update(before=p, move=mv, ref=ref)
    t = X.move_targets(reading, mv, p)
    return {"status": "move", "text": res["descriptions"][0], "from": t["from"], "to": t["to"]}


def verify(path):
    try:
        after, rep = bridge.reading_to_partial(br.read_board(path), _last["before"].draw_count)
    except br.BoardReadError as e:
        return {"ok": False, "reason": str(e)}
    ok, why = X.verify_after_move(_last["before"], _last["move"], after, _last["ref"])
    return {"ok": ok, "reason": why}
