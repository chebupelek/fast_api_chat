from fastapi import Depends, HTTPException
from fastapi.security import HTTPBearer

from .auth.service import identify
from .db import sessions

bearer = HTTPBearer(auto_error=False)


def session():
    with sessions() as db:
        yield db


def token(auth=Depends(bearer)):
    if auth is None:
        raise HTTPException(401, "Bearer token required")
    return auth.credentials


def user_id(value=Depends(token)):
    with sessions() as db:
        return identify(db, value)