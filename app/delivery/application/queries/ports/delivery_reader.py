import uuid
from abc import ABC, abstractmethod
from collections.abc import Sequence

from app.delivery.application.queries.delivery_view import DeliveryView
from app.delivery.domain.delivery_status import DeliveryStatus


class DeliveryReader(ABC):
    @abstractmethod
    async def has_in_progress(self, version_ids: Sequence[uuid.UUID]) -> bool: ...

    @abstractmethod
    async def get_last_status(self, version_id: uuid.UUID) -> DeliveryStatus | None: ...

    @abstractmethod
    async def list_by_versions(self, version_ids: Sequence[uuid.UUID]) -> list[DeliveryView]: ...
