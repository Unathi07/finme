from datetime import UTC, datetime, timedelta

import jwt
from pwdlib import PasswordHash

from app.core.config import settings

_password_hash = PasswordHash.recommended()

# A real hash of a throwaway password, used to keep login timing uniform (see login route).
DUMMY_PASSWORD_HASH = _password_hash.hash("not-a-real-password")


def hash_password(password: str) -> str:
    """Return a salted Argon2id hash of the password."""
    return _password_hash.hash(password)


def verify_password(password: str, password_hash: str) -> bool:
    """Check a typed password against a stored hash."""
    return _password_hash.verify(password, password_hash)


def create_access_token(user_id: int) -> str:
    """Create a signed JWT that identifies the user and expires soon."""
    now = datetime.now(UTC)
    payload = {
        "sub": str(user_id),
        "iat": now,
        "exp": now + timedelta(minutes=settings.access_token_expire_minutes),
    }
    return jwt.encode(payload, settings.secret_key, algorithm=settings.jwt_algorithm)


def decode_access_token(token: str) -> int | None:
    """Return the user id inside a valid token, or None if it is invalid or expired."""
    try:
        payload = jwt.decode(
            token,
            settings.secret_key,
            algorithms=[settings.jwt_algorithm],
            options={"require": ["exp", "sub"]},
        )
        return int(payload["sub"])
    except (jwt.InvalidTokenError, KeyError, ValueError):
        return None
