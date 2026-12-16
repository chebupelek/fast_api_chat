from fastapi import HTTPException
from sqlalchemy import select

from ..integrations import channel_cache
from ..servers.service import require_member, require_owner
from ..transaction import commit
from .models import Channel
from ..timestamps import iso


def access_channel(db, channel_id, user_id):
    channel = db.get(Channel, channel_id)
    if channel is None:
        raise HTTPException(404, "Канал отсутствует")
    require_member(db, channel.server_id, user_id)
    return channel


def create(db, sid, uid, data):
    require_owner(db, sid, uid)
    channel = Channel(server_id=sid, name=data.name, kind=data.kind)
    db.add(channel)
    commit(db)
    channel_cache.invalidate(sid)
    return {"id": channel.id, "name": channel.name, "kind": channel.kind}


def channels(db, sid, uid):
    require_member(db, sid, uid)
    cached = channel_cache.read(sid)
    if cached is not None:
        return cached
    rows = db.scalars(select(Channel).where(Channel.server_id == sid).order_by(Channel.id))
    result = [{"id": row.id, "name": row.name, "kind": row.kind} for row in rows]
    channel_cache.store(sid, result)
    return result