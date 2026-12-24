import argparse
import csv
import json
import time

import httpx

from app.tools.images import HEADERS, MANIFEST, file_credit, key, matches, page_image, wiki_title
from ingest.common import SEED_DIR

DELAY_SEC = 3.0
RETRY_WAIT = 60


def with_retry(fn, *args):
    for attempt in range(4):
        try:
            return fn(*args)
        except httpx.HTTPStatusError as e:
            if e.response.status_code != 429:
                raise
            wait = RETRY_WAIT * (attempt + 1)
            print(f"  ~ 429, {wait}s kutilmoqda")
            time.sleep(wait)
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true", help="bor yozuvlarni ham qayta yig'ish")
    args = ap.parse_args()

    images = json.loads(MANIFEST.read_text(encoding="utf-8")) if MANIFEST.exists() else {}
    with (SEED_DIR / "car_models.csv").open(encoding="utf-8") as f:
        models = [(r["make"], r["model"]) for r in csv.DictReader(f)]

    with httpx.Client(headers=HEADERS, timeout=15) as client:
        for make, model in models:
            k = key(make, model)
            if k in images and not args.refresh:
                continue
            found = with_retry(page_image, client, wiki_title(make, model))
            time.sleep(DELAY_SEC)
            if not found or not matches(found["title"], model):
                images[k] = None
                print(f"  - {make} {model}: mos rasm yo'q")
                continue
            credit = with_retry(file_credit, client, found["file"]) or {}
            time.sleep(DELAY_SEC)
            images[k] = {**found, **credit, "page": f"https://commons.wikimedia.org/wiki/File:{found['file']}"}
            print(f"  + {make} {model}: {found['title']} ({credit.get('license')})")
            MANIFEST.write_text(json.dumps(images, ensure_ascii=False, indent=1), encoding="utf-8")

    MANIFEST.write_text(json.dumps(images, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"Tayyor: {sum(1 for v in images.values() if v)} ta rasm / {len(images)} model")


if __name__ == "__main__":
    main()
