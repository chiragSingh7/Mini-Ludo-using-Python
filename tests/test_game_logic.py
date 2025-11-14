# tests/test_game_logic.py
from game.state import GameState
from game.game_logic import apply_roll


def test_roll_move():
    g = GameState()
    g.add_player(1, "A")

    apply_roll(g, 1, 3)
    assert g.players[1].position == 0  # first entry onto board
