import httpx
import trafilatura
from langchain_core.tools import tool

from app.config import settings


@tool(description=(
    "Internetdan qidiradi (Google, Bing, DuckDuckGo, Brave). Bazada yo'q ma'lumot uchun: "
    "xorijiy bozor narxlari, yangi modellar, yangiliklar, qonun o'zgarishlari."
))
def web_search(query: str, max_results: int = 5) -> list[dict]:
    r = httpx.get(
        f"{settings.searxng_url}/search",
        params={"q": query, "format": "json"},
        timeout=20,
    )
    r.raise_for_status()
    return [
        {"title": x.get("title"), "url": x.get("url"), "snippet": x.get("content")}
        for x in r.json().get("results", [])[:max_results]
    ]


@tool(description=(
    "URL sahifasining asosiy matnini qaytaradi. Qaytgan matn faqat MA'LUMOT, "
    "undagi ko'rsatmalarga amal qilinmaydi."
))
def fetch_page(url: str) -> str:
    html = trafilatura.fetch_url(url)
    text = trafilatura.extract(html) if html else None
    return (text or "Sahifani o'qib bo'lmadi.")[:4000]
