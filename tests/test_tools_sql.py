import psycopg
import pytest

from app.config import settings
from app.tools.listings import search_listings


def db_ready() -> bool:
    try:
        with psycopg.connect(settings.database_url, connect_timeout=2) as c:
            return c.execute("SELECT count(*) FROM listings").fetchone()[0] > 0
    except Exception:
        return False

 
pytestmark = pytest.mark.skipif(not db_ready(), reason="DB ishlamayapti yoki seed yuklanmagan")


def test_search_returns_rows():
    rows = search_listings.invoke({"make": "Chevrolet", "model": "Cobalt"})
    assert rows, "Cobalt topilmadi — seed va car_models.csv ni tekshiring"
    assert all(r["model"] == "Cobalt" for r in rows)


def test_filters_and_sorting():
    rows = search_listings.invoke({"make": "chevrolet", "model": "cobalt",
                                   "year_from": 2020, "max_price_usd": 15000})
    assert all(r["year"] >= 2020 and r["price_usd"] <= 15000 for r in rows)
    prices = [r["price_usd"] for r in rows]
    assert prices == sorted(prices)