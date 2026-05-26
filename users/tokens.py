import uuid
from datetime import datetime, timezone

import jwt
from django.conf import settings

from users.models import AuthToken, User


class TokenError(Exception):
    pass


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


def create_access_token(user: User) -> str:
    now = _utcnow()
    payload = {
        "sub": str(user.id),
        "type": "access",
        "iat": now,
        "exp": now + settings.JWT_ACCESS_TTL,
    }
    return jwt.encode(payload, settings.SECRET_KEY, algorithm="HS256")


def create_refresh_token(user: User) -> tuple[str, AuthToken]:
    now = _utcnow()
    auth_token = AuthToken.objects.create(
        user=user,
        expires_at=now + settings.JWT_REFRESH_TTL,
    )
    payload = {
        "sub": str(user.id),
        "type": "refresh",
        "jti": str(auth_token.jti),
        "iat": now,
        "exp": now + settings.JWT_REFRESH_TTL,
    }
    token = jwt.encode(payload, settings.SECRET_KEY, algorithm="HS256")
    return token, auth_token


def decode_token(token: str, expected_type: str) -> dict:
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=["HS256"])
    except jwt.PyJWTError as exc:
        raise TokenError("Invalid or expired token") from exc

    if payload.get("type") != expected_type:
        raise TokenError("Invalid token type")

    return payload


def get_user_from_access_token(token: str) -> User:
    payload = decode_token(token, "access")
    try:
        user_id = uuid.UUID(payload["sub"])
    except (KeyError, ValueError) as exc:
        raise TokenError("Invalid token payload") from exc

    try:
        user = User.objects.get(pk=user_id, is_active=True, deleted_at__isnull=True)
    except User.DoesNotExist as exc:
        raise TokenError("User not found or inactive") from exc

    return user


def revoke_refresh_token(token: str) -> None:
    payload = decode_token(token, "refresh")
    jti = payload.get("jti")
    if not jti:
        raise TokenError("Invalid refresh token")

    try:
        auth_token = AuthToken.objects.get(jti=jti)
    except AuthToken.DoesNotExist as exc:
        raise TokenError("Session not found") from exc

    if auth_token.revoked_at is None:
        auth_token.revoked_at = _utcnow()
        auth_token.save(update_fields=["revoked_at"])
