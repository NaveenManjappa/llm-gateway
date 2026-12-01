from datetime import datetime, timedelta, timezone
from typing import Any


import jwt
from pwdlib import PasswordHash

from app.config import settings

password_hash = PasswordHash.recommended()


def hash_password(plain: str) -> str:
    return password_hash.hash(plain)


def verify_password(plain: str, hashed: str) -> bool:
    return password_hash.verify(plain, hashed)


def create_access_token(subject: str) -> str:
    date_time_stamp = datetime.now(timezone.utc)
    expire = date_time_stamp + timedelta(minutes=settings.access_token_expire_minutes)
    to_encode = {"sub": subject, "iat": date_time_stamp, "exp": expire}
    encoded_jwt = jwt.encode(
        to_encode, settings.jwt_secret_key, algorithm=settings.jwt_algorithm
    )
    return encoded_jwt


def decode_access_token(token: str) -> dict[str, Any] | None:
    try:
        decoded_jwt = jwt.decode(
            token, settings.jwt_secret_key, algorithms=[settings.jwt_algorithm]
        )
        return decoded_jwt
    except jwt.PyJWTError:
        return None
