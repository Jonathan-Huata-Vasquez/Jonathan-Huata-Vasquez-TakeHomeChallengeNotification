import uuid
from collections.abc import Sequence

from sqlalchemy import exists, select
from sqlalchemy.ext.asyncio import AsyncSession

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
