import uuid
from dataclasses import dataclass

from app.delivery.public import DeliveryReader, DeliveryView
from app.notification.application.queries.ports.notification_reader import NotificationReader
from app.notification.domain.exceptions import NotificationNotFoundError


@dataclass(frozen=True)
class ListNotificationDeliveriesQuery:
    notification_id: uuid.UUID
    user_id: uuid.UUID


class ListNotificationDeliveriesHandler:
    def __init__(
        self, notification_reader: NotificationReader, delivery_reader: DeliveryReader
    ) -> None:
        self._notification_reader = notification_reader
        self._delivery_reader = delivery_reader

    async def handle(self, query: ListNotificationDeliveriesQuery) -> list[DeliveryView]:
        version_ids = await self._notification_reader.get_version_ids(
            user_id=query.user_id, notification_id=query.notification_id
        )
        if not version_ids:
            raise NotificationNotFoundError(query.notification_id)
        delivery_views = await self._delivery_reader.list_by_versions(version_ids)
        return delivery_views
