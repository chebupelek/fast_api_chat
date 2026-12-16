from hashlib import sha256
from secrets import token_urlsafe

from fastapi import HTTPException
from sqlalchemy import select
from time import time
from ..timestamps import iso

from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError

from ..transaction import commit
from .models import LoginSession, User

hasher = PasswordHasher()


def digest(token):
    return sha256(token.encode()).hexdigest()


def register(db, name, password):
    user = User(name=name, password_hash=hasher.hash(password))
    db.add(user)
    commit(db)
    return {"id": user.id, "name": user.name, "created_at": iso(user.created_at)}


def login(db, name, password):
    user = db.scalar(select(User).where(User.name == name))
    
    if user is None:
        raise HTTPException(401, "Invalid credentials")
    try:
        hasher.verify(user.password_hash, password)
    except VerifyMismatchError as exc:
        raise HTTPException(401, "Invalid credentials") from exc
    
    token = token_urlsafe(32)
    db.add(LoginSession(token_hash=digest(token), user_id=user.id, expires_at=int(time()) + 86400))
    commit(db)
    return {"token": token, "user_id": user.id}


def identify(db, token):
    row = db.get(LoginSession, digest(token))
    
    if row is None or row.expires_at <= time():
        raise HTTPException(401, "Invalid or expired token")
    
    return row.user_id


def logout(db, token):
    row = db.get(LoginSession, digest(token))
    
    if row is None:
        raise HTTPException(401, 'Invalid token')
    
    db.delete(row)
    commit(db)
    return {"ok": True}