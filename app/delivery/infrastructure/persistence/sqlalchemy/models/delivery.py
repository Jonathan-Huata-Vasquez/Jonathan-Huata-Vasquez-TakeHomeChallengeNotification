import datetime
import uuid

from sqlalchemy import CheckConstraint, DateTime, Enum, ForeignKey, Index, text
from sqlalchemy.orm import Mapped, mapped_column

from app.delivery.domain.delivery_status import DeliveryStatus
from app.shared.database import Base, enum_values
from app.shared.ids import new_id


class DeliveryModel(Base):
    __tablename__ = "deliveries"


    __table_args__ = (
        # one shipment per version
        Index(
            "uq_deliveries_version_id_in_progress",
            "version_id",
            unique=True,
            postgresql_where=text("status = 'in_progress'"),
        ),
        Index("ix_deliveries_version_id_started_at", "version_id", "started_at"),
        CheckConstraint(
            "(status != 'failed' AND error IS NULL) OR (status = 'failed' AND error IS NOT NULL)",
            name="ck_deliveries_error_matches_status",
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=new_id)
    version_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("notification_versions.id"))
    status: Mapped[DeliveryStatus] = mapped_column(
        Enum(DeliveryStatus, values_callable=enum_values, name="delivery_status")
    )
    error: Mapped[str | None]
    started_at: Mapped[datetime.datetime] = mapped_column(DateTime(timezone=True))
