LANGUAGES = {"uz": "O'zbekcha", "ru": "Русский", "en": "English"}
LANGUAGE_SHORT = {"uz": "UZ", "ru": "RU", "en": "EN"}

TEXT = {
    "uz": {
        "agents": {'local': '📊 Lokal bozor agenti', 'web': '🌐 Internet agenti', 'compare': '⚖️ Solishtirish agenti', 'knowledge': '📚 Maslahat agenti', 'writer': '✍️ Javob agenti', 'finder': '🔎 Mashina topuvchi agent', 'working': 'ishlamoqda…'},
        "greeting": "Qanday yordam bera olaman?",
        "greeting_sub": "Narx, e'lonlar, byudjet yoki chet eldan olib kelish haqida so'rang",
        "settings": "Sozlamalar",
        "logout": "Chiqish",
        "chats": "Suhbatlar",
        "ask_label": "Savolingiz",
        "no_chats": "Hali suhbat yo'q. Birinchi savolingizni bering.",
        "language": "Til",
        "delete_chat": "Joriy suhbatni o'chirish",
        "signed_in": "Hisob",
        "language": "Til",
        "hint_enter": "Enter — yuborish, Shift+Enter — yangi qator",
        "subtitle": "Mashina narxlari, e'lonlar va chet eldan olib kelish bo'yicha yordamchi",
        "placeholder": "Savolingizni yozing, masalan: 2019 Cobalt avtomat qancha turadi?",
        "send": "Yuborish",
        "stop": "To'xtatish",
        "new_chat": "Yangi suhbat",
        "details": "Texnik tafsilotlarni ko'rsatish",
        "quick": "Nima qilmoqchisiz?",
        "examples": "Yoki misol tanlang:",
        "welcome": (
            "### Assalomu alaykum! 👋\n"
            "Men O'zbekiston avtomobil bozori bo'yicha yordamchiman. Quyidagilarda yordam beraman:\n\n"
            "- 💵 **Narx** — mashina bozorda qancha turishini aytaman\n"
            "- 🔎 **E'lonlar** — OLX.uz va Avtoelon.uz dan mos e'lonlarni topaman\n"
            "- 💰 **Byudjet** — pulingizga qanday mashina olish mumkinligini ko'rsataman\n"
            "- 🚢 **Chet eldan olib kelish** — bojxona va boshqa xarajatlarni hisoblayman\n"
            "- 💡 **Maslahat** — mashina tanlash va tekshirish bo'yicha\n\n"
            "Savolni oddiy tilda yozing yoki pastdagi tugmalardan birini bosing."
        ),
        "thinking": "O'ylayapman…",
        "writing": "Javob yozilmoqda…",
        "checking": "Ma'lumotlarni tekshiryapman…",
        "status_ok": "Hammasi ishlayapti",
        "status_db": "Ma'lumotlar bazasi ishlamayapti",
        "status_llm": "Sun'iy intellekt modeli topilmadi",
        "status_search": "Internetdan qidirish ishlamayapti",
        "status_fix": "Kompyuterda Docker Desktop yoqilganini tekshiring yoki administratorga murojaat qiling.",
        "about": "Ma'lumotlar haqida",
        "about_body": (
            "- **{listings}** ta e'lon, **{models}** ta model\n"
            "- Ma'lumotlar sanasi: **{date}**\n"
            "- Manbalar: OLX.uz, Avtoelon.uz, Markaziy bank kursi\n\n"
            "Narxlar e'lonlardagi so'ralgan narxlar asosida. Bojxona hisobi taxminiy — aniq summa uchun bojxona "
            "brokeriga murojaat qiling."
        ),
        "disclaimer": "CarBot maslahat beradi, lekin xato qilishi mumkin. Muhim qaror oldidan ma'lumotni tekshiring.",
        "tools": {
            "market_stats": "Narxlarni hisoblayapman…",
            "search_listings": "E'lonlarni qidiryapman…",
            "budget_options": "Byudjetga mos mashinalarni tanlayapman…",
            "landed_cost": "Olib kelish xarajatlarini hisoblayapman…",
            "fx_rate": "Valyuta kursini olyapman…",
            "knowledge_search": "Ma'lumot qidiryapman…",
            "decode_vin": "VIN raqamni tekshiryapman…",
            "web_search": "Internetdan qidiryapman…",
            "fetch_page": "Sahifani o'qiyapman…",
        },
        "quick_actions": [
            ("💵 Narxni bilish", "2019 yilgi Cobalt avtomat qancha turadi?"),
            ("🔎 E'lon topish", "Toshkentda 10 000$ gacha Gentra e'lonlarini ko'rsat"),
            ("💰 Byudjetga mos", "15 000$ gacha oilaviy mashina tavsiya qil"),
            ("🚢 Olib kelish", "Koreyadan 2023 yilgi Malibu 1.5 turbo 25 000 dollarga olib kelsam, arzonmi?"),
            ("💡 Maslahat", "Ishlatilgan mashina olishda nimalarni tekshirish kerak?"),
        ],
        "examples_list": [
            "Nexia 3 2020 narxi qancha?",
            "Samarqandda Spark e'lonlari",
            "Elektromobil olsam bo'ladimi?",
            "Gaz ballonli mashinada nimaga e'tibor berish kerak?",
        ],
    },
    "ru": {
        "agents": {'local': '📊 Агент местного рынка', 'web': '🌐 Веб-агент', 'compare': '⚖️ Агент сравнения', 'knowledge': '📚 Агент советов', 'writer': '✍️ Агент ответа', 'finder': '🔎 Агент подбора авто', 'working': 'работают…'},
        "greeting": "Чем могу помочь?",
        "greeting_sub": "Спросите о цене, объявлениях, бюджете или ввозе авто",
        "settings": "Настройки",
        "logout": "Выйти",
        "chats": "Чаты",
        "ask_label": "Ваш вопрос",
        "no_chats": "Чатов пока нет. Задайте первый вопрос.",
        "language": "Язык",
        "delete_chat": "Удалить текущий чат",
        "signed_in": "Аккаунт",
        "language": "Язык",
        "hint_enter": "Enter — отправить, Shift+Enter — новая строка",
        "subtitle": "Помощник по ценам на авто, объявлениям и ввозу из-за границы",
        "placeholder": "Напишите вопрос, например: Сколько стоит Кобальт 2019 автомат?",
        "send": "Отправить",
        "stop": "Остановить",
        "new_chat": "Новый чат",
        "details": "Показывать технические детали",
        "quick": "Что вы хотите сделать?",
        "examples": "Или выберите пример:",
        "welcome": (
            "### Здравствуйте! 👋\n"
            "Я помощник по авторынку Узбекистана. Могу помочь:\n\n"
            "- 💵 **Цена** — сколько стоит машина на рынке\n"
            "- 🔎 **Объявления** — найду подходящие на OLX.uz и Avtoelon.uz\n"
            "- 💰 **Бюджет** — какие машины можно купить на ваши деньги\n"
            "- 🚢 **Ввоз из-за границы** — посчитаю растаможку и все расходы\n"
            "- 💡 **Советы** — как выбрать и проверить машину\n\n"
            "Пишите вопрос обычными словами или нажмите кнопку ниже."
        ),
        "thinking": "Думаю…",
        "writing": "Пишу ответ…",
        "checking": "Проверяю данные…",
        "status_ok": "Всё работает",
        "status_db": "База данных недоступна",
        "status_llm": "Модель ИИ не найдена",
        "status_search": "Поиск в интернете не работает",
        "status_fix": "Проверьте, что Docker Desktop запущен, или обратитесь к администратору.",
        "about": "О данных",
        "about_body": (
            "- **{listings}** объявлений, **{models}** моделей\n"
            "- Дата данных: **{date}**\n"
            "- Источники: OLX.uz, Avtoelon.uz, курс Центробанка\n\n"
            "Цены — это цены продавцов в объявлениях. Расчёт растаможки примерный, точную сумму уточняйте "
            "у таможенного брокера."
        ),
        "disclaimer": "CarBot даёт советы, но может ошибаться. Перед важным решением перепроверьте данные.",
        "tools": {
            "market_stats": "Считаю цены…",
            "search_listings": "Ищу объявления…",
            "budget_options": "Подбираю машины под бюджет…",
            "landed_cost": "Считаю расходы на ввоз…",
            "fx_rate": "Получаю курс валют…",
            "knowledge_search": "Ищу информацию…",
            "decode_vin": "Проверяю VIN…",
            "web_search": "Ищу в интернете…",
            "fetch_page": "Читаю страницу…",
        },
        "quick_actions": [
            ("💵 Узнать цену", "Сколько стоит Кобальт 2019 автомат?"),
            ("🔎 Найти объявления", "Покажи объявления Джентра до 10 000$ в Ташкенте"),
            ("💰 Под бюджет", "Что купить для семьи до 15 000$?"),
            ("🚢 Ввоз авто", "Malibu 2023 1.5 turbo из Кореи за 25 000$ — выгоднее, чем купить здесь?"),
            ("💡 Совет", "Что проверить при покупке подержанной машины?"),
        ],
        "examples_list": [
            "Сколько стоит Нексия 3 2020?",
            "Объявления Спарк в Самарканде",
            "Стоит ли покупать электромобиль?",
            "На что смотреть в машине с газовым баллоном?",
        ],
    },
    "en": {
        "agents": {'local': '📊 Local market agent', 'web': '🌐 Web agent', 'compare': '⚖️ Comparison agent', 'knowledge': '📚 Advice agent', 'writer': '✍️ Answer agent', 'finder': '🔎 Car finder agent', 'working': 'working…'},
        "greeting": "How can I help?",
        "greeting_sub": "Ask about prices, listings, budget or importing a car",
        "settings": "Settings",
        "logout": "Sign out",
        "chats": "Chats",
        "ask_label": "Your question",
        "no_chats": "No chats yet. Ask your first question.",
        "language": "Language",
        "delete_chat": "Delete current chat",
        "signed_in": "Account",
        "language": "Language",
        "hint_enter": "Enter to send, Shift+Enter for a new line",
        "subtitle": "Your helper for car prices, listings and importing cars to Uzbekistan",
        "placeholder": "Ask a question, e.g.: How much is a 2019 Chevrolet Cobalt automatic?",
        "send": "Send",
        "stop": "Stop",
        "new_chat": "New chat",
        "details": "Show technical details",
        "quick": "What would you like to do?",
        "examples": "Or pick an example:",
        "welcome": (
            "### Hello! 👋\n"
            "I'm an assistant for the Uzbekistan car market. I can help you with:\n\n"
            "- 💵 **Prices** — what a car costs on the market\n"
            "- 🔎 **Listings** — matching offers from OLX.uz and Avtoelon.uz\n"
            "- 💰 **Budget** — which cars you can afford\n"
            "- 🚢 **Importing** — customs and all other costs\n"
            "- 💡 **Advice** — how to choose and check a car\n\n"
            "Just type your question or tap a button below."
        ),
        "thinking": "Thinking…",
        "writing": "Writing the answer…",
        "checking": "Double-checking the numbers…",
        "status_ok": "All systems working",
        "status_db": "Database is not available",
        "status_llm": "AI model not found",
        "status_search": "Web search is not working",
        "status_fix": "Make sure Docker Desktop is running, or contact the administrator.",
        "about": "About the data",
        "about_body": (
            "- **{listings}** listings, **{models}** models\n"
            "- Data date: **{date}**\n"
            "- Sources: OLX.uz, Avtoelon.uz, Central Bank exchange rate\n\n"
            "Prices are sellers' asking prices. Import costs are estimates — ask a customs broker for the "
            "exact amount."
        ),
        "disclaimer": "CarBot gives advice but can make mistakes. Double-check before making important decisions.",
        "tools": {
            "market_stats": "Calculating prices…",
            "search_listings": "Searching listings…",
            "budget_options": "Picking cars for your budget…",
            "landed_cost": "Calculating import costs…",
            "fx_rate": "Getting the exchange rate…",
            "knowledge_search": "Looking it up…",
            "decode_vin": "Checking the VIN…",
            "web_search": "Searching the web…",
            "fetch_page": "Reading the page…",
        },
        "quick_actions": [
            ("💵 Check a price", "How much is a 2019 Chevrolet Cobalt automatic?"),
            ("🔎 Find listings", "Show Gentra listings under $10,000 in Tashkent"),
            ("💰 Fit my budget", "Recommend a family car under $15,000"),
            ("🚢 Import a car", "Is importing a 2023 Malibu 1.5 turbo from Korea for $25,000 cheaper than buying here?"),
            ("💡 Get advice", "What should I check before buying a used car?"),
        ],
        "examples_list": [
            "How much is a 2020 Nexia 3?",
            "Spark listings in Samarkand",
            "Should I buy an electric car?",
            "What to check on a car with a gas cylinder?",
        ],
    },
}
