from abc import ABC, abstractmethod

from app.user.domain.entities.user import User


class UserRepository(ABC):
    @abstractmethod
    async def add(self, user: User) -> None: ...
