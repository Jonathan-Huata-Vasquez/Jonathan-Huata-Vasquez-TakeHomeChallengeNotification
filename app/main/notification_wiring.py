from typing import Annotated

from fastapi import Depends

from app.channels.registry import ChannelRegistry
from app.delivery.public import DeliveryReader
from app.main.channels_wiring import provide_channel_registry
from app.main.delivery_wiring import provide_get_delivery_reader
from app.notification.application.commands.create_notification import CreateNotificationHandler
from app.notification.application.commands.delete_notification import DeleteNotificationHandler
from app.notification.application.commands.edit_notification import EditNotificationHandler
from app.notification.application.commands.ports.notification_repository import (
    NotificationRepository,
)
from app.notification.application.commands.resend_notification import ResendNotificationHandler
from app.notification.application.queries.get_notification import GetNotificationHandler
from app.notification.application.queries.list_notification_deliveries import (
    ListNotificationDeliveriesHandler,
)
from app.notification.application.queries.list_notifications import ListNotificationsHandler
from app.notification.application.queries.ports.notification_reader import NotificationReader
from app.notification.infrastructure.persistence.sqlalchemy.notification_repository import (
    SqlAlchemyNotificationRepository,
)
from app.notification.infrastructure.persistence.sqlalchemy.readers.notification_reader import (
    SqlAlchemyNotificationReader,
)
from app.shared.database import SessionDep
from app.shared.shared_wiring import provide_unit_of_work
from app.shared.unit_of_work import UnitOfWork


def provide_notification_repository(session: SessionDep) -> NotificationRepository:
    return SqlAlchemyNotificationRepository(session=session)


def provide_create_notification_handler(
    notification_repository: Annotated[
        NotificationRepository, Depends(provide_notification_repository)
    ],
    unit_of_work: Annotated[UnitOfWork, Depends(provide_unit_of_work)],
    channel_registry: Annotated[ChannelRegistry, Depends(provide_channel_registry)],
) -> CreateNotificationHandler:
    return CreateNotificationHandler(
        notification_repository=notification_repository,
        unit_of_work=unit_of_work,
        channel_registry=channel_registry,
    )


def provide_notification_reader(session: SessionDep) -> NotificationReader:
    return SqlAlchemyNotificationReader(session=session)


def provide_list_notifications_handler(
    reader: Annotated[NotificationReader, Depends(provide_notification_reader)],
) -> ListNotificationsHandler:
    return ListNotificationsHandler(reader=reader)


def provide_get_notification_handler(
    reader: Annotated[NotificationReader, Depends(provide_notification_reader)],
) -> GetNotificationHandler:
    return GetNotificationHandler(reader=reader)


def provide_edit_notification_handler(
    notification_repository: Annotated[
        NotificationRepository, Depends(provide_notification_repository)
    ],
    unit_of_work: Annotated[UnitOfWork, Depends(provide_unit_of_work)],
    channel_registry: Annotated[ChannelRegistry, Depends(provide_channel_registry)],
) -> EditNotificationHandler:
    return EditNotificationHandler(
        notification_repository=notification_repository,
        unit_of_work=unit_of_work,
        channel_registry=channel_registry,
    )


def provide_delete_notification_handler(
    notification_repository: Annotated[
        NotificationRepository, Depends(provide_notification_repository)
    ],
    unit_of_work: Annotated[UnitOfWork, Depends(provide_unit_of_work)],
    delivery_reader: Annotated[DeliveryReader, Depends(provide_get_delivery_reader)],
) -> DeleteNotificationHandler:
    return DeleteNotificationHandler(
        notification_repository=notification_repository,
        unit_of_work=unit_of_work,
        delivery_reader=delivery_reader,
    )


def provide_resend_notification_handler(
    notification_repository: Annotated[
        NotificationRepository, Depends(provide_notification_repository)
    ],
    delivery_reader: Annotated[DeliveryReader, Depends(provide_get_delivery_reader)],
) -> ResendNotificationHandler:
    return ResendNotificationHandler(
        delivery_reader=delivery_reader, notification_repository=notification_repository
    )


def provide_list_notification_deliveries_handler(
    notification_reader: Annotated[NotificationReader, Depends(provide_notification_reader)],
    delivery_reader: Annotated[DeliveryReader, Depends(provide_get_delivery_reader)],
) -> ListNotificationDeliveriesHandler:
    return ListNotificationDeliveriesHandler(
        delivery_reader=delivery_reader, notification_reader=notification_reader
    )
