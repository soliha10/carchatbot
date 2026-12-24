CITY_ALIASES = {
    "ташкент": ["toshkent", "tashkent", "тошкент"],
    "самарканд": ["samarqand", "samarkand", "самарқанд"],
    "бухара": ["buxoro", "bukhara", "бухоро"],
    "фергана": ["farg'ona", "fargona", "fergana", "фарғона"],
    "наманган": ["namangan"],
    "навои": ["navoiy", "navoi"],
    "джизак": ["jizzax", "jizzakh", "жиззах"],
    "коканд": ["qo'qon", "qoqon", "kokand", "қўқон"],
    "карши": ["qarshi", "karshi", "қарши"],
    "ургенч": ["urganch", "urgench"],
    "андижан": ["andijon", "andijan", "андижон"],
    "чирчик": ["chirchiq", "chirchik"],
    "нукус": ["nukus"],
    "термез": ["termiz", "termez"],
    "гулистан": ["guliston", "gulistan"],
    "алмалык": ["olmaliq", "almalyk"],
    "ангрен": ["angren"],
    "маргилан": ["marg'ilon", "margilon", "margilan"],
    "хива": ["xiva", "khiva"],
}

LOOKUP = {alias: canon for canon, aliases in CITY_ALIASES.items() for alias in [canon, *aliases]}


def normalize_city(city: str | None) -> str | None:
    if not city:
        return None
    key = city.strip().lower().replace("ʻ", "'").replace("‘", "'").replace("’", "'")
    for suffix in ("da", "dan", "shahri", " shahri", " city"):
        if key.endswith(suffix) and key[: -len(suffix)].strip() in LOOKUP:
            key = key[: -len(suffix)].strip()
            break
    return LOOKUP.get(key, key)


def find_city(text: str) -> str | None:
    low = text.lower().replace("ʻ", "'").replace("‘", "'").replace("’", "'")
    for alias in sorted(LOOKUP, key=len, reverse=True):
        if alias in low:
            return LOOKUP[alias]
    return None
