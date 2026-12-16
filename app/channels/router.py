from fastapi import APIRouter, Depends

from ..dependencies import session, user_id
from . import service
from .schemas import ChannelInput

router = APIRouter(prefix="/servers/{sid}/channels", tags=["channels"])


@router.post("", status_code=201)
def create(sid: int, data: ChannelInput, uid=Depends(user_id), db=Depends(session)):
    return service.create(db, sid, uid, data)


@router.get("")
def channels(sid: int, uid=Depends(user_id), db=Depends(session)):
    return service.channels(db, sid, uid)

def managed(db, sid, cid, uid):
    require_owner(db, sid, uid)
    channel = db.get(Channel, cid)
    if channel is None or channel.server_id != sid:
        raise HTTPException(
            404,
            "Канал не найден"
        )
    return channel


@router.patch("/{cid}")
def rename(
    sid: int,
    cid: int,
    data: Named,
    tasks: BackgroundTasks,
    uid=Depends(user_id),
    db=Depends(session)
):
    channel = managed(db, sid, cid, uid)
    channel.name = data.name
    commit(db)
    channel_cache.invalidate(sid)
    notify(
        tasks,
        audience(db, sid),
        "channel.updated",
        server_id=sid,
        channel_id=cid
    )
    return {
        "id": cid,
        "name": channel.name,
        "kind": channel.kind
    }
    
@router.delete("/{cid}")
def remove(
    sid: int,
    cid: int,
    tasks: BackgroundTasks,
    uid=Depends(user_id),
    db=Depends(session)
):
    channel = managed(db, sid, cid, uid)
    db.execute(
        delete(Message)
        .where(Message.channel_id == cid)
    )
    db.delete(channel)
    commit(db)
    channel_cache.invalidate(sid)
    notify(
        tasks,
        audience(db, sid),
        "channel.deleted",
        server_id=sid,
        channel_id=cid
    )
    return {"id": cid}