import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.notification.application.queries.notification_view import NotificationView
from app.notification.application.queries.ports.notification_reader import NotificationReader
from app.notification.infrastructure.persistence.sqlalchemy.models.notification import (
    NotificationModel,
)
from app.notification.infrastructure.persistence.sqlalchemy.models.notification_version import (
    NotificationVersionModel,
)


class SqlAlchemyNotificationReader(NotificationReader):
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def list_by_user(self, user_id: uuid.UUID) -> list[NotificationView]:
        stmt = (
            select(
                NotificationModel.id,
                NotificationModel.created_at,
                NotificationVersionModel.channel,
                NotificationVersionModel.recipient,
                NotificationVersionModel.title,
                NotificationVersionModel.content,
                (NotificationVersionModel.created_at).label("updated_at"),
            )
            .distinct(NotificationModel.id)
            .select_from(NotificationModel)
            .join(
                NotificationVersionModel,
                NotificationVersionModel.notification_id == NotificationModel.id,
            )
            .where(NotificationModel.user_id == user_id, NotificationModel.deleted_at.is_(None))
            .order_by(
                NotificationModel.id.desc(),
                NotificationVersionModel.created_at.desc(),
                NotificationVersionModel.id.desc(),
            )
        )

        result = await self._session.execute(stmt)
        return [
            NotificationView(
                id=row.id,
                created_at=row.created_at,
                channel=row.channel,
                recipient=row.recipient,
                title=row.title,
                content=row.content,
                updated_at=row.updated_at,
            )
            for row in result
        ]
