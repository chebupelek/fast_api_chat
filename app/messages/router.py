from fastapi import APIRouter, Depends, Query

from ..dependencies import session, user_id
from . import service
from starlette.concurrency import run_in_threadpool
from ..db import sessions
from ..realtime.hub import broadcast
from .schemas import Body

router = APIRouter(tags=["messages"])


@router.post("/channels/{cid}/messages", status_code=201)
async def send(cid: int, data: Body, uid=Depends(user_id)):
    def save():
        with sessions() as db:
            return service.publish(db, cid, uid, data.text)
    message = await run_in_threadpool(save)
    await broadcast(cid, message)
    return message


@router.get("/channels/{cid}/messages")
def messages(cid: int, before: int | None = None, limit: int = Query(30, ge=1, le=100),
             uid=Depends(user_id), db=Depends(session)):
    return service.history(db, cid, uid, before, limit)




def owned(db, mid, uid):
    row = db.get(Message, mid)
    if row is None:
        raise HTTPException(
            404,
            "Сообщение не найдено"
        )
    channel = access_channel(
        db,
        row.channel_id,
        uid
    )
    if row.author_id != uid:
        raise HTTPException(
            403,
            "Только автор может изменить сообщение"
        )
    return row, channel.server_id



@router.patch("/messages/{mid}")
def edit(
    mid: int,
    data: Body,
    tasks: BackgroundTasks,
    uid=Depends(user_id),
    db=Depends(session)
):
    row, sid = owned(db, mid, uid)
    if row.text != data.text:
        row.text = data.text
        row.updated_at = now()
        commit(db)
        notify(
            tasks,
            audience(db, sid),
            "message.updated",
            server_id=sid,
            **service.serialize(row)
        )
    return service.serialize(row)


@router.delete("/messages/{mid}")
def remove(
    mid: int,
    tasks: BackgroundTasks,
    uid=Depends(user_id),
    db=Depends(session)
):
    row, sid = owned(db, mid, uid)
    cid = row.channel_id
    db.delete(row)
    commit(db)
    notify(
        tasks,
        audience(db, sid),
        "message.deleted",
        server_id=sid,
        channel_id=cid,
        id=mid
    )
    return {"id": mid}