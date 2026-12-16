from typing import Literal
from ..servers.schemas import Named


class ChannelInput(Named):
    kind: Literal["text", "announcement"] = "text"