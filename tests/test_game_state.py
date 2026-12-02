import sys, unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"solver"))
from game_state import GameState, StateError

def c(rank,suit,up=True): return {"rank":rank,"suit":suit,"face_up":up}

class GameStateTests(unittest.TestCase):
    def test_rejects_wrong_column_count(self):
        with self.assertRaises(StateError): GameState([[]]*6)

    def test_rejects_duplicate_cards(self):
        cols=[[] for _ in range(7)]
        cols[0]=[c("A","clubs")]
        cols[1]=[c("A","clubs")]
        with self.assertRaises(StateError): GameState(cols)

    def test_legal_alternating_descending_move(self):
        cols=[[] for _ in range(7)]
        cols[0]=[c("8","clubs"),c("7","hearts")]
        cols[1]=[c("8","spades")]
        state=GameState(cols)
        moves=state.legal_moves()
        self.assertIn({"type":"tableau_to_tableau","from_column":0,
                       "from_index":1,"to_column":1,"count":1},moves)

    def test_sequence_move_and_reveal_hidden_card(self):
        cols=[[] for _ in range(7)]
        cols[0]=[c("Q","clubs",False),c("J","hearts"),c("10","clubs")]
        cols[1]=[c("K","spades")]
        state=GameState(cols)
        move={"type":"tableau_to_tableau","from_column":0,"from_index":1,
              "to_column":1,"count":2}
        after=state.apply(move)
        self.assertTrue(after.tableau[0][-1].face_up)
        self.assertEqual(after.tableau[1][-2].rank,"J")

    def test_foundation_ace_move(self):
        cols=[[] for _ in range(7)]
        cols[0]=[c("A","hearts")]
        state=GameState(cols)
        self.assertIn({"type":"tableau_to_foundation","from_column":0},state.legal_moves())

    def test_draw_and_recycle_stock(self):
        cols=[[] for _ in range(7)]
        state=GameState(cols,stock=[c("A","clubs"),c("2","hearts")],draw_count=1)
        after=state.apply({"type":"draw_stock","count":1})
        self.assertEqual(after.waste[-1].rank,"A")
        with self.assertRaises(StateError): after.apply({"type":"recycle_waste"})
        after=after.apply({"type":"draw_stock","count":1})
        recycled=after.apply({"type":"recycle_waste"})
        self.assertEqual(recycled.stock[0].rank,"A")
        self.assertFalse(recycled.waste)

if __name__=="__main__": unittest.main()
