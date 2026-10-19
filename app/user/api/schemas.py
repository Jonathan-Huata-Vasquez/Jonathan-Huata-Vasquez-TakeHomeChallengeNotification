import uuid
from typing import Annotated

from pydantic import BaseModel, EmailStr, Field


class RegisterUserRequest(BaseModel):
    password: Annotated[str, Field(min_length=8)]
    email: EmailStr


class UserResponse(BaseModel):
    id: uuid.UUID
    email: str


class LoginRequest(BaseModel):
    password: Annotated[str, Field(min_length=8)]
    email: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class CurrentUserResponse(BaseModel):
    user_id: uuid.UUID
