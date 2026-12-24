import pytest

from app.agent import summaries
from app.agent.orchestrator import can_orchestrate, dispatch
from app.agent.rewriter import parse_request


@pytest.fixture(autouse=True)
def fixed_rate(monkeypatch):
    monkeypatch.setattr(summaries, "fetch_cbu_rate", lambda currency: {"uzs_per_unit": 12000.0})


def route(text: str) -> list[str]:
    request = parse_request(text)
    return dispatch({"request": request.model_dump(), "user_text": text, "results": {}})


def test_dispatch_picks_specialist_agents():
    assert route("2019 Cobalt avtomat qancha turadi?") == ["local"]
    assert route("15 000$ gacha oilaviy mashina tavsiya qil") == ["local"]
    assert route("Gaz ballonli mashinada nimani tekshirish kerak?") == ["knowledge"]
    assert route("Koreyadan 2023 Malibu 25 000 dollarga 1.5 turbo olib kelsam arzonmi?") == ["compare"]
    assert route("Koreyada 2021 Kia K5 2.0 qancha turadi, olib kelsa necha pul?") == ["web"]


def test_unclear_questions_go_to_general_agent():
    assert not can_orchestrate(parse_request("Salom, qalaysan?"))
    assert not can_orchestrate(parse_request("Bugatti Chiron narxi qancha?"))


@pytest.mark.parametrize("text, price, currency", [
    ("Koreyadan Malibu 25 000 dollarga olib kelsam", 25000, "USD"),
    ("Koreyada Sonata 21 000 000 vonga topdim", 21_000_000, "KRW"),
    ("Sonata из Кореи за 21 млн вон", 21_000_000, "KRW"),
    ("Xitoydan BYD $22,000 ga olib kelsam", 22000, "USD"),
    ("Dubaydan Camry 90 000 dirham", 90000, "AED"),
])
def test_foreign_price(text, price, currency):
    r = parse_request(text)
    assert (r.foreign_price, r.foreign_currency) == (price, currency)


def test_price_summary_is_plain_language():
    r = parse_request("2019 Cobalt avtomat qancha turadi?")
    data = {"n": 15, "median": 7800, "p25": 7500, "p75": 8474, "make": "Chevrolet", "model": "Cobalt",
            "years": "2018-2020", "note_code": "widened"}
    text = summaries.price_summary(r, data, "uz")
    assert "7 800 $" in text and "94 mln so'm" in text and "2018–2020" in text
    assert "median" not in text.lower() and "p25" not in text


def test_import_summary_asks_for_missing_data():
    r = parse_request("Malibu 2022 import from Korea, how much?")
    text = summaries.import_summary(r, {"error": "missing", "missing": ["price", "engine_cc"]},
                                    {"error": "price_not_found"}, "en")
    assert text.startswith("I couldn't find the price abroad online.")
    assert "price abroad" in text and "engine size" in text


def test_listings_summary_uses_local_city_name():
    r = parse_request("Toshkentda Gentra e'lonlarini ko'rsat")
    rows = [{"price_usd": 6100, "year": 2019, "city": "Ташкент"}]
    assert "Toshkentda" in summaries.listings_summary(r, rows, "uz")
    assert "(2019, Toshkent)" in summaries.listings_summary(r, rows, "uz")


@pytest.mark.parametrize("text, body, transmission, fuel, mileage", [
    ("12 000$ gacha avtomat mashina topib bering", None, "automatic", None, None),
    ("20 000 dollargacha 2018 yildan yangi krossover kerak", "suv", None, None, None),
    ("Toshkentda 8000$ gacha 150 ming km dan kam yurgan sedan qidiryapman", "sedan", None, None, 150000),
    ("Find me an electric car under $30,000", None, None, "ev", None),
])
def test_finder_requests(text, body, transmission, fuel, mileage):
    r = parse_request(text)
    assert r.intent == "find" and (r.body_type, r.transmission, r.fuel, r.max_mileage_km) == (body, transmission,
                                                                                              fuel, mileage)
    assert route(text) == ["finder"]


def test_year_from_is_open_ended():
    r = parse_request("20 000 dollargacha 2018 yildan yangi krossover kerak")
    assert (r.year_from, r.year_to) == (2018, None)


def test_finder_summary_mentions_hidden_suspicious_offers():
    r = parse_request("12 000$ gacha avtomat mashina topib bering")
    data = {"cars": [{"make": "BYD", "model": "Seagull", "year": 2024, "price_usd": 10500, "below_market_pct": 29,
                      "city": "Ташкент"}], "total_matches": 466, "suspicious_hidden": 1}
    text = summaries.finder_summary(r, data, "uz")
    assert "466 ta e'lon" in text and "29% arzon" in text and "Toshkent" in text and "1 ta e'lon" in text


@pytest.mark.parametrize("text", ["menga hozirgi cobalt narxalarining eng arzoni qaysi viloyatda ekanini topib ber",
                                  "В каком городе дешевле всего Gentra?", "Where is the cheapest Malibu?"])
def test_region_requests(text):
    r = parse_request(text)
    assert r.intent == "regions" and r.model and r.city is None


def test_regions_summary_names_cheapest_city():
    r = parse_request("Cobalt qaysi viloyatda arzon?")
    data = {"make": "Chevrolet", "model": "Cobalt", "min_listings": 3,
            "regions": [{"city": "Фергана", "n": 3, "median": 6200, "min": 6100},
                        {"city": "Ташкент", "n": 121, "median": 9700, "min": 5400}],
            "cheapest_listing": {"city": "Андижан", "price": 4700}}
    text = summaries.regions_summary(r, data, "uz")
    assert "**Farg'ona**" in text and "6 200 $" in text and "3 500 $" in text and "Andijon" in text
    assert "yilni ham" in text


@pytest.mark.parametrize("language, expected", [("uz", "Toshkentda Chevrolet Cobalt"), ("ru", "В городе Ташкент"),
                                                ("en", "In Tashkent, a Chevrolet Cobalt")])
def test_price_summary_names_the_city(language, expected, monkeypatch):
    monkeypatch.setattr(summaries, "som", lambda *a, **k: "≈ 117 mln")
    r = parse_request("Toshkentda Cobalt narxi qancha?")
    data = {"n": 121, "make": "Chevrolet", "model": "Cobalt", "median": 9700, "p25": 8900, "p75": 10775,
            "city": "ташкент"}
    assert summaries.price_summary(r, data, language).startswith(expected)
