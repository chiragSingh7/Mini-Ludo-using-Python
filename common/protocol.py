# common/protocol.py
import json

# low-level encode/decode for the line-delimited JSON protocol
def encode(msg: dict) -> bytes:
    return (json.dumps(msg) + "\n").encode()

def decode(data: bytes):
    try:
        return json.loads(data.decode())
    except Exception:
        return None

# helper constructors (optional convenience)
def msg_roll(player=None):
    return {"type": "roll", "player": player}

def msg_dice(player, value):
    return {"type": "dice", "player": player, "value": value}

def msg_move(player, token):
    return {"type": "move", "player": player, "token": token}

def msg_state(state):
    return {"type": "state", "state": state}

def msg_info(txt):
    return {"type": "info", "msg": txt}

def msg_winner(player):
    return {"type": "winner", "player": player}
