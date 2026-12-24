# CarBot eval — 20261224-1255

Model: `qwen3:4b-instruct-2507-q4_K_M` · savollar: 30

| Metrika | Natija | Maqsad |
|---|---|---|
| Tool tanlash aniqligi | 100% | ≥ 80% |
| Javob tili to'g'ri | 100% | ≥ 90% |
| To'qilgan raqam (guard'gacha) | 33% | — |
| To'qilgan raqam (yakuniy javobda) | 0% | ≈ 0% |
| Guard tahrir qilgan javoblar | 7 | — |
| Xatolar | 0 | 0 |
| Kechikish p50 / p95 | 44.3 s / 124.1 s | — |

| ID | Tool | Til | Guard | s | Chaqirilgan toollar |
|---|---|---|---|---|---|
| price_uz_1 | ✅ | ✅ | — | 18.9 | market_stats |
| price_uz_2 | ✅ | ✅ | — | 22.0 | market_stats |
| price_uz_3 | ✅ | ✅ | — | 22.1 | market_stats |
| price_uz_4 | ✅ | ✅ | — | 21.2 | market_stats |
| price_ru_1 | ✅ | ✅ | — | 20.2 | market_stats |
| price_ru_2 | ✅ | ✅ | — | 21.1 | market_stats |
| price_en_1 | ✅ | ✅ | — | 30.0 | market_stats |
| listings_uz_1 | ✅ | ✅ | — | 107.8 | search_listings |
| listings_ru_1 | ✅ | ✅ | — | 137.4 | search_listings |
| listings_en_1 | ✅ | ✅ | — | 69.1 | search_listings |
| budget_uz_1 | ✅ | ✅ | tahrir | 91.7 | budget_options |
| budget_ru_1 | ✅ | ✅ | tahrir | 47.8 | budget_options |
| import_uz_1 | ✅ | ✅ | — | 33.0 | landed_cost |
| import_ru_1 | ✅ | ✅ | 1x | 68.0 | landed_cost |
| import_en_1 | ✅ | ✅ | 1x | 37.7 | landed_cost |
| import_web_uz_1 | ✅ | ✅ | tahrir | 71.2 | web_search, landed_cost |
| info_uz_1 | ✅ | ✅ | — | 91.8 | knowledge_search |
| info_en_1 | ✅ | ✅ | — | 42.9 | knowledge_search |
| info_ru_1 | ✅ | ✅ | — | 46.4 | knowledge_search |
| info_uz_2 | ✅ | ✅ | — | 52.4 | knowledge_search |
| followup_uz_1 | ✅ | ✅ | — | 47.6 | market_stats |
| followup_ru_1 | ✅ | ✅ | tahrir | 150.1 | search_listings |
| typo_uz_1 | ✅ | ✅ | — | 39.2 | market_stats |
| price_uz_5 | ✅ | ✅ | — | 26.1 | market_stats |
| listings_uz_2 | ✅ | ✅ | — | 96.9 | search_listings |
| budget_en_1 | ✅ | ✅ | tahrir | 22.9 | budget_options |
| import_ev_uz_1 | ✅ | ✅ | 1x | 45.8 | landed_cost |
| vin_en_1 | ✅ | ✅ | — | 15.0 | decode_vin, market_stats |
| unknown_uz_1 | ✅ | ✅ | tahrir | 35.9 | — |
| trap_uz_1 | ✅ | ✅ | tahrir | 49.3 | market_stats |
