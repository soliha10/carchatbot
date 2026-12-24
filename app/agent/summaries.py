from app.cities import CITY_ALIASES
from app.tools.fx import fetch_cbu_rate

SOM_UNIT = {"uz": "mln so'm", "ru": "млн сум", "en": "mln UZS"}

TRANSMISSION = {
    "uz": {"automatic": "avtomat", "manual": "mexanika"},
    "ru": {"automatic": "автомат", "manual": "механика"},
    "en": {"automatic": "automatic", "manual": "manual"},
}

T = {
    "uz": {
        "price": "{where}{car} bozorda o'rtacha **{median}** ({median_som}) turadi. Ko'pchilik e'lonlar **{low} – {high}** "
                 "oralig'ida.",
        "price_none": "{car} bo'yicha bazada mos e'lon topilmadi. Yilni yoki modelni boshqacha yozib ko'ring.",
        "widened": "E'lonlar kam bo'lgani uchun {years} yillar ham hisobga olindi.",
        "small": "E'lonlar soni kam ({n} ta), shuning uchun narxni taxminiy deb qabul qiling.",
        "price_tip": "Maslahat: bir nechta e'lonni solishtiring va mashinani sotib olishdan oldin ustaga ko'rsating.",
        "listings": "{where}{car} bo'yicha **{n} ta e'lon** topildi. Eng arzoni — **{price}** ({year}, {city}).",
        "listings_none": "{where}{car} bo'yicha mos e'lon topilmadi. Narx chegarasini yoki shaharni o'zgartirib "
                         "ko'ring.",
        "listings_tip": "Maslahat: juda arzon e'lonlarga ehtiyot bo'ling — hujjatlar va avariya tarixini tekshiring.",
        "budget": "**{budget}** gacha bozorda eng ko'p sotilayotgan modellar: {models}.",
        "budget_none": "{budget} gacha bazada yetarli e'lon topilmadi. Byudjetni biroz oshirib ko'ring.",
        "budget_tip": "Ommabop modellarning ehtiyot qismlari arzon va keyin sotish oson — bu katta afzallik.",
        "import": "{verdict} Olib kelish jami **{total}** ({total_som}) bo'ladi, O'zbekistonda esa shunday mashina "
                  "o'rtacha **{local}** turadi.",
        "import_no_local": "Olib kelish jami **{total}** ({total_som}) bo'ladi. O'zbekistonda bu model bo'yicha "
                           "e'lonlar yetarli emas, shuning uchun solishtirib bo'lmadi.",
        "import_note": "Bu taxminiy hisob: bojxona qoidalari o'zgarib turadi, aniq summani bojxona brokeridan "
                       "so'rang.",
        "web_price": "Xorijdagi narx internetdan olindi: [{site}]({url}).",
        "ask": "Hisoblash uchun yana bir oz ma'lumot kerak: {items}.",
        "ask_price": "mashinaning xorijdagi narxi (masalan, 18 000 $ yoki 21 000 000 von)",
        "ask_year": "ishlab chiqarilgan yili",
        "ask_engine_cc": "dvigatel hajmi (masalan, 1.5 yoki 2.0 litr)",
        "ask_shipping": "O'zbekistongacha yetkazib berish narxi (masalan, 2 000 $) — bu yo'nalish bo'yicha "
                        "ishonchli ma'lumotim yo'q",
        "web_failed": "Xorijdagi narxni internetdan topa olmadim.",
        "find": "Shartlaringizga mos **{total} ta e'lon** topildi. Eng foydalisi — **{car}**, {year} yil, "
                "**{price}** ({deal}, {city}).",
        "find_none": "Shartlaringizga mos e'lon topilmadi. Byudjetni oshirib yoki talablarni yumshatib ko'ring.",
        "find_deal_below": "bozor narxidan {pct}% arzon",
        "find_deal_fair": "bozor narxida",
        "find_suspicious": "Yana {n} ta e'lon bozordan juda arzon bo'lgani uchun ko'rsatilmadi — bunday "
                           "e'lonlarda aldov yoki xato bo'lishi mumkin.",
        "find_tip": "Maslahat: tanlaganingizni ustaga ko'rsating va hujjatlarini tekshiring.",
        "regions": "**{car}** o'rtacha narxi eng past shahar — **{city}**: o'rtacha **{price}** ({n} ta e'lon).",
        "regions_top": "Eng qimmati — {city} ({price}), farq {diff}.",
        "regions_one": "Yetarli e'lon faqat bitta shaharda bor — **{city}**: o'rtacha **{price}** ({n} ta e'lon).",
        "regions_none": "{car} bo'yicha shaharlarni solishtirish uchun e'lonlar yetarli emas.",
        "regions_cheapest": "Eng arzon bitta e'lon: {price} ({city}).",
        "regions_note": "Kamida {min} ta e'lon bor shaharlar solishtirildi.",
        "regions_years": "Narx yil va holatga qarab ko'p farq qiladi — yilni ham yozsangiz, solishtirish aniqroq bo'ladi.",
        "and": "va",
    },
    "ru": {
        "price": "{where}{car} на рынке стоит в среднем **{median}** ({median_som}). Большинство объявлений — "
                 "**{low} – {high}**.",
        "price_none": "По {car} подходящих объявлений в базе нет. Попробуйте указать другой год или модель.",
        "widened": "Объявлений мало, поэтому учтены также {years} годы.",
        "small": "Объявлений немного ({n}), поэтому цена ориентировочная.",
        "price_tip": "Совет: сравните несколько объявлений и перед покупкой покажите машину мастеру.",
        "listings": "{where}по {car} найдено **{n} объявл.** Самое дешёвое — **{price}** ({year}, {city}).",
        "listings_none": "{where}по {car} подходящих объявлений нет. Попробуйте изменить цену или город.",
        "listings_tip": "Совет: осторожнее с очень дешёвыми предложениями — проверьте документы и историю аварий.",
        "budget": "До **{budget}** чаще всего продаются: {models}.",
        "budget_none": "До {budget} в базе мало объявлений. Попробуйте немного увеличить бюджет.",
        "budget_tip": "У популярных моделей дешёвые запчасти, и их легко потом продать.",
        "import": "{verdict} Ввоз обойдётся в **{total}** ({total_som}), а в Узбекистане такая машина стоит в "
                  "среднем **{local}**.",
        "import_no_local": "Ввоз обойдётся в **{total}** ({total_som}). Объявлений по этой модели в Узбекистане "
                           "мало, сравнить не получилось.",
        "import_note": "Это примерный расчёт: таможенные правила меняются, точную сумму уточните у брокера.",
        "web_price": "Цена за рубежом взята из интернета: [{site}]({url}).",
        "ask": "Для расчёта нужно ещё немного данных: {items}.",
        "ask_price": "цена машины за рубежом (например, 18 000 $ или 21 000 000 вон)",
        "ask_year": "год выпуска",
        "ask_engine_cc": "объём двигателя (например, 1.5 или 2.0 л)",
        "ask_shipping": "стоимость доставки до Узбекистана (например, 2 000 $) — надёжных данных по этому "
                        "направлению у меня нет",
        "web_failed": "Не удалось найти цену за рубежом в интернете.",
        "find": "Под ваши условия найдено **{total} объявл.** Самое выгодное — **{car}**, {year} г., "
                "**{price}** ({deal}, {city}).",
        "find_none": "Подходящих объявлений нет. Попробуйте увеличить бюджет или смягчить требования.",
        "find_deal_below": "на {pct}% дешевле рынка",
        "find_deal_fair": "по рыночной цене",
        "find_suspicious": "Ещё {n} объявл. не показаны: они слишком дешевле рынка, это может быть обман или "
                           "ошибка.",
        "find_tip": "Совет: покажите выбранную машину мастеру и проверьте документы.",
        "regions": "Дешевле всего **{car}** в городе **{city}**: в среднем **{price}** ({n} объявл.).",
        "regions_top": "Дороже всего — {city} ({price}), разница {diff}.",
        "regions_one": "Достаточно объявлений только в одном городе — **{city}**: в среднем **{price}** ({n} объявл.).",
        "regions_none": "Недостаточно объявлений {car}, чтобы сравнить города.",
        "regions_cheapest": "Самое дешёвое объявление: {price} ({city}).",
        "regions_note": "Сравнивались города, где не меньше {min} объявлений.",
        "regions_years": "Цена сильно зависит от года и состояния — укажите год, и сравнение будет точнее.",
        "and": "и",
    },
    "en": {
        "price": "{where}a {car} sells for **{median}** on average ({median_som}). Most listings are between "
                 "**{low} and {high}**.",
        "price_none": "No matching listings for the {car}. Try a different year or model.",
        "widened": "There were few listings, so {years} were included too.",
        "small": "Only {n} listings were found, so treat this price as a rough guide.",
        "price_tip": "Tip: compare several listings and have a mechanic inspect the car before you buy.",
        "listings": "{where}Found **{n} listings** for the {car}. The cheapest is **{price}** ({year}, {city}).",
        "listings_none": "{where}No matching listings for the {car}. Try a different price limit or city.",
        "listings_tip": "Tip: be careful with very cheap offers — check the documents and accident history.",
        "budget": "The most popular cars under **{budget}** are: {models}.",
        "budget_none": "Not enough listings under {budget}. Try a slightly higher budget.",
        "budget_tip": "Popular models have cheap spare parts and are easy to resell later.",
        "import": "{verdict} Importing would cost **{total}** in total ({total_som}), while the same car in "
                  "Uzbekistan costs **{local}** on average.",
        "import_no_local": "Importing would cost **{total}** in total ({total_som}). There are not enough local "
                           "listings for this model to compare.",
        "import_note": "This is an estimate: customs rules change, so ask a customs broker for the exact amount.",
        "web_price": "The price abroad comes from the web: [{site}]({url}).",
        "ask": "I need a bit more information to calculate: {items}.",
        "ask_price": "the car's price abroad (e.g. $18,000 or 21,000,000 won)",
        "ask_year": "the model year",
        "ask_engine_cc": "the engine size (e.g. 1.5 or 2.0 L)",
        "ask_shipping": "the shipping cost to Uzbekistan (e.g. $2,000) — I don't have reliable data for this "
                        "route",
        "web_failed": "I couldn't find the price abroad online.",
        "find": "Found **{total} listings** that match. The best deal is a **{year} {car}** for **{price}** "
                "({deal}, {city}).",
        "find_none": "No listings match. Try a higher budget or fewer requirements.",
        "find_deal_below": "{pct}% below market",
        "find_deal_fair": "at market price",
        "find_suspicious": "{n} more listings were hidden because they are far below market — these are often "
                           "scams or mistakes.",
        "find_tip": "Tip: have a mechanic check the car and verify the documents.",
        "regions": "The **{car}** is cheapest in **{city}**: **{price}** on average ({n} listings).",
        "regions_top": "Most expensive: {city} ({price}), a difference of {diff}.",
        "regions_one": "Only one city has enough listings — **{city}**: **{price}** on average ({n} listings).",
        "regions_none": "There aren't enough {car} listings to compare cities.",
        "regions_cheapest": "Cheapest single listing: {price} ({city}).",
        "regions_note": "Only cities with at least {min} listings were compared.",
        "regions_years": "Prices depend a lot on year and condition — add a year for a fairer comparison.",
        "and": "and",
    },
}

CITY_PREFIX = {"uz": "{city}da ", "ru": "В городе {city} ", "en": "In {city}, "}


def money(value) -> str:
    return f"{round(float(value)):,} $".replace(",", " ")


DERIVED: list[str] = []


def som(value_usd: float, language: str = "uz", derived: list | None = None) -> str:
    try:
        rate = fetch_cbu_rate("USD")["uzs_per_unit"]
    except Exception:
        return "—"
    text = f"≈ {value_usd * rate / 1_000_000:,.0f} {SOM_UNIT[language]}".replace(",", " ")
    if derived is not None:
        derived.append(text)
    return text


CYR_TO_LAT = dict(zip("абвгдеёжзийклмнопрстуфхцчшщъыьэюяўқғҳ",
                      ["a", "b", "v", "g", "d", "e", "yo", "j", "z", "i", "y", "k", "l", "m", "n", "o", "p", "r", "s",
                       "t", "u", "f", "x", "ts", "ch", "sh", "sh", "", "i", "", "e", "yu", "ya", "o'", "q", "g'", "h"]))


def transliterate(text: str) -> str:
    return "".join(CYR_TO_LAT.get(ch, ch) if ch.islower() else CYR_TO_LAT.get(ch.lower(), ch).capitalize()
                   for ch in text)


def capitalize(text: str) -> str:
    return " ".join(w[:1].upper() + w[1:] for w in text.split())


def city_name(city: str, language: str) -> str:
    aliases = CITY_ALIASES.get(city.lower(), [])
    if language == "uz" and aliases:
        return capitalize(aliases[0])
    if language == "en" and len(aliases) > 1:
        return capitalize(aliases[1])
    if language in ("uz", "en"):
        return capitalize(transliterate(city))
    return capitalize(city)


def car_name(request, language: str, data: dict | None = None) -> str:
    make = (data or {}).get("make") or request.make or ""
    model = (data or {}).get("model") or request.model or ""
    parts = []
    if request.year_from:
        parts.append(str(request.year_from) if request.year_from == request.year_to
                     else f"{request.year_from}–{request.year_to}")
    parts.append(f"{make} {model}".strip())
    if request.transmission:
        parts.append(f"({TRANSMISSION[language][request.transmission]})")
    return " ".join(parts)


def join_items(items: list[str], language: str) -> str:
    if len(items) <= 1:
        return "".join(items)
    return f"{', '.join(items[:-1])} {T[language]['and']} {items[-1]}"


def price_summary(request, data: dict, language: str, derived: list | None = None) -> str:
    t = T[language]
    car = car_name(request, language, data)
    if not data or not data.get("n"):
        return t["price_none"].format(car=car)
    city = data.get("city") or request.city
    where = CITY_PREFIX[language].format(city=city_name(city, language)) if city else ""
    text = t["price"].format(where=where, car=car, median=money(data["median"]),
                             median_som=som(data["median"], language, derived), low=money(data["p25"]),
                             high=money(data["p75"]))
    lines = [text[0].upper() + text[1:]]
    if data.get("note_code") == "widened":
        lines.append(t["widened"].format(years=data.get("years", "").replace("-", "–")))
    elif data.get("warning_code") == "small_sample":
        lines.append(t["small"].format(n=data["n"]))
    lines.append(t["price_tip"])
    return " ".join(lines)


def listings_summary(request, rows: list, language: str) -> str:
    t = T[language]
    where = CITY_PREFIX[language].format(city=city_name(request.city, language)) if request.city else ""
    car = car_name(request, language)
    if not rows:
        return t["listings_none"].format(where=where, car=car)
    cheapest = min(rows, key=lambda r: r.get("price_usd") or 1e12)
    text = t["listings"].format(where=where, car=car, n=len(rows), price=money(cheapest["price_usd"]),
                                year=cheapest.get("year") or "—",
                                city=city_name(cheapest["city"], language) if cheapest.get("city") else "—")
    return f"{text[0].upper()}{text[1:]} {t['listings_tip']}"


def budget_summary(request, rows: list, language: str) -> str:
    t = T[language]
    budget = money(request.budget_usd)
    if not rows:
        return t["budget_none"].format(budget=budget)
    models = join_items([f"{r['make']} {r['model']} (~{money(r['median_usd'])})" for r in rows[:3]], language)
    return f"{t['budget'].format(budget=budget, models=models)} {t['budget_tip']}"


def import_summary(request, data: dict, web: dict | None, language: str, derived: list | None = None) -> str:
    t = T[language]
    if data.get("error") == "missing":
        prefix = t["web_failed"] + " " if web and web.get("error") else ""
        items = [t[f"ask_{name}"] for name in data["missing"]]
        if derived is not None:
            derived.extend(items)
        return prefix + t["ask"].format(items=join_items(items, language))
    if data.get("error"):
        return str(data["error"])
    local = (data.get("local_uzbekistan") or {}).get("median")
    if local and data.get("verdict"):
        text = t["import"].format(verdict=data["verdict"], total=money(data["total_usd"]),
                                  total_som=som(data["total_usd"], language, derived), local=money(local))
    else:
        text = t["import_no_local"].format(total=money(data["total_usd"]), total_som=som(data["total_usd"], language, derived))
    parts = [text]
    if web and web.get("url"):
        site = web["url"].split("/")[2] if "//" in web["url"] else web["url"]
        parts.append(t["web_price"].format(site=site, url=web["url"]))
    parts.append(t["import_note"])
    return " ".join(parts)


def finder_summary(request, data: dict, language: str) -> str:
    t = T[language]
    cars = data.get("cars") or []
    if not cars:
        return t["find_none"]
    best = cars[0]
    pct = best["below_market_pct"]
    deal = t["find_deal_below"].format(pct=pct) if pct >= 5 else t["find_deal_fair"]
    city = city_name(best["city"], language) if best.get("city") else "—"
    parts = [t["find"].format(total=data.get("total_matches", len(cars)), car=f"{best['make']} {best['model']}",
                              year=best["year"], price=money(best["price_usd"]), deal=deal, city=city)]
    if data.get("suspicious_hidden"):
        parts.append(t["find_suspicious"].format(n=data["suspicious_hidden"]))
    parts.append(t["find_tip"])
    return " ".join(parts)


def regions_summary(request, data: dict, language: str, derived: list | None = None) -> str:
    t = T[language]
    car = " ".join(x for x in (data.get("make"), data.get("model")) if x) or car_name(request, language)
    regions = data.get("regions") or []
    if not regions:
        return t["regions_none"].format(car=car)
    low = regions[0]
    if len(regions) == 1:
        parts = [t["regions_one"].format(city=city_name(low["city"], language), price=money(low["median"]), n=low["n"])]
    else:
        high = regions[-1]
        diff = money(high["median"] - low["median"])
        if derived is not None:
            derived.append(diff)
        parts = [t["regions"].format(car=car, city=city_name(low["city"], language), price=money(low["median"]),
                                     n=low["n"]),
                 t["regions_top"].format(city=city_name(high["city"], language), price=money(high["median"]),
                                         diff=diff)]
    if cheap := data.get("cheapest_listing"):
        parts.append(t["regions_cheapest"].format(price=money(cheap["price"]), city=city_name(cheap["city"], language)))
    parts.append(t["regions_note"].format(min=data.get("min_listings", 3)))
    if not data.get("years"):
        parts.append(t["regions_years"])
    return " ".join(parts)


def summarize(request, results: dict, language: str, derived: list | None = None) -> str | None:
    if request.intent == "regions" and isinstance(results.get("regions"), dict):
        return regions_summary(request, results["regions"], language, derived)
    if request.intent == "find" and "finder" in results:
        return finder_summary(request, results["finder"], language)
    if request.intent == "price" and "market" in results:
        return price_summary(request, results["market"], language, derived)
    if request.intent == "listings" and isinstance(results.get("listings"), list):
        return listings_summary(request, results["listings"], language)
    if request.intent == "budget" and isinstance(results.get("budget"), list):
        return budget_summary(request, results["budget"], language)
    if request.intent == "import" and "compare" in results:
        return import_summary(request, results["compare"], results.get("web"), language, derived)
    return None
