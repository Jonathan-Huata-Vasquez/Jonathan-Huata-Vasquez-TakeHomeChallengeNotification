import datetime
import uuid
from dataclasses import dataclass
from typing import Self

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

    def has_same_content(self, other: Self) -> bool:
        return (
            self.channel == other.channel
            and self.recipient == other.recipient
            and self.title == other.title
            and self.content == other.content
        )
