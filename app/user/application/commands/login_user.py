from dataclasses import dataclass

from app.user.application.commands.ports.access_token_issuer import AccessTokenIssuer
from app.user.application.commands.ports.password_hasher import PasswordHasher
from app.user.application.commands.ports.user_repository import UserRepository
from app.user.domain.exceptions.user import InvalidCredentialsError


@dataclass
class LoginUserCommand:
    email: str
    password: str


class LoginUserHandler:
    def __init__(
        self,
        user_repository: UserRepository,
        password_hasher: PasswordHasher,
        access_token_issuer: AccessTokenIssuer,
    ) -> None:
        self._user_repository = user_repository
        self._password_hasher = password_hasher
        self._access_token_issuer = access_token_issuer

    async def handle(self, command: LoginUserCommand) -> str:
        email_formatted = command.email.strip().lower()
        user = await self._user_repository.get_by_email(email_formatted)
        if user is None:
            raise InvalidCredentialsError

        is_same_password = await self._password_hasher.verify(command.password, user.password_hash)
        if not is_same_password:
            raise InvalidCredentialsError
        token = self._access_token_issuer.issue(user_id=user.id)
        return token
