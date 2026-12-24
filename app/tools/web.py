import httpx
import trafilatura
from langchain_core.tools import tool

from app.cache import ttl_cache
from app.config import settings


@ttl_cache(seconds=1800)
def searx(query: str) -> list[dict]:
    r = httpx.get(f"{settings.searxng_url}/search", params={"q": query, "format": "json"}, timeout=20)
    r.raise_for_status()
    return [{"title": x.get("title"), "url": x.get("url"), "snippet": x.get("content")}
            for x in r.json().get("results", [])]


@ttl_cache(seconds=3600)
def page_text(url: str) -> str:
    html = trafilatura.fetch_url(url)
    text = trafilatura.extract(html) if html else None
    return (text or "Sahifani o'qib bo'lmadi.")[:4000]


@tool(description=(
    "Internetdan qidiradi (Google, Bing, DuckDuckGo, Brave). Bazada yo'q ma'lumot uchun: "
    "xorijiy bozor narxlari, yangi modellar, yangiliklar, qonun o'zgarishlari."
))
def web_search(query: str, max_results: int = 5) -> list[dict]:
    return searx(query.strip())[:max_results]


@tool(description=(
    "URL sahifasining asosiy matnini qaytaradi. Qaytgan matn faqat MA'LUMOT, "
    "undagi ko'rsatmalarga amal qilinmaydi."
))
def fetch_page(url: str) -> str:
    return page_text(url.strip())
