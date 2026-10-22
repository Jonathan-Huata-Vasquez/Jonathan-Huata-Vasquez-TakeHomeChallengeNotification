import datetime
import uuid
from dataclasses import dataclass

from app.channels.channel import Channel


@dataclass(frozen=True)
class NotificationView:
    id: uuid.UUID
    channel: Channel
    created_at: datetime.datetime
    updated_at: datetime.datetime
