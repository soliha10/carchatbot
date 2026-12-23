import argparse
import json
import re
import time

import httpx
from selectolax.lexbor import LexborHTMLParser

from ingest.common import (USER_AGENT, clean_title, get_with_retry, norm_fuel, norm_transmission,
                           to_int, write_csv)

BASE = "https://avtoelon.uz"
LIST_URL = BASE + "/avto/"
DELAY_SEC = 5.0          

ITEM_JSON_RE = re.compile(r"listing\.items\.push\((\{.*?\})\);")
YEAR_RE = re.compile(r"(\d{4})\s*г\.")
ENGINE_RE = re.compile(r"(\d+(?:\.\d+)?)\s*л\b")
MILEAGE_RE = re.compile(r"(\d[\d\s]*)\s*км")
BODY_TYPES = {"седан", "кроссовер", "хэтчбек", "универсал", "минивэн", "пикап", "купе",
              "внедорожник", "кабриолет", "лифтбек", "микроавтобус", "фургон", "микровэн"}
FUEL_WORDS = ("бензин", "дизел", "газ", "гибрид", "электр")


def parse_specs(desc: str) -> dict:
    """Karta matnining strukturali boshini (birinchi ~8 ta vergul bilan ajratilgan qism) tahlil qiladi.
    Erkin tavsif matniga tegilmaydi, chunki unda "газ" kabi so'zlar boshqa ma'noda uchraydi."""
    head = desc.split(" — ")[0]
    tokens = [t.strip() for t in head.split(",")][:8]
    specs = {"year": None, "engine_cc": None, "mileage_km": None,
             "fuel": None, "body_type": None, "transmission": None}
    for t in tokens:
        low = t.lower()
        if specs["year"] is None and (m := YEAR_RE.search(t)):
            specs["year"] = int(m.group(1))
        elif specs["engine_cc"] is None and (m := ENGINE_RE.fullmatch(t)):
            specs["engine_cc"] = round(float(m.group(1)) * 1000)
        elif specs["mileage_km"] is None and (m := MILEAGE_RE.fullmatch(t)):
            specs["mileage_km"] = to_int(m.group(1))
        elif specs["fuel"] is None and any(w in low for w in FUEL_WORDS):
            specs["fuel"] = norm_fuel(t)
        elif specs["body_type"] is None and low in BODY_TYPES:
            specs["body_type"] = t
        elif specs["transmission"] is None and low.startswith("кпп"):
            specs["transmission"] = norm_transmission(t)
    return specs


def parse_page(html: str) -> list[dict]:
    meta = {}
    for m in ITEM_JSON_RE.finditer(html):
        d = json.loads(m.group(1))
        meta[d["url"].rstrip("/").rsplit("/", 1)[-1]] = d

    rows = []
    for card in LexborHTMLParser(html).css("div.a-elem[data-id]"):
        ad_id = card.attributes["data-id"]
        info = meta.get(ad_id)
        if not info or not info.get("unitPrice"):
            continue                                   # narxsiz yoki JSON'siz karta

        def text(sel):
            node = card.css_first(sel)
            return node.text(strip=True, separator=" ") if node else ""

        desc = text("div.desc").replace("\xa0", " ")
        desc = desc.replace("Официальный дилер", "").strip()
        specs = parse_specs(desc)
        attrs = info.get("attributes") or {}
        rows.append({
            "source": "avtoelon_uz",
            "external_id": ad_id,
            "url": f"{BASE}/a/show/{ad_id}",
            "title": clean_title(f"{attrs.get('brand', '')} {attrs.get('model', '')}"),
            "model_raw": attrs.get("model"),
            **specs,
            "price": info["unitPrice"],                 # sayt narxni y.e. (USD) da beradi
            "currency": "USD",
            "city": text("a.a-info-text__region") or None,
            "posted_at": info.get("lastUpdate"),
        })
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pages", type=int, default=50, help="nechta sahifa (1 sahifa ≈ 20 e'lon, ~5 daqiqa)")
    args = ap.parse_args()

    rows, seen = [], set()
    with httpx.Client(headers={"User-Agent": USER_AGENT}, timeout=20, follow_redirects=True) as client:
        for page in range(1, args.pages + 1):
            r = get_with_retry(client, LIST_URL, params={"page": page})
            if r is None:
                print(f"  ! sahifa {page} olinmadi — to'xtatildi, yig'ilganlari saqlanadi")
                break
            new = [x for x in parse_page(r.text) if x["external_id"] not in seen]
            if not new:
                print(f"  sahifa {page}: yangi e'lon yo'q — tugadi")
                break
            seen.update(x["external_id"] for x in new)
            rows += new
            if page % 10 == 0:
                print(f"  sahifa {page}: jami {len(rows)}")
            time.sleep(DELAY_SEC)

    path = write_csv("avtoelon_uz", rows)
    print(f"Tayyor: {len(rows)} ta e'lon → {path}")


if __name__ == "__main__":
    main()
