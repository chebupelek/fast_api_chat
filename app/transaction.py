from fastapi import HTTPException
from sqlalchemy.exc import IntegrityError


def commit(db):
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(409, "Конфликт записи") from exc