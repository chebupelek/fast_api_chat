from fastapi import APIRouter, Depends

from ..dependencies import session, token
from . import service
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