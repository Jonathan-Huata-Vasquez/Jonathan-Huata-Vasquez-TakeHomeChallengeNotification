import uuid
from dataclasses import dataclass

from app.notification.application.queries.notification_view import NotificationView
from app.notification.application.queries.ports.notification_reader import NotificationReader
from app.notification.domain.exceptions import NotificationNotFoundError


@dataclass(frozen=True)
class GetNotificationQuery:
    user_id: uuid.UUID
    notification_id: uuid.UUID


class GetNotificationHandler:
    def __init__(self, reader: NotificationReader) -> None:
        self._reader = reader

    async def handle(self, query: GetNotificationQuery) -> NotificationView:
        result = await self._reader.get_for_user(
            user_id=query.user_id, notification_id=query.notification_id
        )
        if result is None:
            raise NotificationNotFoundError(query.notification_id)
        return result
