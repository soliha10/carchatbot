from functools import lru_cache

from app.db import get_pool
from ingest.normalize import build_alias_index, normalize_model


@lru_cache
def model_index() -> tuple[dict[str, int], dict[int, tuple[str, str]]]:
    with get_pool().connection() as conn:
        rows = conn.execute("SELECT id, make, model, aliases FROM car_models").fetchall()
    return build_alias_index(rows), {r["id"]: (r["make"], r["model"]) for r in rows}


def find_model(text: str) -> tuple[str, str] | None:
    aliases, names = model_index()
    model_id = normalize_model(None, text, aliases)
    return names.get(model_id) if model_id else None


def resolve_model(model: str, make: str | None = None) -> tuple[str | None, str]:
    found = find_model(model) or find_model(f"{make or ''} {model}")
    if found:
        return found
    return make, model
