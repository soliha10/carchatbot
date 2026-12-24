import re
from typing import Literal

from pydantic import BaseModel

from app.catalog import find_model
from app.cities import find_city
from app.tools.vin import find_vin

UZ_CYRILLIC_RE = re.compile(r"[ўқғҳ]", re.I)
CYRILLIC_RE = re.compile(r"[а-яё]", re.I)
EN_WORDS_RE = re.compile(
    r"\b(the|what|which|how|is|are|should|price|prices|cost|costs|much|best|cheap\w*|buy|import|for|of"
    r"|from|with|my|i|car|cars|used|recommend|problems?|worth|can|do|does|find|me|an|under|show|need|want"
    r"|looking|please|electric|family|cheap|good|any|get|this|that|there|listings?|around|below|less|than)\b",
    re.I,
)
UZ_WORDS_RE = re.compile(
    r"\b(va|bu|uchun|bilan|narx\w*|yil\w*|qancha|o['ʻ‘’`]rtacha|mashina\w*|e['ʻ‘’`]lon\w*|bo['ʻ‘’`]l\w*"
    r"|kerak|emas|ham|lekin|yoki|agar|sizga|siz|uni|shu|ushbu|asosida|ga|da|dan)\b",
    re.I,
)
UZ_LATIN_HINT_RE = re.compile(r"[og]['ʻ‘’`]|\b\w+(?:chi|mi|ni|ga|da|dan|gacha|lar)\b", re.I)
YEAR_RE = re.compile(r"(?<![\d$])(19[89]\d|20[0-3]\d)(?![\d.,])(?!\s*(?:\$|usd|dollar|долл|so'm|сум|ming|тыс))", re.I)
ENGINE_RE = re.compile(r"(?<![\d.])([0-6][.,]\d)\s*(?:l\b|л\b|litr\w*|литр\w*|turbo|t\b|tsi|tfsi)?", re.I)
ENGINE_CC_RE = re.compile(r"\b(\d{3,4})\s*(?:cc|sm3|sm³|см3|см³|куб)", re.I)
MONEY_RE = re.compile(
    r"\$\s*(\d[\d\s,]*\d|\d)|(\d[\d\s,]*\d|\d)\s*(?:\$|usd\b|dollar\w*|долл\w*|у\.?\s?е\.?)",
    re.I,
)
MONEY_UNIT_RE = re.compile(r"(\d+)\s*(?:ming|k\b|тыс\w*)\s*(?:\$|usd|dollar\w*|долл\w*)", re.I)
BUDGET_WORDS_RE = re.compile(
    r"gacha|до\b|under|up to|budget|byudjet|бюджет|within|tavsiya|посовет|recommend"
    r"|nima ol|qanday mashina ol|what can i buy|что купить|что взять",
    re.I,
)
REGION_RE = re.compile(
    r"qaysi\s+(viloyat|shahar|hudud|joy|region)|qayer(da|dan|ga)\b|viloyatlar|shaharlar(da|ga|i)?\b"
    r"|в\s+как(ом|ой|их)\s+(город|регион|област)|где\s+(дешевл|выгодн|дешев)|по\s+(городам|регионам|област)"
    r"|which\s+(city|region|province|cities|regions)|where\b.*\b(cheap|buy|best)|by\s+(city|region)", re.I)
LISTING_WORDS_RE = re.compile(
    r"e['ʻ‘’`]?lon|ko['ʻ‘’`]rsat|sotuvdagi|listing|offers?\b|show me|объявлен|покажи|предложени", re.I)
PRICE_WORDS_RE = re.compile(
    r"qancha|narx|turadi|necha pul|pulga|price|cost|worth|сколько|почём|почем|цен[аеуы]|стоит\b|стоимость|нарх",
    re.I,
)
ADVICE_WORDS_RE = re.compile(
    r"yaxshi|kamchilik|afzallik|muammo|tekshir|maslahat|bojxona|elektromobil|gaz ballon|metan|propan"
    r"|bo['ʻ‘’`]ladimi|buzil|ishonchli|qaysi biri|which|reliab|vs\b|надёжн|надежн|или лучше|что лучше"
    r"|problem|check|should|advice|pros|cons|reliab|customs|electric|\bev\b|gas cylinder"
    r"|проблем|недостат|плюс|минус|совет|проверить|стоит ли|таможн|электромобил|газ",
    re.I,
)
TRANSMISSION_RE = {
    "automatic": re.compile(r"avtomat|automatic|\bauto\b|автомат", re.I),
    "manual": re.compile(r"mexanik|mexanika|mehanika|manual|механик|механ", re.I),
}
CURRENCY_WORDS = {
    "USD": r"\$|usd|dollar\w*|долл\w*|у\.?\s?е\.?",
    "KRW": r"krw|von\w*|won|вон\w*",
    "CNY": r"cny|rmb|yuan\w*|юан\w*",
    "AED": r"aed|dirham\w*|дирхам\w*",
    "EUR": r"eur|euro\w*|evro\w*|евро|€",
    "JPY": r"jpy|yen|иен\w*|йен\w*",
}
MULTIPLIERS = {"mln": 1_000_000, "млн": 1_000_000, "million": 1_000_000, "ming": 1000, "тыс": 1000, "k": 1000}
FOREIGN_PRICE_RE = re.compile(
    r"(?:(\$)\s*(\d[\d\s,.]*\d|\d))|(?:(\d[\d\s,.]*\d|\d)\s*(mln|млн|million|ming|тыс\w*|k\b)?\s*("
    + "|".join(f"(?:{v})" for v in CURRENCY_WORDS.values()) + r"))",
    re.I,
)
FIND_WORDS_RE = re.compile(
    r"topib ber|topib bering|topgin|qidir|izla|qidiryapman|kerak\b|find\b|search|looking for|recommend.*car"
    r"|подбери|подобрать|найди|ищу|нужн[аоы]|посоветуй.*машин",
    re.I,
)
BODY_RE = {
    "sedan": re.compile(r"sedan|седан", re.I),
    "suv": re.compile(r"krossover|crossover|кроссовер|vnedorojnik|внедорожник|\bsuv\b|jeep|джип|\bjip\b", re.I),
    "hatchback": re.compile(r"xetchbek|hetchbek|hatchback|хэтчбек|хетчбек", re.I),
    "wagon": re.compile(r"universal|универсал|\bwagon\b|estate", re.I),
    "minivan": re.compile(r"miniven|minivan|минивэн|минивен|oilaviy katta", re.I),
    "pickup": re.compile(r"pikap|pickup|пикап", re.I),
}
YEAR_FROM_RE = re.compile(r"(?:19|20)\d\d\s*-?\s*(?:yil\w*)?dan\b|(?:from|since|after|newer than|с|от)\s+(?:19|20)\d\d"
                          r"|(?:19|20)\d\d\s*(?:г\.?|года)?\s*и\s*новее|(?:19|20)\d\d\s*(?:or|and)\s*newer", re.I)
MILEAGE_RE = re.compile(r"(\d[\d\s]*)\s*(ming|тыс\w*|k)?\s*(?:km|км)\b", re.I)
FUEL_RE = {
    "ev": re.compile(r"\bev\b|elektromobil|elektr\b|электромоб|электрич|electric|\bbev\b", re.I),
    "hybrid": re.compile(r"gibrid|hybrid|гибрид|phev|dm-?i\b|\bhev\b", re.I),
    "diesel": re.compile(r"dizel|diesel|дизел", re.I),
    "gas": re.compile(r"\bgaz\b|metan|propan|\bгаз\b|метан|пропан", re.I),
}
SHIPPING_RE = re.compile(
    r"(?:yetkaz\w*|dostavka|shipping|delivery|доставк\w*|transport\w*)\D{0,25}?(\d[\d\s,.]*\d|\d)\s*"
    r"(?:\$|usd|dollar\w*|долл\w*)",
    re.I,
)
COUNTRIES = {
    "KR": r"kore|корея|кореи|south korea",
    "CN": r"xitoy|china|chinese|китай|китая",
    "AE": r"dubai|dubay|baa|uae|emirates|дубай|оаэ|эмират",
    "DE": r"germaniya|germany|german|германи",
    "US": r"amerika|usa|america|сша|америк",
    "JP": r"yaponiya|japan|япони",
}


class Request(BaseModel):
    language: Literal["uz", "ru", "en"]
    make: str | None = None
    model: str | None = None
    year_from: int | None = None
    year_to: int | None = None
    from_country: str | None = None
    city: str | None = None
    engine_cc: int | None = None
    budget_usd: int | None = None

    intent: str | None = None
    followup: bool = False
    vin: str | None = None
    fuel: str | None = None
    foreign_price: float | None = None
    foreign_currency: str | None = None
    shipping_usd: float | None = None
    body_type: str | None = None
    max_mileage_km: int | None = None
    transmission: str | None = None

    def suggested_tools(self) -> list[str]:
        return {
            "budget": ["budget_options", "knowledge_search"],
            "import": ["landed_cost (with model)", "web_search if no foreign price was given"],
            "listings": ["search_listings"],
            "price": ["market_stats"],
            "find": ["car_finder"],
            "regions": ["region_prices"],
            "advice": ["knowledge_search"],
        }.get(self.intent or "", [])

    def hint(self) -> str:
        parts = [f"reply language: {LANGUAGE_NAMES[self.language]}"]
        if self.model:
            parts.append(f"car: {self.make} {self.model}")
        if self.year_from:
            parts.append(f"years: {self.year_from}-{self.year_to}")
        if self.city:
            parts.append(f"city: {self.city}")
        if self.from_country:
            parts.append(f"foreign market: {self.from_country}")
        if self.engine_cc:
            parts.append(f"engine_cc: {self.engine_cc}")
        if self.budget_usd:
            parts.append(f"budget: up to {self.budget_usd} USD")
        if self.vin:
            parts.append(f"VIN {self.vin} already decoded (see decode_vin result)")
        if self.followup:
            parts.append("car and years carried over from the previous question")
        if tools := self.suggested_tools():
            parts.append(f"suggested tools: {', '.join(tools)}")
        return "[" + "; ".join(parts) + "]"


LANGUAGE_NAMES = {"uz": "Uzbek (Latin script)", "ru": "Russian", "en": "English"}


def detect_language(text: str, default: Literal["uz", "ru", "en"] = "uz") -> Literal["uz", "ru", "en"]:
    if UZ_CYRILLIC_RE.search(text):
        return "uz"
    if CYRILLIC_RE.search(text):
        return "ru"
    en = len(EN_WORDS_RE.findall(text))
    uz = len(UZ_WORDS_RE.findall(text)) + len(UZ_LATIN_HINT_RE.findall(text))
    if en >= 2 and en > uz:
        return "en"
    if uz:
        return "uz"
    return default


def detect_model(text: str) -> tuple[str, str] | None:
    try:
        return find_model(text)
    except Exception:
        return None


def detect_country(text: str) -> str | None:
    low = text.lower()
    return next((code for code, pattern in COUNTRIES.items() if re.search(pattern, low)), None)


def detect_engine_cc(text: str) -> int | None:
    if m := ENGINE_CC_RE.search(text):
        return int(m.group(1))
    if m := ENGINE_RE.search(text):
        litres = float(m.group(1).replace(",", "."))
        if 0.6 <= litres <= 6.5:
            return round(litres * 1000)
    return None


def currency_of(word: str) -> str | None:
    return next((code for code, rx in CURRENCY_WORDS.items() if re.fullmatch(rx, word, re.I)), None)


def to_amount(raw: str) -> float | None:
    cleaned = raw.strip().replace(" ", "").replace("\u00a0", "")
    if re.fullmatch(r"\d{1,3}([,.]\d{3})+", cleaned):
        cleaned = re.sub(r"[,.]", "", cleaned)
    else:
        cleaned = cleaned.replace(",", ".")
    try:
        return float(cleaned)
    except ValueError:
        return None


def detect_foreign_price(text: str) -> tuple[float, str] | None:
    for m in FOREIGN_PRICE_RE.finditer(text):
        if m.group(1):
            amount, currency = to_amount(m.group(2)), "USD"
        else:
            amount, currency = to_amount(m.group(3)), currency_of(m.group(5).strip())
            mult = next((v for k, v in MULTIPLIERS.items() if m.group(4) and m.group(4).lower().startswith(k)), 1)
            amount = amount * mult if amount else amount
        if amount and currency and amount >= 500:
            return amount, currency
    return None


def detect_budget(text: str) -> int | None:
    if not BUDGET_WORDS_RE.search(text):
        return None
    if m := MONEY_UNIT_RE.search(text):
        return int(m.group(1)) * 1000
    if m := MONEY_RE.search(text):
        value = int(re.sub(r"\D", "", m.group(1) or m.group(2)))
        return value if value >= 500 else None
    return None


def detect_mileage(text: str) -> int | None:
    m = MILEAGE_RE.search(text)
    if not m:
        return None
    value = int(re.sub(r"\D", "", m.group(1)))
    if m.group(2):
        value *= 1000
    return value if 1000 <= value <= 1_000_000 else None


def detect_intent(text: str, has_model: bool, budget: int | None, country: str | None) -> str | None:
    if not has_model and not country:
        has_filters = any(rx.search(text) for rx in BODY_RE.values()) or bool(TRANSMISSION_RE["automatic"].search(text)
                                                                                 or TRANSMISSION_RE["manual"].search(text))
        if FIND_WORDS_RE.search(text) and (budget or has_filters):
            return "find"
        if budget and has_filters:
            return "find"
    if budget and not has_model:
        return "budget"
    if country:
        return "import"
    if has_model and REGION_RE.search(text):
        return "regions"
    if LISTING_WORDS_RE.search(text):
        return "listings"
    if ADVICE_WORDS_RE.search(text) and not (has_model and PRICE_WORDS_RE.search(text)):
        return "advice"
    if has_model:
        return "price"
    return None


def parse_request(text: str, default_language: Literal["uz", "ru", "en"] = "uz") -> Request:
    years = sorted(int(y) for y in YEAR_RE.findall(text))
    budget = detect_budget(text)
    found = detect_model(text)
    country = detect_country(text)
    request = Request(
        language=detect_language(text, default_language),
        make=found[0] if found else None,
        model=found[1] if found else None,
        year_from=years[0] if years else None,
        year_to=years[-1] if years else None,
        from_country=country,
        city=find_city(text),
        engine_cc=detect_engine_cc(text),
        budget_usd=budget,
        intent=detect_intent(text, bool(found), budget, country),
        vin=find_vin(text),
        transmission=next((k for k, rx in TRANSMISSION_RE.items() if rx.search(text)), None),
    )
    request.fuel = next((fuel for fuel, rx in FUEL_RE.items() if rx.search(text)), None)
    request.body_type = next((body for body, rx in BODY_RE.items() if rx.search(text)), None)
    request.max_mileage_km = detect_mileage(text)
    if request.year_from and request.year_from == request.year_to and YEAR_FROM_RE.search(text):
        request.year_to = None
    if request.from_country:
        shipping = SHIPPING_RE.search(text)
        if shipping:
            request.shipping_usd = to_amount(shipping.group(1))
        price_text = text[:shipping.start()] + text[shipping.end():] if shipping else text
        if found_price := detect_foreign_price(price_text):
            request.foreign_price, request.foreign_currency = found_price
    return request


def apply_vin(request: Request, decoded: dict) -> Request:
    if not decoded.get("model"):
        return request
    found = detect_model(f"{decoded.get('make', '')} {decoded['model']}")
    make, model = found if found else (decoded.get("make"), decoded["model"])
    data = request.model_dump()
    data.update(make=make, model=model, engine_cc=request.engine_cc or decoded.get("engine_cc"),
                fuel=decoded.get("fuel"))
    if decoded.get("year") and not request.year_from:
        data.update(year_from=decoded["year"], year_to=decoded["year"])
    if request.intent is None:
        data["intent"] = "price"
    return Request(**data)


FOLLOWUP_RE = re.compile(
    r"-?chi\b|\bshu\b|\buni(ng)?\b|\bbuni\b|\bularni\b|^\s*(a|а|и|and|what about|how about)\b|что насч|а если"
    r"|\bего\b|\bеё\b|\bих\b|\bit\b|\bthem\b|\bthose\b"
    r"|kamchilig|kamchiliklari|afzallig|afzalliklari|muammolari|sarfi\b|rasxodi|ehtiyot qismlari"
    r"|недостатк|минусы|плюсы|расход\b|its\b|problems\b|cons\b|pros\b",
    re.I,
)
WORD_RE = re.compile(r"[^\W\d_]{3,}", re.U)


def is_followup(text: str, intent: str | None) -> bool:
    if FOLLOWUP_RE.search(text):
        return True
    return intent != "advice" and len(WORD_RE.findall(text)) <= 3


def apply_followup(request: Request, previous: Request | None, text: str) -> Request:
    if (previous is not None and previous.intent == "advice" and request.intent is None and not request.model
            and not request.budget_usd and not request.from_country):
        data = request.model_dump()
        data.update(intent="advice", followup=True, make=previous.make, model=previous.model)
        return Request(**data)
    return carry_car(request, previous, text)


def carry_car(request: Request, previous: Request | None, text: str) -> Request:
    if previous is None or request.model or not previous.model or request.budget_usd \
            or not is_followup(text, request.intent):
        return request
    data = request.model_dump()
    data.update(make=previous.make, model=previous.model, followup=True)
    if not request.year_from:
        data.update(year_from=previous.year_from, year_to=previous.year_to)
    if previous.intent == "import" and not request.from_country and request.intent is None:
        data.update(from_country=previous.from_country, engine_cc=request.engine_cc or previous.engine_cc)
    data["intent"] = request.intent if request.intent not in (None, "price") else \
        detect_intent(text, True, None, data["from_country"])
    return Request(**data)
