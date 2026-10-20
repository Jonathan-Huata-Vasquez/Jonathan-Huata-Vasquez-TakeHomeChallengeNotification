import datetime
import uuid
from dataclasses import dataclass


@dataclass
class Notification:
    id: uuid.UUID
    user_id: uuid.UUID
    created_at: datetime.datetime
    deleted_at: datetime.datetime | None = None
