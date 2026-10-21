import uuid
from abc import ABC, abstractmethod

from app.delivery.domain.entities.delivery import Delivery


class DeliveryRepository(ABC):
    @abstractmethod
    async def add(self, delivery: Delivery) -> None: ...

    @abstractmethod
    async def update(self, delivery: Delivery) -> None: ...

    @abstractmethod
    async def count_by_version(self, version_id: uuid.UUID) -> int: ...
