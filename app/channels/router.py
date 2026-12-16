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