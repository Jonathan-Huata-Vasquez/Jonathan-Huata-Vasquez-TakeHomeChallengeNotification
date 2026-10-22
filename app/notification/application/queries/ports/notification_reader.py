import uuid
from abc import ABC, abstractmethod

from app.notification.application.queries.notification_view import NotificationView


class NotificationReader(ABC):
    @abstractmethod
    async def list_by_user(self, user_id: uuid.UUID) -> list[NotificationView]: ...
