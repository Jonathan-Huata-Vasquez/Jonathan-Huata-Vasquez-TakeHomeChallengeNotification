import uuid
from dataclasses import dataclass
from datetime import UTC, datetime

from app.delivery.public import DeliveryReader
from app.notification.application.commands.ports.notification_repository import (
    NotificationRepository,
)
from app.notification.domain.exceptions import (
    NotificationHasDeliveryInProgressError,
    NotificationNotFoundError,
)
from app.shared.unit_of_work import UnitOfWork


@dataclass(frozen=True)
class DeleteNotificationCommand:
    notification_id: uuid.UUID
    user_id: uuid.UUID


class DeleteNotificationHandler:
    def __init__(
        self,
        notification_repository: NotificationRepository,
        delivery_reader: DeliveryReader,
        unit_of_work: UnitOfWork,
    ) -> None:
        self._notification_repository = notification_repository
        self._delivery_reader = delivery_reader
        self._unit_of_work = unit_of_work

    async def handle(self, command: DeleteNotificationCommand) -> None:
        notification = await self._notification_repository.get_by_id(command.notification_id)
        if notification is None or not notification.is_available(user_id=command.user_id):
            raise NotificationNotFoundError(command.notification_id)

        version_ids = await self._notification_repository.get_version_ids(
            notification_id=command.notification_id
        )
        has_delivery_in_progress = await self._delivery_reader.has_in_progress(version_ids)
        if has_delivery_in_progress:
            raise NotificationHasDeliveryInProgressError(command.notification_id)

        notification.delete(datetime.now(UTC))
        await self._notification_repository.update(notification)
        await self._unit_of_work.commit()
