from argon2 import PasswordHasher

from ..transaction import commit
from .models import User

hasher = PasswordHasher()


def register(db, name, password):
    user = User(name=name, password_hash=hasher.hash(password))
    db.add(user)
    commit(db)
    return {"id": user.id, "name": user.name}