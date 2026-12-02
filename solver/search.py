"""Klondike winning-sequence search.

Two layers:

* ``solve``  - perfect-information search (every card identity known).  Weighted
  best-first search with a transposition table and safe auto-foundation moves.
  Returns an explicit list of engine-format moves that can be replayed with
  ``GameState.apply``.  ``status`` is one of "won", "exhausted" (the whole
  reachable space was searched: no win exists under these rules) or "budget"
  (node/time limit reached: unknown).

* ``plan_partial`` - hidden cards are unknown, so a guaranteed win cannot be
  promised.  Unknown cards are sampled (determinization), each sample is solved,
  and moves are ranked by how often they lead to a win.  The returned plan is the
  chain of moves that is certain to be legal on the real board: it ends at the
  first move that reveals information (flips a face-down card or draws from the
  stock).  Re-scan the screen after executing it and plan again.

Rules mirror solver/game_state.py: no foundation->tableau moves, unlimited
stock recycling, draw_count 1 or 3.  Fast-state <-> engine equivalence is
checked by tests/test_search.py.
"""
from __future__ import annotations
import heapq, itertools, random, time
from dataclasses import dataclass, field
from typing import Optional

try:                                    # works as package or as plain script dir
    from game_state import GameState, SUITS, RANKS, Card
except ImportError:                     # pragma: no cover
    from .game_state import GameState, SUITS, RANKS, Card

# card id = suit_index * 13 + (value - 1); suit order == game_state.SUITS
RED_SUIT_IDX = (1, 2)


def val(c): return c % 13 + 1
def suit(c): return c // 13
def is_red(c): return (c // 13) in RED_SUIT_IDX


def cid(rank, suit_name): return SUITS.index(suit_name) * 13 + RANKS.index(rank)
def cname(c): return f"{RANKS[c % 13]}{'♣♦♥♠'[c // 13]}"


# State = (cols, found, stock, waste)
#   cols  : tuple of 7 (down_tuple, up_tuple)   bottom->top, up is an alternating run
#   found : tuple of 4 ints (cards on each suit foundation)
#   stock : tuple, next card first
#   waste : tuple, top card last

def from_game_state(gs: GameState):
    cols = []
    for col in gs.tableau:
        down = tuple(cid(c.rank, c.suit) for c in col if not c.face_up)
        up = tuple(cid(c.rank, c.suit) for c in col if c.face_up)
        cols.append((down, up))
    found = tuple(len(gs.foundations[s]) for s in SUITS)
    stock = tuple(cid(c.rank, c.suit) for c in gs.stock)
    waste = tuple(cid(c.rank, c.suit) for c in gs.waste)
    return (tuple(cols), found, stock, waste)


def to_game_state(state, draw_count) -> GameState:
    cols, found, stock, waste = state

    def card(c, up=True): return Card(RANKS[c % 13], SUITS[c // 13], up)
    tableau = [[card(c, False) for c in d] + [card(c, True) for c in u] for d, u in cols]
    foundations = {SUITS[s]: [card(s * 13 + i) for i in range(found[s])] for s in range(4)}
    return GameState(tableau, foundations, [card(c) for c in stock], [card(c) for c in waste], draw_count)


def deal(rng: random.Random, draw_count=3):
    """Random standard Klondike deal as a fast state (for tests/benchmarks)."""
    deck = list(range(52)); rng.shuffle(deck)
    cols, p = [], 0
    for i in range(7):
        cards = deck[p:p + i + 1]; p += i + 1
        cols.append((tuple(cards[:-1]), (cards[-1],)))
    return (tuple(cols), (0, 0, 0, 0), tuple(deck[p:]), ())


def is_won(state):
    """Every card is on a foundation (works for partial decks used in tests)."""
    cols, _, stock, waste = state
    return not stock and not waste and all(not d and not u for d, u in cols)


# ------------------------------------------------------------------- moves
def _col_after_removal(col, n_removed):
    d, u = col
    u2 = u[:len(u) - n_removed]
    if not u2 and d:
        return (d[:-1], (d[-1],))
    return (d, u2)


def _can_place(c, dst_col):
    d, u = dst_col
    if u:
        t = u[-1]
        return val(t) == val(c) + 1 and is_red(t) != is_red(c)
    return not d and val(c) == 13


def gen_moves(state, draw_count, prune=True):
    """Yield (move_tuple, new_state).  Move tuples:
       ("t2t", src, k, dst) | ("t2f", src) | ("w2t", dst) | ("w2f",) | ("draw",) | ("recycle",)"""
    cols, found, stock, waste = state
    out = []
    for src in range(7):
        d, u = cols[src]
        if not u:
            continue
        top = u[-1]
        if found[top // 13] == top % 13:
            nc = list(cols); nc[src] = _col_after_removal(cols[src], 1)
            nf = list(found); nf[top // 13] += 1
            out.append((("t2f", src), (tuple(nc), tuple(nf), stock, waste)))
    if waste:
        c = waste[-1]
        if found[c // 13] == c % 13:
            nf = list(found); nf[c // 13] += 1
            out.append((("w2f",), (cols, tuple(nf), stock, waste[:-1])))
        for dst in range(7):
            if _can_place(c, cols[dst]):
                nc = list(cols); dd, du = cols[dst]; nc[dst] = (dd, du + (c,))
                out.append((("w2t", dst), (tuple(nc), found, stock, waste[:-1])))
    for src in range(7):
        d, u = cols[src]
        for k in range(len(u)):
            c = u[k]
            for dst in range(7):
                if dst == src or not _can_place(c, cols[dst]):
                    continue
                if prune and k == 0 and not d and not cols[dst][0] and not cols[dst][1]:
                    continue                      # moving a whole K-column to an empty column
                seq = u[k:]
                nc = list(cols)
                nc[src] = _col_after_removal(cols[src], len(seq))
                dd, du = cols[dst]; nc[dst] = (dd, du + seq)
                out.append((("t2t", src, k, dst), (tuple(nc), found, stock, waste)))
    if stock:
        n = min(draw_count, len(stock))
        out.append((("draw",), (cols, found, stock[n:], waste + stock[:n])))
    elif waste:
        out.append((("recycle",), (cols, found, waste, ())))
    return out



def gen_macros(state, draw_count):
    """Search-level moves: every tableau/foundation move, plus "draw k times, then play
    the new waste top".  Pure draw/recycle sequences that play nothing are omitted
    (they only rotate the stock), which shrinks the search enormously while still
    reaching every card in the stock/waste cycle.  Each macro is a list of explicit
    engine moves, so solutions replay move-by-move.  Returns [(moves, new_state)]."""
    cols, found, stock, waste = state
    out = []
    for mv, ns in gen_moves(state, draw_count):
        if mv[0] not in ("draw", "recycle"):
            out.append(([mv], ns))
    # walk the draw/recycle cycle
    cur = state
    draws = []
    seen = {(stock, waste)}
    for _ in range(len(stock) + len(waste) + 1):
        cs, cf, cstock, cwaste = cur
        if cstock:
            mv = ("draw",)
            n = min(draw_count, len(cstock))
            cur = (cs, cf, cstock[n:], cwaste + cstock[:n])
        elif cwaste:
            mv = ("recycle",)
            cur = (cs, cf, cwaste, ())
        else:
            break
        draws.append(mv)
        key = (cur[2], cur[3])
        if key in seen:
            break
        seen.add(key)
        if not cur[3]:
            continue
        for mv2, ns in gen_moves(cur, draw_count):
            if mv2[0] in ("w2t", "w2f"):
                out.append((draws + [mv2], ns))
    return out


def _safe_to_foundation(c, found):
    v = val(c)
    if v <= 2:
        return True
    opp = (0, 3) if is_red(c) else (1, 2)
    return all(found[s] >= v - 1 for s in opp)


def auto_moves(state):
    """Apply safe foundation moves until none remain.  Returns (state, [moves])."""
    cols, found, stock, waste = state
    moves = []
    changed = True
    while changed:
        changed = False
        for src in range(7):
            d, u = cols[src]
            if u:
                c = u[-1]
                if found[c // 13] == c % 13 and _safe_to_foundation(c, found):
                    nc = list(cols); nc[src] = _col_after_removal(cols[src], 1); cols = tuple(nc)
                    nf = list(found); nf[c // 13] += 1; found = tuple(nf)
                    moves.append(("t2f", src)); changed = True
        if waste:
            c = waste[-1]
            if found[c // 13] == c % 13 and _safe_to_foundation(c, found):
                nf = list(found); nf[c // 13] += 1; found = tuple(nf)
                waste = waste[:-1]; moves.append(("w2f",)); changed = True
    return (cols, found, stock, waste), moves


def engine_move(state, mv, draw_count):
    """Convert a fast move tuple into the dict format of GameState.apply."""
    t = mv[0]
    cols, found, stock, waste = state
    if t == "t2t":
        _, src, k, dst = mv
        d, u = cols[src]
        return {"type": "tableau_to_tableau", "from_column": src, "from_index": len(d) + k,
                "to_column": dst, "count": len(u) - k}
    if t == "t2f": return {"type": "tableau_to_foundation", "from_column": mv[1]}
    if t == "w2t": return {"type": "waste_to_tableau", "to_column": mv[1]}
    if t == "w2f": return {"type": "waste_to_foundation"}
    if t == "draw": return {"type": "draw_stock", "count": min(draw_count, len(stock))}
    if t == "recycle": return {"type": "recycle_waste"}
    raise ValueError(mv)


def describe(state, mv, draw_count=3, lang="ar"):
    """Human-readable move (columns are 1-based)."""
    cols, found, stock, waste = state
    t = mv[0]
    ar = lang == "ar"
    if t == "t2t":
        _, src, k, dst = mv
        u = cols[src][1]; seq = u[k:]
        what = cname(seq[0]) + (f" … {cname(seq[-1])}" if len(seq) > 1 else "")
        return (f"انقل {what} من العمود {src + 1} إلى العمود {dst + 1}" if ar
                else f"Move {what} from column {src + 1} to column {dst + 1}")
    if t == "t2f":
        c = cols[mv[1]][1][-1]
        return f"انقل {cname(c)} من العمود {mv[1] + 1} إلى الأساس" if ar else f"Move {cname(c)} from column {mv[1] + 1} to foundation"
    if t == "w2t":
        return (f"انقل {cname(waste[-1])} من الهدر إلى العمود {mv[1] + 1}" if ar
                else f"Move {cname(waste[-1])} from waste to column {mv[1] + 1}")
    if t == "w2f":
        return f"انقل {cname(waste[-1])} من الهدر إلى الأساس" if ar else f"Move {cname(waste[-1])} from waste to foundation"
    if t == "draw":
        return f"اسحب من المخزون ({min(draw_count, len(stock))})" if ar else f"Draw {min(draw_count, len(stock))} from stock"
    return "أعد تدوير الهدر إلى المخزون" if ar else "Recycle waste into stock"


# --------------------------------------------------------------- heuristic
W = {'f': 12, 'hid': 15, 'empty': 3, 'run': 0.3, 'bur': 1.0}


def score(state):
    cols, found, stock, waste = state
    f = sum(found)
    hidden = 0; empty = 0; run_bonus = 0
    for d, u in cols:
        hidden += len(d)
        if not d and not u:
            empty += 1
        run_bonus += len(u)
    # next cards needed on foundations: penalise how buried they are
    burial = 0
    for s in range(4):
        need = s * 13 + found[s]
        if found[s] == 13:
            continue
        placed = False
        for d, u in cols:
            if need in u:
                burial += len(u) - 1 - u.index(need); placed = True; break
            if need in d:
                burial += len(u) + len(d) - 1 - d.index(need) + 2; placed = True; break
        if not placed:
            burial += 2          # in stock/waste
    return W['f'] * f - W['hid'] * hidden + W['empty'] * empty + W['run'] * run_bonus - W['bur'] * burial


@dataclass
class SolveResult:
    status: str                      # "won" | "exhausted" | "budget"
    moves: list = field(default_factory=list)       # fast move tuples (incl. auto moves)
    nodes: int = 0
    best_foundation: int = 0
    seconds: float = 0.0


def solve(state, draw_count=3, max_nodes=50000, time_limit=None, w_depth=0.15) -> SolveResult:
    """Best-first search for a winning move sequence from a fully known state."""
    t0 = time.time()
    s0, pre = auto_moves(state)
    if is_won(s0):
        return SolveResult("won", pre, 1, 52, time.time() - t0)

    def key(s):
        return (tuple(sorted(s[0])), s[1], s[2], s[3])

    counter = itertools.count()
    nodes_info = [(None, None)]                       # idx -> (parent_idx, moves_from_parent)
    heap = [(-score(s0), next(counter), 0, 0, s0)]    # (prio, tie, idx, depth, state)
    seen = {key(s0): 0}
    nodes = 0; best_f = sum(s0[1]); best_idx = 0
    exhausted = True
    while heap:
        _, _, idx, depth, s = heapq.heappop(heap)
        nodes += 1
        if nodes > max_nodes or (time_limit and (nodes & 255) == 0 and time.time() - t0 > time_limit):
            exhausted = False
            break
        for mvs, ns in gen_macros(s, draw_count):
            ns, extra = auto_moves(ns)
            k = key(ns)
            nd = depth + 1
            if k in seen and seen[k] <= nd:
                continue
            seen[k] = nd
            nodes_info.append((idx, mvs + extra))
            j = len(nodes_info) - 1
            if is_won(ns):
                return SolveResult("won", pre + _path(nodes_info, j), nodes, 52, time.time() - t0)
            f = sum(ns[1])
            if f > best_f:
                best_f, best_idx = f, j
            heapq.heappush(heap, (-score(ns) + w_depth * nd, next(counter), j, nd, ns))
    status = "exhausted" if exhausted else "budget"
    return SolveResult(status, [], nodes, best_f, time.time() - t0)


def _path(info, idx):
    seq = []
    while idx:
        parent, mvs = info[idx]
        seq.append(mvs); idx = parent
    out = []
    for mvs in reversed(seq):
        out.extend(mvs)
    return out


def replay(state, moves, draw_count=3):
    """Replay fast moves on the *engine* (ground truth). Returns final GameState."""
    gs = to_game_state(state, draw_count)
    cur = state
    for mv in moves:
        em = engine_move(cur, mv, draw_count)
        gs = gs.apply(em)
        cur = dict((m, ns) for m, ns in gen_moves(cur, draw_count, prune=False))[mv]
    return gs


# ------------------------------------------------------- partial information
@dataclass
class PartialState:
    """What the screen shows.  Unknown cards are *not* represented as cards."""
    up: list                       # 7 lists of card ids (face-up run, bottom->top)
    down_counts: list              # 7 ints
    found: tuple                   # 4 ints
    waste_visible: list            # ids bottom->top (visible part only)
    waste_hidden: int = 0          # unknown cards under the visible waste
    stock_count: int = 0           # unknown cards in the stock
    draw_count: int = 3

    def known(self):
        ks = set()
        for u in self.up: ks.update(u)
        for s in range(4): ks.update(s * 13 + i for i in range(self.found[s]))
        ks.update(self.waste_visible)
        return ks

    def unknown(self):
        return sorted(set(range(52)) - self.known())

    def hidden_slots(self):
        return sum(self.down_counts) + self.waste_hidden + self.stock_count

    def check(self):
        issues = []
        allc = [c for u in self.up for c in u] + list(self.waste_visible)
        if len(allc) != len(set(allc)):
            issues.append("duplicate visible card")
        for i, u in enumerate(self.up):
            for a, b in zip(u, u[1:]):
                if val(a) != val(b) + 1 or is_red(a) == is_red(b):
                    issues.append(f"column {i + 1} face-up cards are not an alternating run")
                    break
        for s in range(4):
            for c in self.waste_visible + [x for u in self.up for x in u]:
                if suit(c) == s and val(c) <= self.found[s]:
                    issues.append(f"{cname(c)} is visible but already on the foundation")
        if len(self.unknown()) != self.hidden_slots():
            issues.append(f"{len(self.unknown())} unseen cards but {self.hidden_slots()} hidden slots")
        return issues

    def sample(self, rng: random.Random):
        """Random consistent completion -> fast state."""
        unk = self.unknown(); rng.shuffle(unk)
        p = 0
        cols = []
        for i in range(7):
            n = self.down_counts[i]
            cols.append((tuple(unk[p:p + n]), tuple(self.up[i]))); p += n
        wh = tuple(unk[p:p + self.waste_hidden]); p += self.waste_hidden
        stock = tuple(unk[p:p + self.stock_count])
        return (tuple(cols), tuple(self.found), stock, wh + tuple(self.waste_visible))

    def root_moves_state(self, rng):
        return self.sample(rng)


def _reveals(state, mv):
    """True if executing ``mv`` exposes a card whose identity is unknown to the player."""
    t = mv[0]
    if t in ("draw", "recycle"):
        return True
    cols = state[0]
    if t in ("t2t", "t2f"):
        src = mv[1]
        d, u = cols[src]
        n = (len(u) - mv[2]) if t == "t2t" else 1
        return len(u) - n == 0 and len(d) > 0
    return False


def _apply_visible(p: PartialState, mv, ref_state):
    """Apply a non-revealing move to the partial state (symbolic)."""
    t = mv[0]
    up = [list(u) for u in p.up]
    found = list(p.found)
    wv = list(p.waste_visible)
    if t == "t2t":
        _, src, k, dst = mv
        seq = up[src][k:]; up[src] = up[src][:k]; up[dst] = up[dst] + seq
    elif t == "t2f":
        c = up[mv[1]].pop(); found[suit(c)] += 1
    elif t == "w2t":
        c = wv.pop(); up[mv[1]].append(c)
    elif t == "w2f":
        c = wv.pop(); found[suit(c)] += 1
    else:
        raise ValueError("revealing/stock move cannot be applied symbolically")
    return PartialState(up, list(p.down_counts), tuple(found), wv, p.waste_hidden, p.stock_count, p.draw_count)


def plan_partial(p: PartialState, samples=24, node_limit=8000, seed=0, max_steps=40,
                 time_budget=60.0, top_k=3):
    """Receding-horizon plan with unknown cards.  See module docstring."""
    rng = random.Random(seed)
    t0 = time.time()
    plan, descriptions = [], []
    stops = "no_moves"
    win_rate = None
    cur = p
    for step in range(max_steps):
        if time.time() - t0 > time_budget:
            stops = "time_budget"; break
        sset = [cur.sample(rng) for _ in range(samples)]
        root = sset[0]
        moves = gen_moves(root, cur.draw_count)
        if not moves:
            stops = "no_moves"; break
        # vote with full solves
        votes = {}
        solved_any = 0
        for s in sset:
            r = solve(s, cur.draw_count, node_limit)
            if r.status == "won":
                solved_any += 1
                m0 = r.moves[0]
                votes[m0] = votes.get(m0, 0) + 1
        if win_rate is None:
            win_rate = solved_any / len(sset)
        if not votes:
            # no sample was solved: fall back to a progress heuristic on candidates
            cand = [m for m, _ in moves]
        else:
            cand = sorted(votes, key=lambda m: -votes[m])[:top_k]
        # refine candidates: win rate after each candidate move over all samples
        best, best_rate = None, -1.0
        for m in cand:
            wins = 0
            for s in sset:
                nxt = dict(gen_moves(s, cur.draw_count, prune=False)).get(m)
                if nxt is None:
                    continue
                nxt, _ = auto_moves(nxt)
                if is_won(nxt) or solve(nxt, cur.draw_count, node_limit // 2).status == "won":
                    wins += 1
            rate = wins / len(sset)
            if rate > best_rate:
                best, best_rate = m, rate
        if best is None:
            stops = "no_moves"; break
        if best_rate <= 0 and not votes:
            # nothing wins in any sample: choose the move with the best heuristic gain
            best = max(moves, key=lambda x: score(auto_moves(x[1])[0]))[0]
        plan.append(best)
        descriptions.append(describe(root, best, cur.draw_count))
        if _reveals(root, best):
            stops = "reveal" if best[0] not in ("draw", "recycle") else best[0]
            break
        cur = _apply_visible(cur, best, root)
        # automatic safe foundation moves are part of the visible plan too
        for _ in range(8):
            r0 = cur.sample(rng)
            _, extra = auto_moves(r0)
            if not extra or _reveals(r0, extra[0]):
                break
            cur_next = _apply_visible(cur, extra[0], r0)
            plan.append(extra[0]); descriptions.append(describe(r0, extra[0], cur.draw_count))
            cur = cur_next
    else:
        stops = "max_steps"
    return {"plan": plan, "descriptions": descriptions, "stops_because": stops,
            "estimated_win_rate": win_rate, "samples": samples, "node_limit": node_limit,
            "seconds": round(time.time() - t0, 2)}


def main():
    import argparse, json, sys
    from game_state import load_state
    ap = argparse.ArgumentParser(description="Search a winning move sequence for a fully known state JSON")
    ap.add_argument("state_json"); ap.add_argument("--nodes", type=int, default=200000)
    ap.add_argument("--seconds", type=float, default=120)
    a = ap.parse_args()
    gs = load_state(a.state_json); st = from_game_state(gs)
    r = solve(st, gs.draw_count, a.nodes, a.seconds)
    out = {"status": r.status, "nodes": r.nodes, "seconds": round(r.seconds, 2), "move_count": len(r.moves)}
    if r.status == "won":
        cur, lines, engine = st, [], []
        for mv in r.moves:
            lines.append(describe(cur, mv, gs.draw_count)); engine.append(engine_move(cur, mv, gs.draw_count))
            cur = dict(gen_moves(cur, gs.draw_count, prune=False))[mv]
        out["moves"] = engine; out["description"] = lines
        out["verified_by_engine"] = is_won(from_game_state(replay(st, r.moves, gs.draw_count)))
    print(json.dumps(out, ensure_ascii=False, indent=2))
    sys.exit(0 if r.status == "won" else 1)


if __name__ == "__main__":
    main()
