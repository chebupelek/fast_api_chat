from fastapi import APIRouter, BackgroundTasks, Depends

from sqlalchemy import select

from ..dependencies import session, token, user_id
from ..realtime.hub import notify
from ..servers.models import Membership
from ..servers.schemas import Named
from ..timestamps import iso
from ..transaction import commit

from . import service
from .models import User
from .schemas import Credentials

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", status_code=201)
def register(data: Credentials, db=Depends(session)):
    return service.register(db, data.name, data.password)


@router.post("/login")
def login(data: Credentials, db=Depends(session)):
    return service.login(db, data.name, data.password)


@router.post("/logout")
def logout(value=Depends(token), db=Depends(session)):
    return service.logout(db, value)

@router.get("/me")
def profile(uid=Depends(user_id), db=Depends(session)):
    user = db.get(User, uid)
    return {
        "id": uid,
        "name": user.name,
        "created_at": iso(user.created_at)
    }
    
@router.patch("/me")
def rename(data: Named, tasks: BackgroundTasks, uid=Depends(user_id), db=Depends(session)):
    user = db.get(User, uid)
    user.name = data.name
    commit(db)
    shared = (
        select(Membership.server_id)
        .where(Membership.user_id == uid)
    )
    peers = (
        select(Membership.user_id)
        .where(Membership.server_id.in_(shared))
    )
    notify(
        tasks,
        set(db.scalars(peers)) | {uid},
        "user.updated",
        user_id=uid
    )
    return profile(uid, db)