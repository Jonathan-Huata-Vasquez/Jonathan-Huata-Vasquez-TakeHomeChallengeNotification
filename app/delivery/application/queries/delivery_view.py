import datetime
import uuid
from dataclasses import dataclass

from app.delivery.domain.delivery_status import DeliveryStatus


@dataclass(frozen=True)
class DeliveryView:
    id: uuid.UUID
    version_id: uuid.UUID
    status: DeliveryStatus
    error: str | None
    started_at: datetime.datetime
