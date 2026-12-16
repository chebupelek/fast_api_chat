from alembic import context

from app.db import Base, engine
from app.auth.models import LoginSession, User
from app.channels.models import Channel
from app.messages.models import Message
from app.servers.models import Membership, Server

with engine.connect() as connection:
    context.configure(connection=connection, target_metadata=Base.metadata)
    with context.begin_transaction():
        context.run_migrations()