"""Compatibility exports; new code should import from app.core.security."""

from app.core.security import (
    ALGORITHM,
    ACCESS_TOKEN_EXPIRE_MINUTES,
    create_access_token,
    decode_access_token,
    get_current_user,
    get_optional_user,
    hash_password,
    oauth2_scheme,
    verify_password,
)

__all__ = [
    "ALGORITHM",
    "ACCESS_TOKEN_EXPIRE_MINUTES",
    "create_access_token",
    "decode_access_token",
    "get_current_user",
    "get_optional_user",
    "hash_password",
    "oauth2_scheme",
    "verify_password",
]
