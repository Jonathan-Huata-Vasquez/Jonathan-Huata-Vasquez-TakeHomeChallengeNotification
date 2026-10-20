from typing import Annotated

from fastapi import Depends

from app.notification.application.commands.create_notification import CreateNotificationHandler


def get_create_notification_handler() -> CreateNotificationHandler:
    raise NotImplementedError


CreateNotificationHandlerDep = Annotated[
    CreateNotificationHandler, Depends(get_create_notification_handler)
]
