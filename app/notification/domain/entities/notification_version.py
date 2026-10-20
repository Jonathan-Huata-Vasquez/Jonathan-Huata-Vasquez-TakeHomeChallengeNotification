import datetime
import uuid
from dataclasses import dataclass

from app.channels.channel import Channel


@dataclass(frozen=True)
class NotificationVersion:
    id: uuid.UUID
    notification_id: uuid.UUID
    created_at: datetime.datetime
    channel: Channel
    recipient: str
    title: str
    content: str
