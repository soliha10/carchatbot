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
