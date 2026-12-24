import httpx
import psycopg
import pytest

from app.config import settings
from app.tools.knowledge import knowledge_search
from app.tools.listings import search_listings
from app.tools.market import market_stats


def db_ready() -> bool:
    try:
        with psycopg.connect(settings.database_url, connect_timeout=2) as c:
            return c.execute("SELECT count(*) FROM import_rules").fetchone()[0] > 0
    except Exception:
        return False


def rag_ready() -> bool:
    try:
        httpx.get(f"{settings.ollama_base_url}/api/tags", timeout=2).raise_for_status()
        with psycopg.connect(settings.database_url, connect_timeout=2) as c:
            return c.execute("SELECT count(*) FROM chunks").fetchone()[0] > 0
    except Exception:
        return False


needs_db = pytest.mark.skipif(not db_ready(), reason="DB yoki seed tayyor emas")


@needs_db
def test_market_stats_resolves_aliases():
    a = market_stats.invoke({"model": "jentra", "year_from": 2018, "year_to": 2020})
    b = market_stats.invoke({"model": "Chevrolet Gentra", "year_from": 2018, "year_to": 2020})
    assert a["n"] == b["n"] > 5
    assert a["p25"] <= a["median"] <= a["p75"]


@needs_db
def test_market_stats_unknown_model():
    assert market_stats.invoke({"model": "Bugatti Chiron"})["n"] == 0


@needs_db
def test_city_filter():
    rows = search_listings.invoke({"model": "Cobalt", "city": "Toshkent", "limit": 20})
    assert rows and all(r["city"] == "Ташкент" for r in rows)


@pytest.mark.skipif(not rag_ready(), reason="Ollama yoki embed_docs tayyor emas")
def test_knowledge_search_finds_relevant_doc():
    hits = knowledge_search.invoke({"query": "elektromobil qishda batareya"})
    assert any("Elektromobil" in h["source"] for h in hits)
