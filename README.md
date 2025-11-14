Mini-Ludo (Minimal rules) — Asyncio server + terminal clients

Run server:
    python -m server.server

Run client (each player in its own terminal):
    python -m client.client

Commands in client:
    roll           -> roll the dice (only on your turn)
    move <index>   -> move chosen token (index 0..3)
    state          -> request current state
