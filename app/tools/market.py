from datetime import date

from langchain.tools import ToolRuntime
from langchain_core.tools import tool

from app.catalog import resolve_model
from app.cities import normalize_city
from app.context import CarContext
from app.db import get_pool
from app.tools.fx import fetch_cbu_rate

DISCLAIMER = ("Taxminiy hisob. Bojxona qoidalari tez-tez o'zgaradi, aniq summa uchun "
              "bojxona brokeriga yoki customs.uz ga murojaat qiling.")

STATS_SQL = """
SELECT count(*) AS n,
       percentile_cont(0.25) WITHIN GROUP (ORDER BY l.price_usd) AS p25,
       percentile_cont(0.50) WITHIN GROUP (ORDER BY l.price_usd) AS median,
       percentile_cont(0.75) WITHIN GROUP (ORDER BY l.price_usd) AS p75,
       min(l.price_usd)::float AS min,
       max(l.price_usd)::float AS max,
       min(m.make) AS make,
       min(m.model) AS model,
       array_agg(DISTINCT s.code) AS sources,
       max(l.scraped_at)::date::text AS data_date
FROM listings l
JOIN car_models m ON m.id = l.model_id
JOIN sources s ON s.id = l.source_id
WHERE l.is_active
  AND (%(make)s::text IS NULL OR m.make ILIKE %(make)s::text)
  AND (m.model ILIKE %(model)s OR %(model_l)s = ANY(m.aliases))
  AND (%(yf)s::int IS NULL OR l.year >= %(yf)s::int)
  AND (%(yt)s::int IS NULL OR l.year <= %(yt)s::int)
  AND (%(tr)s::text IS NULL OR l.transmission = %(tr)s::text)
  AND (%(city)s::text IS NULL OR l.city ILIKE %(city)s::text)
"""

RULE_SQL = """
SELECT rule, source_url, effective_from::text
FROM import_rules
WHERE country = 'UZ' AND effective_from <= current_date
  AND (effective_to IS NULL OR effective_to >= current_date)
ORDER BY effective_from DESC
LIMIT 1
"""


def pick_bracket(table: list[dict], engine_cc: int) -> dict:
    return next(b for b in table if engine_cc <= b["max_cc"])


def calc_landed_cost(price_usd: float, shipping_usd: float, year: int, engine_cc: int,
                     fuel: str, rule: dict, usd_uzs: float, today: date | None = None) -> dict:
    today = today or date.today()
    age = max(today.year - year, 0)
    is_ev = fuel == "ev"
    bhm_usd = rule["bhm_uzs"] / usd_uzs
    customs_value = price_usd + shipping_usd

    if is_ev and rule["ev_duty_exempt"]:
        duty = 0.0
    else:
        group = "new" if age == 0 else "mid" if age <= 3 else "used"
        pct, usd_per_cc = pick_bracket(rule["duty"], engine_cc)[group]
        duty = customs_value * pct / 100 + engine_cc * usd_per_cc

    vat = (customs_value + duty) * rule["vat_pct"] / 100

    age_key = "le3" if age <= 3 else "gt3"
    if age >= rule["util_fee_exempt_age"]:
        util_bhm = 0
    elif is_ev:
        util_bhm = rule["util_fee_ev_bhm"][age_key]
    else:
        util_bhm = pick_bracket(rule["util_fee_bhm"], engine_cc)[age_key]
    util_fee = util_bhm * bhm_usd

    clearance = rule["clearance_fee_bhm"] * bhm_usd
    registration = rule["registration_bhm"]["ev" if is_ev else "ice"] * bhm_usd
    items = {
        "car_price": price_usd,
        "shipping": shipping_usd,
        "customs_duty": duty,
        "vat": vat,
        "utilization_fee": util_fee,
        "clearance_fee": clearance,
        "registration": registration,
    }
    total = sum(items.values())
    return {
        "breakdown": [{"item": k, "usd": round(v), "uzs": int(round(v * usd_uzs, -3))}
                      for k, v in items.items()],
        "total_usd": round(total),
        "total_uzs": int(round(total * usd_uzs, -3)),
        "car_age_years": age,
    }


def to_usd(price: float, currency: str) -> tuple[float, str]:
    currency = currency.upper()
    usd = fetch_cbu_rate("USD")
    if currency == "USD":
        return price, usd["date"]
    if currency == "UZS":
        return price / usd["uzs_per_unit"], usd["date"]
    rate = fetch_cbu_rate(currency)
    return price * rate["uzs_per_unit"] / usd["uzs_per_unit"], rate["date"]


def load_rule(conn) -> dict:
    row = conn.execute(RULE_SQL).fetchone()
    if row is None:
        raise ValueError("import_rules jadvali bo'sh: uv run python -m ingest.load_seed")
    return row


def load_shipping(conn, from_country: str) -> dict | None:
    return conn.execute(
        "SELECT cost_usd::float AS cost_usd, days, source_note FROM shipping_routes "
        "WHERE from_country = %s AND to_country = 'UZ'",
        (from_country.upper(),),
    ).fetchone()


DIST_SQL = """
WITH f AS (
  SELECT l.price_usd::float AS p
  FROM listings l
  JOIN car_models m ON m.id = l.model_id
  WHERE l.is_active
    AND (%(make)s::text IS NULL OR m.make ILIKE %(make)s::text)
    AND (m.model ILIKE %(model)s OR %(model_l)s = ANY(m.aliases))
    AND (%(yf)s::int IS NULL OR l.year >= %(yf)s::int)
    AND (%(yt)s::int IS NULL OR l.year <= %(yt)s::int)
    AND (%(tr)s::text IS NULL OR l.transmission = %(tr)s::text)
    AND (%(city)s::text IS NULL OR l.city ILIKE %(city)s::text)
), b AS (
  SELECT percentile_cont(0.05) WITHIN GROUP (ORDER BY p) AS lo,
         percentile_cont(0.95) WITHIN GROUP (ORDER BY p) AS hi
  FROM f
)
SELECT width_bucket(least(greatest(p, lo), hi - 0.01), lo, hi, %(buckets)s) AS bucket, count(*) AS n,
       min(lo) AS lo, min(hi) AS hi
FROM f, b
WHERE hi > lo
GROUP BY 1
ORDER BY 1
"""
BUCKETS = 6


def price_distribution(params: dict) -> list[dict]:
    with get_pool().connection() as conn:
        rows = conn.execute(DIST_SQL, {**params, "buckets": BUCKETS}).fetchall()
    if not rows:
        return []
    lo, hi = rows[0]["lo"], rows[0]["hi"]
    step = (hi - lo) / BUCKETS
    counts = {r["bucket"]: r["n"] for r in rows}
    return [{"from_usd": round(lo + i * step, -2), "to_usd": round(lo + (i + 1) * step, -2),
             "n": counts.get(i + 1, 0)} for i in range(BUCKETS)]


def query_stats(make: str | None, model: str, year_from: int | None, year_to: int | None,
                transmission: str | None, city: str | None = None) -> dict:
    params = dict(make=make, model=model, model_l=model.lower(), yf=year_from, yt=year_to,
                  tr=transmission, city=city)
    with get_pool().connection() as conn:
        return conn.execute(STATS_SQL, params).fetchone()


def local_stats(model: str, make: str | None, year_from: int | None, year_to: int | None,
                transmission: str | None, city: str | None = None) -> dict:
    make, model = resolve_model(model, make)
    city = normalize_city(city)
    row = query_stats(make, model, year_from, year_to, transmission, city)
    widened = False
    if row["n"] < 5 and year_from and year_to and year_to - year_from < 2:
        wide = query_stats(make, model, year_from - 1, year_to + 1, transmission, city)
        if wide["n"] > row["n"]:
            row, widened = wide, True
            year_from, year_to = year_from - 1, year_to + 1
    if not row["n"]:
        return {"n": 0, "model": model, "warning": "Bazada bu filtr bo'yicha e'lon topilmadi."}
    result = {k: round(v) if isinstance(v, float) else v for k, v in row.items()}
    if year_from or year_to:
        result["years"] = str(year_from) if year_from == year_to else f"{year_from or '…'}–{year_to or '…'}"
    if row["n"] >= 10:
        result["distribution"] = price_distribution(dict(
            make=make, model=model, model_l=model.lower(), yf=year_from, yt=year_to, tr=transmission, city=city))
    if city:
        result["city"] = city
    if widened:
        result["note"] = "E'lonlar kam bo'lgani uchun yil oralig'i ±1 yilga kengaytirildi."
        result["note_code"] = "widened"
    if row["n"] < 5:
        result["warning"] = f"Ma'lumot kam (n={row['n']}), statistika ishonchli emas."
        result["warning_code"] = "small_sample"
    return result


MIN_FOREIGN_USD = 500


VERDICTS = {
    "uz": {"local": "O'zbekistonda sotib olish arzonroq: olib kelish {diff} USD qimmatga tushadi.",
           "import": "Olib kelish arzonroq: O'zbekistondagi median narxdan {diff} USD arzon."},
    "ru": {"local": "Купить в Узбекистане дешевле: импорт обойдётся на {diff} USD дороже.",
           "import": "Импорт дешевле: на {diff} USD ниже медианной цены в Узбекистане."},
    "en": {"local": "Buying in Uzbekistan is cheaper: importing costs {diff} USD more.",
           "import": "Importing is cheaper: {diff} USD below the Uzbekistan median price."},
}


def verdict(cheaper: str, diff: int, language: str) -> str:
    return VERDICTS.get(language, VERDICTS["uz"])[cheaper].format(diff=f"{diff:,}".replace(",", " ")).replace(
        " USD", " $")


def check_price_source(price_source: str) -> str | None:
    src = (price_source or "").strip().lower()
    if src == "user" or src.startswith("http"):
        return None
    return ("Xorijiy narx manbasi yo'q. Narxni o'ylab topmang: avval web_search bilan toping va "
            "price_source ga URL bering, yoki foydalanuvchidan so'rang.")


def import_cost(price: float, currency: str, year: int, engine_cc: int | None, fuel: str,
                from_country: str | None, shipping_usd: float | None) -> dict:
    if fuel != "ev" and not engine_cc:
        return {"error": "engine_cc kerak (elektromobil bo'lmasa)."}
    price_usd, fx_date = to_usd(price, currency)
    if price_usd < MIN_FOREIGN_USD:
        return {"error": f"Narx {round(price_usd)} USD chiqdi — juda past. Valyutani (currency) tekshiring."}
    with get_pool().connection() as conn:
        rule = load_rule(conn)
        route = load_shipping(conn, from_country) if from_country else None
        if route:
            shipping_usd = route["cost_usd"]
        elif shipping_usd is None:
            return {"error": f"{from_country or '?'} -> UZ yetkazish narxi bazada yo'q. "
                             "web_search bilan toping va shipping_usd sifatida bering."}
    usd_uzs = fetch_cbu_rate("USD")["uzs_per_unit"]
    result = calc_landed_cost(price_usd, shipping_usd, year, engine_cc or 0, fuel,
                              rule["rule"], usd_uzs)
    result["fx_rate_date"] = fx_date
    result["rules_source"] = {"url": rule["source_url"], "effective_from": rule["effective_from"]}
    result["shipping_source"] = route["source_note"] if route else "web_search yoki foydalanuvchi"
    result["disclaimer"] = DISCLAIMER
    return result


@tool(description=(
    "O'zbekiston bozoridagi narx statistikasi (bazadagi e'lonlar bo'yicha): soni, p25, median, "
    "p75, min, max USD da. Savol 'qancha turadi', 'o'rtacha narx' bo'lsa shu tool. "
    "model: masalan 'Gentra'; make: brend, ixtiyoriy; transmission: 'automatic' yoki 'manual'; "
    "city: shahar, ixtiyoriy. Foydalanuvchi so'ramagan filtrlarni qo'shmang."
))
def market_stats(model: str, make: str | None = None, year_from: int | None = None,
                 year_to: int | None = None, transmission: str | None = None,
                 city: str | None = None) -> dict:
    return local_stats(model, make, year_from, year_to, transmission, city)


MIN_REGION_LISTINGS = 3
MAX_REGIONS = 10

REGION_SQL = """
SELECT l.city, count(*) AS n,
       percentile_cont(0.5) WITHIN GROUP (ORDER BY l.price_usd) AS median,
       min(l.price_usd)::float AS min,
       min(m.make) AS make,
       min(m.model) AS model
FROM listings l
JOIN car_models m ON m.id = l.model_id
WHERE l.is_active AND coalesce(l.city, '') <> ''
  AND (%(make)s::text IS NULL OR m.make ILIKE %(make)s::text)
  AND (m.model ILIKE %(model)s OR %(model_l)s = ANY(m.aliases))
  AND (%(yf)s::int IS NULL OR l.year >= %(yf)s::int)
  AND (%(yt)s::int IS NULL OR l.year <= %(yt)s::int)
  AND (%(tr)s::text IS NULL OR l.transmission = %(tr)s::text)
GROUP BY l.city
"""


def regional_prices(model: str, make: str | None = None, year_from: int | None = None, year_to: int | None = None,
                    transmission: str | None = None) -> dict:
    make, model = resolve_model(model, make)
    params = dict(make=make, model=model, model_l=model.lower(), yf=year_from, yt=year_to, tr=transmission)
    with get_pool().connection() as conn:
        rows = conn.execute(REGION_SQL, params).fetchall()
    enough = sorted((r for r in rows if r["n"] >= MIN_REGION_LISTINGS), key=lambda r: r["median"])
    regions = [{"city": r["city"], "n": r["n"], "median": round(r["median"]), "min": round(r["min"])}
               for r in enough[:MAX_REGIONS]]
    cheapest = min(rows, key=lambda r: r["min"]) if rows else None
    result = {"make": rows[0]["make"] if rows else make, "model": rows[0]["model"] if rows else model,
              "regions": regions, "total": sum(r["n"] for r in rows), "cities": len(rows),
              "skipped": len(rows) - len(enough), "min_listings": MIN_REGION_LISTINGS}
    if cheapest:
        result["cheapest_listing"] = {"city": cheapest["city"], "price": round(cheapest["min"])}
    if year_from or year_to:
        result["years"] = str(year_from) if year_from == year_to else f"{year_from or '…'}–{year_to or '…'}"
    return result


@tool(description=(
    "Shaharlar/viloyatlar bo'yicha model narxini solishtiradi: har bir shahar uchun o'rtacha narx, eng arzon e'lon "
    "va e'lonlar soni, arzondan qimmatga tartiblangan. 'Qaysi viloyatda arzon' kabi savollar uchun."))
def region_prices(model: str, make: str | None = None, year_from: int | None = None, year_to: int | None = None,
                  transmission: str | None = None) -> dict:
    return regional_prices(model, make, year_from, year_to, transmission)


BUDGET_SQL = """
SELECT m.make, m.model, count(*) AS n,
       round(percentile_cont(0.5) WITHIN GROUP (ORDER BY l.price_usd)::numeric)::int AS median_usd,
       min(l.year) AS year_min, max(l.year) AS year_max
FROM listings l
JOIN car_models m ON m.id = l.model_id
WHERE l.is_active
  AND l.price_usd <= %(maxp)s
  AND (%(minp)s::numeric IS NULL OR l.price_usd >= %(minp)s::numeric)
  AND (%(yf)s::int IS NULL OR l.year >= %(yf)s::int)
GROUP BY m.make, m.model
HAVING count(*) >= 5
ORDER BY count(*) DESC
LIMIT %(limit)s
"""


@tool(description=(
    "Byudjet bo'yicha tavsiya uchun: O'zbekiston bozorida shu narxgacha eng ko'p sotilayotgan "
    "modellar, e'lonlar soni va median narxi bilan. Savol 'X dollargacha qanday mashina olsam bo'ladi' "
    "bo'lsa shu tool, keyin kerak bo'lsa knowledge_search bilan modellar haqida ma'lumot oling."
))
def budget_options(max_price_usd: float, min_price_usd: float | None = None,
                   year_from: int | None = None) -> list[dict]:
    params = dict(maxp=max_price_usd, minp=min_price_usd, yf=year_from, limit=8)
    with get_pool().connection() as conn:
        return conn.execute(BUDGET_SQL, params).fetchall()


@tool(description=(
    "Xorijdagi mashinani O'zbekistonga olib kelishning taxminiy to'liq narxi: mashina + "
    "yetkazish + bojxona boji + QQS + utilizatsiya yig'imi + rasmiylashtirish + ro'yxatga olish. "
    "model berilsa, O'zbekistondagi median narx bilan solishtiradi (difference, cheaper). "
    "price va currency: xorijdagi narx va valyutasi (USD, KRW, CNY, AED, EUR). "
    "price_source: 'user' (narxni foydalanuvchi aytgan) yoki web_search natijasidagi URL. "
    "fuel: 'petrol', 'diesel', 'hybrid' yoki 'ev'. engine_cc: dvigatel hajmi sm3 (ev uchun shart emas). "
    "from_country: 'KR', 'CN', 'AE', 'DE', 'US'. shipping_usd: faqat tool 'bazada yo'q' desa, "
    "web_search orqali topilgan yetkazish narxini bering."
))
def landed_cost(price: float, year: int, price_source: str, currency: str = "USD",
                engine_cc: int | None = None, fuel: str = "petrol", from_country: str | None = None,
                shipping_usd: float | None = None, model: str | None = None,
                make: str | None = None, runtime: ToolRuntime[CarContext] = None) -> dict:
    if error := check_price_source(price_source):
        return {"error": error}
    context = runtime.context if runtime is not None and runtime.context is not None else CarContext()
    engine_cc = engine_cc or context.engine_cc
    from_country = from_country or context.from_country
    result = import_cost(price, currency, year, engine_cc, fuel, from_country, shipping_usd)
    if "error" in result:
        return result
    result["price_source"] = price_source
    if not model:
        make, model = context.make, context.model
    if model:
        local = local_stats(model, make, year, year, None)
        result["local_uzbekistan"] = local
        if local.get("median"):
            usd_uzs = fetch_cbu_rate("USD")["uzs_per_unit"]
            diff = result["total_usd"] - local["median"]
            result["local_median_uzs"] = int(round(local["median"] * usd_uzs, -3))
            result["difference_usd"] = abs(diff)
            result["difference_uzs"] = int(round(abs(diff) * usd_uzs, -3))
            result["cheaper"] = "import" if diff < 0 else "local"
            result["verdict"] = verdict(result["cheaper"], abs(diff), context.language)
    return result
