from fastapi import APIRouter, HTTPException, status

from app.user.api.dependencies import RegisterUserHandlerDep
from app.user.api.schemas import RegisterUserRequest, UserResponse
from app.user.application.commands.register_user import RegisterUserCommand
from app.user.domain.entities.user import User
from app.user.domain.exceptions.user import EmailAlreadyRegisteredError

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register",status_code=status.HTTP_201_CREATED)
async def register(body: RegisterUserRequest, handler: RegisterUserHandlerDep) -> UserResponse:
    cmd = RegisterUserCommand(email=body.email, password=body.password)
    try:
        new_user: User = await handler.handle(cmd)
    except EmailAlreadyRegisteredError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT, 
            detail="Email already registered") from exc

    response: UserResponse = UserResponse(email=new_user.email, id=new_user.id)
    return response
    







