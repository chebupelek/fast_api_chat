from fastapi import APIRouter, Depends

from ..dependencies import session
from . import service
from .schemas import Credentials

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", status_code=201)
def register(data: Credentials, db=Depends(session)):
    return service.register(db, data.name, data.password)