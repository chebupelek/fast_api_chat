from .db import sessions


def session():
    with sessions() as db:
        yield db