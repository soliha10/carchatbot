from langchain_core.tools import tool

from app.cities import normalize_city
from app.db import get_pool

BODY_TYPES = {
    "sedan": ["Седан"],
    "hatchback": ["Хэтчбек"],
    "suv": ["Внедорожник", "Кроссовер"],
    "wagon": ["Универсал"],
    "minivan": ["Минивэн", "Микровэн", "Микроавтобус"],
    "pickup": ["Пикап"],
    "coupe": ["Купе", "Кабриолет"],
}

FIND_SQL = """
WITH market AS (
  SELECT model_id, year, count(*) AS n,
         percentile_cont(0.5) WITHIN GROUP (ORDER BY price_usd) AS median
  FROM listings
  WHERE is_active AND model_id IS NOT NULL AND year IS NOT NULL
  GROUP BY model_id, year
)
SELECT * FROM (
SELECT m.make, m.model, l.year, l.mileage_km, l.transmission, l.fuel, l.body_type, l.city,
       l.price_usd::float AS price_usd, round(mk.median)::int AS market_median, mk.n AS market_n,
       round(100 * (1 - l.price_usd / mk.median))::int AS below_market_pct,
       s.code AS source, l.url
FROM listings l
JOIN car_models m ON m.id = l.model_id
JOIN sources s ON s.id = l.source_id
JOIN market mk ON mk.model_id = l.model_id AND mk.year = l.year
WHERE l.is_active AND mk.n >= %(min_n)s
  AND (%(maxp)s::numeric IS NULL OR l.price_usd <= %(maxp)s::numeric)
  AND (%(minp)s::numeric IS NULL OR l.price_usd >= %(minp)s::numeric)
  AND (%(yf)s::int IS NULL OR l.year >= %(yf)s::int)
  AND (%(yt)s::int IS NULL OR l.year <= %(yt)s::int)
  AND (%(tr)s::text IS NULL OR l.transmission = %(tr)s::text)
  AND (%(fuel)s::text IS NULL OR l.fuel = %(fuel)s::text)
  AND (%(bodies)s::text[] IS NULL OR l.body_type = ANY(%(bodies)s::text[]))
  AND (%(city)s::text IS NULL OR l.city ILIKE %(city)s::text)
  AND (%(maxkm)s::int IS NULL OR l.mileage_km <= %(maxkm)s::int)
) found
WHERE below_market_pct BETWEEN %(min_pct)s AND %(max_pct)s
ORDER BY below_market_pct DESC, year DESC
LIMIT %(pool)s
"""
SUSPICIOUS_PCT = 30
MAX_ABOVE_MARKET_PCT = 10


def diversify(rows: list[dict], limit: int, per_model: int = 2) -> list[dict]:
    picked, counts, seen = [], {}, set()
    for r in rows:
        twin = (r["make"], r["model"], r["year"], round(r["price_usd"]), r["city"])
        if twin in seen:
            continue
        seen.add(twin)
        k = (r["make"], r["model"])
        if counts.get(k, 0) < per_model:
            picked.append(r)
            counts[k] = counts.get(k, 0) + 1
        if len(picked) == limit:
            break
    return picked


def find_cars(max_price_usd: float | None = None, min_price_usd: float | None = None,
              year_from: int | None = None, year_to: int | None = None, transmission: str | None = None,
              fuel: str | None = None, body_type: str | None = None, city: str | None = None,
              max_mileage_km: int | None = None, limit: int = 6) -> dict:
    params = {"maxp": max_price_usd, "minp": min_price_usd, "yf": year_from, "yt": year_to, "tr": transmission,
              "fuel": fuel, "bodies": BODY_TYPES.get(body_type) if body_type else None,
              "city": normalize_city(city), "maxkm": max_mileage_km, "min_n": 3, "pool": 60}
    with get_pool().connection() as conn:
        fair = {**params, "min_pct": -MAX_ABOVE_MARKET_PCT, "max_pct": SUSPICIOUS_PCT}
        rows = conn.execute(FIND_SQL, fair).fetchall()
        total = conn.execute(f"SELECT count(*) AS n FROM ({FIND_SQL.replace('LIMIT %(pool)s', '')}) x",
                             fair).fetchone()["n"]
        suspicious = conn.execute(f"SELECT count(*) AS n FROM ({FIND_SQL.replace('LIMIT %(pool)s', '')}) x",
                                  {**params, "min_pct": SUSPICIOUS_PCT + 1, "max_pct": 100}).fetchone()["n"]
    picked = diversify(rows, min(limit, 10))
    return {"cars": picked, "total_matches": total, "suspicious_hidden": suspicious}


@tool(description=(
    "Foydalanuvchi talablariga mos mashinalarni barcha modellar bo'yicha topadi va bozor narxidan "
    "eng arzon (foydali) e'lonlarni birinchi qo'yadi. max_price_usd, year_from, year_to, "
    "transmission ('automatic'/'manual'), fuel ('petrol','gas','ev','hybrid','diesel'), "
    "body_type ('sedan','hatchback','suv','wagon','minivan','pickup','coupe'), city, max_mileage_km."
))
def car_finder(max_price_usd: float | None = None, min_price_usd: float | None = None,
               year_from: int | None = None, year_to: int | None = None, transmission: str | None = None,
               fuel: str | None = None, body_type: str | None = None, city: str | None = None,
               max_mileage_km: int | None = None, limit: int = 6) -> dict:
    return find_cars(max_price_usd, min_price_usd, year_from, year_to, transmission, fuel, body_type, city,
                     max_mileage_km, limit)
