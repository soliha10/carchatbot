import json
from datetime import date
from pathlib import Path

import pytest

from app.tools.market import calc_landed_cost, check_price_source

RULE = json.loads(Path("data/seed/import_rules.json").read_text(encoding="utf-8"))[0]["rule"]
TODAY = date(2026, 12, 23)
USD_UZS = 12000.0


def items(result: dict) -> dict:
    return {row["item"]: row["usd"] for row in result["breakdown"]}


def test_new_car_matches_hbr_example():
    r = items(calc_landed_cost(20000, 0, 2026, 1490, "petrol", RULE, USD_UZS, TODAY))
    assert r["customs_duty"] == round(20000 * 0.15 + 1490 * 0.6)
    assert r["vat"] == round((20000 + 3894) * 0.12)
    assert r["utilization_fee"] == round(120 * 440000 / USD_UZS)


def test_used_car_pays_40_percent_and_3_usd_per_cc():
    r = items(calc_landed_cost(10000, 2000, 2018, 1500, "petrol", RULE, USD_UZS, TODAY))
    assert r["customs_duty"] == round(12000 * 0.40 + 1500 * 3.0)
    assert r["utilization_fee"] == round(210 * 440000 / USD_UZS)


def test_mid_age_bracket():
    r = items(calc_landed_cost(15000, 0, 2024, 2000, "petrol", RULE, USD_UZS, TODAY))
    assert r["customs_duty"] == round(15000 * 0.30 + 2000 * 2.5)


def test_ev_has_no_duty_but_pays_vat_and_util_fee():
    r = items(calc_landed_cost(30000, 1500, 2026, 0, "ev", RULE, USD_UZS, TODAY))
    assert r["customs_duty"] == 0
    assert r["vat"] == round(31500 * 0.12)
    assert r["utilization_fee"] == round(120 * 440000 / USD_UZS)
    assert r["registration"] == round(14.0 * 440000 / USD_UZS)


def test_total_is_sum_of_items():
    result = calc_landed_cost(18000, 2000, 2021, 2000, "petrol", RULE, USD_UZS, TODAY)
    assert result["total_usd"] == pytest.approx(sum(items(result).values()), abs=7)
    assert result["total_uzs"] == pytest.approx(result["total_usd"] * USD_UZS, rel=0.001)


def test_very_old_car_is_exempt_from_util_fee():
    r = items(calc_landed_cost(3000, 1000, 1990, 1500, "petrol", RULE, USD_UZS, TODAY))
    assert r["utilization_fee"] == 0


def test_foreign_price_needs_a_source():
    assert check_price_source("user") is None
    assert check_price_source("https://www.encar.com/abc") is None
    assert check_price_source("") is not None
    assert check_price_source("estimate") is not None


def test_verdict_text():
    from app.tools.market import verdict
    assert verdict("local", 24698, "uz") == "O'zbekistonda sotib olish arzonroq: olib kelish 24 698 USD qimmatga tushadi."
    assert verdict("import", 500, "en").startswith("Importing is cheaper")
