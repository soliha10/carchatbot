from app.agent.price_extract import extract_price

RATES = {"USD": 1.0, "KRW": 1 / 1350, "CNY": 1 / 7.2, "AED": 1 / 3.67, "EUR": 1.08}


def to_usd(value, currency):
    return value * RATES[currency], "today"


def test_korean_man_won():
    results = [{"title": "2021 Kia K5 2.0 중고", "snippet": "판매가 2,150만원 무사고", "url": "https://encar.com/a"},
               {"title": "Kia K5 2021", "snippet": "가격 2,300만원", "url": "https://encar.com/b"}]
    found = extract_price(results, "K5", "KR", to_usd)
    assert found["currency"] == "KRW" and found["price"] in (21_500_000, 23_000_000) and found["sources"] == 2


def test_chinese_wan_yuan_and_aed():
    cn = [{"title": "BYD Song Plus 2023", "snippet": "售价 15.8万元", "url": "https://dongchedi.com/x"}]
    assert extract_price(cn, "Song Plus", "CN", to_usd)["price"] == 158_000
    ae = [{"title": "Toyota Camry 2022 for sale", "snippet": "AED 89,500 low mileage", "url": "https://dubizzle.com/y"}]
    assert extract_price(ae, "Camry", "AE", to_usd) == {"price": 89500, "currency": "AED",
                                                         "url": "https://dubizzle.com/y", "sources": 1}


def test_ignores_other_models_and_implausible_numbers():
    results = [{"title": "Hyundai Sonata", "snippet": "$18,000", "url": "u1"},
               {"title": "Kia K5 parts", "snippet": "$45 filter", "url": "u2"}]
    assert extract_price(results, "K5", "KR", to_usd) is None
