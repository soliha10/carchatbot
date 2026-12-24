import csv
import json
from collections import Counter
from datetime import date

from psycopg.types.json import Jsonb

from app.db import get_pool
from app.tools.fx import fetch_cbu_rate
from ingest.common import SEED_DIR as SEED, SOURCES
from ingest.normalize import build_alias_index, normalize_model

MIN_USD, MAX_USD = 500, 300_000
INSTALLMENT_RE = r"(vznos|взнос|рассроч|kredit|кредит|nasiya|bo.lib to|boshlang.ich|первонач|oylik|ежемесяч|lizing|лизинг)"
OUTLIER_LOW, OUTLIER_HIGH = 0.45, 2.5
MODEL_LOW, MODEL_HIGH = 0.2, 3.5

CLEAN_SQL = """
WITH med AS (
  SELECT model_id, year, count(*) AS n, percentile_cont(0.5) WITHIN GROUP (ORDER BY price_usd) AS m
  FROM listings
  WHERE is_active AND model_id IS NOT NULL AND year IS NOT NULL
  GROUP BY model_id, year
)
UPDATE listings l SET is_active = FALSE
FROM med
WHERE l.model_id = med.model_id AND l.year = med.year AND med.n >= 5
  AND (l.price_usd < %(low)s * med.m OR l.price_usd > %(high)s * med.m)
"""


MODEL_CLEAN_SQL = """
WITH med AS (
  SELECT model_id, count(*) AS n, percentile_cont(0.5) WITHIN GROUP (ORDER BY price_usd) AS m
  FROM listings
  WHERE is_active AND model_id IS NOT NULL
  GROUP BY model_id
)
UPDATE listings l SET is_active = FALSE
FROM med
WHERE l.model_id = med.model_id AND l.is_active AND med.n >= 10
  AND (l.price_usd < %(low)s * med.m OR l.price_usd > %(high)s * med.m)
"""


def clean_listings(conn) -> tuple[int, int]:
    installments = conn.execute("UPDATE listings SET is_active = FALSE WHERE title ~* %s",
                                (INSTALLMENT_RE,)).rowcount
    outliers = conn.execute(CLEAN_SQL, {"low": OUTLIER_LOW, "high": OUTLIER_HIGH}).rowcount
    outliers += conn.execute(MODEL_CLEAN_SQL, {"low": MODEL_LOW, "high": MODEL_HIGH}).rowcount
    return installments, outliers


def none_if_empty(v):
    return v if v not in ("", None) else None


def load_sources(conn) -> dict[str, int]:
    for src in SOURCES:
        conn.execute(
            """INSERT INTO sources (code, country, market, base_url, default_currency)
               VALUES (%(code)s, %(country)s, %(market)s, %(base_url)s, %(default_currency)s)
               ON CONFLICT (code) DO NOTHING""",
            src,
        )
    return {r["code"]: r["id"] for r in conn.execute("SELECT id, code FROM sources").fetchall()}


def load_models(conn) -> int:
    with (SEED / "car_models.csv").open(encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    for r in rows:
        aliases = [a.strip().lower() for a in r["aliases"].split("|") if a.strip()]
        conn.execute(
            """INSERT INTO car_models (make, model, aliases) VALUES (%s, %s, %s)
               ON CONFLICT (make, model) DO UPDATE SET aliases = EXCLUDED.aliases""",
            (r["make"], r["model"], aliases),
        )
    return len(rows)


def load_fx(conn) -> dict[str, float]:
    rates = {"UZS": 1.0}
    for cur in ("USD", "EUR"):
        fx = fetch_cbu_rate(cur)
        rates[cur] = fx["uzs_per_unit"]
        conn.execute(
            """INSERT INTO fx_rates (rate_date, currency, uzs_per_unit) VALUES (%s, %s, %s)
               ON CONFLICT DO NOTHING""",
            (date.today(), cur, fx["uzs_per_unit"]),
        )
    return rates


def load_import_rules(conn) -> int:
    rules = json.loads((SEED / "import_rules.json").read_text(encoding="utf-8"))
    conn.execute("DELETE FROM import_rules")
    for r in rules:
        conn.execute(
            """INSERT INTO import_rules (country, rule, source_url, effective_from, effective_to)
               VALUES (%s, %s, %s, %s, %s)""",
            (r["country"], Jsonb(r["rule"]), r["source_url"], r["effective_from"],
             r.get("effective_to")),
        )
    return len(rules)


def load_shipping(conn) -> int:
    with (SEED / "shipping_routes.csv").open(encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    conn.execute("DELETE FROM shipping_routes")
    for r in rows:
        conn.execute(
            """INSERT INTO shipping_routes (from_country, to_country, cost_usd, days, source_note, updated_at)
               VALUES (%(from_country)s, %(to_country)s, %(cost_usd)s, %(days)s, %(source_note)s,
                       %(updated_at)s)""",
            r,
        )
    return len(rows)


def load_listings(conn, rates: dict[str, float], source_ids: dict[str, int]) -> None:
    alias_index = build_alias_index(
        conn.execute("SELECT id, make, model, aliases FROM car_models").fetchall()
    )

    rows = []
    for path in sorted(SEED.glob("listings_*.csv")):
        with path.open(encoding="utf-8") as f:
            part = list(csv.DictReader(f))
        print(f"  {path.name}: {len(part)} qator")
        rows += part

    stats = Counter()
    unmatched = Counter()
    batch = []
    for r in rows:
        if r["currency"] not in rates:
            stats["skip_currency"] += 1
            continue
        price = float(r["price"])
        price_usd = round(price * rates[r["currency"]] / rates["USD"], 2)
        if not (MIN_USD <= price_usd <= MAX_USD):
            stats["skip_price"] += 1
            continue

        model_id = normalize_model(r["model_raw"], r["title"], alias_index)
        if model_id is None:
            unmatched[r["model_raw"] or "?"] += 1
        stats["matched" if model_id else "unmatched"] += 1

        batch.append({
            "source_id": source_ids[r["source"]], "external_id": r["external_id"], "url": r["url"],
            "model_id": model_id, "model_raw": none_if_empty(r["model_raw"]),
            "title": r["title"], "year": none_if_empty(r["year"]),
            "mileage_km": none_if_empty(r["mileage_km"]), "engine_cc": none_if_empty(r["engine_cc"]),
            "fuel": none_if_empty(r["fuel"]), "transmission": none_if_empty(r["transmission"]),
            "body_type": none_if_empty(r["body_type"]), "price": price, "currency": r["currency"],
            "price_usd": price_usd, "city": none_if_empty(r["city"]),
            "posted_at": none_if_empty(r["posted_at"]),
        })

    with conn.cursor() as cur:
        cur.executemany(
            """INSERT INTO listings (source_id, external_id, url, model_id, model_raw, title, year,
                   mileage_km, engine_cc, fuel, transmission, body_type, price, currency, price_usd,
                   city, country, posted_at)
               VALUES (%(source_id)s, %(external_id)s, %(url)s, %(model_id)s, %(model_raw)s, %(title)s,
                   %(year)s, %(mileage_km)s, %(engine_cc)s, %(fuel)s, %(transmission)s, %(body_type)s,
                   %(price)s, %(currency)s, %(price_usd)s, %(city)s, 'UZ', %(posted_at)s)
               ON CONFLICT (source_id, external_id) DO UPDATE SET
                   model_id = EXCLUDED.model_id, year = EXCLUDED.year,
                   mileage_km = EXCLUDED.mileage_km, price = EXCLUDED.price,
                   currency = EXCLUDED.currency, price_usd = EXCLUDED.price_usd,
                   is_active = TRUE, scraped_at = now()""",
            batch,
        )

    total = stats["matched"] + stats["unmatched"]
    pct = 100 * stats["matched"] / total if total else 0
    print(f"E'lonlar: {total} yuklandi, model aniqlandi: {pct:.1f}%  "
          f"(narx xato: {stats['skip_price']}, valyuta: {stats['skip_currency']})")
    if unmatched:
        print("Aniqlanmagan modellar (car_models.csv ga qo'shing):")
        for name, n in unmatched.most_common(15):
            print(f"  {n:4d}  {name}")


def main():
    with get_pool().connection() as conn:
        source_ids = load_sources(conn)
        print(f"Manbalar: {', '.join(source_ids)}")
        print(f"Modellar: {load_models(conn)}")
        rates = load_fx(conn)
        print(f"Kurs: 1 USD = {rates['USD']:.2f} so'm")
        print(f"Bojxona qoidalari: {load_import_rules(conn)}")
        print(f"Yetkazish yo'nalishlari: {load_shipping(conn)}")
        load_listings(conn, rates, source_ids)
        installments, outliers = clean_listings(conn)
        print(f"Tozalandi: bo'lib to'lash e'lonlari {installments}, g'ayrioddiy narxlar {outliers}")


if __name__ == "__main__":
    main()
