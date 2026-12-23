import httpx
from langchain_core.tools import tool

CBU_URL = "https://cbu.uz/uz/arkhiv-kursov-valyut/json/{currency}/"


def fetch_cbu_rate(currency: str) -> dict:
    """CBU.uz dan rasmiy kurs: 1 birlik valyuta necha so'm."""
    r = httpx.get(CBU_URL.format(currency=currency.upper()), timeout=10)
    r.raise_for_status()
    d = r.json()[0]
    return {
        "currency": d["Ccy"],
        "uzs_per_unit": float(d["Rate"]) / float(d["Nominal"]),
        "date": d["Date"],
    }


@tool
def fx_rate(currency: str) -> dict:
    """O'zbekiston Markaziy bankining rasmiy kursi: 1 birlik valyuta necha so'm.
    currency: ISO kod, masalan USD, EUR, KRW, CNY, AED, RUB."""
    return fetch_cbu_rate(currency)