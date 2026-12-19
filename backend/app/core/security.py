from datetime import datetime, timedelta, timezone
from uuid import UUID

import jwt
from pwdlib import PasswordHash

from app.core.config import get_settings

password_hasher = PasswordHash.recommended()
_DUMMY_PASSWORD_HASH = password_hasher.hash(
    "dummy-password-used-to-equalize-login-work"
)


def hash_password(password: str) -> str:
    return password_hasher.hash(password)


def verify_password(password: str, password_hash: str | None) -> bool:
    if password_hash is None:
        password_hasher.verify(password, _DUMMY_PASSWORD_HASH)
        return False
    return password_hasher.verify(password, password_hash)


def create_access_token(user_id: UUID, email: str, display_name: str) -> str:
    settings = get_settings()
    if settings.secret_key is None:
        raise RuntimeError(
            "CODEMIND_SECRET_KEY is not configured. Set it before using account APIs."
        )
    now = datetime.now(timezone.utc)
    expires_at = now + timedelta(minutes=settings.auth_token_expiry_minutes)
    return jwt.encode(
        {
            "sub": str(user_id),
            "user_id": str(user_id),
            "email": email,
            "display_name": display_name,
            "token_type": "access",
            "iat": now,
            "exp": expires_at,
            "iss": "codemind-api",
        },
        settings.secret_key.get_secret_value(),
        algorithm="HS256",
    )


def read_access_token(token: str) -> UUID:
    settings = get_settings()
    if settings.secret_key is None:
        raise RuntimeError(
            "CODEMIND_SECRET_KEY is not configured. Set it before using account APIs."
        )
    payload = jwt.decode(
        token,
        settings.secret_key.get_secret_value(),
        algorithms=["HS256"],
        issuer="codemind-api",
        options={
            "require": [
                "exp",
                "iat",
                "sub",
                "iss",
                "user_id",
                "email",
                "display_name",
                "token_type",
            ]
        },
    )
    string_claims = ("sub", "user_id", "email", "display_name", "token_type")
    if not isinstance(payload, dict) or any(
        not isinstance(payload.get(claim), str) for claim in string_claims
    ):
        raise jwt.InvalidTokenError("Invalid bearer token.")
    if payload["token_type"] != "access" or payload["user_id"] != payload["sub"]:
        raise jwt.InvalidTokenError("Invalid bearer token.")
    return UUID(payload["user_id"])
