import logging
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.main.health import router as health_router
from app.main.user_wiring import provide_login_user_handler, provide_register_user_handler
from app.shared.database import engine
from app.user.api.dependencies import get_login_user_handler, get_register_user_handler
from app.user.api.router import router as user_router


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    # Startup: nothing to do for now
    yield
    # Shutdown: close the pooled connections to the database
    await engine.dispose()


def create_app() -> FastAPI:
    logging.basicConfig(level=logging.INFO)
    app = FastAPI(title="Notifications API", debug=False, lifespan=lifespan)
    app.include_router(health_router)
    app.include_router(user_router)
    app.dependency_overrides[get_register_user_handler] = provide_register_user_handler
    app.dependency_overrides[get_login_user_handler] = provide_login_user_handler
    return app
