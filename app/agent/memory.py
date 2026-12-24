import re
from collections import defaultdict, deque
from functools import lru_cache

from psycopg.types.json import Jsonb

from app.db import get_pool

MAX_MESSAGES = 12
MAX_CHARS = 1200
MAX_DISPLAY = 200
INTERNAL_LINE_RE = re.compile(
    r"^\s*\[(?:hint|reply language|knowledge base results|market_stats result|budget_options result|"
    r"decode_vin result|suggested tools|guard)[^\n]*\n?",
    re.I | re.M,
)
CARD_RE = re.compile(r"^\s*(?:#{2,4} |\||!\[|<sub>).*$\n?", re.M)
MIXED_WORD_RE = re.compile(r"\b(?=\w*[a-zA-Z])(?=\w*[а-яА-ЯёЁўқғҳЎҚҒҲ])\w+\b")

SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS chat_messages (
    id BIGSERIAL PRIMARY KEY,
    session_id TEXT NOT NULL,
    role TEXT NOT NULL,
    content TEXT NOT NULL,
    display TEXT,
    meta JSONB,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE INDEX IF NOT EXISTS chat_messages_session_idx ON chat_messages (session_id, id);
CREATE TABLE IF NOT EXISTS chat_sessions (
    session_id TEXT PRIMARY KEY,
    owner TEXT NOT NULL,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE INDEX IF NOT EXISTS chat_sessions_owner_idx ON chat_sessions (owner, updated_at DESC);
"""

_fallback: dict[str, deque] = defaultdict(lambda: deque(maxlen=MAX_DISPLAY))


def fix_mixed_script(text: str) -> str:
    from app.agent.cards import CYR_TO_LAT

    def latin(m: re.Match) -> str:
        return "".join(CYR_TO_LAT.get(ch.lower(), ch).upper() if ch.isupper() and ch.lower() in CYR_TO_LAT
                       else CYR_TO_LAT.get(ch, ch) for ch in m.group(0))
    return MIXED_WORD_RE.sub(latin, text)


def clean_output(text: str) -> str:
    return fix_mixed_script(INTERNAL_LINE_RE.sub("", text)).strip()


@lru_cache
def ensure_schema() -> bool:
    try:
        with get_pool().connection() as conn:
            conn.execute(SCHEMA_SQL)
        return True
    except Exception:
        return False


def remember(session_id: str, role: str, content: str, display: str | None = None,
             meta: dict | None = None) -> None:
    text = CARD_RE.sub("", content).strip()[:MAX_CHARS]
    row = {"role": role, "content": text, "display": display or content, "meta": meta}
    if ensure_schema():
        try:
            with get_pool().connection() as conn:
                conn.execute("INSERT INTO chat_messages (session_id, role, content, display, meta) "
                             "VALUES (%s, %s, %s, %s, %s)",
                             (session_id, role, text, row["display"], Jsonb(meta) if meta else None))
            return
        except Exception:
            pass
    _fallback[session_id].append(row)


def _rows(session_id: str, limit: int) -> list[dict]:
    if ensure_schema():
        try:
            with get_pool().connection() as conn:
                rows = conn.execute("SELECT role, content, display, meta FROM chat_messages WHERE session_id = %s "
                                    "ORDER BY id DESC LIMIT %s", (session_id, limit)).fetchall()
            return list(reversed(rows))
        except Exception:
            pass
    return list(_fallback[session_id])[-limit:]


def history(session_id: str) -> list[dict]:
    return [{"role": r["role"], "content": r["content"]} for r in _rows(session_id, MAX_MESSAGES) if r["content"]]


def transcript(session_id: str) -> list[dict]:
    return [{"role": r["role"], "content": r["display"] or r["content"]} for r in _rows(session_id, MAX_DISPLAY)]


def last_user_message(session_id: str) -> str | None:
    return next((r["content"] for r in reversed(_rows(session_id, MAX_MESSAGES)) if r["role"] == "user"), None)


def last_request(session_id: str) -> dict | None:
    return next((r["meta"] for r in reversed(_rows(session_id, MAX_MESSAGES))
                 if r["role"] == "assistant" and r["meta"]), None)


def forget(session_id: str) -> None:
    _fallback.pop(session_id, None)
    if ensure_schema():
        try:
            with get_pool().connection() as conn:
                conn.execute("DELETE FROM chat_messages WHERE session_id = %s", (session_id,))
                conn.execute("DELETE FROM chat_sessions WHERE session_id = %s", (session_id,))
        except Exception:
            pass


def claim(session_id: str, owner: str) -> bool:
    if not ensure_schema():
        return True
    with get_pool().connection() as conn:
        row = conn.execute("INSERT INTO chat_sessions (session_id, owner) VALUES (%s, %s) "
                           "ON CONFLICT (session_id) DO UPDATE SET updated_at = now() "
                           "WHERE chat_sessions.owner = EXCLUDED.owner RETURNING owner",
                           (session_id, owner)).fetchone()
    return row is not None


def owner_of(session_id: str) -> str | None:
    if not ensure_schema():
        return None
    with get_pool().connection() as conn:
        row = conn.execute("SELECT owner FROM chat_sessions WHERE session_id = %s", (session_id,)).fetchone()
    return row["owner"] if row else None


def latest_session(owner: str) -> str | None:
    if not ensure_schema():
        return None
    with get_pool().connection() as conn:
        row = conn.execute("SELECT session_id FROM chat_sessions WHERE owner = %s ORDER BY updated_at DESC LIMIT 1",
                           (owner,)).fetchone()
    return row["session_id"] if row else None


def list_sessions(owner: str, limit: int = 40) -> list[dict]:
    if not ensure_schema():
        return []
    with get_pool().connection() as conn:
        return conn.execute(
            "SELECT s.session_id, first.content AS title FROM chat_sessions s "
            "JOIN LATERAL (SELECT content FROM chat_messages m WHERE m.session_id = s.session_id AND m.role = 'user' "
            "ORDER BY m.id LIMIT 1) first ON true WHERE s.owner = %s ORDER BY s.updated_at DESC LIMIT %s",
            (owner, limit)).fetchall()
