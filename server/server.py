# server/server.py
import asyncio
from common.utils import log
from game.state import GameState
from server.handler import ClientHandler

class GameServer:
    def __init__(self, host="127.0.0.1", port=8888, max_players=2):
        self.host = host
        self.port = port
        self.max_players = max_players

        self.game = GameState()
        self.next_player_id = 1
        self.clients = {}          
        self.pending_dice = {}     

    async def start(self):
        server = await asyncio.start_server(self.accept_client, self.host, self.port)
        log(f"Server started on {self.host}:{self.port}")
        async with server:
            await server.serve_forever()

    async def accept_client(self, reader, writer):
        pid = self.next_player_id
        self.next_player_id += 1

        name = f"Player-{pid}"
        self.game.add_player(pid, name)

        handler = ClientHandler(self, pid, reader, writer)
        self.clients[pid] = handler

        log(f"{name} connected")
        
        await handler.send({"type": "welcome", "id": pid, "name": name})
        await self.broadcast_state()

        
        if len(self.clients) == self.max_players and not self.game.started:
            self.game.started = True
            await self.broadcast({"type": "start", "msg": "Game started"})
            await self.broadcast_state()

        
        asyncio.create_task(handler.run())

    def remove_player(self, pid):
        if pid in self.clients:
            del self.clients[pid]
            
            if pid in self.game.players:
                self.game.players[pid].finished = 4

    async def handle_roll(self, pid):
        """
        Called when a client sends {"type":"roll"}.
        Rolls dice, broadcasts dice, stores pending dice for the player,
        and if no valid moves exist, consumes the dice and advances turn.
        """
        from game.game_logic import roll_dice, valid_moves_for_player

        if pid != self.game.current_player_id():
            await self.send_to(pid, {"type": "info", "msg": "Not your turn"})
            return

        dice = roll_dice()
        self.pending_dice[pid] = dice

        await self.broadcast({"type": "dice", "player": pid, "value": dice})

        options = valid_moves_for_player(self.game, pid, dice)

        if not options:
            # no valid moves: discard dice, advance turn
            del self.pending_dice[pid]
            self.game.next_turn()
            await self.broadcast_state()
            return
        else:
            # send an info to the player listing available tokens (optional)
            await self.send_to(pid, {"type": "info", "msg": f"Dice={dice}. Send move <token_index> to move. Available tokens: {options}"})

    async def handle_move(self, pid, token_index):
        from game.game_logic import valid_moves_for_player, apply_move

        if pid != self.game.current_player_id():
            await self.send_to(pid, {"type": "info", "msg": "Not your turn"})
            return

        if pid not in self.pending_dice:
            await self.send_to(pid, {"type": "info", "msg": "You must roll before moving"})
            return

        dice = self.pending_dice[pid]

        # Get which tokens are actually allowed to move
        valid_tokens = valid_moves_for_player(self.game, pid, dice)

        # Check if player selected a token that is valid
        if token_index not in valid_tokens:
            await self.send_to(pid, {
                "type": "info",
                "msg": f"Invalid token selected. Valid tokens: {valid_tokens}"
            })
            # do NOT remove pending dice
            # do NOT end turn
            return

        # Now apply the move (valid)
        del self.pending_dice[pid]
        xtra_turn = apply_move(self.game, pid, token_index, dice)

        # broadcast updated state
        await self.broadcast_state()

        # check for winner
        if self.game.winner:
            await self.broadcast({"type": "winner", "player": self.game.winner})
            return

    # if no extra turn, next player
        if not extra_turn:
            self.game.next_turn()

        await self.broadcast_state()


    async def broadcast(self, msg):
        for handler in list(self.clients.values()):
            try:
                await handler.send(msg)
            except Exception:
                pass

    async def broadcast_state(self):
        msg = {"type": "state", "state": self.game.to_dict()}
        await self.broadcast(msg)


if __name__ == "__main__":
    print(">>> Launching GameServer")
    server = GameServer()
    asyncio.run(server.start())
    print(">>> Server stopped")
