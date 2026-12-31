"""Cryptographically secure opaque short codes and deletion token utilities."""

from __future__ import annotations

import hashlib
import hmac
import re
import secrets
import string

from .catalog import RESERVED_PATHS

BASE62_ALPHABET = string.ascii_letters + string.digits
MIN_CODE_LENGTH = 8
_CODE_PATTERN = re.compile(r"^[A-Za-z0-9]{8,24}$")
_TOKEN_PATTERN = re.compile(r"^[A-Za-z0-9_\-]{24,128}$")


def generate_short_code(length: int = MIN_CODE_LENGTH) -> str:
    """Generate an opaque base62 code using the OS CSPRNG."""
    effective_length = max(MIN_CODE_LENGTH, int(length))
    while True:
        code = "".join(secrets.choice(BASE62_ALPHABET) for _ in range(effective_length))
        if code.lower() not in RESERVED_PATHS:
            return code


def is_valid_code_format(code: str) -> bool:
    """Return True if candidate matches the opaque short-code shape."""
    if not isinstance(code, str):
        return False
    return bool(_CODE_PATTERN.match(code)) and code.lower() not in RESERVED_PATHS


def generate_delete_token() -> str:
    """Generate a high-entropy anonymous management/deletion token (~256 bits)."""
    return secrets.token_urlsafe(32)


def is_valid_delete_token_format(token: str) -> bool:
    if not isinstance(token, str):
        return False
    return bool(_TOKEN_PATTERN.match(token))


def hash_delete_token(token: str) -> str:
    """Hash a deletion token using SHA-256 before storing it in the database."""
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def verify_delete_token(candidate: str, stored_hash: str) -> bool:
    """Constant-time verification of an anonymous deletion token against its stored hash."""
    if not candidate or not stored_hash:
        return False
    if not is_valid_delete_token_format(candidate):
        return False
    candidate_hash = hash_delete_token(candidate)
    return hmac.compare_digest(candidate_hash, stored_hash)
