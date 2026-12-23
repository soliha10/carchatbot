# CarBot

O'zbekiston avtomobil bozori bo'yicha AI agent. Lokal e'lonlarni (OLX.uz, Avtoelon.uz) global bozor bilan solishtiradi, internetdan qidiradi. Faqat open-source va bepul vositalar: Ollama (Qwen3), PostgreSQL + pgvector, SearXNG, LangChain.

## Talablar

- Docker Desktop
- [uv](https://docs.astral.sh/uv/)
- [Ollama](https://ollama.com)
- 8 GB+ RAM

## Ishga tushirish

Barcha buyruqlar loyiha papkasida, ketma-ket ishga tushiriladi.

1. Repozitoriyni yuklab olish:

```bash
git clone <repo-url> carchatbot
cd carchatbot
```

2. Sozlamalar faylini yaratish:

```bash
cp .env.example .env
```

3. Postgres va SearXNG'ni ishga tushirish:

```bash
docker compose up -d --wait
```

4. Python kutubxonalarini o'rnatish:

```bash
uv sync
```

5. LLM modelini yuklab olish:

```bash
ollama pull qwen3:4b
```

6. Seed ma'lumotlarni bazaga yuklash (manbalar, modellar, valyuta kursi, ~4 000 e'lon):

```bash
uv run python -m ingest.load_seed
```

7. Testlar:

```bash
uv run pytest -q
```

8. LLM ishlayotganini tekshirish:

```bash
uv run python -m app.llm
```

3–6-qadamlarni qisqacha `make up` va `make setup` bilan ham bajarish mumkin.

## Ma'lumotlarni yangilash (ixtiyoriy)

Repozitoriyda tayyor seed CSV fayllar bor, scraping shart emas. Yangi e'lonlar kerak bo'lsa:

```bash
uv run python -m ingest.scrape_olx --target 3000
uv run python -m ingest.scrape_avtoelon --pages 50
uv run python -m ingest.load_seed
```

Avtoelon scraper sekin ishlaydi (sahifalar orasida 5 soniya pauza), aks holda sayt IP'ni vaqtincha bloklaydi.

## Make buyruqlari

| Buyruq | Vazifasi |
|---|---|
| `make up` | Docker servislarini ishga tushiradi |
| `make setup` | Kutubxonalar, LLM modeli va seed ma'lumotlar |
| `make scrape` | OLX va Avtoelon'dan yangi e'lonlar yig'adi |
| `make test` | Testlar |
| `make reset` | Bazani o'chirib, qaytadan yaratadi |

## Muammolar

| Xato | Yechim |
|---|---|
| `role "car" does not exist` | Bazaga ulanish manzilida 5433-port ko'rsatilganini tekshiring (`.env`). Docker Postgres 5433-portda ishlaydi |
| `container ... postgres-1 exited` | `docker compose logs postgres`, `db/init.sql` ni tuzatib, `make reset` |
| `ModuleNotFoundError: app` | Buyruqni loyiha papkasidan `python -m ...` ko'rinishida ishga tushiring |
| SearXNG 403 | `searxng/settings.yml` da `formats` ichida `json` borligini tekshiring |

## Litsenziyalar

SearXNG — AGPL-3.0 (alohida servis sifatida ishlatiladi), Qwen3 — Apache-2.0, bge-m3 — MIT, PostgreSQL / pgvector — PostgreSQL License.
