from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.main.health import router as health_router
from app.shared.database import engine


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    # Startup: nothing to do for now
    yield
    # Shutdown: close the pooled connections to the database
    await engine.dispose()


def create_app() -> FastAPI:
    app = FastAPI(title="Notifications API", debug=False, lifespan=lifespan)
    app.include_router(health_router)
    return app


