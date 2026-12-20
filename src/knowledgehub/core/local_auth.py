"""SQLite-backed authentication sessions for the local demonstration workspace."""

from collections import deque
from contextlib import closing, contextmanager
import hashlib
import hmac
from pathlib import Path
import secrets
import sqlite3
import threading
import time

from knowledgehub.config.settings import get_settings

COOKIE_NAME = "knowledgehub_session"
SESSION_SECONDS = 8 * 60 * 60
_ACCOUNTS = {
    "officer": ("claims_officer", "Officer123!"),
    "reviewer": ("claims_reviewer", "Reviewer123!"),
}
_PASSWORDS = {
    name: hashlib.pbkdf2_hmac("sha256", password.encode(), name.encode(), 200_000)
    for name, (_, password) in _ACCOUNTS.items()
}
_attempts = {}
_lock = threading.Lock()
_initialised_paths: set[Path] = set()


@contextmanager
def _connect():
    path = get_settings().sqlite_database_path
    path.parent.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(path)) as connection:
        with connection:
            if path not in _initialised_paths:
                connection.execute(
                    """CREATE TABLE IF NOT EXISTS local_auth_sessions (
                        token_hash BLOB PRIMARY KEY,
                        username TEXT NOT NULL,
                        role TEXT NOT NULL,
                        expires_at REAL NOT NULL
                    )"""
                )
                _initialised_paths.add(path)
            yield connection


def authenticate(username: str, password: str, client: str):
    """Return a new session token and identity, or raise for excessive attempts."""
    mono_now = time.monotonic()
    with _lock:
        attempts = _attempts.setdefault(client, deque())
        while attempts and attempts[0] <= mono_now - 60:
            attempts.popleft()
        if len(attempts) >= 5:
            raise ValueError("Too many login attempts. Try again in a minute.")
        attempts.append(mono_now)
    salt = username if username in _ACCOUNTS else "unknown"
    candidate = hashlib.pbkdf2_hmac("sha256", password.encode(), salt.encode(), 200_000)
    expected = _PASSWORDS.get(username, bytes(32))
    valid = hmac.compare_digest(candidate, expected) and username in _ACCOUNTS
    if not valid:
        return None
    token = secrets.token_urlsafe(32)
    identity = {"username": username, "role": _ACCOUNTS[username][0]}
    now = time.time()
    with _lock, _connect() as con:
        _attempts.pop(client, None)
        con.execute("DELETE FROM local_auth_sessions WHERE expires_at <= ?", (now,))
        con.execute(
            """INSERT OR REPLACE INTO local_auth_sessions (token_hash, username, role, expires_at)
            VALUES (?, ?, ?, ?)""",
            (_token_key(token), identity["username"], identity["role"], now + SESSION_SECONDS),
        )
    return token, identity


def _token_key(token: str):
    return hashlib.sha256(token.encode()).digest()


def session_identity(token: str | None):
    if not token:
        return None
    key = _token_key(token)
    now = time.time()
    with _lock, _connect() as con:
        row = con.execute(
            "SELECT username, role, expires_at FROM local_auth_sessions WHERE token_hash = ?",
            (key,),
        ).fetchone()
        if not row:
            return None
        username, role, expires_at = row
        if expires_at <= now:
            con.execute("DELETE FROM local_auth_sessions WHERE token_hash = ?", (key,))
            return None
        return {"username": username, "role": role}


def revoke_session(token: str | None):
    if token:
        with _lock, _connect() as con:
            con.execute("DELETE FROM local_auth_sessions WHERE token_hash = ?", (_token_key(token),))
