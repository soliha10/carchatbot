import pytest

from app.agent.rewriter import detect_country, detect_language, parse_request
from app.cities import find_city, normalize_city


@pytest.mark.parametrize("text, lang", [
    ("2018 Gentra avtomat qancha turadi?", "uz"),
    ("Malibu olib kelsam arzonmi?", "uz"),
    ("Кобальт 2022 нархи қанча?", "uz"),
    ("Сколько стоит Кобальт 2020?", "ru"),
    ("What are common problems of Chevrolet Cobalt?", "en"),
])
def test_language(text, lang):
    assert detect_language(text) == lang


@pytest.mark.parametrize("text, years", [
    ("Gentra 2019-2021", (2019, 2021)),
    ("2018 yilgi Cobalt 9000 dollarga", (2018, 2018)),
    ("2000$ gacha mashina", (None, None)),
    ("Malibu 2", (None, None)),
])
def test_years(text, years):
    r = parse_request(text)
    assert (r.year_from, r.year_to) == years


def test_country_and_city():
    assert detect_country("Koreyadan olib kelsam") == "KR"
    assert detect_country("растаможка из Китая") == "CN"
    assert detect_country("Toshkentda qancha") is None
    assert find_city("Toshkentda 2020 Cobalt") == "ташкент"
    assert normalize_city("Samarqandda") == "самарканд"
    assert normalize_city("Ташкент") == "ташкент"


@pytest.mark.parametrize("text, cc", [
    ("Sonata 2.0 olib kelsam", 2000),
    ("Malibu 1.5 turbo 2023", 1500),
    ("Nexia 3 1.5L", 1500),
    ("двигатель 1598 см3", 1598),
    ("Malibu 2 qancha", None),
])
def test_engine(text, cc):
    assert parse_request(text).engine_cc == cc


@pytest.mark.parametrize("text, budget", [
    ("15 000$ gacha oilaviy mashina tavsiya qil", 15000),
    ("Бюджет до 10 тыс долларов", 10000),
    ("$12,000 budget sedan", 12000),
    ("Cobalt 2021 9000$ ga oldim", None),
])
def test_budget(text, budget):
    assert parse_request(text).budget_usd == budget


@pytest.mark.parametrize("text, intent", [
    ("Lacetti 2015 necha pul?", "price"),
    ("Матиз 2012 сколько примерно?", "price"),
    ("Gentra 2019", "price"),
    ("Nexia 2 sotuvdagilari bormi Samarqandda?", "listings"),
    ("Damas olsam bo'ladimi, buzilmaydimi?", "advice"),
    ("Is the Tracker reliable?", "advice"),
    ("Xitoydan BYD Han olib kelish qanchaga tushadi?", "import"),
    ("10 ming dollarga nima olsam bo'ladi?", "budget"),
])
def test_intent_routing(text, intent):
    assert parse_request(text).intent == intent


def test_transmission():
    assert parse_request("Gentra 2019 avtomat").transmission == "automatic"
    assert parse_request("Spark mexanika qancha").transmission == "manual"
    assert parse_request("Cobalt 2020").transmission is None
