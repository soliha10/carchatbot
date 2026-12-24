import json
import re
from functools import lru_cache
from pathlib import Path

import httpx

MANIFEST = Path("data/seed/car_images.json")
OVERRIDES = Path("data/seed/car_image_overrides.json")
WIKI_API = "https://en.wikipedia.org/w/api.php"
COMMONS_API = "https://commons.wikimedia.org/w/api.php"
HEADERS = {"User-Agent": "CarBot/0.1 (open-source car market assistant)"}
WIKI_TITLES: dict[tuple[str, str], str] = {}
ACCEPTED_TITLES: set[str] = set()
TAG_RE = re.compile(r"<[^>]+>")


def plain(html: str | None) -> str:
    return re.sub(r"\s+", " ", TAG_RE.sub("", html or "")).strip()


def key(make: str | None, model: str) -> str:
    return f"{(make or '').lower()}|{model.lower()}"


def wiki_title(make: str | None, model: str) -> str:
    return WIKI_TITLES.get(((make or "").lower(), model.lower())) or f"{make or ''} {model}".strip()


def matches(page_title: str, model: str) -> bool:
    if page_title in ACCEPTED_TITLES:
        return True
    words = [w for w in re.split(r"\W+", model.lower()) if w]
    return all(w in page_title.lower() for w in words)


def page_image(client: httpx.Client, title: str) -> dict | None:
    r = client.get(WIKI_API, params={"action": "query", "format": "json", "titles": title, "redirects": 1,
                                     "prop": "pageimages", "piprop": "thumbnail|name", "pithumbsize": 640,
                                     "pilicense": "free"})
    r.raise_for_status()
    page = next(iter(r.json().get("query", {}).get("pages", {}).values()), {})
    if not page.get("thumbnail") or not page.get("pageimage"):
        return None
    return {"title": page["title"], "file": page["pageimage"], "url": page["thumbnail"]["source"]}


def file_credit(client: httpx.Client, file: str) -> dict:
    r = client.get(COMMONS_API, params={"action": "query", "format": "json", "titles": f"File:{file}",
                                        "prop": "imageinfo", "iiprop": "extmetadata"})
    r.raise_for_status()
    page = next(iter(r.json().get("query", {}).get("pages", {}).values()), {})
    meta = ((page.get("imageinfo") or [{}])[0]).get("extmetadata", {})
    return {"author": plain((meta.get("Artist") or {}).get("value"))[:80] or None,
            "license": plain((meta.get("LicenseShortName") or {}).get("value")) or None}


@lru_cache
def overrides() -> dict:
    if not OVERRIDES.exists():
        return {}
    return json.loads(OVERRIDES.read_text(encoding="utf-8"))


@lru_cache
def manifest() -> dict:
    if not MANIFEST.exists():
        return {}
    return json.loads(MANIFEST.read_text(encoding="utf-8"))


def car_image(make: str | None, model: str) -> dict | None:
    k = key(make, model)
    if k in overrides() and overrides()[k] is None:
        return None
    return manifest().get(k)
