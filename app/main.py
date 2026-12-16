from contextlib import asynccontextmanager

from fastapi import FastAPI

from . import health
from .auth import router as auth
from .db import engine


@asynccontextmanager
async def lifespan(app):
    try:
        yield
    finally:
        engine.dispose()


def create_app():
    app = FastAPI(title="Messenger", lifespan=lifespan)
    for module in (health, auth):
        app.include_router(module.router)
    return app


app = create_app()