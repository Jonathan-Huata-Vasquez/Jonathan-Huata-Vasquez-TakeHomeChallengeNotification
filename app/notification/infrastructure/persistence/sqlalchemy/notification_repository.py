import uuid

from sqlalchemy import select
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
    def _notification_to_entity(model: NotificationModel) -> Notification:
        return Notification(
            id=model.id,
            user_id=model.user_id,
            created_at=model.created_at,
            deleted_at=model.deleted_at,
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

    @staticmethod
    def _version_to_entity(model: NotificationVersionModel) -> NotificationVersion:
        return NotificationVersion(
            id=model.id,
            notification_id=model.notification_id,
            created_at=model.created_at,
            channel=model.channel,
            recipient=model.recipient,
            title=model.title,
            content=model.content,
        )

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def add(self, notification: Notification, version: NotificationVersion) -> None:
        notification_model = self._notification_to_model(notification)
        notification_version_model = self._version_to_model(version)
        self._session.add_all([notification_model, notification_version_model])
        await self._session.flush()

    async def get_by_id(self, notification_id: uuid.UUID) -> Notification | None:
        notification_model = await self._session.get(NotificationModel, notification_id)
        if notification_model is None:
            return None
        return self._notification_to_entity(model=notification_model)

    async def get_current_version(self, notification_id: uuid.UUID) -> NotificationVersion:
        stmt = (
            select(NotificationVersionModel)
            .where(NotificationVersionModel.notification_id == notification_id)
            .order_by(
                NotificationVersionModel.created_at.desc(), NotificationVersionModel.id.desc()
            )
            .limit(1)
        )

        version_model = (await self._session.scalars(stmt)).one()
        return self._version_to_entity(version_model)

    async def add_version(self, version: NotificationVersion) -> None:
        model = self._version_to_model(version)
        self._session.add(model)
        await self._session.flush()

    async def get_version_ids(self, notification_id: uuid.UUID) -> list[uuid.UUID]:
        stmt = select(NotificationVersionModel.id).where(
            NotificationVersionModel.notification_id == notification_id
        )
        rows = (await self._session.scalars(stmt)).all()
        return list(rows)

    async def update(self, notification: Notification) -> None:
        model = await self._session.get(NotificationModel, notification.id)
        if model is None:
            raise LookupError(f"Notification {notification.id} not found")
        model.deleted_at = notification.deleted_at
        await self._session.flush()
