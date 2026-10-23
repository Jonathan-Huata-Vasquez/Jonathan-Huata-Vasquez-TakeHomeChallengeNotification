import logging
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError

from app.channels.channel import Channel
from app.main.channels_wiring import provide_channel_registry
from app.main.delivery_wiring import provide_send_delivery
from app.main.error_handlers import validation_exception_handler
from app.main.health import router as health_router
from app.main.notification_wiring import (
    provide_create_notification_handler,
    provide_delete_notification_handler,
    provide_edit_notification_handler,
    provide_get_notification_handler,
    provide_list_notification_deliveries_handler,
    provide_list_notifications_handler,
    provide_resend_notification_handler,
)
from app.main.user_wiring import provide_login_user_handler, provide_register_user_handler
from app.notification.api.dependencies import (
    get_create_notification_handler,
    get_delete_notification_handler,
    get_edit_notification_handler,
    get_list_notification_deliveries_handler,
    get_list_notifications_handler,
    get_notification_handler,
    get_resend_notification_handler,
    get_send_delivery,
)
from app.notification.api.router import router as notification_router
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
    channel_registry = provide_channel_registry()
    missing_channels = set(Channel) - channel_registry.registered_channels()
    if missing_channels:
        raise RuntimeError(
            f"Channels without a registered strategy: {sorted(missing_channels)}",
        )

    app = FastAPI(title="Notifications API", debug=False, lifespan=lifespan)
    app.include_router(health_router)
    app.include_router(user_router)
    app.include_router(notification_router)
    app.dependency_overrides[get_register_user_handler] = provide_register_user_handler
    app.dependency_overrides[get_login_user_handler] = provide_login_user_handler
    app.dependency_overrides[get_create_notification_handler] = provide_create_notification_handler
    app.dependency_overrides[get_send_delivery] = provide_send_delivery
    app.dependency_overrides[get_list_notifications_handler] = provide_list_notifications_handler
    app.dependency_overrides[get_notification_handler] = provide_get_notification_handler
    app.dependency_overrides[get_edit_notification_handler] = provide_edit_notification_handler
    app.dependency_overrides[get_delete_notification_handler] = provide_delete_notification_handler
    app.dependency_overrides[get_resend_notification_handler] = provide_resend_notification_handler
    app.dependency_overrides[get_list_notification_deliveries_handler] = (
        provide_list_notification_deliveries_handler
    )
    app.add_exception_handler(RequestValidationError, validation_exception_handler)
    return app
