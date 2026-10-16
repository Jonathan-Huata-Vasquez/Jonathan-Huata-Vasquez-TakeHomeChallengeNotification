from app.shared.database import SessionDep
from app.user.application.commands.register_user import RegisterUserHandler
from app.user.infrastructure.persistence.sqlalchemy.repositories.user_repository import (
    SQLAlchemyUserRepository,
)
from app.user.infrastructure.persistence.sqlalchemy.unit_of_work import SQLAlchemyUnitOfWork
from app.user.infrastructure.security.argon2_password_hasher import Argon2PasswordHasher


def provide_register_user_handler(session: SessionDep) -> RegisterUserHandler:
    return RegisterUserHandler(
        SQLAlchemyUserRepository(session=session),
        Argon2PasswordHasher(),
        SQLAlchemyUnitOfWork(session),
    )
