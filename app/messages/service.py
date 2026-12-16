from ..channels.policies import require_publisher
from ..channels.service import access_channel
from ..transaction import commit
from .models import Message
from .repository import page
from ..timestamps import iso


def serialize(row):
    return {"id": row.id, "channel_id": row.channel_id, "author_id": row.author_id, "text": row.text, "created_at": iso(row.created_at), "updated_at": iso(row.updated_at)}


def publish(db, channel_id, user_id, text):
    channel = access_channel(db, channel_id, user_id)
    require_publisher(db, channel, user_id)
    message = Message(channel_id=channel.id, author_id=user_id, text=text)
    db.add(message)
    commit(db)
    return serialize(message)


def history(db, channel_id, user_id, before, limit):
    access_channel(db, channel_id, user_id)
    return [serialize(row) for row in page(db, channel_id, before, limit)]