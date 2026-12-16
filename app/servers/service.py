from fastapi import HTTPException
from sqlalchemy import select

from ..auth.models import User
from ..transaction import commit
from .models import Membership, Server


def require_member(db, server_id, user_id):
    if db.get(Membership, (server_id, user_id)) is None:
        raise HTTPException(403, "Требуется членство")


def require_owner(db, server_id, user_id):
    server = db.get(Server, server_id)
    if server is None or server.owner_id != user_id:
        raise HTTPException(403, "Требуются права владельца")


def create(db, uid, name):
    server = Server(name=name, owner_id=uid)
    db.add(server)
    db.flush()
    db.add(Membership(server_id=server.id, user_id=uid))
    commit(db)
    return {"id": server.id, "name": server.name}


def mine(db, uid):
    query = select(Server).join(Membership).where(Membership.user_id == uid).order_by(Server.id)
    return [{"id": row.id, "name": row.name} for row in db.scalars(query)]


def join(db, sid, uid, member_id):
    require_owner(db, sid, uid)
    if db.get(User, member_id) is None:
        raise HTTPException(404, "Unknown user")
    if db.get(Membership, (sid, member_id)) is None:
        db.add(Membership(server_id=sid, user_id=member_id))
        commit(db)
    return {"user_id": member_id}