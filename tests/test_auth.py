"""Tests for auth.py."""

import pytest

from auth import ITERATIONS, hash_password, verify_password


def test_hash_has_expected_format_and_hides_password(password):
    stored = hash_password(password)
    algorithm, iterations, salt_hex, digest_hex = stored.split("$")
    assert algorithm == "pbkdf2_sha256"
    assert int(iterations) == ITERATIONS >= 200_000
    assert len(bytes.fromhex(salt_hex)) == 16
    assert len(bytes.fromhex(digest_hex)) == 32
    assert password not in stored


def test_same_password_gets_different_salts(password):
    assert hash_password(password) != hash_password(password)


def test_verify_accepts_correct_password(password):
    assert verify_password(password, hash_password(password)) is True


def test_verify_rejects_wrong_password(password):
    stored = hash_password(password)
    assert verify_password(password + "x", stored) is False
    assert verify_password("", stored) is False


def test_verify_rejects_tampered_hash(password):
    algorithm, iterations, salt_hex, digest_hex = hash_password(password).split("$")
    flipped = ("0" if digest_hex[0] != "0" else "1") + digest_hex[1:]
    tampered = "$".join([algorithm, iterations, salt_hex, flipped])
    assert verify_password(password, tampered) is False


@pytest.mark.parametrize(
    "stored",
    [
        "",
        "not-a-hash",
        "pbkdf2_sha256$600000$abcd",
        "pbkdf2_sha256$many$abcd$abcd",
        "pbkdf2_sha256$600000$not-hex$abcd",
        "pbkdf2_sha256$0$abcd$abcd",
        "pbkdf2_sha256$600000$$abcd",
        "md5$600000$abcd$abcd",
    ],
)
def test_verify_rejects_malformed_hash(password, stored):
    assert verify_password(password, stored) is False
