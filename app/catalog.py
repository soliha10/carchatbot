import difflib
import re
from functools import lru_cache

from app.db import get_pool
from ingest.normalize import build_alias_index, normalize_model


@lru_cache
def model_index() -> tuple[dict[str, int], dict[int, tuple[str, str]]]:
    with get_pool().connection() as conn:
        rows = conn.execute("SELECT id, make, model, aliases FROM car_models").fetchall()
    return build_alias_index(rows), {r["id"]: (r["make"], r["model"]) for r in rows}


FUZZY_CUTOFF = 0.75
STOPWORDS = {"narxi", "narx", "qancha", "turadi", "yilgi", "yilgisi", "mashina", "avtomat", "mexanika", "price",
             "сколько", "стоит", "цена", "машина", "olib", "kelsam", "e'lon", "elon", "ko'rsat", "kerak", "yaxshi",
             "toshkentda", "samarqandda", "dollar", "dollarga", "gacha", "between", "listings", "import"}


def fuzzy_model(text: str, aliases: dict[str, int]) -> int | None:
    single = {a: i for a, i in aliases.items() if " " not in a and len(a) >= 4 and not a.isdigit()}
    for word in re.findall(r"[a-zа-яёўқғҳ][a-zа-яёўқғҳ'ʻ‘’-]{4,}", text.lower()):
        if word in STOPWORDS:
            continue
        options = [a for a in single if a[0] == word[0]]
        match = difflib.get_close_matches(word, options, n=1, cutoff=FUZZY_CUTOFF)
        if match:
            return single[match[0]]
    return None


def find_model(text: str) -> tuple[str, str] | None:
    aliases, names = model_index()
    model_id = normalize_model(None, text, aliases) or fuzzy_model(text, aliases)
    return names.get(model_id) if model_id else None


def resolve_model(model: str, make: str | None = None) -> tuple[str | None, str]:
    found = find_model(model) or find_model(f"{make or ''} {model}")
    if found:
        return found
    return make, model
