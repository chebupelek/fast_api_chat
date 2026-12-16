from contextlib import asynccontextmanager

from fastapi import FastAPI

from . import health
from .auth import router as auth
from .channels import router as channels
from .db import engine
from .integrations.channel_cache import client
from .messages import router as messages
from .realtime import router as realtime
from .servers import router as servers


@asynccontextmanager
async def lifespan(app):
    try:
        yield
    finally:
        client.close()
        engine.dispose()


def create_app():
    app = FastAPI(title="Messenger", lifespan=lifespan)
    for module in (health, auth, servers, channels, messages, realtime):
        app.include_router(module.router)
    return app


app = create_app()