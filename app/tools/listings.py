from langchain_core.tools import tool

from app.catalog import resolve_model
from app.cities import normalize_city
from app.db import get_pool

SQL = """
SELECT m.make, m.model, l.title, l.year, l.mileage_km, l.engine_cc, l.fuel, l.transmission,
       l.price::float AS price, l.currency, l.price_usd::float AS price_usd,
       l.city, s.code AS source, l.url, l.scraped_at::date::text AS seen
FROM listings l
JOIN car_models m ON m.id = l.model_id
JOIN sources s ON s.id = l.source_id
WHERE l.is_active
  AND (%(make)s::text IS NULL OR m.make ILIKE %(make)s::text)
  AND (m.model ILIKE %(model)s OR %(model_l)s = ANY(m.aliases))
  AND (%(yf)s::int IS NULL OR l.year >= %(yf)s::int)
  AND (%(yt)s::int IS NULL OR l.year <= %(yt)s::int)
  AND (%(maxp)s::numeric IS NULL OR l.price_usd <= %(maxp)s::numeric)
  AND (%(tr)s::text IS NULL OR l.transmission = %(tr)s::text)
  AND (%(city)s::text IS NULL OR l.city ILIKE %(city)s::text)
ORDER BY l.price_usd
LIMIT %(limit)s
"""


@tool(description=(
    "O'zbekistondagi faol e'lonlarni bazadan qidiradi (OLX.uz, Avtoelon.uz), eng arzonidan boshlab. "
    "model: model nomi (masalan 'Gentra', 'Cobalt'); make: brend, ixtiyoriy (masalan 'Chevrolet'). "
    "transmission: 'automatic' yoki 'manual'; city: shahar, masalan 'Toshkent'. "
    "Foydalanuvchi so'ramagan filtrlarni qo'shmang."
))
def search_listings(model: str, make: str | None = None, year_from: int | None = None,
                    year_to: int | None = None, max_price_usd: float | None = None,
                    transmission: str | None = None, city: str | None = None,
                    limit: int = 10) -> list[dict]:
    make, model = resolve_model(model, make)
    params = dict(make=make, model=model, model_l=model.lower(), yf=year_from, yt=year_to,
                  maxp=max_price_usd, tr=transmission, city=normalize_city(city),
                  limit=min(limit, 20))
    with get_pool().connection() as conn:
        return conn.execute(SQL, params).fetchall()
