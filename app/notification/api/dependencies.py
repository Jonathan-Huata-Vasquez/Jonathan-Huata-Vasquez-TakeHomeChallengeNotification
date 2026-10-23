from typing import Annotated

from fastapi import Depends

from app.delivery.public import SendDelivery
from app.notification.application.commands.create_notification import CreateNotificationHandler
from app.notification.application.commands.delete_notification import DeleteNotificationHandler
from app.notification.application.commands.edit_notification import EditNotificationHandler
from app.notification.application.commands.resend_notification import ResendNotificationHandler
from app.notification.application.queries.get_notification import GetNotificationHandler
from app.notification.application.queries.list_notification_deliveries import (
    ListNotificationDeliveriesHandler,
)
from app.notification.application.queries.list_notifications import ListNotificationsHandler


def get_create_notification_handler() -> CreateNotificationHandler:
    raise NotImplementedError


CreateNotificationHandlerDep = Annotated[
    CreateNotificationHandler, Depends(get_create_notification_handler)
]


def get_send_delivery() -> SendDelivery:
    raise NotImplementedError


SendDeliveryDep = Annotated[SendDelivery, Depends(get_send_delivery)]


def get_list_notifications_handler() -> ListNotificationsHandler:
    raise NotImplementedError


ListNotificationsHandlerDep = Annotated[
    ListNotificationsHandler, Depends(get_list_notifications_handler)
]


def get_notification_handler() -> GetNotificationHandler:
    raise NotImplementedError


GetNotificationHandlerDep = Annotated[GetNotificationHandler, Depends(get_notification_handler)]


def get_edit_notification_handler() -> EditNotificationHandler:
    raise NotImplementedError


EditNotificationHandlerDep = Annotated[
    EditNotificationHandler, Depends(get_edit_notification_handler)
]


def get_delete_notification_handler() -> DeleteNotificationHandler:
    raise NotImplementedError


DeleteNotificationHandlerDep = Annotated[
    DeleteNotificationHandler, Depends(get_delete_notification_handler)
]


def get_resend_notification_handler() -> ResendNotificationHandler:
    raise NotImplementedError


ResendNotificationHandlerDep = Annotated[
    ResendNotificationHandler, Depends(get_resend_notification_handler)
]


def get_list_notification_deliveries_handler() -> ListNotificationDeliveriesHandler:
    raise NotImplementedError


ListNotificationDeliveriesHandlerDep = Annotated[
    ListNotificationDeliveriesHandler, Depends(get_list_notification_deliveries_handler)
]
