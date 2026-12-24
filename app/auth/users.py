import hashlib
import hmac
import re
import secrets
from functools import lru_cache

from psycopg.errors import UniqueViolation

from app.db import get_pool

USERNAME_RE = re.compile(r"^[a-z0-9_]{3,24}$")
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
MIN_PASSWORD = 8
SCRYPT = {"n": 2 ** 14, "r": 8, "p": 1, "dklen": 32}
RESERVED = {"admin", "carbot", "root", "support", "system", "null", "guest"}

SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS users (
    id BIGSERIAL PRIMARY KEY,
    email TEXT UNIQUE,
    username TEXT UNIQUE,
    password_hash TEXT,
    google_sub TEXT UNIQUE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);
"""


def hash_password(password: str) -> str:
    salt = secrets.token_bytes(16)
    digest = hashlib.scrypt(password.encode(), salt=salt, **SCRYPT)
    return f"scrypt${salt.hex()}${digest.hex()}"


def verify_password(password: str, stored: str | None) -> bool:
    try:
        _, salt, digest = (stored or DUMMY_HASH).split("$")
        candidate = hashlib.scrypt(password.encode(), salt=bytes.fromhex(salt), **SCRYPT)
        return stored is not None and hmac.compare_digest(candidate.hex(), digest)
    except ValueError:
        return False


DUMMY_HASH = hash_password(secrets.token_hex(8))


def normalize_username(value: str) -> str:
    return (value or "").strip().lstrip("@").lower()


def username_error(username: str) -> str | None:
    if not USERNAME_RE.match(username) or username in RESERVED:
        return "username_invalid"
    return None


@lru_cache
def ensure_schema() -> None:
    with get_pool().connection() as conn:
        conn.execute(SCHEMA_SQL)


def _one(sql: str, params: tuple) -> dict | None:
    ensure_schema()
    with get_pool().connection() as conn:
        return conn.execute(sql, params).fetchone()


def create_user(email: str, username: str, password: str, password2: str) -> tuple[dict | None, str | None]:
    email, username = (email or "").strip().lower(), normalize_username(username)
    if not EMAIL_RE.match(email):
        return None, "email_invalid"
    if error := username_error(username):
        return None, error
    if len(password or "") < MIN_PASSWORD:
        return None, "password_short"
    if password != password2:
        return None, "password_mismatch"
    if _one("SELECT 1 FROM users WHERE email = %s", (email,)):
        return None, "email_taken"
    try:
        user = _one("INSERT INTO users (email, username, password_hash) VALUES (%s, %s, %s) "
                    "RETURNING id, username", (email, username, hash_password(password)))
    except UniqueViolation:
        return None, "username_taken"
    return user, None


def authenticate(login: str, password: str) -> dict | None:
    login = (login or "").strip().lower().lstrip("@")
    user = _one("SELECT id, username, password_hash FROM users WHERE email = %s OR username = %s",
                (login, login))
    if not verify_password(password or "", user["password_hash"] if user else None):
        return None
    return {"id": user["id"], "username": user["username"]}


def google_user(sub: str, email: str) -> dict:
    email = email.strip().lower()
    if user := _one("SELECT id, username FROM users WHERE google_sub = %s", (sub,)):
        return user
    if user := _one("UPDATE users SET google_sub = %s, password_hash = NULL WHERE email = %s AND google_sub IS NULL "
                    "RETURNING id, username", (sub, email)):
        return user
    return _one("INSERT INTO users (email, google_sub) VALUES (%s, %s) RETURNING id, username", (email, sub))


def suggest_username(email: str) -> str:
    base = re.sub(r"[^a-z0-9_]", "", email.split("@")[0].lower())[:20] or "user"
    return base if len(base) >= 3 else f"{base}_car"


def set_username(user_id: int, username: str) -> tuple[dict | None, str | None]:
    username = normalize_username(username)
    if error := username_error(username):
        return None, error
    try:
        user = _one("UPDATE users SET username = %s WHERE id = %s AND username IS NULL RETURNING id, username",
                    (username, user_id))
    except UniqueViolation:
        return None, "username_taken"
    return (user, None) if user else (None, "username_invalid")


def delete_user(email: str) -> None:
    ensure_schema()
    with get_pool().connection() as conn:
        conn.execute("DELETE FROM users WHERE email = %s", (email.strip().lower(),))
