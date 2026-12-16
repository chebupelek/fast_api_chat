from sqlalchemy import Identity, String, ForeignKey, TIMESTAMP
from sqlalchemy.orm import Mapped, mapped_column

from ..db import Base
from datetime import datetime
from ..timestamps import now


class Server(Base):
    __tablename__ = "servers"
    id: Mapped[int] = mapped_column(Identity(), primary_key=True)
    name: Mapped[str] = mapped_column(String(80))
    owner_id: Mapped[int] = mapped_column(ForeignKey("chat_users.id")),
    created_at: Mapped[datetime | None] = mapped_column(TIMESTAMP(), default=now)


class Membership(Base):
    __tablename__ = "members"
    server_id: Mapped[int] = mapped_column(ForeignKey("servers.id"), primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("chat_users.id"), primary_key=True)