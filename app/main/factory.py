from fastapi import FastAPI

from app.api.router import api_router
from app.main.config.settings import Settings, get_settings


def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or get_settings()
    app = FastAPI(title=settings.name, debug=settings.debug)
    app.include_router(api_router)
    return app