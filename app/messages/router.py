from fastapi import APIRouter, Depends, Query

from ..dependencies import session, user_id
from . import service
from .schemas import Body

router = APIRouter(tags=["messages"])


@router.post("/channels/{cid}/messages", status_code=201)
def send(cid: int, data: Body, uid=Depends(user_id), db=Depends(session)):
    return service.publish(db, cid, uid, data.text)


@router.get("/channels/{cid}/messages")
def messages(cid: int, before: int | None = None, limit: int = Query(30, ge=1, le=100),
             uid=Depends(user_id), db=Depends(session)):
    return service.history(db, cid, uid, before, limit)