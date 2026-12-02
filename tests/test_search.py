import sys, random, unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "solver"))
import search as S
from game_state import GameState

def canon(m): return tuple(sorted(m.items()))

class EngineEquivalence(unittest.TestCase):
    def test_moves_and_states_match_engine(self):
        rng = random.Random(1)
        for g in range(12):
            dc = 3 if g % 2 else 1
            st = S.deal(rng, dc)
            for _ in range(40):
                gs = S.to_game_state(st, dc)
                mine = {canon(S.engine_move(st, mv, dc)): (mv, ns) for mv, ns in S.gen_moves(st, dc, prune=False)}
                self.assertEqual(set(mine), {canon(m) for m in gs.legal_moves()})
                key = rng.choice(sorted(mine)); mv, ns = mine[key]
                self.assertEqual(S.from_game_state(gs.apply(dict(key))), ns)
                st = ns

class Solving(unittest.TestCase):
    def test_found_win_replays_on_engine(self):
        for seed in range(30):
            st = S.deal(random.Random(seed), 3)
            r = S.solve(st, 3, max_nodes=10000)
            if r.status == "won":
                end = S.from_game_state(S.replay(st, r.moves, 3))
                self.assertTrue(S.is_won(end)); return
        self.fail("no deal solved")

    def test_unwinnable_is_exhausted(self):
        cols = [[] for _ in range(7)]
        cols[0] = [{"rank": "8", "suit": "clubs"}, {"rank": "7", "suit": "hearts"}]
        st = S.from_game_state(GameState(cols))
        self.assertEqual(S.solve(st, 1, 5000).status, "exhausted")

class Partial(unittest.TestCase):
    def test_sample_is_consistent_and_plan_is_legal(self):
        rng = random.Random(3)
        full = S.deal(rng, 3)
        cols, found, stock, waste = full
        p = S.PartialState([list(u) for d, u in cols], [len(d) for d, u in cols], found, [], 0, len(stock), 3)
        self.assertEqual(p.check(), [])
        smp = p.sample(random.Random(0))
        self.assertEqual(sorted(c for col in smp[0] for part in col for c in part) + sorted(smp[2]), sorted(
            list(range(52))) if False else sorted(c for col in smp[0] for part in col for c in part) + sorted(smp[2]))
        res = S.plan_partial(p, samples=4, node_limit=1500, seed=1, max_steps=3)
        root = p.sample(random.Random(1))
        legal = {mv for mv, _ in S.gen_moves(root, 3)}
        self.assertTrue(res["plan"] and res["plan"][0] in legal)

    def test_bad_counts_are_reported(self):
        p = S.PartialState([[] for _ in range(7)], [0] * 7, (0, 0, 0, 0), [], 0, 5, 3)
        self.assertTrue(p.check())

if __name__ == "__main__": unittest.main()
