import csv
import re 
import time 
from pathlib import Path
import httpx
SEED_DIR = Path("data/seed")
SOURCES = [
    {"code": "olx_uz", "country": "UZ", "market": "local",
    "base_url": "https://www.olx.uz", "default_currency": "UZS"
    },
    {"code": "avtoelon_uz", "country": "UZ", "market": "local",
     "base_url": "https://avtoelon.uz", "default_currency": "USD"},
]
FIELDS =[
    "source", "external_id", "url", "title", "model_raw", "year", "mileage_km", "engine_cc", "fuel", "transmission", "body_type", "price", "currency", "city", "posted_at",
]
PHONE_RE =re.compile(r"\+?\d[\d\s\-()]{7,}\d")
USER_AGENT = "Mozilla/5.0 (carchatbot research project)"

def to_int(value) -> int | None:
    digits = re.sub(r"[^\d]", "", str(value or ""))
    return int(digits) if digits else None
def clean_title(title: str | None) -> str:
    return PHONE_RE.sub("",  title or "").strip()
def norm_transmission(label: str | None) -> str | None:
    if not label:
        return None
    return "manual" if "механ" in label.lower() else "automatic"
def norm_fuel(label: str | None) -> str | None:
    if not label:
        return None
    s = label.lower()
    for key, value in [("гибрид", "hybrid"), ("электр", "ev"), ("дизел", "diesel"),
                       ("газ", "gas"), ("метан", "gas"), ("пропан", "gas"), ("бензин", "petrol")]:
                       if key in s:
                        return value
    return "other"

def write_csv(source_code: str, rows: list[dict]) -> Path:
    path = SEED_DIR / f"listings_{source_code}.csv"
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as f:
        w= csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        w.writerows(rows)
    return path
def get_with_retry(client: httpx.Client, url: str, params:dict | None = None,
                    tries: int =4, backoff: float = 5.0) -> httpx.Response | None:
    for attempt in range(tries):
        try:
            r = client.get(url, params=params)
            if r.status_code ==200:
                return r
            if r.status_code not in (429, 500, 502, 503, 504):
                print(f"  ! {r.status_code} {url} {params} ")
                return None
            reason = r.status_code
        except httpx.TransportError as e:
            reason = type(e).__name__
        wait = backoff * 2 ** attempt
        print(f" ~ {reason}, {wait:.0f}s dan keyin qayta urinish({attempt + 1}/{tries})  ")
        time.sleep(wait)
    return None

