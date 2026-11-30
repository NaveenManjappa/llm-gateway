"""Milestone 2a: password hashing."""

from app.security import hash_password, verify_password


def test_hash_is_not_the_plain_password() -> None:
    hashed = hash_password("secret")
    assert hashed != "secret"
    assert "secret" not in hashed
    assert hashed.startswith("$argon2id$")


def test_same_password_gives_different_hashes_because_of_salt() -> None:
    assert hash_password("secret") != hash_password("secret")


def test_verify_accepts_right_and_rejects_wrong_password() -> None:
    hashed = hash_password("secret")
    assert verify_password("secret", hashed) is True
    assert verify_password("wrong", hashed) is False
