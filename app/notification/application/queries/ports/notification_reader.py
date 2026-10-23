import uuid
from abc import ABC, abstractmethod

from app.notification.application.queries.notification_view import NotificationView


class NotificationReader(ABC):
    @abstractmethod
    async def list_by_user(self, user_id: uuid.UUID) -> list[NotificationView]: ...

    @abstractmethod
    async def get_for_user(
        self, notification_id: uuid.UUID, user_id: uuid.UUID
    ) -> NotificationView | None: ...

    @abstractmethod
    async def get_version_ids(
        self, notification_id: uuid.UUID, user_id: uuid.UUID
    ) -> list[uuid.UUID]: ...
