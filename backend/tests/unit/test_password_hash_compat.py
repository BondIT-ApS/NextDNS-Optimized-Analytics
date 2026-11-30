# file: backend/tests/unit/test_password_hash_compat.py
"""A bcrypt hash in AUTH_PASSWORD signs in, whoever made it.

passlib 1.7.4 (2020, the original author's last release) cannot use bcrypt
5.x: every hash and verify raised ``ValueError`` (its bug-detection probe
hashes a 73+ byte password, which bcrypt 5 refuses). 1.9.5, from the
maintained fork (github.com/notypecheck/passlib, also ``libpass``), works with
it again.

The fixtures are real bcrypt hashes of the kinds AUTH_PASSWORD can hold:
made by passlib 1.7.4 (with the bcrypt 4.0 it last worked with), by passlib
1.9.5, and by the ``bcrypt`` package directly.
"""

import pytest

import auth

ASCII_PASSWORD = "Round-Trip-Fixture-2026!"
NON_ASCII_PASSWORD = "Æblegrød-med-flødeskum-7€"

FIXTURES = [
    pytest.param(
        ASCII_PASSWORD,
        "$2b$12$BRvCJbHs8LvEeP2lFELC6ea1P8C5rynuv2I4fRgTt50h8QmobEZtO",
        id="passlib-1.7.4-ascii",
    ),
    pytest.param(
        NON_ASCII_PASSWORD,
        "$2b$12$D.04Zq.PgbwAkkYR5yt0GO4Y25iS2FtUcjF3bt1pFPytwdOlDQgWC",
        id="passlib-1.7.4-non-ascii",
    ),
    pytest.param(
        ASCII_PASSWORD,
        "$2b$12$veWFWXOwoCOkJFMDSlaG6.gmBva3wQsHvXxLEIqm.clLY1xBSkhcG",
        id="passlib-1.9.5-ascii",
    ),
    pytest.param(
        NON_ASCII_PASSWORD,
        "$2b$12$MGik6v3hILgnvfqB5txLCebjyrtp14FbOjowWLyU04WxPAzVq/6mO",
        id="passlib-1.9.5-non-ascii",
    ),
    pytest.param(
        ASCII_PASSWORD,
        "$2b$12$97xpKPHc3fupcXUwVF.tWutKAc2iNqQXEZVYfYqAQtpe2pq1XhqlW",
        id="bcrypt-direct-ascii",
    ),
    pytest.param(
        NON_ASCII_PASSWORD,
        "$2b$12$XVixAEJfQl6znNEaQfPGReeIe4gWfTbZIAtbs2oJA44MaMdTWAJ5G",
        id="bcrypt-direct-non-ascii",
    ),
]


@pytest.mark.unit
@pytest.mark.parametrize(("password", "stored"), FIXTURES)
class TestStoredHashes:
    """Each fixture signs in with its own password and nothing else."""

    def test_the_right_password_matches(self, password, stored):
        assert auth.verify_password(password, stored) is True

    def test_a_wrong_password_does_not_match(self, password, stored):
        assert auth.verify_password(password + "x", stored) is False

    def test_no_rehash_flagged(self, password, stored):
        assert auth.pwd_context.needs_update(stored) is False

    def test_it_signs_in_through_auth_password(self, monkeypatch, password, stored):
        monkeypatch.setattr(auth, "AUTH_USERNAME", "admin")
        monkeypatch.setattr(auth, "AUTH_PASSWORD", stored)
        assert auth.authenticate_user("admin", password) is True
        assert auth.authenticate_user("admin", password + "x") is False


@pytest.mark.unit
def test_a_new_hash_round_trips():
    stored = auth.get_password_hash(NON_ASCII_PASSWORD)
    assert stored.startswith("$2b$12$")
    assert auth.verify_password(NON_ASCII_PASSWORD, stored) is True
    assert auth.verify_password(ASCII_PASSWORD, stored) is False
