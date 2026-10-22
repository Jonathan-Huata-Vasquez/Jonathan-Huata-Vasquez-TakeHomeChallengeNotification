import uuid
from abc import ABC, abstractmethod
from collections.abc import Sequence


class DeliveryReader(ABC):
    @abstractmethod
    async def has_in_progress(self, version_ids: Sequence[uuid.UUID]) -> bool: ...
