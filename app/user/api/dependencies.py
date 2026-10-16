from typing import Annotated

from fastapi import Depends

from app.user.application.commands.register_user import RegisterUserHandler


def get_register_user_handler() -> RegisterUserHandler:
    raise NotImplementedError


RegisterUserHandlerDep = Annotated[RegisterUserHandler, Depends(get_register_user_handler)]
