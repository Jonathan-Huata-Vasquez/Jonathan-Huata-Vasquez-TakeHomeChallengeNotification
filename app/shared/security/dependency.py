import uuid
from typing import Annotated

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.shared.config import SettingsDep
from app.shared.security.access_token import InvalidAccessTokenError, decode_access_token

bearer_scheme = HTTPBearer(auto_error=False, bearerFormat="JWT")

BearerCredentialsDep = Annotated[HTTPAuthorizationCredentials | None, Depends(bearer_scheme)]


async def get_current_user_id(
    bearer_credentials: BearerCredentialsDep, settings: SettingsDep
) -> uuid.UUID:
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )

    if bearer_credentials is None or bearer_credentials.credentials is None:
        raise credentials_exception
    try:
        user_id = decode_access_token(
            token=bearer_credentials.credentials,
            secret_key=settings.jwt_secret_key,
            algorithm=settings.jwt_algorithm,
        )
        return user_id

    except InvalidAccessTokenError as e:
        raise credentials_exception from e


CurrentUserIdDep = Annotated[uuid.UUID, Depends(get_current_user_id)]
