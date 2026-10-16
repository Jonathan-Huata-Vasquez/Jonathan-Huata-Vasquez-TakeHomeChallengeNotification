from fastapi import APIRouter, HTTPException, status

from app.user.api.dependencies import LoginUserHandlerDep, RegisterUserHandlerDep
from app.user.api.schemas import LoginRequest, RegisterUserRequest, TokenResponse, UserResponse
from app.user.application.commands.login_user import LoginUserCommand
from app.user.application.commands.register_user import RegisterUserCommand
from app.user.domain.entities.user import User
from app.user.domain.exceptions.user import EmailAlreadyRegisteredError, InvalidCredentialsError

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", status_code=status.HTTP_201_CREATED)
async def register(body: RegisterUserRequest, handler: RegisterUserHandlerDep) -> UserResponse:
    cmd = RegisterUserCommand(email=body.email, password=body.password)
    try:
        new_user: User = await handler.handle(cmd)
    except EmailAlreadyRegisteredError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT, detail="Email already registered"
        ) from exc

    response: UserResponse = UserResponse(email=new_user.email, id=new_user.id)
    return response


@router.post("/login", status_code=status.HTTP_200_OK)
async def login(body: LoginRequest, handler: LoginUserHandlerDep) -> TokenResponse:
    cmd = LoginUserCommand(email=body.email, password=body.password)
    try:
        token = await handler.handle(cmd)
    except InvalidCredentialsError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, 
            detail="Invalid Credrantials",
            headers={"WWW-Authenticate": "Bearer"}
        ) from exc
    response = TokenResponse(access_token=token)
    return response
