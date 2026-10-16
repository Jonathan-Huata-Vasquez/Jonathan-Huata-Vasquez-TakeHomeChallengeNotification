import uuid
from abc import ABC, abstractmethod


class AccessTokenIssuer(ABC):
    @abstractmethod
    def issue(self, user_id: uuid.UUID) -> str: ...
