from sqlalchemy import Identity, Text, ForeignKey, Index
from sqlalchemy.orm import Mapped, mapped_column

from ..db import Base


class Message(Base):
    __tablename__ = "messages"
    __table_args__ = (Index("ix_message_history", "channel_id", "id"),)
    id: Mapped[int] = mapped_column(Identity(), primary_key=True)
    channel_id: Mapped[int] = mapped_column(ForeignKey("channels.id"))
    author_id: Mapped[int] = mapped_column(ForeignKey("chat_users.id"))
    text: Mapped[str] = mapped_column(Text)