"""Security helpers: rate limiting, password hashing, sessions, CSRF, and headers."""

from __future__ import annotations

import hashlib
import hmac
import secrets
import threading
import time
from collections import deque
from typing import Deque, Dict, Tuple


def hash_password(password: str, iterations: int = 260_000) -> str:
    """Hash an admin password with PBKDF2-HMAC-SHA256 and a random salt."""
    salt = secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt.encode("ascii"), iterations)
    return f"pbkdf2_sha256${iterations}${salt}${digest.hex()}"


def verify_password(password: str, stored_hash: str) -> bool:
    """Verify a password against a PBKDF2-HMAC-SHA256 hash using constant-time comparison."""
    if not password or not stored_hash:
        return False
    parts = stored_hash.split("$")
    if len(parts) != 4 or parts[0] != "pbkdf2_sha256":
        return False
    try:
        iterations = int(parts[1])
    except ValueError:
        return False
    if iterations < 10_000:
        return False
    salt = parts[2]
    expected_hex = parts[3]
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt.encode("ascii"), iterations)
    return hmac.compare_digest(digest.hex(), expected_hex)


class RateLimiter:
    """Thread-safe in-memory sliding-window rate limiter keyed by scope + client key."""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._events: Dict[Tuple[str, str], Deque[float]] = {}

    def check(self, scope: str, client_key: str, limit: int, window_seconds: int) -> Tuple[bool, int]:
        """Record an event if under limit. Returns (allowed, retry_after_seconds)."""
        now = time.monotonic()
        cutoff = now - window_seconds
        bucket_key = (scope, client_key)
        with self._lock:
            queue = self._events.get(bucket_key)
            if queue is None:
                queue = deque()
                self._events[bucket_key] = queue
            while queue and queue[0] <= cutoff:
                queue.popleft()
            if len(queue) >= limit:
                retry_after = max(1, int(queue[0] + window_seconds - now) + 1)
                return False, retry_after
            queue.append(now)
            # Periodic opportunistic cleanup if table grows large.
            if len(self._events) > 10_000:
                stale_keys = [k for k, v in self._events.items() if not v or v[-1] <= cutoff]
                for stale_key in stale_keys:
                    self._events.pop(stale_key, None)
            return True, 0


class AdminSessionStore:
    """Minimal server-side session store for authenticated admin access."""

    def __init__(self, ttl_seconds: int = 8 * 3600) -> None:
        self._lock = threading.Lock()
        self._ttl = ttl_seconds
        self._sessions: Dict[str, Dict[str, object]] = {}

    def create(self, username: str) -> Tuple[str, str]:
        session_id = secrets.token_urlsafe(32)
        csrf_token = secrets.token_urlsafe(24)
        expires_at = time.time() + self._ttl
        with self._lock:
            self._prune_locked()
            self._sessions[session_id] = {
                "username": username,
                "csrf_token": csrf_token,
                "expires_at": expires_at,
            }
        return session_id, csrf_token

    def get(self, session_id: str | None) -> Dict[str, object] | None:
        if not session_id:
            return None
        with self._lock:
            record = self._sessions.get(session_id)
            if not record:
                return None
            if float(record["expires_at"]) <= time.time():
                self._sessions.pop(session_id, None)
                return None
            return dict(record)

    def destroy(self, session_id: str | None) -> None:
        if not session_id:
            return
        with self._lock:
            self._sessions.pop(session_id, None)

    def verify_csrf(self, session_id: str | None, candidate: str) -> bool:
        record = self.get(session_id)
        if not record or not candidate:
            return False
        return hmac.compare_digest(str(record["csrf_token"]), candidate)

    def _prune_locked(self) -> None:
        now = time.time()
        expired = [sid for sid, rec in self._sessions.items() if float(rec["expires_at"]) <= now]
        for sid in expired:
            self._sessions.pop(sid, None)


def sign_value(value: str, secret_key: str) -> str:
    mac = hmac.new(secret_key.encode("utf-8"), value.encode("utf-8"), hashlib.sha256).hexdigest()
    return f"{value}.{mac}"


def unsign_value(signed: str | None, secret_key: str) -> str | None:
    if not signed or "." not in signed:
        return None
    value, mac = signed.rsplit(".", 1)
    expected = hmac.new(secret_key.encode("utf-8"), value.encode("utf-8"), hashlib.sha256).hexdigest()
    if not hmac.compare_digest(mac, expected):
        return None
    return value


def base_security_headers(private_page: bool = False, hsts: bool = False) -> Dict[str, str]:
    csp = (
        "default-src 'self'; "
        "style-src 'self' https://fonts.googleapis.com; "
        "font-src 'self' https://fonts.gstatic.com; "
        "script-src 'self'; "
        "img-src 'self' data:; "
        "connect-src 'self'; "
        "base-uri 'self'; "
        "form-action 'self'; "
        "frame-ancestors 'none'"
    )
    headers = {
        "Content-Security-Policy": csp,
        "X-Content-Type-Options": "nosniff",
        "X-Frame-Options": "DENY",
        "Permissions-Policy": "camera=(), microphone=(), geolocation=()",
        "Referrer-Policy": "no-referrer" if private_page else "strict-origin-when-cross-origin",
        "Cross-Origin-Opener-Policy": "same-origin",
    }
    if hsts:
        headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
    if private_page:
        headers["X-Robots-Tag"] = "noindex, nofollow, noarchive"
        headers["Cache-Control"] = "no-store"
    return headers
