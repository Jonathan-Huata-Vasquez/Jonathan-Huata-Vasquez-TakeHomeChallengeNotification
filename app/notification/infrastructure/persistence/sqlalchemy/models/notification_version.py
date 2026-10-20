import datetime
import uuid

import sqlalchemy as sa
from sqlalchemy import DateTime, ForeignKey, Index
from sqlalchemy.orm import Mapped, mapped_column

from app.channels.channel import Channel
from app.notification.infrastructure.persistence.sqlalchemy.models.notification import (
    NotificationModel,
)
from app.shared.database import Base, enum_values
from app.shared.ids import new_id


class NotificationVersionModel(Base):
    __tablename__ = "notification_versions"
    __table_args__ = (
        Index(
            "ix_notification_versions_notification_id_created_at", "notification_id", "created_at"
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=new_id)
    notification_id: Mapped[uuid.UUID] = mapped_column(ForeignKey(NotificationModel.id))
    created_at: Mapped[datetime.datetime] = mapped_column(DateTime(timezone=True))
    channel: Mapped[Channel] = mapped_column(
        sa.Enum(Channel, values_callable=enum_values, name="channel")
    )
    recipient: Mapped[str]
    title: Mapped[str]
    content: Mapped[str]
