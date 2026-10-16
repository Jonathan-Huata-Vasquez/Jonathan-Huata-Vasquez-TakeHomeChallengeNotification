import uuid
from typing import Annotated

from pydantic import BaseModel, EmailStr, Field


class RegisterUserRequest(BaseModel):
    password: Annotated[str,Field(min_length=8)]
    email: EmailStr 


class UserResponse(BaseModel):
    id: uuid.UUID
    email: str














