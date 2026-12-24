# CarBot

O'zbekiston avtomobil bozori bo'yicha AI agent:

- lokal narxlar statistikasi va e'lonlar (OLX.uz, Avtoelon.uz, ~4 000 e'lon);
- xorijdan olib kelishning to'liq narxi (boj, QQS, utilizatsiya yig'imi, yetkazish, ro'yxatga olish) va lokal bozor bilan solishtirish;
- byudjet bo'yicha tavsiya, modellar haqida bilimlar bazasi (RAG), internetdan qidiruv;
- 3 tilli oddiy interfeys (o'zbek, rus, ingliz): tez tugmalar, misollar, mobil ekranga moslashgan;
- VIN bo'yicha mashina ma'lumoti (NHTSA vPIC), narx taqsimoti grafigi, suhbat xotirasi ("2021 yilgisi-chi?").

Faqat open-source va bepul vositalar: Ollama (Qwen3 4B Instruct, bge-m3), PostgreSQL + pgvector, SearXNG, LangChain/LangGraph, Gradio.

![CarBot UI](docs/screenshot.png)

## Talablar

- Docker Desktop
- [uv](https://docs.astral.sh/uv/)
- [Ollama](https://ollama.com)
- 8 GB+ RAM, ~10 GB bo'sh disk (modellar va Docker obrazlari uchun)

## Ishga tushirish

Barcha buyruqlar loyiha papkasida, ketma-ket ishga tushiriladi.

1. Repozitoriyni yuklab olish:

```bash
git clone https://github.com/soliha10/carchatbot.git
cd carchatbot
```

2. Sozlamalar faylini yaratish:

```bash
cp .env.example .env
```

Ixtiyoriy: `.env` dagi `SEARXNG_SECRET` va `SESSION_SECRET` ga tasodifiy qiymat yozing (`openssl rand -hex 32`). `SESSION_SECRET` brauzerda saqlanadigan suhbat ID'sini himoyalaydi.

3. Postgres va SearXNG'ni ishga tushirish:

```bash
docker compose up -d --wait
```

4. Python kutubxonalarini o'rnatish:

```bash
uv sync
```

5. LLM va embedding modellarini yuklab olish:

```bash
ollama pull gemma4:e2b-it-qat
ollama pull bge-m3
```

6. Seed ma'lumotlarni bazaga yuklash (manbalar, modellar, valyuta kursi, bojxona qoidalari, e'lonlar):

```bash
uv run python -m ingest.load_seed
```

7. Bilimlar bazasini embedding qilish:

```bash
uv run python -m ingest.embed_docs
```

8. Testlar:

```bash
uv run pytest -q
```

9. Chat UI:

```bash
uv run python -m app.web
```

Brauzerda: http://127.0.0.1:7860

Terminalda savol berish:

```bash
uv run python -m app.agent.agent "2018-2020 Gentra avtomat o'rtacha qancha turadi?"
```

Toza clone'da 1–8-qadamlar modellarni yuklab olishdan tashqari ~1 daqiqa oladi; modellar ~3.7 GB.

3–7-qadamlarni qisqacha `make up` va `make setup`, UI'ni `make run` bilan ishga tushirish mumkin.

## Savollar namunasi

- 2018–2020 Chevrolet Gentra avtomat o'rtacha qancha turadi?
- Koreyadan 2023 yilgi Malibu 25 000 dollarga olib kelsam, 1.5 turbo, shu yerdan olgandan arzonroqmi?
- Сколько стоит Кобальт 2021 в Самарканде?
- 15 000$ gacha oilaviy mashina tavsiya qil
- What should I check before buying a used car with a gas cylinder?
- Decode VIN KMHL14JA5MA123456 and tell me what car it is

## Qanday ishlaydi: multi-agent arxitektura

Har bir ishni alohida agent bajaradi. Orkestrator (LangGraph) savolga qarab kerakli agentlarni tanlaydi, mustaqil agentlar parallel ishlaydi.

```
                 ┌──────────────────────── Orkestrator (rewriter + LangGraph) ────────────────────────┐
 savol ──► til, model, yil, shahar, byudjet, VIN, xorijiy narx aniqlanadi ──► kerakli agentlar tanlanadi
                 │                 │                    │                          │
          📊 Lokal bozor     🌐 Internet agenti   📚 Maslahat agenti        🔑 VIN (NHTSA vPIC)
          (SQL: narx,        (SearXNG + LLM:      (pgvector + full-text)
          e'lon, byudjet)     xorijiy narx)
                 │                 │                    │
                 │           ⚖️ Solishtirish agenti (bojxona, QQS, yig'imlar, lokal narx bilan solishtirish)
                 │                 │                    │
                 └────────────► ✍️ Javob agenti ◄───────┘
                                (oddiy tildagi xulosa; raqamlar guard bilan tekshiriladi)
```

| Agent | Fayl | LLM |
|---|---|---|
| Orkestrator | `app/agent/orchestrator.py`, `app/agent/rewriter.py` | Yo'q |
| Lokal bozor | `app/tools/market.py`, `app/tools/listings.py` | Yo'q |
| Internet | `app/tools/web.py` + narxni ajratib olish | Ha (bitta qisqa chaqiruv) |
| Solishtirish | `app/tools/market.py` (`landed_cost`) | Yo'q |
| Maslahat | `app/tools/knowledge.py` | Yo'q |
| Javob | `app/agent/summaries.py` (narx/e'lon/byudjet/import — 3 tilda shablon), maslahat uchun LLM | Faqat maslahatda |
| Umumiy (boshqa savollar) | `app/agent/agent.py` — ReAct agent | Ha |

Natija: narx, e'lon, byudjet va olib kelish savollariga javob 1 soniya atrofida; raqamlarni model emas, kod chiqaradi. Jadvallar (`app/agent/cards.py`) va xulosalar oddiy foydalanuvchi tushunadigan tilda. Bazadagi bo'lib to'lash e'lonlari va g'ayrioddiy narxlar yuklashda chiqarib tashlanadi.

Bojxona qoidalari manbasi: [hbr.uz](https://hbr.uz/maqola/avtomobil-rasmiylashtirish-narxi) (2026-yil holatiga). Hisob taxminiy, aniq summa uchun bojxona brokeriga murojaat qiling.

## Baholash

`eval/golden.jsonl` da 30 ta savol (o'zbek, rus, ingliz): narx, e'lonlar, byudjet, olib kelish, maslahat, VIN, ketma-ket savollar, xato yozilgan nomlar, bazada yo'q mashina va "toolsiz ayt" kabi tuzoq savollar. UI'dagi 👎 javoblar `eval/feedback.jsonl` ga yoziladi — ulardan yangi savollar qo'shing.

```bash
uv run python -m eval.run_eval
```

Faqat ayrim savollar uchun: `uv run python -m eval.run_eval --ids price_uz_1 import_uz_1`.

| Metrika | Qanday o'lchanadi |
|---|---|
| Tool tanlash aniqligi | Kutilgan tool chaqirildimi |
| Javob tili | Javob matni savol tilida yozilganmi (jadval va havolalarsiz) |
| To'qilgan raqam (guard'gacha) | Model tool'da yo'q raqam yozib, guard uni rad etgan holatlar |
| To'qilgan raqam (yakuniy) | Foydalanuvchiga yetgan javobda tool'da yo'q raqam |
| Kechikish p50 / p95 | Bitta savolga javob vaqti |

Oxirgi natija: [`eval/results/latest.md`](eval/results/latest.md).

## Ma'lumotlarni yangilash (ixtiyoriy)

Seed ma'lumotlar 2026-12-23 holatiga yig'ilgan. Repozitoriyda tayyor seed CSV fayllar bor, scraping shart emas. Yangi e'lonlar kerak bo'lsa:

```bash
uv run python -m ingest.scrape_olx --target 3000
uv run python -m ingest.scrape_avtoelon --pages 50
uv run python -m ingest.load_seed
```

Avtoelon scraper sekin ishlaydi (sahifalar orasida 5 soniya pauza), aks holda sayt IP'ni vaqtincha bloklaydi.

## Kirish va ro'yxatdan o'tish

Chatdan foydalanish uchun hisob kerak. Ochilgan sahifa `/auth/login` ga yo'naltiradi.

- **Email va parol:** `/auth/register` da email, username va parol bilan ro'yxatdan o'tiladi. Parollar `scrypt` bilan xeshlanib `users` jadvalida saqlanadi. 10 daqiqada 5 ta noto'g'ri urinishdan keyin kirish vaqtincha bloklanadi.
- **Google:** `.env` ga `GOOGLE_CLIENT_ID` va `GOOGLE_CLIENT_SECRET` yozilsa, "Google bilan davom etish" tugmasi paydo bo'ladi. Birinchi kirishda foydalanuvchi username tanlaydi.
- Har bir foydalanuvchi faqat o'z suhbatlarini ko'radi.

Chap paneldagi bo'limlar: "Yangi suhbat", suhbatlar tarixi, sozlamalar (til, texnik tafsilotlar, joriy suhbatni o'chirish, ma'lumotlar haqida) va pastda hisob hamda chiqish tugmasi. Telefonda panel yopiq holda ochiladi.

Google kalitlarini olish (bepul):

1. https://console.cloud.google.com → yangi loyiha → **APIs & Services → OAuth consent screen**, turi **External**.
2. **Credentials → Create credentials → OAuth client ID**, turi **Web application**.
3. **Authorized redirect URIs** ga `http://127.0.0.1:7860/auth/google/callback` qo'shing.
4. Client ID va Client secret'ni `.env` ga yozib, serverni qayta ishga tushiring.

Serverga joylashtirilganda `GOOGLE_REDIRECT_URI` ga haqiqiy manzilni va `SECURE_COOKIES=true` ni yozing (HTTPS bilan).

## Suhbat xotirasi

Suhbatlar Postgres'dagi `chat_messages` jadvalida saqlanadi, brauzer esa faqat suhbat ID'si va tanlangan tilni `localStorage` da eslaydi. Sahifa yangilansa yoki server qayta ishga tushsa ham suhbat jadvallari bilan tiklanadi va bot davom savollarini tushunadi. "Yangi suhbat" eski suhbatni tarixda qoldiradi, o'chirish uchun sozlamalardagi "Joriy suhbatni o'chirish" ishlatiladi.

## Mashina rasmlari

Javoblarda model uchun namuna rasm ko'rsatiladi. Rasmlar faqat [Wikimedia Commons](https://commons.wikimedia.org) dagi erkin litsenziyali (CC) fayllar, har birida muallif va litsenziya ko'rsatiladi. E'lonlardagi sotuvchi rasmlari ishlatilmaydi.

Rasm havolalari `data/seed/car_images.json` da saqlanadi, ishlash paytida Wikipedia'ga so'rov yuborilmaydi. Yangi model qo'shilganda: `make images` (sekin ishlaydi, Wikimedia limitlariga rioya qiladi). Model nomi Wikipedia'dagi sahifa nomiga mos kelmasa, rasm ko'rsatilmaydi — noto'g'ri rasmdan rasmsiz yaxshi.

## Make buyruqlari

| Buyruq | Vazifasi |
|---|---|
| `make up` | Docker servislarini ishga tushiradi |
| `make setup` | Kutubxonalar, modellar, seed ma'lumotlar va embedding |
| `make run` | Gradio UI |
| `make ask` | Terminalda savol berish |
| `make images` | Model rasmlari ro'yxatini Wikimedia'dan yangilaydi |
| `make scrape` | OLX va Avtoelon'dan yangi e'lonlar yig'adi |
| `make test` | Testlar |
| `make eval` | 30 ta savollik baholash |
| `make reset` | Bazani o'chirib, qaytadan yaratadi |

## Cheklovlar

- 8 GB RAM'da bitta javob 10–90 soniya oladi. Docker Desktop oynasi, brauzer va IDE yopiq bo'lsa tezroq.
- 4B model o'zbek tilida ba'zan noaniq so'zlar ishlatadi; raqamlar esa guard tufayli faqat tool natijalaridan olinadi.
- Xorijiy narxlar internetdan topilmasa, agent narxni foydalanuvchidan so'raydi. Topilgan narx sifati
  qidiruv natijasiga bog'liq (diler, auksion, depozit narxi bo'lishi mumkin) — javobda manba havolasi ko'rsatiladi.
- Yetkazish narxi bazada faqat Koreya uchun bor; boshqa yo'nalishlar uchun agent internetdan qidiradi.

## Muammolar

| Xato | Yechim |
|---|---|
| `role "car" does not exist` | Bazaga ulanish manzilida 5433-port ko'rsatilganini tekshiring (`.env`). Docker Postgres 5433-portda ishlaydi |
| `container ... postgres-1 exited` | `docker compose logs postgres`, `db/init.sql` ni tuzatib, `make reset` |
| `ModuleNotFoundError: app` | Buyruqni loyiha papkasidan `python -m ...` ko'rinishida ishga tushiring |
| SearXNG 403 | `searxng/settings.yml` da `formats` ichida `json` borligini tekshiring |
| Javob juda sekin yoki `<think>` chiqadi | `.env` da `LLM_MODEL=qwen3:4b-instruct-2507-q4_K_M` ekanini tekshiring; `qwen3:4b` — fikrlaydigan versiya |

## Litsenziyalar

SearXNG — AGPL-3.0 (alohida servis sifatida ishlatiladi), Qwen3 — Apache-2.0, bge-m3 — MIT, PostgreSQL / pgvector — PostgreSQL License, Gradio — Apache-2.0.
