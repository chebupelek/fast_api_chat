from sqlalchemy import Identity, String, ForeignKey, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from ..db import Base


class Channel(Base):
    __tablename__ = "channels"
    __table_args__ = (UniqueConstraint("server_id", "name"),)
    id: Mapped[int] = mapped_column(Identity(), primary_key=True)
    server_id: Mapped[int] = mapped_column(ForeignKey("servers.id"))
    name: Mapped[str] = mapped_column(String(80))
    kind: Mapped[str] = mapped_column(String(20))