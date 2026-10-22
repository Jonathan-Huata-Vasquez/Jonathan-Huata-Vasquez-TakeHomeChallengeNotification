import datetime
import uuid
from dataclasses import dataclass


@dataclass
class Notification:
    id: uuid.UUID
    user_id: uuid.UUID
    created_at: datetime.datetime
    deleted_at: datetime.datetime | None = None

    def is_available(self, user_id: uuid.UUID) -> bool:
        return self.user_id == user_id and self.deleted_at is None

    def delete(self, now: datetime.datetime) -> None:
        self.deleted_at = now
