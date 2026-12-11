"""Password hashing and verification with PBKDF2-HMAC-SHA256."""

import hashlib
import hmac
import secrets

ALGORITHM = "pbkdf2_sha256"
ITERATIONS = 600_000
SALT_BYTES = 16


def _derive_key(password: str, salt: bytes, iterations: int) -> bytes:
    """Run PBKDF2-HMAC-SHA256 over the password."""
    return hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, iterations)


def hash_password(password: str) -> str:
    """Hash a password with a new random salt.

    The result looks like ``pbkdf2_sha256$600000$<salt hex>$<hash hex>`` and
    is safe to store in the database.
    """
    salt = secrets.token_bytes(SALT_BYTES)
    digest = _derive_key(password, salt, ITERATIONS)
    return "$".join([ALGORITHM, str(ITERATIONS), salt.hex(), digest.hex()])


def verify_password(password: str, stored_hash: str) -> bool:
    """Return True if the password matches a hash made by hash_password."""
    try:
        algorithm, iterations_text, salt_hex, digest_hex = stored_hash.split("$")
        iterations = int(iterations_text)
        salt = bytes.fromhex(salt_hex)
        expected = bytes.fromhex(digest_hex)
    except ValueError:
        return False
    if algorithm != ALGORITHM or iterations < 1 or not salt or not expected:
        return False
    actual = _derive_key(password, salt, iterations)
    return hmac.compare_digest(actual, expected)
