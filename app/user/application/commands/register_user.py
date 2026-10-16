from dataclasses import dataclass

from app.user.application.commands.ports.password_hasher import PasswordHasher
from app.user.application.commands.ports.unit_of_work import UnitOfWork
from app.user.application.commands.ports.user_repository import UserRepository
from app.user.domain.entities.user import User


@dataclass
class RegisterUserCommand:
    password: str
    email: str


class RegisterUserHandler:
    def __init__(
        self,
        user_repository: UserRepository,
        password_hasher: PasswordHasher,
        unit_of_work: UnitOfWork,
    ):
        self._userRepository = user_repository
        self._passwordHasher = password_hasher
        self._unit_of_work = unit_of_work

    async def handle(self, command: RegisterUserCommand) -> User:
        formatted_email: str = command.email.lower().strip()
        password_hashed: str = await self._passwordHasher.hash(command.password)
        newUser: User = User(email=formatted_email, password_hash=password_hashed)
        await self._userRepository.add(newUser)
        await self._unit_of_work.commit()
        return newUser
