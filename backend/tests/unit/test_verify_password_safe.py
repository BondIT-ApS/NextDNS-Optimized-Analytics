# file: backend/tests/unit/test_verify_password_safe.py
"""verify_password answers False, never raises, for input bcrypt refuses."""

import pytest

import auth

# bcrypt of "Round-Trip-Fixture-2026!", made by the bcrypt package directly.
STORED = "$2b$12$97xpKPHc3fupcXUwVF.tWutKAc2iNqQXEZVYfYqAQtpe2pq1XhqlW"


@pytest.mark.unit
def test_a_password_over_72_bytes_is_no_match():
    assert auth.verify_password("x" * 73, STORED) is False


@pytest.mark.unit
def test_a_password_over_72_bytes_in_multibyte_characters_is_no_match():
    # 25 characters, 75 bytes in UTF-8.
    assert auth.verify_password("€" * 25, STORED) is False


@pytest.mark.unit
def test_an_unreadable_hash_is_no_match():
    assert auth.verify_password("anything", "$2b$not-a-hash") is False


@pytest.mark.unit
def test_an_over_long_login_is_refused_not_an_error(monkeypatch):
    monkeypatch.setattr(auth, "AUTH_USERNAME", "admin")
    monkeypatch.setattr(auth, "AUTH_PASSWORD", STORED)
    assert auth.authenticate_user("admin", "x" * 5000) is False
