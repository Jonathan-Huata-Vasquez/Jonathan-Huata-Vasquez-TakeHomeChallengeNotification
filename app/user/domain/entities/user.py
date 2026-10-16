import uuid
from dataclasses import dataclass, field

from app.shared.ids import new_id


@dataclass
class User:
    id: uuid.UUID = field(default_factory=new_id, kw_only=True)
    email: str
    password_hash: str
