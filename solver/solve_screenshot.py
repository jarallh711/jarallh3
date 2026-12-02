#!/usr/bin/env python3
"""Screenshot -> board reading -> game state -> winning-sequence search.

  python solver/solve_screenshot.py docs/reference-screenshots/screen-05.jpg
  python solver/solve_screenshot.py shot.jpg --corrections fixes.json --waste-total 8

Prints a plan (Arabic by default) and writes JSON with --json.  It never taps
anything: the plan is advice for a human, or input for a future, separately
validated executor.
"""
import argparse, json, random, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "solver")); sys.path.insert(0, str(ROOT / "vision"))
import board_reader as br          # noqa: E402
import bridge                      # noqa: E402
import search as S                 # noqa: E402


def run(image, draw=3, waste_total=None, corrections=None, samples=16, nodes=6000, seed=0,
        allow_review=False, lang="ar", time_budget=90.0):
    reading = br.read_board(image)
    p, rep = bridge.reading_to_partial(reading, draw, waste_total, corrections)
    out = {"image": str(image), "reading_report": rep.to_dict(), "state": bridge.partial_summary(p)}
    if rep.issues or (rep.needs_review and not allow_review):
        out["result"] = "blocked_needs_review"
        return out
    if p.hidden_slots() == 0:
        st = p.sample(random.Random(0))
        r = S.solve(st, draw, max_nodes=200000, time_limit=time_budget)
        out["result"] = r.status
        if r.status == "won":
            cur, lines = st, []
            for mv in r.moves:
                lines.append(S.describe(cur, mv, draw, lang)); cur = dict(S.gen_moves(cur, draw, prune=False))[mv]
            out["full_plan"] = lines
        return out
    res = S.plan_partial(p, samples=samples, node_limit=nodes, seed=seed, time_budget=time_budget)
    lines = []
    cur = p.sample(random.Random(seed))
    for mv in res["plan"]:
        lines.append(S.describe(cur, mv, draw, lang))
        nxt = dict(S.gen_moves(cur, draw, prune=False)).get(mv)
        if nxt is None:
            break
        cur = nxt
    out["result"] = "plan_until_next_reveal"
    out["plan"] = res["descriptions"] if lang == "ar" else lines
    out["stops_because"] = res["stops_because"]
    out["estimated_win_rate"] = res["estimated_win_rate"]
    out["samples"] = samples
    out["seconds"] = res["seconds"]
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("image")
    ap.add_argument("--draw", type=int, choices=(1, 3), default=3)
    ap.add_argument("--waste-total", type=int)
    ap.add_argument("--corrections")
    ap.add_argument("--samples", type=int, default=16)
    ap.add_argument("--nodes", type=int, default=6000)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--allow-review", action="store_true", help="plan even if some glyph readings are low-confidence")
    ap.add_argument("--lang", choices=("ar", "en"), default="ar")
    ap.add_argument("--json")
    a = ap.parse_args()
    corr = json.loads(Path(a.corrections).read_text(encoding="utf-8")) if a.corrections else None
    try:
        out = run(a.image, a.draw, a.waste_total, corr, a.samples, a.nodes, a.seed, a.allow_review, a.lang)
    except br.BoardReadError as e:
        print(f"ERROR: {e}", file=sys.stderr); sys.exit(3)
    txt = json.dumps(out, ensure_ascii=False, indent=2)
    if a.json:
        Path(a.json).write_text(txt + "\n", encoding="utf-8")
    print(txt)
    sys.exit(2 if out["result"] == "blocked_needs_review" else 0)


if __name__ == "__main__":
    main()
