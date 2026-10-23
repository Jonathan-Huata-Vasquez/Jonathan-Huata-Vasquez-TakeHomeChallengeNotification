import uuid
from collections.abc import Sequence

from sqlalchemy import exists, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.delivery.application.queries.delivery_view import DeliveryView
from app.delivery.application.queries.ports.delivery_reader import DeliveryReader
from app.delivery.domain.delivery_status import DeliveryStatus
from app.delivery.infrastructure.persistence.sqlalchemy.models.delivery import DeliveryModel


class SqlAlchemyDeliveryReader(DeliveryReader):
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def has_in_progress(self, version_ids: Sequence[uuid.UUID]) -> bool:
        stmt = select(
            exists().where(
                DeliveryModel.version_id.in_(version_ids),
                DeliveryModel.status == DeliveryStatus.IN_PROGRESS,
            )
        )
        row = await self._session.scalar(stmt)
        return bool(row)

    async def get_last_status(self, version_id: uuid.UUID) -> DeliveryStatus | None:
        stmt = (
            select(DeliveryModel.status)
            .where(DeliveryModel.version_id == version_id)
            .order_by(DeliveryModel.started_at.desc(), DeliveryModel.id.desc())
            .limit(1)
        )
        status = await self._session.scalar(stmt)
        return status

    async def list_by_versions(self, version_ids: Sequence[uuid.UUID]) -> list[DeliveryView]:
        stmt = (
            select(DeliveryModel)
            .where(DeliveryModel.version_id.in_(version_ids))
            .order_by(DeliveryModel.started_at.desc(), DeliveryModel.id.desc())
        )
        models = (await self._session.scalars(stmt)).all()
        return [
            DeliveryView(
                id=model.id,
                version_id=model.version_id,
                status=model.status,
                error=model.error,
                started_at=model.started_at,
            )
            for model in models
        ]
