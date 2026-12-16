from sqlalchemy import ForeignKey, Identity, String, TIMESTAMP
from sqlalchemy.orm import Mapped, mapped_column

from ..db import Base
from datetime import datetime
from ..timestamps import now


class User(Base):
    __tablename__ = "chat_users"
    id: Mapped[int] = mapped_column(Identity(), primary_key=True)
    name: Mapped[str] = mapped_column(String(80), unique=True)
    password_hash: Mapped[str] = mapped_column(String(255))
    created_at: Mapped[datetime | None] = mapped_column(TIMESTAMP(), default=now)
    
    
class LoginSession(Base):
    __tablename__ = "login_sessions"
    token_hash: Mapped[str] = mapped_column(String(64), primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("chat_users.id"))
    expires_at: Mapped[int]