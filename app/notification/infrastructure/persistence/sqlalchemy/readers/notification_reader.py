import datetime
import uuid

from sqlalchemy import Row, Select, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.channels.channel import Channel
from app.notification.application.queries.notification_view import NotificationView
from app.notification.application.queries.ports.notification_reader import NotificationReader
from app.notification.infrastructure.persistence.sqlalchemy.models.notification import (
    NotificationModel,
)
from app.notification.infrastructure.persistence.sqlalchemy.models.notification_version import (
    NotificationVersionModel,
)

type _ViewRow = tuple[uuid.UUID, datetime.datetime, Channel, str, str, str, datetime.datetime]


class SqlAlchemyNotificationReader(NotificationReader):
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def list_by_user(self, user_id: uuid.UUID) -> list[NotificationView]:
        result = await self._session.execute(self._base_stmt(user_id))
        return [self._to_view(row) for row in result]

    async def get_for_user(
        self, notification_id: uuid.UUID, user_id: uuid.UUID
    ) -> NotificationView | None:
        stmt = self._base_stmt(user_id).where(NotificationModel.id == notification_id)
        row = (await self._session.execute(stmt)).one_or_none()
        return None if row is None else self._to_view(row)

    async def get_version_ids(
        self, notification_id: uuid.UUID, user_id: uuid.UUID
    ) -> list[uuid.UUID]:
        stmt = (
            select(NotificationVersionModel.id)
            .join(
                NotificationModel, NotificationModel.id == NotificationVersionModel.notification_id
            )
            .where(
                NotificationModel.user_id == user_id,
                NotificationModel.id == notification_id,
                NotificationModel.deleted_at.is_(None),
            )
        )
        version_ids = (await self._session.scalars(stmt)).all()
        return list(version_ids)

    @staticmethod
    def _base_stmt(user_id: uuid.UUID) -> Select[_ViewRow]:
        """The user's notifications, not deleted, each one with its current version."""
        return (
            select(
                NotificationModel.id,
                NotificationModel.created_at,
                NotificationVersionModel.channel,
                NotificationVersionModel.recipient,
                NotificationVersionModel.title,
                NotificationVersionModel.content,
                NotificationVersionModel.created_at.label("updated_at"),
            )
            .join(
                NotificationVersionModel,
                NotificationVersionModel.notification_id == NotificationModel.id,
            )
            .where(
                NotificationModel.user_id == user_id,
                NotificationModel.deleted_at.is_(None),
            )
            .distinct(NotificationModel.id)
            .order_by(
                NotificationModel.id.desc(),
                NotificationVersionModel.created_at.desc(),
                NotificationVersionModel.id.desc(),
            )
        )

    @staticmethod
    def _to_view(row: Row[_ViewRow]) -> NotificationView:
        return NotificationView(
            id=row.id,
            created_at=row.created_at,
            channel=row.channel,
            recipient=row.recipient,
            title=row.title,
            content=row.content,
            updated_at=row.updated_at,
        )
