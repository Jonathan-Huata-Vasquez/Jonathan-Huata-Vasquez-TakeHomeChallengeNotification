import datetime
import uuid
from dataclasses import dataclass
from typing import Self

from app.delivery.domain.delivery_status import DeliveryStatus
from app.delivery.domain.exceptions import DeliveryAlreadyFinishedError


@dataclass
class Delivery:
    id: uuid.UUID
    version_id: uuid.UUID
    status: DeliveryStatus
    error: str | None
    started_at: datetime.datetime

    @classmethod
    def start(cls, id: uuid.UUID, version_id: uuid.UUID, started_at: datetime.datetime) -> Self:
        return cls(
            id=id,
            version_id=version_id,
            status=DeliveryStatus.IN_PROGRESS,
            error=None,
            started_at=started_at,
        )

    def mark_succeeded(self) -> None:
        if self.status is not DeliveryStatus.IN_PROGRESS:
            raise DeliveryAlreadyFinishedError(f"Delivery {self.id} is already {self.status}")
        
        self.status = DeliveryStatus.SUCCEEDED

    def mark_failed(self, error: str) -> None:
        if self.status is not DeliveryStatus.IN_PROGRESS:
            raise DeliveryAlreadyFinishedError(f"Delivery {self.id} is already {self.status}")
        
        self.status = DeliveryStatus.FAILED
        self.error = error
            
