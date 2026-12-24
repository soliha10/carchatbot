# CarBot: yaxshilash rejasi

Hammasi bepul va ochiq manbali. Har bir band uchun: nima beradi, narxi (vaqt, RAM), holati.

## 1. Bajarilgan (v0.2)

| O'zgarish | Natija |
|---|---|
| Tool natijalari Python'da jadval-kartaga aylanadi | Raqam formati bir xil, model jadvalni qayta yozmaydi, javob 2–3 baravar qisqa |
| Suhbat xotirasi ("2021 yilgisi-chi?") | Oldingi savoldagi model, yil, davlat saqlanadi |
| Guard foizlarni ham tekshiradi | "15–20% arzon" kabi to'qilgan foizlar ushlanadi |
| `landed_cost` so'rovdan dvigatel hajmi va davlatni o'zi oladi | Kichik model argumentni tushirib qoldirsa ham hisob ishlaydi |
| UI: holat belgilari, sidebar, tool qadamlari vaqti bilan, like/dislike | Foydalanuvchi nima bo'layotganini ko'radi, fikrlar `eval/feedback.jsonl` ga yoziladi |
| "Yangi suhbat" xotirani tozalaydi, navbat 1 ta so'rov | Bir vaqtda ikki so'rov lokal modelni bo'g'ib qo'ymaydi |
| Guard mashina nomlarini tekshiradi | Bazada yo'q "Toyota Corolla" kabi tavsiyalar ushlanadi |
| Byudjet savolida tool kod tomonidan chaqiriladi | 4B model toolni o'tkazib yuborsa ham javob bazaga asoslanadi |
| VIN tool (NHTSA vPIC) | VIN'dan marka, yil, dvigatel hajmi; olib kelish hisobiga avtomatik uzatiladi |
| TTL kesh (CBU kursi 1 soat, qidiruv 30 daqiqa, VIN 1 kun) | Takroriy so'rovlar 1.3 s → 0 s |
| Narx taqsimoti grafigi | Median atrofida e'lonlar qanday taqsimlangani ko'rinadi |
| Eval 20 → 30 savol, ko'p bosqichli suhbat | Ketma-ket savollar, tuzoqlar va bazada yo'q mashina ham o'lchanadi |

## 2. Model va agent

| G'oya | Manba / litsenziya | Foyda | Narx |
|---|---|---|---|
| Kattaroq model | `qwen3:8b` (Apache-2.0), Ollama | O'zbekcha sifat va tool tanlash yaxshilanadi | ~5.5 GB RAM, 16 GB kompyuter kerak |
| Reranker | [BAAI/bge-reranker-v2-m3](https://huggingface.co/BAAI/bge-reranker-v2-m3), Apache-2.0 | RAG natijalari aniqroq tartiblanadi | ~1.1 GB, 8 GB'da sekin; hujjatlar 100+ bo'lganda foydali |
| Eval'ni kengaytirish | `eval/feedback.jsonl` dagi dislike'lar | Haqiqiy foydalanuvchi savollari eval'ga qo'shiladi | Doimiy |
| Kuzatuv (tracing) | [Arize Phoenix](https://github.com/Arize-ai/phoenix) yoki Langfuse (self-host) | Har bir tool chaqiruvi va kechikish ko'rinadi | Docker'da +0.5–1 GB RAM |

## 3. Ma'lumot manbalari

| Manba | Nima beradi | Holat |
|---|---|---|
| [NHTSA vPIC API](https://vpic.nhtsa.dot.gov/api/) | VIN dekodlash, model texnik ma'lumoti. Bepul, ro'yxatdan o'tish shart emas | ✅ `decode_vin` qo'shildi |
| [data.egov.uz](https://egov.uz/en/projects/open-data) | Davlat ochiq ma'lumotlari, IIV'ning avtotransport bo'yicha shaxsiy ma'lumotsiz to'plami ([gov.uz](https://gov.uz/en/iiv/pages/ochiq-ma-lumotlar-to-plami_)) | Format va yangilanish tezligi tekshirilmagan |
| [stat.uz](https://stat.uz/img/news/1032-uslugi_number-of-newly-registered-motor-vehicles-en_p96503.pdf) | Yangi ro'yxatga olingan mashinalar statistikasi | Bozor trendi bo'limi uchun |
| lex.uz | Bojxona qarorlarining rasmiy matni | `import_rules.json` raqamlarini rasmiy manba bilan tasdiqlash kerak |
| Scheduler (cron + `make scrape`) | E'lonlar har hafta yangilanadi, narx tarixi yig'iladi | Narx o'zgarishi grafigi uchun asos |

## 4. UI

- ✅ Narx taqsimoti grafigi qo'shildi.
- Javobni PDF/CSV qilib yuklab olish.
- Mobil ekran uchun jadvallarni ixchamlashtirish.
