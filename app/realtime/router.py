import asyncio

from fastapi import APIRouter, HTTPException, WebSocket, WebSocketDisconnect
from starlette.concurrency import run_in_threadpool

from ..auth.service import identify
from ..channels.service import access_channel
from ..db import sessions
from .hub import connections

router = APIRouter()


def authenticate(token, cid):
    with sessions() as db:
        uid = identify(db, token)
        if cid is not None:
            access_channel(db, cid, uid)
        return uid


async def subscribe(socket, cid=None):
    await socket.accept()
    try:
        token = await asyncio.wait_for(socket.receive_text(), 15)
        uid = await run_in_threadpool(authenticate, token, cid)
        lock = asyncio.Lock()
        async with lock:
            connections[socket] = (uid, token, cid, lock)
            await socket.send_json({"type": "ready"})
        while True:
            await socket.receive_text()
    except (HTTPException, asyncio.TimeoutError):
        await socket.close(code=1008)
    except WebSocketDisconnect:
        pass
    finally:
        connections.pop(socket, None)


@router.websocket("/ws")
async def personal(socket: WebSocket):
    await subscribe(socket)


@router.websocket("/ws/{cid}")
async def by_channel(socket: WebSocket, cid: int):
    await subscribe(socket, cid)
