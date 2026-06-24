"""Unit tests for JWT security utilities."""
import pytest
from jose import jwt

from app.utils.security import (
    create_access_token,
    create_refresh_token,
    decode_token,
    hash_password,
    verify_password,
)
from app.utils.settings import settings


# ── password hashing ──────────────────────────────────────────────────────────

def test_hash_and_verify():
    plain = "MySecurePassword123!"
    hashed = hash_password(plain)
    assert hashed != plain
    assert verify_password(plain, hashed)


def test_wrong_password_fails():
    hashed = hash_password("correct")
    assert verify_password("wrong", hashed) is False


# ── JWT tokens ────────────────────────────────────────────────────────────────

def test_access_token_has_correct_type():
    token = create_access_token("user-123")
    payload = decode_token(token)
    assert payload["type"] == "access"
    assert payload["sub"] == "user-123"
    assert "jti" in payload  # unique token ID for revocation


def test_refresh_token_has_correct_type():
    token = create_refresh_token("user-456")
    payload = decode_token(token)
    assert payload["type"] == "refresh"
    assert payload["sub"] == "user-456"


def test_tokens_are_different():
    t1 = create_access_token("same-user")
    t2 = create_access_token("same-user")
    # Each token has a unique jti
    assert decode_token(t1)["jti"] != decode_token(t2)["jti"]


def test_invalid_token_raises():
    from jose import JWTError
    with pytest.raises(JWTError):
        decode_token("not.a.valid.token")


def test_access_token_expires_from_settings():
    import time
    token = create_access_token("exp-test")
    payload = decode_token(token)
    now = int(time.time())
    expected_exp = now + settings.jwt_access_token_expires_minutes * 60
    # Allow ±5 seconds tolerance
    assert abs(payload["exp"] - expected_exp) <= 5
