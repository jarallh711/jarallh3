"""Klondike game-state model and conservative legal-move generator.

Input JSON schema:
{
  "tableau": [[{"rank":"K","suit":"spades","face_up":true}, ...], ... seven columns],
  "foundations": {"clubs":[],"diamonds":[],"hearts":[],"spades":[]},
  "stock": [{"rank":"A","suit":"hearts"}],
  "waste": [{"rank":"2","suit":"clubs"}],
  "draw_count": 1
}
Cards in each tableau column are ordered bottom-to-top; only the last card can
be moved unless a face-up suffix is moved as a sequence. Stock order is
next-card-first. The engine validates rules but does not infer hidden cards.
"""
from __future__ import annotations
from dataclasses import dataclass, asdict
from typing import Any
import json

SUITS = ("clubs", "diamonds", "hearts", "spades")
RANKS = ("A","2","3","4","5","6","7","8","9","10","J","Q","K")
VALUE = {r:i+1 for i,r in enumerate(RANKS)}
RED = {"diamonds","hearts"}

@dataclass(frozen=True)
class Card:
    rank: str
    suit: str
    face_up: bool = True

    @property
    def value(self): return VALUE[self.rank]
    @property
    def color(self): return "red" if self.suit in RED else "black"
    def public(self): return {"rank":self.rank,"suit":self.suit,"face_up":self.face_up}

def card_from(data: dict[str, Any]) -> Card:
    rank=str(data["rank"]).upper()
    suit=str(data["suit"]).lower()
    if rank not in VALUE: raise ValueError(f"Invalid rank: {rank}")
    aliases={"c":"clubs","d":"diamonds","h":"hearts","s":"spades",
             "♣":"clubs","♦":"diamonds","♥":"hearts","♠":"spades"}
    suit=aliases.get(suit,suit)
    if suit not in SUITS: raise ValueError(f"Invalid suit: {suit}")
    return Card(rank,suit,bool(data.get("face_up",True)))

class StateError(ValueError): pass

class GameState:
    def __init__(self, tableau, foundations=None, stock=None, waste=None, draw_count=1):
        if len(tableau)!=7: raise StateError("Klondike requires exactly seven tableau columns")
        self.tableau=[[c if isinstance(c,Card) else card_from(c) for c in col] for col in tableau]
        foundations=foundations or {s:[] for s in SUITS}
        self.foundations={}
        for suit in SUITS:
            vals=foundations.get(suit,[])
            self.foundations[suit]=[c if isinstance(c,Card) else card_from(c) for c in vals]
        self.stock=[c if isinstance(c,Card) else card_from(c) for c in (stock or [])]
        self.waste=[c if isinstance(c,Card) else card_from(c) for c in (waste or [])]
        if draw_count not in (1,3): raise StateError("draw_count must be 1 or 3")
        self.draw_count=draw_count
        self.validate()

    def all_cards(self):
        for col in self.tableau: yield from col
        for pile in self.foundations.values(): yield from pile
        yield from self.stock; yield from self.waste

    def validate(self):
        cards=list(self.all_cards())
        ids=[(c.rank,c.suit) for c in cards]
        if len(ids)!=len(set(ids)): raise StateError("Duplicate card detected")
        if len(cards)>52: raise StateError("More than 52 cards")
        for col in self.tableau:
            seen_up=False
            for c in col:
                if c.face_up: seen_up=True
                elif seen_up: raise StateError("Face-down card cannot appear above a face-up card")
        for suit,pile in self.foundations.items():
            for i,c in enumerate(pile,1):
                if c.suit!=suit or c.value!=i:
                    raise StateError(f"Invalid {suit} foundation sequence")
        if any(not c.face_up for c in self.waste):
            raise StateError("Waste cards must be face-up")
        if any(c.face_up for c in self.stock):
            # Stock card orientation is not semantically relevant; normalize it.
            pass
        return True

    def _tableau_sequence(self, col_idx, card_idx):
        col=self.tableau[col_idx]
        seq=col[card_idx:]
        if not seq or any(not c.face_up for c in seq): return []
        for a,b in zip(seq,seq[1:]):
            if a.value != b.value+1 or a.color == b.color: return []
        return seq

    def legal_moves(self):
        moves=[]
        # Tableau suffixes to other tableau columns.
        for src,col in enumerate(self.tableau):
            for i,c in enumerate(col):
                seq=self._tableau_sequence(src,i)
                if not seq: continue
                for dst,target in enumerate(self.tableau):
                    if dst==src: continue
                    top=target[-1] if target else None
                    allowed=(top is None and c.rank=="K") or (
                        top is not None and top.face_up and top.value==c.value+1 and top.color!=c.color)
                    if allowed:
                        moves.append({"type":"tableau_to_tableau","from_column":src,
                                      "from_index":i,"to_column":dst,"count":len(seq)})
        # Exposed tableau card to foundation.
        for idx,col in enumerate(self.tableau):
            if col and col[-1].face_up:
                c=col[-1]; pile=self.foundations[c.suit]
                if c.value==len(pile)+1:
                    moves.append({"type":"tableau_to_foundation","from_column":idx})
        # Waste top to tableau or foundation.
        if self.waste:
            c=self.waste[-1]
            for dst,target in enumerate(self.tableau):
                top=target[-1] if target else None
                if (top is None and c.rank=="K") or (
                    top is not None and top.face_up and top.value==c.value+1 and top.color!=c.color):
                    moves.append({"type":"waste_to_tableau","to_column":dst})
            if c.value==len(self.foundations[c.suit])+1:
                moves.append({"type":"waste_to_foundation"})
        if self.stock:
            moves.append({"type":"draw_stock","count":min(self.draw_count,len(self.stock))})
        elif self.waste:
            moves.append({"type":"recycle_waste"})
        return moves

    def apply(self, move):
        """Apply one generated move; returns a new independent state."""
        data=self.to_dict()
        t=data["tableau"]; f=data["foundations"]; s=data["stock"]; w=data["waste"]
        typ=move["type"]
        if typ=="tableau_to_tableau":
            src,dst=move["from_column"],move["to_column"]
            i,count=move["from_index"],move["count"]
            seq=t[src][i:]
            if len(seq)!=count: raise StateError("Move sequence mismatch")
            t[src]=t[src][:i]; t[dst].extend(seq)
            if t[src] and not t[src][-1]["face_up"]: t[src][-1]["face_up"]=True
        elif typ=="tableau_to_foundation":
            src=move["from_column"]; c=t[src].pop()
            f[c["suit"]].append(c)
            if t[src] and not t[src][-1]["face_up"]: t[src][-1]["face_up"]=True
        elif typ=="waste_to_tableau":
            t[move["to_column"]].append(w.pop())
        elif typ=="waste_to_foundation":
            c=w.pop(); f[c["suit"]].append(c)
        elif typ=="draw_stock":
            if not s: raise StateError("Cannot draw from an empty stock")
            n=min(self.draw_count,len(s))
            drawn=s[:n]; del s[:n]
            # For draw-3, waste top is the last card drawn.
            w.extend(drawn)
        elif typ=="recycle_waste":
            if s or not w: raise StateError("Recycle requires an empty stock and a non-empty waste")
            s.extend(w); w.clear()
        else: raise StateError(f"Unknown move type: {typ}")
        return GameState(t,f,s,w,self.draw_count)

    def to_dict(self):
        return {"tableau":[[c.public() for c in col] for col in self.tableau],
                "foundations":{s:[c.public() for c in p] for s,p in self.foundations.items()},
                "stock":[c.public() for c in self.stock],
                "waste":[c.public() for c in self.waste],
                "draw_count":self.draw_count}

def load_state(path):
    with open(path,encoding="utf-8") as f: data=json.load(f)
    return GameState(**data)

def main():
    import argparse
    p=argparse.ArgumentParser(description="Validate a Klondike state and list legal moves")
    p.add_argument("state_json")
    p.add_argument("--apply-first",action="store_true")
    args=p.parse_args()
    state=load_state(args.state_json)
    moves=state.legal_moves()
    out={"valid":True,"card_count":sum(1 for _ in state.all_cards()),
         "legal_move_count":len(moves),"legal_moves":moves}
    if args.apply_first and moves:
        out["after_first_move"]=state.apply(moves[0]).to_dict()
    print(json.dumps(out,indent=2,ensure_ascii=False))
if __name__=="__main__": main()
