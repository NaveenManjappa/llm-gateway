"""Milestone 3a: creating and verifying JWTs."""

from datetime import datetime, timedelta, timezone

import jwt

from app.config import settings
from app.security import create_access_token, decode_access_token


def test_round_trip_has_standard_claims() -> None:
    claims = decode_access_token(create_access_token("alice"))
    assert claims is not None
    assert claims["sub"] == "alice"
    assert claims["exp"] > claims["iat"]


def test_payload_is_readable_without_the_key() -> None:
    # Encoded, NOT encrypted: anyone can read the claims.
    token = create_access_token("alice")
    claims = jwt.decode(token, options={"verify_signature": False})
    assert claims["sub"] == "alice"


def test_token_signed_with_another_key_is_rejected() -> None:
    forged = jwt.encode({"sub": "alice", "exp": datetime.now(timezone.utc) + timedelta(minutes=5)},
                        "attacker-key-that-is-long-enough-for-hs256!!", algorithm="HS256")
    assert decode_access_token(forged) is None


def test_tampered_payload_is_rejected() -> None:
    token = create_access_token("alice")
    header, _, signature = token.split(".")
    fake_payload = jwt.utils.base64url_encode(b'{"sub":"admin","exp":9999999999}').decode()
    assert decode_access_token(f"{header}.{fake_payload}.{signature}") is None


def test_expired_token_is_rejected() -> None:
    past = datetime.now(timezone.utc) - timedelta(minutes=1)
    expired = jwt.encode({"sub": "alice", "exp": past}, settings.jwt_secret_key,
                         algorithm=settings.jwt_algorithm)
    assert decode_access_token(expired) is None


def test_unsigned_alg_none_token_is_rejected() -> None:
    unsigned = jwt.encode({"sub": "alice"}, key=None, algorithm="none")  # type: ignore[arg-type]
    assert decode_access_token(unsigned) is None
