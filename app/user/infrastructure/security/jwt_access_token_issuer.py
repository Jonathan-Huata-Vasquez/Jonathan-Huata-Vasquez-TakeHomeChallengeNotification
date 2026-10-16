import uuid
from datetime import UTC, datetime, timedelta
from typing import Any

import jwt
from pydantic import BaseModel, SecretStr

from app.user.application.commands.ports.access_token_issuer import AccessTokenIssuer


class TokenPayload(BaseModel):
    sub: str
    iat: datetime
    exp: datetime


class JwtAccessTokenIssuer(AccessTokenIssuer):
    def __init__(self, secret_key: SecretStr, algorithm: str, expiration_minutes: int) -> None:
        self._secret_key = secret_key.get_secret_value()
        self._algorithm = algorithm
        self._expiration_minutes = expiration_minutes

    def issue(self, user_id: uuid.UUID) -> str:
        now: datetime = datetime.now(tz=UTC)
        exp: datetime = now + timedelta(minutes=self._expiration_minutes)
        payload: dict[str, Any] = TokenPayload(sub=str(user_id), iat=now, exp=exp).model_dump()
        return jwt.encode(payload=payload, key=self._secret_key, algorithm=self._algorithm)
