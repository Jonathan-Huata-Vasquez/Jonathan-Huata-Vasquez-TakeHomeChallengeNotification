import uuid
from dataclasses import dataclass

from app.delivery.public import DeliveryReader, DeliveryStatus
from app.notification.application.commands.ports.notification_repository import (
    NotificationRepository,
)
from app.notification.domain.entities.notification_version import NotificationVersion
from app.notification.domain.exceptions import (
    NotificationNotFoundError,
    NotificationNotResendableError,
)


@dataclass(frozen=True)
class ResendNotificationCommand:
    notification_id: uuid.UUID
    user_id: uuid.UUID


class ResendNotificationHandler:
    def __init__(
        self, notification_repository: NotificationRepository, delivery_reader: DeliveryReader
    ) -> None:
        self._notification_repository = notification_repository
        self._delivery_reader = delivery_reader

    async def handle(self, command: ResendNotificationCommand) -> NotificationVersion:
        notification = await self._notification_repository.get_by_id(command.notification_id)
        if notification is None or not notification.is_available(command.user_id):
            raise NotificationNotFoundError(command.notification_id)

        current_version = await self._notification_repository.get_current_version(
            notification_id=command.notification_id
        )

        last_version_status = await self._delivery_reader.get_last_status(
            version_id=current_version.id
        )

        if last_version_status is None or last_version_status is not DeliveryStatus.FAILED:
            raise NotificationNotResendableError(command.notification_id)

        return current_version
