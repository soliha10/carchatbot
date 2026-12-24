import httpx
import psycopg

from app.config import settings


def database_status() -> dict:
    try:
        with psycopg.connect(settings.database_url, connect_timeout=2) as conn:
            listings, data_date = conn.execute(
                "SELECT count(*), max(scraped_at)::date::text FROM listings WHERE is_active").fetchone()
            models = conn.execute("SELECT count(*) FROM car_models").fetchone()[0]
            chunks = conn.execute("SELECT count(*) FROM chunks").fetchone()[0]
        return {"ok": True, "listings": listings, "models": models, "chunks": chunks, "data_date": data_date}
    except Exception:
        return {"ok": False}


def ollama_status() -> dict:
    try:
        tags = httpx.get(f"{settings.ollama_base_url}/api/tags", timeout=2).json()
        names = {m["name"] for m in tags.get("models", [])}
        return {"ok": settings.llm_model in names, "embed": any(n.startswith(settings.embed_model) for n in names)}
    except Exception:
        return {"ok": False, "embed": False}


def search_status() -> dict:
    try:
        r = httpx.get(f"{settings.searxng_url}/healthz", timeout=2)
        return {"ok": r.status_code == 200}
    except Exception:
        return {"ok": False}


def snapshot() -> dict:
    return {"db": database_status(), "llm": ollama_status(), "search": search_status()}
