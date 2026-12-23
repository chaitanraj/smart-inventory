import asyncio

import psycopg

from shared.db import PSYCOPG_URL

connections = set()


async def broadcast(event):
    for websocket in list(connections):
        try:
            await websocket.send_json({"event": event})
        except Exception:
            connections.discard(websocket)


def wait_for_notifies(conn):
    return [n.channel for n in conn.notifies(timeout=1)]


async def listen_to_db():
    conn = psycopg.connect(PSYCOPG_URL, autocommit=True)
    conn.execute("LISTEN stock_changed")
    conn.execute("LISTEN alerts_changed")
    while True:
        channels = await asyncio.to_thread(wait_for_notifies, conn)
        for channel in channels:
            await broadcast(channel)
