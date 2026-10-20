import datetime
import uuid

from sqlalchemy import DateTime, Enum, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column

from app.delivery.domain.delivery_status import DeliveryStatus
from app.shared.database import Base, enum_values
from app.shared.ids import new_id


class DeliveryModel(Base):
    __tablename__ = "deliveries"
    
    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=new_id)
    version_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("notification_versions.id"))
    status: Mapped[DeliveryStatus] = mapped_column(
        Enum(DeliveryStatus, value_callables=enum_values, name="delivery_status")
    )
    error: Mapped[str | None]
    started_at: Mapped[datetime.datetime] = mapped_column(DateTime(timezone=True))
