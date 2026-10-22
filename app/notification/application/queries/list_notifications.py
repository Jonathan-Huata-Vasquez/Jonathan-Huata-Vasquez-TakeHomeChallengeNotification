import uuid
from dataclasses import dataclass

from app.notification.application.queries.notification_view import NotificationView
from app.notification.application.queries.ports.notification_reader import NotificationReader


@dataclass(frozen=True)
class ListNotificationsQuery:
    user_id: uuid.UUID


class ListNotificationsHandler:
    def __init__(self, reader: NotificationReader) -> None:
        self._reader = reader

    async def handle(self, query: ListNotificationsQuery) -> list[NotificationView]:
        return await self._reader.list_by_user(user_id=query.user_id)
