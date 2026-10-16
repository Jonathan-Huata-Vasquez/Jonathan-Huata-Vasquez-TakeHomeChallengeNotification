from typing import Annotated

from fastapi import Depends

from app.user.application.commands.login_user import LoginUserHandler
from app.user.application.commands.register_user import RegisterUserHandler


def get_register_user_handler() -> RegisterUserHandler:
    raise NotImplementedError


def get_login_user_handler() -> LoginUserHandler:
    raise NotImplementedError


RegisterUserHandlerDep = Annotated[RegisterUserHandler, Depends(get_register_user_handler)]
LoginUserHandlerDep = Annotated[LoginUserHandler, Depends(get_login_user_handler)]
