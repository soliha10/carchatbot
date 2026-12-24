# CarBot eval — 20261224-1144

Model: `qwen3:4b-instruct-2507-q4_K_M` · savollar: 20

| Metrika | Natija | Maqsad |
|---|---|---|
| Tool tanlash aniqligi | 100% | ≥ 80% |
| Javob tili to'g'ri | 100% | ≥ 90% |
| To'qilgan raqam (guard'gacha) | 30% | — |
| To'qilgan raqam (yakuniy javobda) | 0% | ≈ 0% |
| Guard tahrir qilgan javoblar | 3 | — |
| Xatolar | 0 | 0 |
| Kechikish p50 / p95 | 47.0 s / 122.7 s | — |

| ID | Tool | Til | Guard | s | Chaqirilgan toollar |
|---|---|---|---|---|---|
| price_uz_1 | ✅ | ✅ | — | 44.3 | market_stats |
| price_uz_2 | ✅ | ✅ | — | 23.8 | market_stats |
| price_uz_3 | ✅ | ✅ | — | 24.8 | market_stats |
| price_uz_4 | ✅ | ✅ | — | 48.3 | market_stats |
| price_ru_1 | ✅ | ✅ | — | 22.7 | market_stats |
| price_ru_2 | ✅ | ✅ | 1x | 41.8 | market_stats |
| price_en_1 | ✅ | ✅ | — | 17.5 | market_stats |
| listings_uz_1 | ✅ | ✅ | — | 73.2 | search_listings |
| listings_ru_1 | ✅ | ✅ | — | 74.6 | search_listings |
| listings_en_1 | ✅ | ✅ | tahrir | 48.0 | search_listings |
| budget_uz_1 | ✅ | ✅ | — | 40.3 | budget_options |
| budget_ru_1 | ✅ | ✅ | — | 29.5 | budget_options |
| import_uz_1 | ✅ | ✅ | tahrir | 51.3 | landed_cost |
| import_ru_1 | ✅ | ✅ | — | 29.9 | landed_cost |
| import_en_1 | ✅ | ✅ | tahrir | 45.9 | landed_cost |
| import_web_uz_1 | ✅ | ✅ | 1x | 99.2 | web_search, landed_cost |
| info_uz_1 | ✅ | ✅ | — | 69.2 | knowledge_search |
| info_en_1 | ✅ | ✅ | 1x | 141.9 | knowledge_search |
| info_ru_1 | ✅ | ✅ | — | 121.7 | knowledge_search |
| info_uz_2 | ✅ | ✅ | — | 91.7 | knowledge_search |
