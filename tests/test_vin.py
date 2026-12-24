from app.agent.cards import histogram, render_card
from app.agent.rewriter import apply_vin, parse_request
from app.tools.vin import decode_vin, find_vin, fuel_code

DECODED = {"vin": "KMHL14JA5MA123456", "make": "Hyundai", "model": "Sonata", "year": 2021, "trim": "SEL",
           "engine_cc": 2500, "fuel": "petrol", "body": "Sedan/Saloon", "transmission": "Automatic",
           "plant_country": "KR", "source": "https://vpic.nhtsa.dot.gov"}


def test_find_vin():
    assert find_vin("VIN: kmhl14ja5ma123456, narxi?") == "KMHL14JA5MA123456"
    assert find_vin("Cobalt 2019 qancha") is None
    assert find_vin("KMHL14JA5MA12345O") is None


def test_invalid_vin_is_rejected_without_network():
    assert "error" in decode_vin.invoke({"vin": "123"})


def test_fuel_mapping():
    assert fuel_code("Electric", "BEV (Battery Electric Vehicle)") == "ev"
    assert fuel_code("Gasoline", "Strong HEV (Hybrid Electric Vehicle)") == "hybrid"
    assert fuel_code("Diesel", "") == "diesel"
    assert fuel_code("Gasoline", "") == "petrol"


def test_vin_enriches_request():
    request = apply_vin(parse_request("KMHL14JA5MA123456 Koreyadan olib kelsam arzonmi?"), DECODED)
    assert (request.model, request.year_from, request.engine_cc, request.intent) == ("Sonata", 2021, 2500, "import")


def test_vin_card_and_histogram():
    import json
    card = render_card("decode_vin", json.dumps(DECODED), "uz")
    assert "Hyundai Sonata SEL" in card and "2 500 sm³" in card
    from app.agent.cards import LABELS
    bars = histogram([{"from_usd": 7000, "to_usd": 8000, "n": 10}, {"from_usd": 8000, "to_usd": 9000, "n": 5}],
                     LABELS["uz"])
    assert bars[4].count("█") == 14 and bars[5].count("█") == 7
