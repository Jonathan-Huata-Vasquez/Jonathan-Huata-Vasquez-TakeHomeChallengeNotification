import uuid

import jwt
from pydantic import SecretStr, ValidationError

from app.shared.security.token_payload import TokenPayload


class InvalidAccessTokenError(Exception):
    pass


def decode_access_token(token: str, secret_key: SecretStr, algorithm: str) -> uuid.UUID:
    try:
        payload = jwt.decode(
            jwt=token,
            key=secret_key.get_secret_value(),
            algorithms=[algorithm],
            options={"require": ["exp", "iat", "sub"]},
        )
        token_payload = TokenPayload.model_validate(payload)
        user_id = uuid.UUID(token_payload.sub)
        return user_id
    except (jwt.InvalidTokenError, ValidationError, ValueError) as e:
        raise InvalidAccessTokenError from e
