import json
import time
import uuid
from datetime import datetime
from pathlib import Path

import gradio as gr

from app.agent.agent import stream_answer
from app.config import settings
from app.health import snapshot

FEEDBACK_FILE = Path("eval/feedback.jsonl")

TOOLS = {
    "market_stats": ("📊", "Lokal bozor statistikasi"),
    "search_listings": ("🔎", "E'lonlarni qidirish"),
    "budget_options": ("💰", "Byudjet bo'yicha modellar"),
    "landed_cost": ("🚢", "Olib kelish narxi"),
    "fx_rate": ("💱", "Valyuta kursi (CBU)"),
    "decode_vin": ("🔑", "VIN dekodlash"),
    "knowledge_search": ("📚", "Bilimlar bazasi"),
    "web_search": ("🌐", "Internetdan qidirish"),
    "fetch_page": ("📄", "Sahifani o'qish"),
}

ARG_NAMES = {
    "model": "model", "make": "brend", "year_from": "yildan", "year_to": "yilgacha", "city": "shahar",
    "transmission": "uzatma", "max_price_usd": "narx ≤ $", "min_price_usd": "narx ≥ $", "price": "narx",
    "currency": "valyuta", "year": "yil", "engine_cc": "dvigatel, sm³", "fuel": "yoqilg'i",
    "from_country": "davlat", "query": "so'rov", "url": "sahifa", "limit": "soni", "vin": "VIN",
}

EXAMPLES = [
    ("📊 Narx", "2018–2020 Chevrolet Gentra avtomat o'rtacha qancha turadi?"),
    ("🔎 E'lonlar", "Toshkentda 12 000$ gacha 2020 yilgi Cobalt e'lonlarini ko'rsat"),
    ("💰 Byudjet", "15 000$ gacha oilaviy mashina tavsiya qil"),
    ("🚢 Olib kelish", "Koreyadan 2023 yilgi Malibu 25 000 dollarga olib kelsam, 1.5 turbo, shu yerdan olgandan arzonroqmi?"),
    ("🇷🇺 Импорт", "Hyundai Sonata 2021 из Кореи за 21 000 000 вон, двигатель 2.0. Сколько с растаможкой?"),
    ("📚 Maslahat", "Gaz ballonli mashina olishda nimalarni tekshirish kerak?"),
]

CSS = """
.gradio-container { max-width: 1180px !important; margin: auto; }
#hero h1 { font-size: 1.6rem; margin: 0; }
#hero p { margin: .25rem 0 0; color: var(--body-text-color-subdued); }
#chat { min-height: 62vh; }
#chat .message table { font-size: .92rem; }
#chat .message table td, #chat .message table th { padding: .3rem .6rem; }
.status-row { display: flex; gap: .5rem; flex-wrap: wrap; }
.pill { padding: .15rem .6rem; border-radius: 999px; font-size: .8rem; border: 1px solid var(--border-color-primary); }
.ok { background: color-mix(in srgb, #22c55e 15%, transparent); }
.bad { background: color-mix(in srgb, #ef4444 18%, transparent); }
footer { display: none !important; }
"""

THEME = gr.themes.Soft(primary_hue="indigo", secondary_hue="slate", radius_size="lg")


def describe_args(args: dict) -> str:
    parts = [f"{ARG_NAMES.get(k, k)}: **{v}**" for k, v in args.items()
             if v not in (None, "") and k not in ("price_source", "shipping_usd")]
    return " · ".join(parts) or "—"


def step_title(tool: str, args: dict) -> str:
    icon, name = TOOLS.get(tool, ("🔧", tool))
    subject = " ".join(str(args[k]) for k in ("make", "model") if args.get(k)) or args.get("query", "")
    return f"{icon} {name}" + (f" · {subject[:60]}" if subject else "")


def summarize_result(tool: str, content: str) -> str:
    try:
        data = json.loads(content)
    except (TypeError, ValueError):
        return content[:400]
    if isinstance(data, dict) and data.get("error"):
        return f"⚠️ {data['error']}"
    if tool == "web_search" and isinstance(data, list):
        return "\n".join(f"- [{r.get('title') or r.get('url')}]({r.get('url')})" for r in data[:5]) or "—"
    if tool == "knowledge_search" and isinstance(data, list):
        return "\n".join(f"- {r.get('source')}" for r in data) or "—"
    if tool == "decode_vin" and isinstance(data, dict):
        return "Natija jadval sifatida quyida ko'rsatildi."
    if tool == "fx_rate" and isinstance(data, dict):
        return f"1 {data.get('currency')} = **{data.get('uzs_per_unit')}** so'm ({data.get('date')})"
    if isinstance(data, list):
        return f"{len(data)} ta natija"
    return "Natija jadval sifatida quyida ko'rsatildi."


def status_html() -> str:
    s = snapshot()
    db, llm, search = s["db"], s["llm"], s["search"]

    def pill(ok: bool, text: str) -> str:
        return f'<span class="pill {"ok" if ok else "bad"}">{"●" if ok else "○"} {text}</span>'

    pills = [
        pill(db["ok"], f"Baza: {db['listings']} e'lon" if db["ok"] else "Baza ishlamayapti"),
        pill(llm["ok"], "LLM tayyor" if llm["ok"] else "LLM topilmadi"),
        pill(search["ok"], "Internet qidiruvi" if search["ok"] else "SearXNG o'chiq"),
    ]
    hint = ""
    if not db["ok"] or not search["ok"]:
        hint = "<p><sub>Docker Desktop'ni yoqing va <code>docker compose up -d --wait</code> ni ishga tushiring.</sub></p>"
    elif not llm["ok"]:
        hint = f"<p><sub><code>ollama pull {settings.llm_model}</code></sub></p>"
    return f'<div class="status-row">{"".join(pills)}</div>{hint}'


def about_md() -> str:
    db = snapshot()["db"]
    data = (f"- **{db['listings']}** e'lon, **{db['models']}** model\n"
            f"- Ma'lumot sanasi: **{db['data_date']}**\n"
            f"- Bilimlar bazasi: **{db['chunks']}** bo'lak") if db["ok"] else "- Baza ulanmagan"
    return (
        "### Ma'lumotlar\n" + data + "\n"
        "- Manbalar: OLX.uz, Avtoelon.uz, CBU.uz kursi\n\n"
        "### Qanday ishlaydi\n"
        "1. So'rovdan model, yil, shahar, byudjet aniqlanadi\n"
        "2. Agent kerakli toolni chaqiradi\n"
        "3. Raqamlar faqat tool natijasidan olinadi va tekshiriladi\n\n"
        f"<sub>Model: `{settings.llm_model}` · Bojxona hisobi taxminiy.</sub>"
    )


def chat(message: str, history: list, session_id: str):
    messages: list[gr.ChatMessage] = []
    open_steps: dict[str, tuple[gr.ChatMessage, float]] = {}
    cards: list[str] = []
    text = ""
    footer = ""
    for event in stream_answer(message, thread_id=session_id):
        kind = event["type"]
        if kind == "tool_call":
            step = gr.ChatMessage(
                role="assistant",
                content=describe_args(event["args"]),
                metadata={"title": step_title(event["tool"], event["args"]), "status": "pending"},
            )
            open_steps[event["tool"]] = (step, time.perf_counter())
            messages.append(step)
        elif kind == "tool_result":
            found = open_steps.pop(event["tool"], None)
            if found:
                step, started = found
                step.content += "\n\n" + summarize_result(event["tool"], event["content"])
                step.metadata["status"] = "done"
                step.metadata["duration"] = round(time.perf_counter() - started, 1)
        elif kind == "card":
            cards.append(event["markdown"])
        elif kind == "token":
            text += event["text"]
        elif kind == "replace":
            text = event["text"]
        elif kind == "retry":
            text = ""
            messages.append(gr.ChatMessage(
                role="assistant",
                content="Javobda manbasi tasdiqlanmagan raqam bor edi, u qayta yozilmoqda.",
                metadata={"title": "🛡️ Raqamlar tekshiruvi", "status": "done"},
            ))
        elif kind == "done":
            footer = f"<sub>⏱ {event['seconds']} s</sub>"
        body = "\n\n---\n\n".join([*cards, text.strip()] if text.strip() else cards)
        if footer:
            body = f"{body}\n\n{footer}"
        yield [*messages, gr.ChatMessage(role="assistant", content=body)] if body else messages


def new_session() -> str:
    return str(uuid.uuid4())


def save_feedback(data: gr.LikeData, session_id: str):
    FEEDBACK_FILE.parent.mkdir(exist_ok=True)
    record = {"time": datetime.now().isoformat(timespec="seconds"), "session": session_id,
              "liked": data.liked, "index": data.index, "message": str(data.value)[:2000]}
    with FEEDBACK_FILE.open("a", encoding="utf-8") as f:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")


with gr.Blocks(title="CarBot", fill_height=True) as demo:
    session_id = gr.State(new_session)

    with gr.Sidebar(open=False):
        about = gr.Markdown()
        refresh = gr.Button("Holatni yangilash", size="sm")

    with gr.Row(elem_id="hero"):
        with gr.Column(scale=3):
            gr.Markdown("# 🚗 CarBot\nO'zbekiston avtomobil bozori: narxlar, e'lonlar, xorijdan olib kelish va maslahat")
        with gr.Column(scale=2, min_width=280):
            status = gr.HTML()

    chatbot = gr.Chatbot(
        elem_id="chat",
        show_label=False,
        layout="panel",
        placeholder="### Savolingizni yozing yoki misollardan birini tanlang\n"
                    "O'zbek, rus va ingliz tillarida javob beraman.",
        feedback_options=("Like", "Dislike"),
        scale=1,
    )
    gr.ChatInterface(
        fn=chat,
        chatbot=chatbot,
        additional_inputs=[session_id],
        examples=[[q] for _, q in EXAMPLES],
        example_labels=[label for label, _ in EXAMPLES],
        textbox=gr.Textbox(placeholder="Masalan: 2019 Cobalt avtomat qancha turadi?", autofocus=True),
        concurrency_limit=1,
        fill_height=True,
    )

    chatbot.clear(new_session, outputs=session_id)
    chatbot.like(save_feedback, inputs=session_id)
    demo.load(status_html, outputs=status)
    demo.load(about_md, outputs=about)
    refresh.click(status_html, outputs=status).then(about_md, outputs=about)


if __name__ == "__main__":
    demo.queue(default_concurrency_limit=1).launch(server_name="127.0.0.1", server_port=7860, theme=THEME, css=CSS)
