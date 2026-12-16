from pydantic import Field

from ..servers.schemas import Named


class Credentials(Named):
    password: str = Field(min_length=8, max_length=128)