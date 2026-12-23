from ingest.scrape_avtoelon import parse_specs


def test_full_specs():
    s = parse_specs("2015 г., 1.5 л, Бензин, 565 000 км, Седан, КПП Механика, Противотуманки")
    assert s == {"year": 2015, "engine_cc": 1500, "mileage_km": 565000, "fuel": "petrol",
                 "body_type": "Седан", "transmission": "manual"}


def test_free_text_is_ignored():
    # "газ" tavsifda uchraydi, lekin yoqilg'i "Бензин"
    s = parse_specs("2020 г., Бензин, Кроссовер — газ балон йўқ, КПП Механика")
    assert s["fuel"] == "petrol"
    assert s["transmission"] is None


def test_ev_and_automatic():
    s = parse_specs("2026 г., Электричество, Кроссовер, КПП Автомат, To'lov shakli")
    assert (s["fuel"], s["transmission"]) == ("ev", "automatic")