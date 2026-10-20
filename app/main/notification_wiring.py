from typing import Annotated

from fastapi import Depends

from app.channels.registry import ChannelRegistry
from app.main.channels_wiring import provide_channel_registry
from app.notification.application.commands.create_notification import CreateNotificationHandler
from app.notification.application.commands.ports.notification_repository import (
    NotificationRepository,
)
from app.notification.infrastructure.persistence.sqlalchemy.notification_repository import (
    SqlAlchemyNotificationRepository,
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
