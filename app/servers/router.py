from fastapi import APIRouter, Depends

from ..dependencies import session, user_id
from . import service
from .schemas import Named

router = APIRouter(prefix="/servers", tags=["servers"])


@router.post("", status_code=201)
def create(data: Named, uid=Depends(user_id), db=Depends(session)):
    return service.create(db, uid, data.name)


@router.get("")
def mine(uid=Depends(user_id), db=Depends(session)):
    return service.mine(db, uid)


@router.put("/{sid}/members/{member_id}")
def join(sid: int, member_id: int, uid=Depends(user_id), db=Depends(session)):
    return service.join(db, sid, uid, member_id)