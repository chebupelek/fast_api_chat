from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException
from sqlalchemy import delete, select

from ..auth.models import User
from ..channels.models import Channel
from ..dependencies import session, user_id
from ..integrations import channel_cache
from ..messages.models import Message
from ..realtime.hub import audience, notify
from ..transaction import commit
from . import service
from .models import Membership, Server
from .schemas import Named

router = APIRouter(prefix="/servers", tags=["servers"])


@router.post("", status_code=201)
def create(data: Named, tasks: BackgroundTasks, uid=Depends(user_id), db=Depends(session)):
    server = service.create(db, uid, data.name)
    notify(tasks, [uid], "server.created", server_id=server["id"])
    return server


@router.get("")
def mine(uid=Depends(user_id), db=Depends(session)):
    return service.mine(db, uid)


@router.patch("/{sid}")
def rename(sid: int, data: Named, tasks: BackgroundTasks, uid=Depends(user_id), db=Depends(session)):
    service.require_owner(db, sid, uid)
    server = db.get(Server, sid)
    server.name = data.name
    commit(db)
    notify(tasks, audience(db, sid), "server.updated", server_id=sid)
    return service.describe(server)


@router.delete("/{sid}")
def remove(sid: int, tasks: BackgroundTasks, uid=Depends(user_id), db=Depends(session)):
    service.require_owner(db, sid, uid)
    recipients = audience(db, sid)
    channels = select(Channel.id).where(Channel.server_id == sid)
    db.execute(delete(Message).where(Message.channel_id.in_(channels)).execution_options(synchronize_session=False))
    db.execute(delete(Channel).where(Channel.server_id == sid))
    db.execute(delete(Membership).where(Membership.server_id == sid))
    db.execute(delete(Server).where(Server.id == sid))
    commit(db)
    channel_cache.invalidate(sid)
    notify(tasks, recipients, "server.deleted", server_id=sid)
    return {"id": sid}


@router.get("/{sid}/members")
def members(sid: int, uid=Depends(user_id), db=Depends(session)):
    service.require_member(db, sid, uid)
    query = select(User).join(Membership).where(Membership.server_id == sid).order_by(User.id)
    return [{"id": user.id, "name": user.name} for user in db.scalars(query)]


@router.put("/{sid}/members/{member_id}")
def join(sid: int, member_id: int, tasks: BackgroundTasks, uid=Depends(user_id), db=Depends(session)):
    if service.join(db, sid, uid, member_id):
        notify(tasks, audience(db, sid), "member.added", server_id=sid, user_id=member_id)
    return {"user_id": member_id}


def remove_member(db, sid, member_id, tasks):
    if db.get(Server, sid).owner_id == member_id:
        raise HTTPException(409, "Владелец не может покинуть свой сервер")
    membership = db.get(Membership, (sid, member_id))
    if membership is None:
        raise HTTPException(404, "Участник не найден")
    recipients = audience(db, sid)
    db.delete(membership)
    commit(db)
    notify(tasks, recipients, "member.removed", server_id=sid, user_id=member_id)
    return {"user_id": member_id}


@router.delete("/{sid}/members/me")
def leave(sid: int, tasks: BackgroundTasks, uid=Depends(user_id), db=Depends(session)):
    service.require_member(db, sid, uid)
    return remove_member(db, sid, uid, tasks)


@router.delete("/{sid}/members/{member_id}")
def kick(sid: int, member_id: int, tasks: BackgroundTasks, uid=Depends(user_id), db=Depends(session)):
    service.require_owner(db, sid, uid)
    return remove_member(db, sid, member_id, tasks)
