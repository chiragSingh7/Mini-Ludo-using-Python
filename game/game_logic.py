# game/game_logic.py
import random
from .state import BOARD_SIZE, SAFE_CELLS, GameState

# Token states:
# -1 = at home, -2 = finished, >=0 = steps moved since entering (physical pos = steps % BOARD_SIZE)

def roll_dice():
    return random.randint(1, 6)


def physical_pos_for_steps(steps: int):
    """Convert steps (>=0) to board position index."""
    return steps % BOARD_SIZE


def valid_moves_for_player(game: GameState, pid: int, dice: int):
    """
    Return list of token indices that the player can move given dice.
    Rules:
      - token at -1 (home) can enter only if dice == 6
      - token at -2 is finished -> cannot move
      - otherwise token can move
    """
    p = game.players[pid]
    options = []
    for i, tok in enumerate(p.tokens):
        if tok == -2:
            continue
        if tok == -1:
            if dice == 6:
                options.append(i)
            else:
                continue
        else:
            options.append(i)
    return options


def apply_move(game: GameState, pid: int, token_index: int, dice: int):
    """
    Applies the move for `pid` on `token_index` with dice.
    Returns: extra_turn: bool
    Effects:
      - enters token on 6 if at home
      - moves token forward by dice (steps)
      - if steps >= BOARD_SIZE => token finished
      - check capture: if new physical pos equals opponent token physical pos and not safe => send that token home
      - extra turn on capture or dice == 6 (entering counts as 6)
    """
    p = game.players[pid]
    if token_index < 0 or token_index >= len(p.tokens):
        return False  # invalid index: do nothing

    tok = p.tokens[token_index]

    # ENTER from home
    if tok == -1:
        if dice != 6:
            return False
        # enter with 0 steps
        new_steps = 0
        # compute capture against new physical pos
        new_phys = physical_pos_for_steps(new_steps)
        captured = _capture_at_pos(game, pid, new_phys)
        p.tokens[token_index] = new_steps
        extra = True  # entering via 6 gives extra turn
        # No finishing possible on entering
        return extra or captured

    # already finished
    if tok == -2:
        return False

    # normal move
    new_steps = tok + dice
    # finished?
    if new_steps >= BOARD_SIZE:
        # token finishes
        p.tokens[token_index] = -2
        p.finished += 1
        # set game winner if all finished
        if p.finished >= 4:
            game.winner = pid
        # finishing does not cause capture; finishing doesn't give extra turn here
        return False

    # otherwise move on board
    new_phys = physical_pos_for_steps(new_steps)
    captured = _capture_at_pos(game, pid, new_phys)
    p.tokens[token_index] = new_steps

    # extra turn if capture or rolled 6
    if captured or dice == 6:
        return True
    return False


def _capture_at_pos(game: GameState, pid: int, pos: int):
    """
    Send opponent tokens at physical pos back to home if pos is not safe.
    Return True if at least one token was captured.
    """
    if pos in SAFE_CELLS:
        return False

    captured_any = False
    for other_id, other in game.players.items():
        if other_id == pid:
            continue
        for i, tok in enumerate(other.tokens):
            if tok >= 0:
                if physical_pos_for_steps(tok) == pos:
                    # capture: send home
                    other.tokens[i] = -1
                    captured_any = True
    return captured_any
