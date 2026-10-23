import uuid
from abc import ABC, abstractmethod
from collections.abc import Sequence

from app.delivery.domain.delivery_status import DeliveryStatus


class DeliveryReader(ABC):
    @abstractmethod
    async def has_in_progress(self, version_ids: Sequence[uuid.UUID]) -> bool: ...

    @abstractmethod
    async def get_last_status(self, version_id: uuid.UUID) -> DeliveryStatus | None: ...
