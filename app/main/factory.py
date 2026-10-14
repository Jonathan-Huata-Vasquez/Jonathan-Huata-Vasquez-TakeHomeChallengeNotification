from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api.router import api_router
from app.main.config.settings import Settings, get_settings
from app.shared.database import engine


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: nothing to do for now
    yield
    # Shutdown: close the pooled connections to the database
    await engine.dispose()


def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or get_settings()
    app = FastAPI(title=settings.name, debug=settings.debug, lifespan=lifespan)
    app.include_router(api_router)
    return app


