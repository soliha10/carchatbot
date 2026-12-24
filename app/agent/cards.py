import json

from app.cities import CITY_ALIASES

CYR_TO_LAT = dict(zip("абвгдеёжзийклмнопрстуфхцчшщъыьэюяўқғҳ",
                      ["a", "b", "v", "g", "d", "e", "yo", "j", "z", "i", "y", "k", "l", "m", "n", "o", "p", "r", "s",
                       "t", "u", "f", "x", "ts", "ch", "sh", "sh", "", "i", "", "e", "yu", "ya", "o'", "q", "g'", "h"]))


def capitalize(text: str) -> str:
    return " ".join(w[:1].upper() + w[1:] for w in text.split())


def local_city(city: str | None, language: str) -> str:
    if not city:
        return "—"
    aliases = CITY_ALIASES.get(city.lower(), [])
    if language == "uz" and aliases:
        return capitalize(aliases[0])
    if language == "en" and len(aliases) > 1:
        return capitalize(aliases[1])
    if language in ("uz", "en"):
        return capitalize("".join(CYR_TO_LAT.get(ch.lower(), ch) for ch in city))
    return capitalize(city)

LABELS = {
    "uz": {
        "market": "Lokal bozor narxi", "listings": "E'lonlar", "budget": "Byudjet bo'yicha modellar",
        "import": "Olib kelish narxi", "n": "E'lonlar soni", "median": "Median narx", "p25": "Arzon chorak (p25)",
        "p75": "Qimmat chorak (p75)", "range": "Oraliq", "years": "Yillar", "sources": "Manbalar",
        "date": "Ma'lumot sanasi", "model": "Model", "year": "Yil", "mileage": "Probeg", "price": "Narx",
        "city": "Shahar", "link": "Havola", "open": "ochish", "item": "Xarajat", "total": "Jami",
        "local_median": "O'zbekistonda o'rtacha narx", "listings_word": "ta e'lon", "rules": "Bojxona qoidalari", "shipping_src": "Yetkazish manbasi",
        "car_price": "Mashina narxi", "shipping": "Yetkazib berish", "customs_duty": "Bojxona boji", "vat": "QQS",
        "utilization_fee": "Utilizatsiya yig'imi", "clearance_fee": "Rasmiylashtirish yig'imi",
        "registration": "Ro'yxatga olish", "km": "km", "count": "E'lon", "years_span": "Yillar",
        "no_data": "Bazada mos e'lon topilmadi.", "estimate": "Taxminiy hisob.",
        "metric": "Ko'rsatkich", "value": "Qiymat", "price_band": "Narx", "spread": "Qancha e'lon",
        "avg": "O'rtacha narx", "typical": "Ko'pchilik e'lonlar", "extremes": "Eng arzon / eng qimmat",
        "count_all": "E'lonlar soni", "dist_title": "Narxlar bo'yicha e'lonlar",
        "widened": "E'lonlar kam bo'lgani uchun yillar oralig'i ±1 yilga kengaytirildi.",
        "small_sample": "E'lonlar kam ({n} ta) — narx taxminiy, ehtiyot bo'ling.",
    },
    "ru": {
        "market": "Цены на местном рынке", "listings": "Объявления", "budget": "Модели в рамках бюджета",
        "import": "Стоимость ввоза", "n": "Объявлений", "median": "Медианная цена", "p25": "Нижний квартиль (p25)",
        "p75": "Верхний квартиль (p75)", "range": "Диапазон", "years": "Годы", "sources": "Источники",
        "date": "Дата данных", "model": "Модель", "year": "Год", "mileage": "Пробег", "price": "Цена",
        "city": "Город", "link": "Ссылка", "open": "открыть", "item": "Статья", "total": "Итого",
        "local_median": "Средняя цена в Узбекистане", "listings_word": "объявл.", "rules": "Таможенные правила", "shipping_src": "Источник доставки",
        "car_price": "Цена авто", "shipping": "Доставка", "customs_duty": "Таможенная пошлина", "vat": "НДС",
        "utilization_fee": "Утилизационный сбор", "clearance_fee": "Сбор за оформление",
        "registration": "Регистрация", "km": "км", "count": "Объявл.", "years_span": "Годы",
        "no_data": "Подходящих объявлений в базе нет.", "estimate": "Оценочный расчёт.",
        "metric": "Показатель", "value": "Значение", "price_band": "Цена", "spread": "Сколько объявлений",
        "avg": "Средняя цена", "typical": "Большинство объявлений", "extremes": "Самая низкая / высокая",
        "count_all": "Объявлений", "dist_title": "Объявления по ценам",
        "widened": "Объявлений мало, поэтому диапазон лет расширен на ±1 год.",
        "small_sample": "Объявлений мало ({n}) — цена ориентировочная.",
    },
    "en": {
        "market": "Local market price", "listings": "Listings", "budget": "Models within budget",
        "import": "Import cost", "n": "Listings", "median": "Median price", "p25": "Lower quartile (p25)",
        "p75": "Upper quartile (p75)", "range": "Range", "years": "Years", "sources": "Sources",
        "date": "Data date", "model": "Model", "year": "Year", "mileage": "Mileage", "price": "Price",
        "city": "City", "link": "Link", "open": "open", "item": "Item", "total": "Total",
        "local_median": "Average price in Uzbekistan", "listings_word": "listings", "rules": "Customs rules", "shipping_src": "Shipping source",
        "car_price": "Car price", "shipping": "Shipping", "customs_duty": "Customs duty", "vat": "VAT",
        "utilization_fee": "Utilization fee", "clearance_fee": "Clearance fee",
        "registration": "Registration", "km": "km", "count": "Listings", "years_span": "Years",
        "no_data": "No matching listings in the database.", "estimate": "Estimate.",
        "metric": "Metric", "value": "Value", "price_band": "Price", "spread": "How many listings",
        "avg": "Average price", "typical": "Most listings", "extremes": "Cheapest / most expensive",
        "count_all": "Listings", "dist_title": "Listings by price",
        "widened": "Few listings, so the year range was widened by ±1 year.",
        "small_sample": "Only {n} listings — treat the price as a rough guide.",
    },
}

SOURCE_NAMES = {"olx_uz": "OLX.uz", "avtoelon_uz": "Avtoelon.uz"}


def num(value) -> str:
    if value is None:
        return "—"
    return f"{round(float(value)):,}".replace(",", " ")


def usd(value) -> str:
    return f"{num(value)} $"


def uzs(value) -> str:
    return f"{num(value)} so'm"


def parse(content: str):
    try:
        return json.loads(content)
    except (TypeError, ValueError):
        return None


def histogram(dist: list[dict], t: dict, width: int = 14) -> list[str]:
    peak = max((b["n"] for b in dist), default=0)
    if not peak:
        return []
    lines = [f"**{t['dist_title']}**", "", f"| {t['price_band']} | {t['spread']} | |", "|---|:---|---:|"]
    for b in dist:
        bar = "█" * max(1, round(width * b["n"] / peak)) if b["n"] else "·"
        lines.append(f"| {num(b['from_usd'])} – {num(b['to_usd'])} $ | {bar} | {b['n']} |")
    return lines


def market_card(d: dict, t: dict, language: str = "uz") -> str | None:
    if not d.get("n"):
        return f"#### {t['market']}\n{t['no_data']}"
    head = f"#### {t['market']} · {d.get('make', '')} {d.get('model', '')}"
    meta = [f"{t['years']}: {d['years']}" if d.get("years") else None,
            local_city(d["city"], language) if d.get("city") else None,
            f"{t['n']}: {d['n']}"]
    rows = [
        f"| **{t['avg']}** | **{usd(d.get('median'))}** |",
        f"| {t['typical']} | {usd(d.get('p25'))} – {usd(d.get('p75'))} |",
        f"| {t['extremes']} | {usd(d.get('min'))} / {usd(d.get('max'))} |",
        f"| {t['count_all']} | {d.get('n')} |",
    ]
    sources = ", ".join(SOURCE_NAMES.get(s, s) for s in d.get("sources") or [])
    foot = f"<sub>{t['sources']}: {sources} · {t['date']}: {d.get('data_date', '—')}</sub>"
    notes = [f"> ⚠️ {t[d[k + '_code']].format(n=d.get('n'))}" if d.get(k + "_code") in t else f"> ⚠️ {d[k]}"
             for k in ("note", "warning") if d.get(k)]
    chart = histogram(d.get("distribution") or [], t)
    return "\n".join([head, f"<sub>{' · '.join(m for m in meta if m)}</sub>", "",
                      f"| {t['metric']} | {t['value']} |", "|---|---:|", *rows, "",
                      *chart, "" if chart else "", *notes, "" if notes else "", foot])


def listings_card(rows: list, t: dict, language: str = "uz") -> str | None:
    if not rows:
        return f"**{t['listings']}** · {t['no_data']}"
    lines = [f"#### {t['listings']} · {len(rows)}", "",
             f"| {t['model']} | {t['year']} | {t['mileage']} | {t['price']} | {t['city']} | {t['link']} |",
             "|---|---:|---:|---:|---|---|"]
    for r in rows[:10]:
        mileage = f"{num(r.get('mileage_km'))} {t['km']}" if r.get("mileage_km") else "—"
        src = SOURCE_NAMES.get(r.get("source"), r.get("source"))
        lines.append(f"| {r.get('make', '')} {r.get('model', '')} | {r.get('year') or '—'} | {mileage} "
                     f"| **{usd(r.get('price_usd'))}** | {local_city(r.get('city'), language)} | [{src}]({r.get('url')}) |")
    return "\n".join(lines)


def budget_card(rows: list, t: dict) -> str | None:
    if not rows:
        return f"**{t['budget']}** · {t['no_data']}"
    lines = [f"#### {t['budget']}", "", f"| {t['model']} | {t['median']} | {t['count']} | {t['years_span']} |",
             "|---|---:|---:|---:|"]
    for r in rows:
        lines.append(f"| {r['make']} {r['model']} | **{usd(r['median_usd'])}** | {r['n']} "
                     f"| {r['year_min']}–{r['year_max']} |")
    return "\n".join(lines)


def import_card(d: dict, t: dict) -> str | None:
    if "breakdown" not in d:
        return None
    lines = [f"#### {t['import']}", "", f"| {t['item']} | USD | UZS |", "|---|---:|---:|"]
    for row in d["breakdown"]:
        lines.append(f"| {t.get(row['item'], row['item'])} | {usd(row['usd'])} | {uzs(row['uzs'])} |")
    lines.append(f"| **{t['total']}** | **{usd(d['total_usd'])}** | **{uzs(d['total_uzs'])}** |")
    local = d.get("local_uzbekistan") or {}
    if local.get("median"):
        years = local.get("years", "")
        first, _, last = years.partition("-")
        years = first if first == last else years.replace("-", "–")
        lines.append(f"| {t['local_median']} ({years}, {local.get('n')} {t['listings_word']}) "
                     f"| {usd(local['median'])} | {uzs(d.get('local_median_uzs'))} |")
    lines.append("")
    if d.get("verdict"):
        icon = "🟢" if d.get("cheaper") == "import" else "🔵"
        lines.append(f"> {icon} **{d['verdict']}**")
        lines.append("")
    rules = d.get("rules_source") or {}
    foot = [f"{t['rules']}: [{rules.get('url', '').split('/')[2] if rules.get('url') else '—'}]({rules.get('url', '')})"
            f" ({rules.get('effective_from', '')})"]
    if str(d.get("shipping_source", "")).find("http") >= 0:
        url = d["shipping_source"][d["shipping_source"].find("http"):].split()[0]
        foot.append(f"{t['shipping_src']}: [{url.split('/')[2]}]({url})")
    lines.append(f"<sub>{' · '.join(foot)} · {t['estimate']}</sub>")
    return "\n".join(lines)


VIN_LABELS = {
    "uz": ("VIN ma'lumoti", "Marka va model", "Yil", "Dvigatel", "Yoqilg'i", "Kuzov", "Uzatma", "Zavod davlati"),
    "ru": ("Данные по VIN", "Марка и модель", "Год", "Двигатель", "Топливо", "Кузов", "КПП", "Страна завода"),
    "en": ("VIN data", "Make and model", "Year", "Engine", "Fuel", "Body", "Transmission", "Plant country"),
}


def vin_card(d: dict, language: str) -> str | None:
    if not d.get("make"):
        return None
    title, *names = VIN_LABELS.get(language, VIN_LABELS["uz"])
    values = [f"{d.get('make')} {d.get('model') or ''} {d.get('trim') or ''}".strip(), d.get("year"),
              f"{num(d['engine_cc'])} sm³" if d.get("engine_cc") else None, d.get("fuel"), d.get("body"),
              d.get("transmission"), d.get("plant_country")]
    rows = [f"| {n} | {v} |" for n, v in zip(names, values) if v]
    notes = [f"> ⚠️ {d['warning']}"] if d.get("warning") else []
    return "\n".join([f"#### {title} · `{d['vin']}`", "", f"| {names[0]} | {values[0]} |", "|---|---|", *rows[1:], "",
                      *notes,
                      "<sub>NHTSA vPIC · https://vpic.nhtsa.dot.gov</sub>"])


FINDER = {
    "uz": {"title": "Siz uchun topilgan mashinalar", "car": "Mashina", "year": "Yil", "km": "Probeg",
           "price": "Narx", "deal": "Bozorga nisbatan", "city": "Shahar", "link": "E'lon", "below": "arzon",
           "fair": "bozor narxida", "above": "qimmat", "none": "Shartlarga mos e'lon topilmadi."},
    "ru": {"title": "Подобранные машины", "car": "Машина", "year": "Год", "km": "Пробег", "price": "Цена",
           "deal": "К рынку", "city": "Город", "link": "Объявл.", "below": "дешевле", "fair": "по рынку",
           "above": "дороже", "none": "Подходящих объявлений не найдено."},
    "en": {"title": "Cars found for you", "car": "Car", "year": "Year", "km": "Mileage", "price": "Price",
           "deal": "vs market", "city": "City", "link": "Listing", "below": "below", "fair": "at market",
           "above": "above", "none": "No matching listings found."},
}


REGIONS = {
    "uz": {"title": "Shaharlar bo'yicha narx", "city": "Shahar", "avg": "O'rtacha narx", "min": "Eng arzon e'lon",
           "n": "E'lonlar", "years": "Yillar", "none": "Shaharlar bo'yicha solishtirish uchun e'lonlar yetarli emas."},
    "ru": {"title": "Цены по городам", "city": "Город", "avg": "Средняя цена", "min": "Самое дешёвое",
           "n": "Объявл.", "years": "Годы", "none": "Недостаточно объявлений для сравнения по городам."},
    "en": {"title": "Prices by city", "city": "City", "avg": "Average price", "min": "Cheapest listing",
           "n": "Listings", "years": "Years", "none": "Not enough listings to compare cities."},
}


def region_card(data: dict, language: str) -> str:
    f = REGIONS[language]
    head = f"#### {f['title']} · {data.get('make') or ''} {data.get('model') or ''}".rstrip()
    regions = data.get("regions") or []
    if not regions:
        return f"{head}\n{f['none']}"
    meta = f"<sub>{f['years']}: {data['years']}</sub>\n" if data.get("years") else ""
    lines = [head, meta, f"| # | {f['city']} | {f['avg']} | {f['min']} | {f['n']} |", "|---:|---|---:|---:|---:|"]
    for i, r in enumerate(regions, 1):
        place = "🏆" if i == 1 else str(i)
        avg = f"**{usd(r['median'])}**" if i == 1 else usd(r["median"])
        lines.append(f"| {place} | {local_city(r['city'], language)} | {avg} | {usd(r['min'])} | {r['n']} |")
    return "\n".join(lines)


def deal_label(pct: int, f: dict) -> str:
    if pct >= 5:
        return f"🟢 {pct}% {f['below']}"
    if pct <= -5:
        return f"🔴 {-pct}% {f['above']}"
    return f"⚪ {f['fair']}"


def finder_card(data: dict, language: str) -> str:
    f = FINDER.get(language, FINDER["uz"])
    cars = data.get("cars") or []
    if not cars:
        return f"#### {f['title']}\n{f['none']}"
    lines = [f"#### {f['title']}", "",
             f"| {f['car']} | {f['year']} | {f['km']} | {f['price']} | {f['deal']} | {f['city']} | {f['link']} |",
             "|---|---:|---:|---:|---|---|---|"]
    for c in cars:
        km = f"{num(c['mileage_km'])} km" if c.get("mileage_km") else "—"
        src = SOURCE_NAMES.get(c.get("source"), c.get("source"))
        lines.append(f"| {c['make']} {c['model']} | {c['year']} | {km} | **{usd(c['price_usd'])}** "
                     f"| {deal_label(c['below_market_pct'], f)} | {local_city(c.get('city'), language)} "
                     f"| [{src}]({c['url']}) |")
    return "\n".join(lines)


IMAGE_LABEL = {"uz": "Namuna rasm", "ru": "Иллюстрация", "en": "Illustrative photo"}


def image_card(image: dict, language: str) -> str:
    credit = " · ".join(x for x in (image.get("license"), image.get("author")) if x)
    alt = image.get("title", "").replace("[", "").replace("]", "")
    return (f"![{alt}]({image['url']})\n"
            f"<sub>📷 {IMAGE_LABEL.get(language, IMAGE_LABEL['uz'])} · [Wikimedia Commons]({image['page']})"
            f"{' · ' + credit if credit else ''}</sub>")


def render_card(tool: str, content: str, language: str) -> str | None:
    data = parse(content)
    if data is None:
        return None
    t = LABELS.get(language, LABELS["uz"])
    if isinstance(data, dict) and data.get("error"):
        return None
    if tool == "market_stats" and isinstance(data, dict):
        return market_card(data, t, language)
    if tool == "search_listings" and isinstance(data, list):
        return listings_card(data, t, language)
    if tool == "budget_options" and isinstance(data, list):
        return budget_card(data, t)
    if tool == "landed_cost" and isinstance(data, dict):
        return import_card(data, t)
    if tool == "decode_vin" and isinstance(data, dict):
        return vin_card(data, language)
    if tool == "car_finder" and isinstance(data, dict):
        return finder_card(data, language)
    if tool == "region_prices" and isinstance(data, dict):
        return region_card(data, language)
    return None
