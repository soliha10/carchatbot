import json
import time
import uuid
from datetime import datetime
from functools import partial
from pathlib import Path

import gradio as gr

from app.agent.agent import stream_answer
from app.health import snapshot
from app.ui.texts import LANGUAGES, TEXT

FEEDBACK_FILE = Path("eval/feedback.jsonl")
LABEL_TO_CODE = {label: code for code, label in LANGUAGES.items()}

TOOL_ICONS = {
    "market_stats": "📊", "search_listings": "🔎", "budget_options": "💰", "landed_cost": "🚢",
    "fx_rate": "💱", "knowledge_search": "📚", "decode_vin": "🔑", "web_search": "🌐", "fetch_page": "📄",
}

CSS = """
.gradio-container { max-width: 980px !important; margin: auto; }
#title h1 { font-size: 1.7rem; margin: 0; }
#title p { margin: .2rem 0 0; color: var(--body-text-color-subdued); font-size: 1rem; }
#lang { flex: 0 0 auto !important; width: auto !important; min-width: 0 !important; margin-left: auto; }
#lang .wrap { justify-content: flex-end; flex-wrap: nowrap; gap: .35rem; }
#lang label { padding: .35rem .7rem; font-size: .9rem; }
#status { font-size: .9rem; }
.status-ok { color: #15803d; }
.status-bad { background: color-mix(in srgb, #ef4444 12%, transparent); border-radius: 10px; padding: .5rem .8rem; }
#chat { min-height: 55vh; }
#chat .message { font-size: 1rem; line-height: 1.55; }
#chat table { font-size: .93rem; }
#chat td, #chat th { padding: .3rem .6rem; }
.quick button { white-space: normal; min-height: 52px; font-size: .95rem; }
.example button { font-size: .85rem; }
#ask textarea { font-size: 1.05rem; }
#disclaimer { text-align: center; font-size: .8rem; color: var(--body-text-color-subdued); }
footer { display: none !important; }
.quick, .example { flex-wrap: wrap !important; gap: .5rem !important; }
.quick button { flex: 1 1 150px !important; }
.example button { flex: 1 1 200px !important; }
@media (max-width: 640px) {
  #lang { margin-left: 0; }
  #lang .wrap { flex-wrap: wrap; justify-content: flex-start; }
  .quick button { flex: 1 1 42% !important; min-height: 46px; font-size: .9rem; }
  .example button { flex: 1 1 100% !important; }
  #askrow { flex-wrap: wrap !important; }
  #askrow > * { flex: 1 1 100% !important; min-width: 100% !important; }
  #chat { min-height: 50vh; }
}
"""

THEME = gr.themes.Soft(primary_hue="indigo", secondary_hue="slate", radius_size="lg", text_size="md")


def welcome(lang: str) -> list[dict]:
    return [{"role": "assistant", "content": TEXT[lang]["welcome"]}]


def title_md(lang: str) -> str:
    t = TEXT[lang]
    return f"# {t['title']}\n{t['subtitle']}"


def status_html(lang: str) -> str:
    t = TEXT[lang]
    s = snapshot()
    problems = [t[key] for key, ok in (("status_db", s["db"]["ok"]), ("status_llm", s["llm"]["ok"]),
                                       ("status_search", s["search"]["ok"])) if not ok]
    if not problems:
        return f'<span class="status-ok">● {t["status_ok"]}</span>'
    return f'<div class="status-bad">⚠️ {" · ".join(problems)}<br><small>{t["status_fix"]}</small></div>'


def about_md(lang: str) -> str:
    db = snapshot()["db"]
    if not db["ok"]:
        return TEXT[lang]["status_db"]
    return TEXT[lang]["about_body"].format(listings=db["listings"], models=db["models"], date=db["data_date"])


def step_message(tool: str, args: dict) -> dict:
    shown = {k: v for k, v in args.items() if v not in (None, "") and k not in ("price_source",)}
    body = "\n".join(f"- `{k}`: {v}" for k, v in shown.items()) or "—"
    return {"role": "assistant", "content": body,
            "metadata": {"title": f"{TOOL_ICONS.get(tool, '🔧')} {tool}", "status": "pending"}}


def short_result(content: str) -> str:
    try:
        data = json.loads(content)
    except (TypeError, ValueError):
        return content[:300]
    if isinstance(data, dict) and data.get("error"):
        return f"⚠️ {data['error']}"
    if isinstance(data, list):
        lines = [f"- [{r.get('title') or r.get('url')}]({r.get('url')})" for r in data[:5]
                 if isinstance(r, dict) and r.get("url")]
        return "\n".join(lines) or f"{len(data)} ✓"
    return "✓"


def respond(message: str, history: list, session_id: str, lang: str, details: bool):
    message = (message or "").strip()
    if not message:
        yield history, ""
        return
    t = TEXT[lang]
    history = [*history, {"role": "user", "content": message}]
    steps: list[dict] = []
    open_steps: dict[str, tuple[dict, float]] = {}
    cards: list[str] = []
    text = ""
    status = t["thinking"]

    def render() -> list[dict]:
        body = "\n\n---\n\n".join([*cards, text.strip()] if text.strip() else cards)
        if not body:
            body = f"_{status}_"
        elif not text.strip():
            body = f"{body}\n\n_{status}_"
        return [*history, *(steps if details else []), {"role": "assistant", "content": body}]

    yield render(), ""
    for event in stream_answer(message, thread_id=session_id, ui_language=lang):
        kind = event["type"]
        if kind == "tool_call":
            status = t["tools"].get(event["tool"], t["thinking"])
            step = step_message(event["tool"], event["args"])
            open_steps[event["tool"]] = (step, time.perf_counter())
            steps.append(step)
        elif kind == "tool_result":
            found = open_steps.pop(event["tool"], None)
            if found:
                step, started = found
                step["content"] += "\n\n" + short_result(event["content"])
                step["metadata"]["status"] = "done"
                step["metadata"]["duration"] = round(time.perf_counter() - started, 1)
            status = t["thinking"]
        elif kind == "card":
            cards.append(event["markdown"])
        elif kind == "token":
            text += event["text"]
        elif kind == "replace":
            text = event["text"]
        elif kind == "retry":
            text = ""
            status = t["checking"]
        elif kind == "done" and details:
            text += f"\n\n<sub>⏱ {event['seconds']} s</sub>"
        yield render(), ""


def quick_prompt(index: int, lang: str) -> str:
    return TEXT[lang]["quick_actions"][index][1]


def example_prompt(index: int, lang: str) -> str:
    return TEXT[lang]["examples_list"][index]


def save_feedback(data: gr.LikeData, session_id: str, lang: str):
    FEEDBACK_FILE.parent.mkdir(exist_ok=True)
    record = {"time": datetime.now().isoformat(timespec="seconds"), "session": session_id, "ui_language": lang,
              "liked": data.liked, "index": data.index, "message": str(data.value)[:2000]}
    with FEEDBACK_FILE.open("a", encoding="utf-8") as f:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")


def switch_language(label: str, history: list):
    lang = LABEL_TO_CODE[label]
    t = TEXT[lang]
    only_welcome = len(history) <= 1
    updates = [
        lang,
        title_md(lang),
        status_html(lang),
        welcome(lang) if only_welcome else history,
        gr.update(placeholder=t["placeholder"]),
        gr.update(value=t["send"]),
        gr.update(value=t["stop"]),
        gr.update(value=t["new_chat"]),
        gr.update(label=t["details"]),
        f"**{t['quick']}**",
        f"<small>{t['examples']}</small>",
        gr.update(label=t["about"]),
        about_md(lang),
        t["disclaimer"],
    ]
    updates += [gr.update(value=label_) for label_, _ in t["quick_actions"]]
    updates += [gr.update(value=q) for q in t["examples_list"]]
    return updates


def new_chat(lang: str):
    return welcome(lang), str(uuid.uuid4()), ""


with gr.Blocks(title="CarBot", fill_height=True) as demo:
    lang = gr.State("uz")
    session_id = gr.State(lambda: str(uuid.uuid4()))

    with gr.Row(equal_height=True):
        title = gr.Markdown(title_md("uz"), elem_id="title")
        language = gr.Radio(list(LANGUAGES.values()), value=LANGUAGES["uz"], show_label=False,
                            container=False, elem_id="lang")
    status = gr.HTML(elem_id="status")

    chatbot = gr.Chatbot(value=welcome("uz"), elem_id="chat", show_label=False, layout="bubble",
                         feedback_options=("Like", "Dislike"), scale=1)

    quick_title = gr.Markdown(f"**{TEXT['uz']['quick']}**")
    with gr.Row(elem_classes="quick"):
        quick_buttons = [gr.Button(label_, size="md", variant="secondary", min_width=0)
                         for label_, _ in TEXT["uz"]["quick_actions"]]

    with gr.Row(equal_height=True, elem_id="askrow"):
        ask = gr.Textbox(placeholder=TEXT["uz"]["placeholder"], show_label=False, scale=8, lines=1,
                         max_lines=4, autofocus=True, elem_id="ask")
        send = gr.Button(TEXT["uz"]["send"], variant="primary", scale=1, min_width=110)
        stop = gr.Button(TEXT["uz"]["stop"], variant="stop", scale=1, min_width=110, visible=False)

    examples_title = gr.Markdown(f"<small>{TEXT['uz']['examples']}</small>")
    with gr.Row(elem_classes="example"):
        example_buttons = [gr.Button(q, size="sm", variant="secondary", min_width=0)
                           for q in TEXT["uz"]["examples_list"]]

    with gr.Row():
        new = gr.Button(TEXT["uz"]["new_chat"], size="sm")
        details = gr.Checkbox(label=TEXT["uz"]["details"], value=False)
    with gr.Accordion(TEXT["uz"]["about"], open=False) as about:
        about_text = gr.Markdown()
    disclaimer = gr.Markdown(TEXT["uz"]["disclaimer"], elem_id="disclaimer")

    inputs = [ask, chatbot, session_id, lang, details]
    busy = [gr.update(visible=False), gr.update(visible=True)]
    idle = [gr.update(visible=True), gr.update(visible=False)]

    def run(trigger):
        event = trigger(lambda: busy, outputs=[send, stop])
        event = event.then(respond, inputs=inputs, outputs=[chatbot, ask], concurrency_limit=1)
        event.then(lambda: idle, outputs=[send, stop])
        return event

    running = [run(ask.submit), run(send.click)]
    for i, button in enumerate(quick_buttons):
        running.append(run(button.click(partial(quick_prompt, i), inputs=lang, outputs=ask).then))
    for i, button in enumerate(example_buttons):
        running.append(run(button.click(partial(example_prompt, i), inputs=lang, outputs=ask).then))
    stop.click(lambda: idle, outputs=[send, stop], cancels=running)

    new.click(new_chat, inputs=lang, outputs=[chatbot, session_id, ask])
    chatbot.like(save_feedback, inputs=[session_id, lang])
    language.change(
        switch_language,
        inputs=[language, chatbot],
        outputs=[lang, title, status, chatbot, ask, send, stop, new, details, quick_title, examples_title,
                 about, about_text, disclaimer, *quick_buttons, *example_buttons],
    )
    demo.load(status_html, inputs=lang, outputs=status)
    demo.load(about_md, inputs=lang, outputs=about_text)


if __name__ == "__main__":
    demo.queue(default_concurrency_limit=1).launch(server_name="127.0.0.1", server_port=7860, theme=THEME, css=CSS)
