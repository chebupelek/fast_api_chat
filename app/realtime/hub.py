from collections import defaultdict

from fastapi import HTTPException, WebSocketDisconnect
from starlette.concurrency import run_in_threadpool

from ..auth.service import identify
from ..db import sessions

subscribers = defaultdict(dict)


def validate(token):
    with sessions() as db:
        identify(db, token)


async def broadcast(cid, message):
    peers = subscribers.get(cid, {})
    for socket, token in tuple(peers.items()):
        try:
            await run_in_threadpool(validate, token)
            await socket.send_json({"type": "message.created", **message})
        except HTTPException:
            peers.pop(socket, None)
            try:
                await socket.close(code=1008)
            except (RuntimeError, OSError):
                pass
        except (WebSocketDisconnect, RuntimeError, OSError):
            peers.pop(socket, None)
            
def audience(db, sid):
    return set(db.scalars(select(Membership.user_id).where(Membership.server_id == sid)))

def notify(tasks, users, kind, **payload):
    tasks.add_task(broadcast, set(users), {"type": kind, **payload})