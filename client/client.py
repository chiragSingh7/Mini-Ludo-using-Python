# client/client.py
import asyncio
import sys
from common.protocol import encode, decode

async def client_task(host="127.0.0.1", port=8888):
    reader, writer = await asyncio.open_connection(host, port)

    async def send(msg: dict):
        writer.write(encode(msg))
        await writer.drain()

    async def listen():
        while not reader.at_eof():
            raw = await reader.readline()
            if not raw:
                break
            msg = decode(raw)
            if not msg:
                continue
            await handle_msg(msg)

    async def handle_msg(msg: dict):
        t = msg.get("type")
        if t == "welcome":
            print(f">> Welcome. You are player id {msg.get('id')} name={msg.get('name')}")
        elif t == "info":
            print(">> INFO:", msg.get("msg"))
        elif t == "dice":
            print(f">> DICE: Player {msg.get('player')} rolled {msg.get('value')}")
        elif t == "state":
            s = msg.get("state")
            print(">> GAME STATE:")
            print_state(s)
        elif t == "winner":
            print(">> WINNER:", msg.get("player"))
        else:
            print(">> MSG:", msg)

    def print_state(s):
        print("  started:", s.get("started"))
        print("  turn_order:", s.get("turn_order"))
        print("  current_turn_index:", s.get("current_turn_index"))
        print("  board_size:", s.get("board_size"))
        for pid, p in s.get("players", {}).items():
            print(f"  Player {pid} {p['name']}: tokens={p['tokens']} finished={p['finished']}")
        print("-" * 30)

    # spawn listener
    asyncio.create_task(listen())

    loop = asyncio.get_event_loop()
    print("Connected. Commands: 'roll' or 'move <token_index>' (e.g. move 0) or 'state'")

    while True:
        line = await loop.run_in_executor(None, sys.stdin.readline)
        if not line:
            break
        cmd = line.strip()
        if not cmd:
            continue
        if cmd == "roll":
            await send({"type": "roll"})
        elif cmd.startswith("move"):
            parts = cmd.split()
            if len(parts) != 2:
                print("Usage: move <token_index>")
                continue
            try:
                idx = int(parts[1])
            except:
                print("token index must be integer")
                continue
            await send({"type": "move", "token": idx})
        elif cmd == "state":
            await send({"type": "state_request"})
        else:
            print("Unknown command. Use 'roll' or 'move <n>' or 'state'")

if __name__ == "__main__":
    try:
        asyncio.run(client_task())
    except KeyboardInterrupt:
        print("Client exiting")
