import httpx
from langchain_core.tools import tool

from app.cache import ttl_cache

CBU_URL = "https://cbu.uz/uz/arkhiv-kursov-valyut/json/{currency}/"


def fetch_cbu_rate(currency: str) -> dict:
    return cbu_rate(currency.upper())


@ttl_cache(seconds=3600)
def cbu_rate(currency: str) -> dict:
    r = httpx.get(CBU_URL.format(currency=currency), timeout=10)
    r.raise_for_status()
    d = r.json()[0]
    return {
        "currency": d["Ccy"],
        "uzs_per_unit": float(d["Rate"]) / float(d["Nominal"]),
        "date": d["Date"],
    }


@tool(description=(
    "O'zbekiston Markaziy bankining rasmiy kursi: 1 birlik valyuta necha so'm. "
    "currency: ISO kod, masalan USD, EUR, KRW, CNY, AED, RUB."
))
def fx_rate(currency: str) -> dict:
    return fetch_cbu_rate(currency)
