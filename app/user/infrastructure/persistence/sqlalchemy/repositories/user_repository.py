from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.user.application.commands.ports.user_repository import UserRepository
from app.user.domain.entities.user import User
from app.user.domain.exceptions.user import EmailAlreadyRegisteredError
from app.user.infrastructure.persistence.sqlalchemy.models.user import UserModel


class SQLAlchemyUserRepository(UserRepository):
    def __init__(self, session: AsyncSession) -> None:
        self._session = session
        super().__init__()

    @staticmethod
    def _to_model(user: User) -> UserModel:
        return UserModel(
            id=user.id,
            email=user.email,
            password_hash=user.password_hash,
        )

    async def add(self, user: User) -> None:
        model: UserModel = SQLAlchemyUserRepository._to_model(user)
        self._session.add(model)
        try:
            await self._session.flush()
        except IntegrityError as exc:
            raise EmailAlreadyRegisteredError from exc
