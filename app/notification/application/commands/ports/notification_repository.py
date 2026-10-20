from abc import ABC, abstractmethod

from app.notification.domain.entities.notification import Notification
from app.notification.domain.entities.notification_version import NotificationVersion


class NotificationRepository(ABC):
    @abstractmethod
    async def add(self, notification: Notification, version: NotificationVersion) -> None: ...
