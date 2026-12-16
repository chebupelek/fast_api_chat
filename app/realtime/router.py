import asyncio

from fastapi import APIRouter, HTTPException, WebSocket, WebSocketDisconnect
from starlette.concurrency import run_in_threadpool

from ..auth.service import identify
from ..channels.service import access_channel
from ..db import sessions
from .hub import subscribers

router = APIRouter()


@router.websocket("/ws/{cid}")
async def subscribe(socket: WebSocket, cid: int):
    await socket.accept()
    try:
        token = await asyncio.wait_for(socket.receive_text(), 15)
        def validate():
            with sessions() as db:
                uid = identify(db, token)
                access_channel(db, cid, uid)
        try:
            await run_in_threadpool(validate)
        except HTTPException:
            await socket.close(code=1008)
            return
        subscribers[cid][socket] = token
        await socket.send_json({"type": "ready"})
        while True:
            await socket.receive_text()
    except TimeoutError:
        await socket.close(code=1008)
    except WebSocketDisconnect:
        pass
    finally:
        peers = subscribers.get(cid)
        if peers is not None:
            peers.pop(socket, None)
            if not peers:
                subscribers.pop(cid, None)
                
@router.websocket("/ws")
async def personal(socket: WebSocket):
    await subscribe(socket)
    
@router.websocket("/ws/{cid}")
async def by_channel(socket: WebSocket, cid: int):
    await subscribe(socket, cid)