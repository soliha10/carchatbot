import re
from collections import defaultdict, deque

MAX_MESSAGES = 12
MAX_CHARS = 1200
INTERNAL_LINE_RE = re.compile(
    r"^\s*\[(?:hint|reply language|knowledge base results|market_stats result|budget_options result|"
    r"decode_vin result|suggested tools|guard)[^\n]*\n?",
    re.I | re.M,
)
CARD_RE = re.compile(r"^\s*(?:#{2,4} |\||!\[|<sub>).*$\n?", re.M)

MIXED_WORD_RE = re.compile(r"\b(?=\w*[a-zA-Z])(?=\w*[а-яА-ЯёЁўқғҳЎҚҒҲ])\w+\b")

_store: dict[str, deque] = defaultdict(lambda: deque(maxlen=MAX_MESSAGES))


def fix_mixed_script(text: str) -> str:
    from app.agent.cards import CYR_TO_LAT

    def latin(m: re.Match) -> str:
        word = m.group(0)
        return "".join(CYR_TO_LAT.get(ch.lower(), ch).upper() if ch.isupper() and ch.lower() in CYR_TO_LAT
                       else CYR_TO_LAT.get(ch, ch) for ch in word)
    return MIXED_WORD_RE.sub(latin, text)


def clean_output(text: str) -> str:
    return fix_mixed_script(INTERNAL_LINE_RE.sub("", text)).strip()


def remember(thread_id: str, role: str, content: str) -> None:
    text = CARD_RE.sub("", content).strip()
    if text:
        _store[thread_id].append({"role": role, "content": text[:MAX_CHARS]})


def history(thread_id: str) -> list[dict]:
    return list(_store[thread_id])


def last_user_message(thread_id: str) -> str | None:
    return next((m["content"] for m in reversed(_store[thread_id]) if m["role"] == "user"), None)


def forget(thread_id: str) -> None:
    _store.pop(thread_id, None)
