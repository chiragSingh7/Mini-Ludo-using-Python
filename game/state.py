# game/state.py
from dataclasses import dataclass, field
from typing import Dict, Optional, List

# Board parameters for minimal Ludo
BOARD_SIZE = 52   # number of cells in outer track
SAFE_CELLS = {0, 8, 13, 21, 26, 34, 39, 47}  # simple safe cell set

@dataclass
class PlayerState:
    id: int
    name: str
    tokens: List[int] = field(default_factory=lambda: [-1, -1, -1, -1])
    finished: int = 0   # how many tokens finished (reached end)

@dataclass
class GameState:
    players: Dict[int, PlayerState] = field(default_factory=dict)
    turn_order: List[int] = field(default_factory=list)
    current_turn_index: int = 0
    started: bool = False
    winner: Optional[int] = None

    def add_player(self, player_id: int, name: str):
        self.players[player_id] = PlayerState(player_id, name)
        self.turn_order.append(player_id)

    def current_player_id(self):
        if not self.turn_order:
            return None
        return self.turn_order[self.current_turn_index % len(self.turn_order)]

    def next_turn(self):
        if not self.turn_order:
            return
        self.current_turn_index = (self.current_turn_index + 1) % len(self.turn_order)

    def to_dict(self):
        return {
            "players": {
                pid: {
                    "id": p.id,
                    "name": p.name,
                    "tokens": p.tokens,
                    "finished": p.finished
                } for pid, p in self.players.items()
            },
            "turn_order": list(self.turn_order),
            "current_turn_index": self.current_turn_index,
            "started": self.started,
            "winner": self.winner,
            "board_size": BOARD_SIZE,
            "safe_cells": list(SAFE_CELLS)
        }
