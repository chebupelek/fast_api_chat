from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException
from sqlalchemy import delete

from ..integrations import channel_cache
from ..messages.models import Message
from ..realtime.hub import audience, notify
from ..servers.schemas import Named
from ..servers.service import require_owner
from ..transaction import commit
from .models import Channel

from ..dependencies import session, user_id
from . import service
from .schemas import ChannelInput

router = APIRouter(prefix="/servers/{sid}/channels", tags=["channels"])


@router.post("", status_code=201)
def create(sid: int, data: ChannelInput, tasks: BackgroundTasks, uid=Depends(user_id), db=Depends(session)):
    created = service.create(db, sid, uid, data)
    notify(tasks, audience(db, sid), "channel.created", server_id=sid, channel_id=created["id"])
    return created


@router.get("")
def channels(sid: int, uid=Depends(user_id), db=Depends(session)):
    return service.channels(db, sid, uid)

def managed(db, sid, cid, uid):
    require_owner(db, sid, uid)
    channel = db.get(Channel, cid)
    if channel is None or channel.server_id != sid:
        raise HTTPException(404, "Канал не найден")
    return channel


@router.patch("/{cid}")
def rename(sid: int, cid: int, data: Named, tasks: BackgroundTasks, uid=Depends(user_id), db=Depends(session)):
    channel = managed(db, sid, cid, uid)
    channel.name = data.name
    commit(db)
    channel_cache.invalidate(sid)
    notify(tasks, audience(db, sid), "channel.updated", server_id=sid, channel_id=cid)
    return {"id": cid, "name": channel.name, "kind": channel.kind}


@router.delete("/{cid}")
def remove(sid: int, cid: int, tasks: BackgroundTasks, uid=Depends(user_id), db=Depends(session)):
    channel = managed(db, sid, cid, uid)
    db.execute(delete(Message).where(Message.channel_id == cid))
    db.delete(channel)
    commit(db)
    channel_cache.invalidate(sid)
    notify(tasks, audience(db, sid), "channel.deleted", server_id=sid, channel_id=cid)
    return {"id": cid}
