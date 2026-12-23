import re


def build_alias_index(rows: list[dict]) -> dict[str, int]:
    """car_models qatorlaridan {taxallus: model_id} lug'atini quradi."""
    index: dict[str, int] = {}
    for r in rows:
        for alias in [r["model"], *r["aliases"]]:
            index[alias.lower().strip()] = r["id"]
    return index


def normalize_model(model_raw: str | None, title: str | None, alias_index: dict[str, int]) -> int | None:
    """Avval OLX'ning model maydoni bo'yicha aniq moslik, keyin sarlavhadan qidiruv."""
    if model_raw:
        hit = alias_index.get(model_raw.lower().strip())
        if hit:
            return hit
    text = f"{model_raw or ''} {title or ''}".lower()
    for alias, model_id in sorted(alias_index.items(), key=lambda x: -len(x[0])):
        if re.search(rf"(?<!\w){re.escape(alias)}(?!\w)", text):
            return model_id
    return None