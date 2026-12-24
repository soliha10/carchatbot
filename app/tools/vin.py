import re

import httpx
from langchain_core.tools import tool

from app.cache import ttl_cache

VPIC_URL = "https://vpic.nhtsa.dot.gov/api/vehicles/DecodeVinValues/{vin}?format=json"
VIN_RE = re.compile(r"\b[A-HJ-NPR-Z0-9]{17}\b")
COUNTRY_CODES = {
    "SOUTH KOREA": "KR", "KOREA (SOUTH)": "KR", "CHINA": "CN", "JAPAN": "JP", "GERMANY": "DE",
    "UNITED STATES (USA)": "US", "UNITED STATES": "US", "MEXICO": "MX", "CANADA": "CA",
    "UNITED ARAB EMIRATES": "AE", "UZBEKISTAN": "UZ",
}


def find_vin(text: str) -> str | None:
    m = VIN_RE.search(text.upper())
    return m.group(0) if m else None


def fuel_code(primary: str, electrification: str) -> str | None:
    p, e = (primary or "").lower(), (electrification or "").lower()
    if "bev" in e or p == "electric":
        return "ev"
    if "hev" in e or "hybrid" in e:
        return "hybrid"
    if "diesel" in p:
        return "diesel"
    if "gasoline" in p or "petrol" in p:
        return "petrol"
    return None


def to_number(value: str) -> float | None:
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


@ttl_cache(seconds=86400)
def decode(vin: str) -> dict:
    r = httpx.get(VPIC_URL.format(vin=vin), timeout=20)
    r.raise_for_status()
    d = r.json()["Results"][0]
    cc = to_number(d.get("DisplacementCC"))
    country = (d.get("PlantCountry") or "").upper()
    result = {
        "vin": vin,
        "make": (d.get("Make") or "").title() or None,
        "model": d.get("Model") or None,
        "year": int(d["ModelYear"]) if (d.get("ModelYear") or "").isdigit() else None,
        "trim": d.get("Trim") or None,
        "engine_cc": round(cc) if cc else None,
        "fuel": fuel_code(d.get("FuelTypePrimary"), d.get("ElectrificationLevel")),
        "body": d.get("BodyClass") or None,
        "transmission": d.get("TransmissionStyle") or None,
        "plant_country": COUNTRY_CODES.get(country, country or None),
        "source": "https://vpic.nhtsa.dot.gov",
    }
    code = str(d.get("ErrorCode") or "0")
    if code != "0":
        result["warning"] = d.get("ErrorText")
    return result


@tool(description=(
    "VIN (17 belgi) bo'yicha mashina ma'lumoti: marka, model, yil, dvigatel hajmi (sm3), yoqilg'i, "
    "kuzov, zavod davlati. Manba: AQSh NHTSA vPIC (bepul). Asosan AQSh, Koreya, Yaponiya, Yevropa "
    "mashinalari uchun ishlaydi. Natijani landed_cost yoki market_stats ga berish mumkin."
))
def decode_vin(vin: str) -> dict:
    vin = vin.strip().upper()
    if not VIN_RE.fullmatch(vin):
        return {"error": "VIN 17 belgidan iborat bo'lishi kerak (I, O, Q harflarisiz)."}
    try:
        result = decode(vin)
    except httpx.HTTPError:
        return {"error": "NHTSA vPIC xizmatiga ulanib bo'lmadi."}
    if not result["make"]:
        return {"error": "Bu VIN bo'yicha ma'lumot topilmadi.", "vin": vin}
    return result
