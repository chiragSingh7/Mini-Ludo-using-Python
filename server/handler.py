# server/handler.py
import asyncio
from common.protocol import encode, decode
from common.utils import log

class ClientHandler:
    def __init__(self, server, player_id, reader, writer):
        self.server = server
        self.pid = player_id
        self.reader = reader
        self.writer = writer

    async def send(self, msg: dict):
        try:
            self.writer.write(encode(msg))
            await self.writer.drain()
        except Exception:
            # ignore send errors (client might be gone)
            pass

    async def run(self):
        """
        Asynchronous receive loop for a single client.
        Accepts messages of form JSON lines:
        {"type":"roll"} or {"type":"move","token":0}
        """
        try:
            while not self.reader.at_eof():
                raw = await self.reader.readline()
                if not raw:
                    break
                msg = decode(raw)
                if not msg:
                    continue
                t = msg.get("type")
                if t == "roll":
                    await self.server.handle_roll(self.pid)
                elif t == "move":
                    token = msg.get("token")
                    # token might come as string; coerce
                    try:
                        token_index = int(token)
                    except Exception:
                        await self.send({"type": "info", "msg": "Invalid token index"})
                        continue
                    await self.server.handle_move(self.pid, token_index)
                elif t == "state_request":
                    await self.send({"type": "state", "state": self.server.game.to_dict()})
                else:
                    await self.send({"type": "info", "msg": f"Unknown message type: {t}"})
        except Exception as e:
            log("Client handler error:", e)
        finally:
            log(f"Player-{self.pid} disconnected")
            # let server cleanup
            self.server.remove_player(self.pid)
            try:
                self.writer.close()
                await self.writer.wait_closed()
            except Exception:
                pass
