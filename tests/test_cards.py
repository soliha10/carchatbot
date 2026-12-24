import json

from app.agent.cards import num, render_card
from app.agent.rewriter import apply_followup, parse_request

STATS = {"n": 34, "p25": 7525, "median": 8246, "p75": 8600, "min": 6100, "max": 13000, "make": "Chevrolet",
         "model": "Gentra", "sources": ["olx_uz"], "data_date": "2026-12-23", "years": "2019-2019"}
IMPORT = {"breakdown": [{"item": "car_price", "usd": 25000, "uzs": 301622000}], "total_usd": 47845,
          "total_uzs": 577242000, "cheaper": "local", "verdict": "O'zbekistonda sotib olish arzonroq.",
          "rules_source": {"url": "https://hbr.uz/x", "effective_from": "2026-09-01"},
          "local_uzbekistan": {"median": 23150, "n": 6, "years": "2023-2023"}, "local_median_uzs": 279302000}


def test_number_format():
    assert num(1234567.4) == "1 234 567"
    assert num(None) == "—"


def test_market_card_languages():
    uz = render_card("market_stats", json.dumps(STATS), "uz")
    ru = render_card("market_stats", json.dumps(STATS), "ru")
    assert "8 246 $" in uz and "O'rtacha narx" in uz and "OLX.uz" in uz
    assert "Средняя цена" in ru


def test_import_card_has_verdict_and_total():
    card = render_card("landed_cost", json.dumps(IMPORT), "uz")
    assert "47 845 $" in card and "577 242 000 so'm" in card and "arzonroq" in card and "hbr.uz" in card


def test_errors_and_unknown_tools_render_nothing():
    assert render_card("landed_cost", json.dumps({"error": "x"}), "uz") is None
    assert render_card("web_search", "[]", "uz") is None
    assert render_card("market_stats", "not json", "uz") is None


def test_followup_keeps_car():
    first = parse_request("2019 Cobalt avtomat qancha turadi?")
    second = apply_followup(parse_request("2021 yilgisi-chi?"), first, "2021 yilgisi-chi?")
    assert (second.model, second.year_from, second.intent, second.followup) == ("Cobalt", 2021, "price", True)
    budget = apply_followup(parse_request("10 000$ gacha nima olsam bo'ladi?"), first, "x")
    assert budget.model is None and budget.intent == "budget"


def test_notes_are_localized():
    stats = {**STATS, "n": 3, "note": "x", "note_code": "widened", "warning": "y", "warning_code": "small_sample"}
    ru = render_card("market_stats", json.dumps(stats), "ru")
    assert "расширен" in ru and "Объявлений мало (3)" in ru


def test_image_card_has_credit_and_label():
    from app.agent.cards import image_card
    card = image_card({"title": "Kia K5", "url": "https://upload.wikimedia.org/k5.jpg",
                       "page": "https://commons.wikimedia.org/wiki/File:K5.jpg", "license": "CC BY-SA 4.0",
                       "author": "Jane Doe"}, "uz")
    assert card.startswith("![Kia K5](https://upload.wikimedia.org/k5.jpg)")
    assert "Namuna rasm" in card and "CC BY-SA 4.0" in card and "Jane Doe" in card and "Wikimedia Commons" in card


def test_blocked_models_have_no_image():
    from app.tools.images import car_image
    assert car_image("Chevrolet", "Cobalt") is None
    assert car_image("Chevrolet", "Tracker") is None
    assert car_image("Kia", "K5")["title"] == "Kia K5"
