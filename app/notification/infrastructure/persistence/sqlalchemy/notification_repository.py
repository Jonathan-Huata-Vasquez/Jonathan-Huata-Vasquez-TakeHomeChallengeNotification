from sqlalchemy.ext.asyncio import AsyncSession

from app.notification.application.commands.ports.notification_repository import (
    NotificationRepository,
)
from app.notification.domain.entities.notification import Notification
from app.notification.domain.entities.notification_version import NotificationVersion
from app.notification.infrastructure.persistence.sqlalchemy.models.notification import (
    NotificationModel,
)
from app.notification.infrastructure.persistence.sqlalchemy.models.notification_version import (
    NotificationVersionModel,
)


class SqlAlchemyNotificationRepository(NotificationRepository):
    @staticmethod
    def _notification_to_model(entity: Notification) -> NotificationModel:
        return NotificationModel(
            id=entity.id,
            user_id=entity.user_id,
            created_at=entity.created_at,
            deleted_at=entity.deleted_at,
        )

    @staticmethod
    def _version_to_model(entity: NotificationVersion) -> NotificationVersionModel:
        return NotificationVersionModel(
            id=entity.id,
            notification_id=entity.notification_id,
            created_at=entity.created_at,
            channel=entity.channel,
            recipient=entity.recipient,
            title=entity.title,
            content=entity.content,
        )

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def add(self, notification: Notification, version: NotificationVersion) -> None:
        model_notification = self._notification_to_model(notification)
        model_notification_version = self._version_to_model(version)
        self._session.add_all([model_notification, model_notification_version])
        await self._session.flush()
