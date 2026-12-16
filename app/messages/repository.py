from sqlalchemy import select
from .models import Message


def page(db, channel_id, before, limit):
    query = select(Message).where(Message.channel_id == channel_id)
    if before is not None:
        query = query.where(Message.id < before)
    rows = db.scalars(query.order_by(Message.id.desc()).limit(limit))
    return list(rows)