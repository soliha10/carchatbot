import re
import statistics

NUM = r"(\d{1,3}(?:[,\s.]\d{3})+|\d+(?:\.\d+)?)"
PATTERNS = [
    ("KRW", 10_000, re.compile(NUM + r"\s*만\s*원?")),
    ("KRW", 1, re.compile(r"₩\s*" + NUM)),
    ("KRW", 1, re.compile(NUM + r"\s*(?:원|won\b|KRW)", re.I)),
    ("CNY", 10_000, re.compile(NUM + r"\s*万\s*元?")),
    ("CNY", 1, re.compile(NUM + r"\s*(?:元|yuan\b|CNY|RMB)", re.I)),
    ("AED", 1, re.compile(r"(?:AED|Dh)\s*" + NUM, re.I)),
    ("AED", 1, re.compile(NUM + r"\s*(?:AED|dirhams?)", re.I)),
    ("EUR", 1, re.compile(r"€\s*" + NUM)),
    ("EUR", 1, re.compile(NUM + r"\s*(?:€|EUR\b)", re.I)),
    ("USD", 1, re.compile(r"(?:US)?\$\s*" + NUM)),
    ("USD", 1, re.compile(NUM + r"\s*(?:USD|dollars?)", re.I)),
]
PREFERRED = {"KR": "KRW", "CN": "CNY", "AE": "AED", "DE": "EUR", "US": "USD", "JP": "JPY"}
MIN_USD, MAX_USD = 2_000, 250_000


def to_number(raw: str) -> float | None:
    s = raw.replace(" ", "").replace("\u00a0", "")
    if re.fullmatch(r"\d{1,3}([,.]\d{3})+", s):
        s = re.sub(r"[,.]", "", s)
    try:
        return float(s)
    except ValueError:
        return None


def mentions(text: str, model: str | None) -> bool:
    if not model:
        return True
    words = [w for w in re.split(r"\W+", model.lower()) if len(w) > 1]
    return all(w in text.lower() for w in words)


def candidates(results: list[dict], model: str | None) -> list[tuple[float, str, str]]:
    found = []
    for r in results:
        text = f"{r.get('title') or ''} {r.get('snippet') or ''}"
        if not mentions(text, model):
            continue
        for currency, multiplier, pattern in PATTERNS:
            for m in pattern.finditer(text):
                value = to_number(m.group(1))
                if value:
                    found.append((value * multiplier, currency, r.get("url") or ""))
    return found


def extract_price(results: list[dict], model: str | None, country: str | None, to_usd) -> dict | None:
    found = candidates(results, model)
    preferred = PREFERRED.get(country or "")
    ordered = [c for c in found if c[1] == preferred] or found
    plausible = []
    for value, currency, url in ordered:
        try:
            usd, _ = to_usd(value, currency)
        except Exception:
            continue
        if MIN_USD <= usd <= MAX_USD:
            plausible.append((usd, value, currency, url))
    if not plausible:
        return None
    median_usd = statistics.median(p[0] for p in plausible)
    best = min(plausible, key=lambda p: abs(p[0] - median_usd))
    return {"price": best[1], "currency": best[2], "url": best[3], "sources": len({p[3] for p in plausible})}
