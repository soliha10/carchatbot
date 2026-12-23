import argparse
import time 
from collections import Counter
import httpx
from ingest.common import (USER_AGENT, clean_title, get_with_retry, norm_fuel, norm_transmission, to_int, write_csv)
API = "https://www.olx.uz/api/v1/offers/"
CARS_CATEGORY=108
PAGE_SIZE = 50
MAX_OFFSET = 1000
DELAY_SEC = 1.5

def parse_offer(o: dict) -> dict | None:
    params = {p["key"]: p["value"] for p in o.get("params", [])}
    price = params.get("price") or {}
    if not price.get("value"):
        return None
    currency = {"UYE": "USD"}.get(price.get("currency"), price.get("currency"))
    def key(name):
        return (params.get(name) or {}).get("key")
    def label(name):
        return (params.get(name) or {}).get("label")
    return {
                "source": "olx_uz",
        "external_id": str(o["id"]),
        "url": o["url"],
        "title": clean_title(o.get("title")),
        "model_raw": label("model"),
        "year": to_int(key("motor_year")),
        "mileage_km": to_int(key("motor_mileage")),
        "engine_cc": to_int(key("motor_engine_size")),
        "fuel": norm_fuel(label("fuel_type")),
        "transmission": norm_transmission(label("transmission_type")),
        "body_type": label("car_body"),
        "price": price["value"],
        "currency": currency,
        "city": ((o.get("location") or {}).get("city") or {}).get("name"),
        "posted_at": o.get("created_time"),
    }

def crawl_category(client: httpx.Client, category_id: int, limit: int, seen: set,
                   brand_counter: Counter | None = None) -> list[dict]:
    rows = []
    for offset in range(0, MAX_OFFSET, PAGE_SIZE):
        if len(rows) >= limit:
            break
        r = get_with_retry(client, API,
                           params={"offset": offset, "limit": PAGE_SIZE, "category_id": category_id})
        if r is None:
            print(f"  ! category={category_id} offset={offset} olinmadi — keyingisiga o'tildi")
            break
        data = r.json().get("data", [])
        if not data:
            break
        for o in data:
            if brand_counter is not None:
                brand_counter[o["category"]["id"]] += 1
            if str(o["id"]) in seen:
                continue
            row = parse_offer(o)
            if row:
                seen.add(row["external_id"])
                rows.append(row)
        time.sleep(DELAY_SEC)
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--target", type=int, default=3000, help="nechta e'lon yig'ish kerak")
    ap.add_argument("--per-brand", type=int, default=400, help="har bir brenddan maksimum")
    args = ap.parse_args()

    seen: set[str] = set()
    brands: Counter = Counter()
    with httpx.Client(headers={"User-Agent": USER_AGENT}, timeout=20) as client:
        print("1) Umumiy kategoriya...")
        rows = crawl_category(client, CARS_CATEGORY, args.target, seen, brands)
        print(f"   {len(rows)} ta e'lon, {len(brands)} ta brend kategoriyasi topildi")

        for brand_id, _ in brands.most_common():
            if len(rows) >= args.target:
                break
            need = min(args.per_brand, args.target - len(rows))
            new = crawl_category(client, brand_id, need, seen)
            rows += new
            print(f"2) brend kategoriya {brand_id}: +{len(new)} (jami {len(rows)})")

    path = write_csv("olx_uz", rows)
    print(f"Tayyor: {len(rows)} ta e'lon → {path}")


if __name__ == "__main__":
    main()