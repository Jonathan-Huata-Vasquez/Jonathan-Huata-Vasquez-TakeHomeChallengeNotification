from typing import Annotated

from fastapi import Depends

from app.delivery.public import SendDelivery
from app.notification.application.commands.create_notification import CreateNotificationHandler


def get_create_notification_handler() -> CreateNotificationHandler:
    raise NotImplementedError


CreateNotificationHandlerDep = Annotated[
    CreateNotificationHandler, Depends(get_create_notification_handler)
]


def get_send_delivery() -> SendDelivery:
    raise NotImplementedError


SendDeliveryDep = Annotated[SendDelivery, Depends(get_send_delivery)]
