from typing import Annotated

from fastapi import Depends

from app.shared.config import Settings, get_settings
from app.shared.database import SessionDep
from app.user.application.commands.login_user import LoginUserHandler
from app.user.application.commands.ports.access_token_issuer import AccessTokenIssuer
from app.user.application.commands.ports.password_hasher import PasswordHasher
from app.user.application.commands.ports.unit_of_work import UnitOfWork
from app.user.application.commands.ports.user_repository import UserRepository
from app.user.application.commands.register_user import RegisterUserHandler
from app.user.infrastructure.persistence.sqlalchemy.repositories.user_repository import (
    SQLAlchemyUserRepository,
)
from app.user.infrastructure.persistence.sqlalchemy.unit_of_work import SQLAlchemyUnitOfWork
from app.user.infrastructure.security.argon2_password_hasher import Argon2PasswordHasher
from app.user.infrastructure.security.jwt_access_token_issuer import JwtAccessTokenIssuer


def provide_user_repository(session: SessionDep) -> UserRepository:
    return SQLAlchemyUserRepository(session)


def provide_unit_of_work(session: SessionDep) -> UnitOfWork:
    return SQLAlchemyUnitOfWork(session)


def provide_password_hasher() -> PasswordHasher:
    return Argon2PasswordHasher()


def provide_access_token_issuer(
    settings: Annotated[Settings, Depends(get_settings)],
) -> AccessTokenIssuer:
    return JwtAccessTokenIssuer(
        secret_key=settings.jwt_secret_key,
        algorithm=settings.jwt_algorithm,
        expiration_minutes=settings.jwt_expiration_minutes,
    )


def provide_register_user_handler(
    user_repository: Annotated[UserRepository, Depends(provide_user_repository)],
    unit_of_work: Annotated[UnitOfWork, Depends(provide_unit_of_work)],
    password_hasher: Annotated[PasswordHasher, Depends(provide_password_hasher)],
) -> RegisterUserHandler:
    return RegisterUserHandler(
        user_repository=user_repository,
        password_hasher=password_hasher,
        unit_of_work=unit_of_work,
    )


def provide_login_user_handler(
    user_repository: Annotated[UserRepository, Depends(provide_user_repository)],
    password_hasher: Annotated[PasswordHasher, Depends(provide_password_hasher)],
    access_token_issuer: Annotated[AccessTokenIssuer, Depends(provide_access_token_issuer)],
) -> LoginUserHandler:

    return LoginUserHandler(
        user_repository=user_repository,
        password_hasher=password_hasher,
        access_token_issuer=access_token_issuer,
    )
