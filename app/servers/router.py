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

@router.patch("/{sid}")
def rename(
    sid: int,
    data: Named,
    tasks: BackgroundTasks,
    uid=Depends(user_id),
    db=Depends(session)
):
    service.require_owner(db, sid, uid)

    server = db.get(Server, sid)

    server.name = data.name

    commit(db)

    notify(
        tasks,
        audience(db, sid),
        "server.updated",
        server_id=sid
    )

    return service.describe(server)

@router.get("/{sid}/members")
def members(
    sid: int,
    uid=Depends(user_id),
    db=Depends(session)
):
    service.require_member(db, sid, uid)

    query = (
        select(User)
        .join(Membership)
        .where(Membership.server_id == sid)
        .order_by(User.id)
    )

    return [
        {
            "id": user.id,
            "name": user.name
        }
        for user in db.scalars(query)
    ]
   
   
 
@router.delete("/{sid}/members/me")
def leave(
    sid: int,
    tasks: BackgroundTasks,
    uid=Depends(user_id),
    db=Depends(session)
):
    service.require_member(db, sid, uid)

    return remove_member(
        db,
        sid,
        uid,
        tasks
    )
    
    
    
@router.delete("/{sid}/members/{member_id}")
def kick(
    sid: int,
    member_id: int,
    tasks: BackgroundTasks,
    uid=Depends(user_id),
    db=Depends(session)
):
    service.require_owner(db, sid, uid)

    return remove_member(
        db,
        sid,
        member_id,
        tasks
    )