import uuid

from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.delivery.application.commands.ports.delivery_repository import DeliveryRepository
from app.delivery.domain.entities.delivery import Delivery
from app.delivery.domain.exceptions import (
    DeliveryAlreadyInProgressError,
)
from app.delivery.infrastructure.persistence.sqlalchemy.models.delivery import DeliveryModel


class SqlAlchemyDeliveryRepository(DeliveryRepository):
    @staticmethod
    def _to_model(entity: Delivery) -> DeliveryModel:
        return DeliveryModel(
            id=entity.id,
            version_id=entity.version_id,
            status=entity.status,
            error=entity.error,
            started_at=entity.started_at,
        )

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def add(self, delivery: Delivery) -> None:
        model = self._to_model(delivery)
        self._session.add(model)
        try:
            await self._session.flush()
        except IntegrityError as exc:
            cause = getattr(exc.orig, "__cause__", None)
            constraint = getattr(cause, "constraint_name", None)
            if constraint == "uq_deliveries_version_id_in_progress":
                raise DeliveryAlreadyInProgressError(
                    f"Version {delivery.version_id} already has a delivery in progress"
                ) from exc
            raise

    async def update(self, delivery: Delivery) -> None:
        model = await self._session.get(DeliveryModel, delivery.id)
        if model is None:
            raise LookupError(f"Delivery {delivery.id} not found")
        model.status = delivery.status
        model.error = delivery.error
        await self._session.flush()

    async def count_by_version(self, version_id: uuid.UUID) -> int:
        result = await self._session.scalar(
            select(func.count())
            .select_from(DeliveryModel)
            .where(DeliveryModel.version_id == version_id)
        )
        return result or 0
