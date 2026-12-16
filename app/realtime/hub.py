import asyncio
from contextlib import suppress

from fastapi import HTTPException, WebSocketDisconnect
from sqlalchemy import select
from starlette.concurrency import run_in_threadpool

from ..auth.service import identify
from ..db import sessions
from ..servers.models import Membership

connections = {}


def audience(db, sid):
    return set(db.scalars(select(Membership.user_id).where(Membership.server_id == sid)))


def notify(tasks, users, kind, **payload):
    tasks.add_task(broadcast, set(users), {"type": kind, **payload})


def allowed(uid, token, event):
    with sessions() as db:
        if identify(db, token) != uid:
            return False
        sid = event.get("server_id")
        if sid and event["type"] not in ("member.removed", "server.deleted"):
            if db.get(Membership, (sid, uid)) is None:
                return False
        return True


async def deliver(socket, peer, event):
    uid, token, cid, lock = peer
    if cid is not None and (event.get("channel_id") != cid or not event["type"].startswith("message.")):
        return
    try:
        async with lock:
            if await run_in_threadpool(allowed, uid, token, event):
                await asyncio.wait_for(socket.send_json(event), timeout=4)
    except (HTTPException, WebSocketDisconnect, RuntimeError, OSError, asyncio.TimeoutError):
        connections.pop(socket, None)
        with suppress(RuntimeError, OSError, WebSocketDisconnect):
            await socket.close(code=1008)


async def broadcast(users, event):
    await asyncio.gather(*(deliver(ws, peer, event)
                           for ws, peer in list(connections.items()) if peer[0] in users))
