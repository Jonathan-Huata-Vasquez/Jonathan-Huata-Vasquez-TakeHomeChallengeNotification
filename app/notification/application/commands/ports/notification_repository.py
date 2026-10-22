import uuid
from abc import ABC, abstractmethod

from app.notification.domain.entities.notification import Notification
from app.notification.domain.entities.notification_version import NotificationVersion


class NotificationRepository(ABC):
    @abstractmethod
    async def add(self, notification: Notification, version: NotificationVersion) -> None: ...

    @abstractmethod
    async def get_by_id(self, notification_id: uuid.UUID) -> Notification | None: ...

    @abstractmethod
    async def get_current_version(self, notification_id: uuid.UUID) -> NotificationVersion: ...

    @abstractmethod
    async def add_version(self, version: NotificationVersion) -> None: ...

    @abstractmethod
    async def get_version_ids(self, notification_id: uuid.UUID) -> list[uuid.UUID]: ...

    @abstractmethod
    async def update(self, notification: Notification) -> None: ...
