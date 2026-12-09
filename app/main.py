from fastapi import FastAPI

from .health import router as health_router


def create_app():
    app = FastAPI(title="Messenger")
    app.include_router(health_router)
    return app


app = create_app()