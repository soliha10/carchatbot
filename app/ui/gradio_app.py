import json
import time
import uuid
from datetime import datetime
from functools import partial
from pathlib import Path

import gradio as gr

from app.agent.agent import stream_answer
from app.health import snapshot
from app.ui.style import CSS, THEME
from app.ui.texts import LANGUAGES, TEXT

FEEDBACK_FILE = Path("eval/feedback.jsonl")
LABEL_TO_CODE = {label: code for code, label in LANGUAGES.items()}

TOOL_ICONS = {
    "market_stats": "📊", "search_listings": "🔎", "budget_options": "💰", "landed_cost": "🚢",
    "fx_rate": "💱", "knowledge_search": "📚", "decode_vin": "🔑", "web_search": "🌐", "fetch_page": "📄",
}

BOT_AVATAR = Path(__file__).parent / "assets" / "bot.svg"
LOGO_SVG = BOT_AVATAR.read_text(encoding="utf-8").replace("<svg ", '<svg class="cb-logo" ', 1)


def welcome(lang: str) -> list[dict]:
    return [{"role": "assistant", "content": TEXT[lang]["welcome"]}]


def header_html(lang: str) -> str:
    t = TEXT[lang]
    s = snapshot()
    problems = [t[key] for key, ok in (("status_db", s["db"]["ok"]), ("status_llm", s["llm"]["ok"]),
                                       ("status_search", s["search"]["ok"])) if not ok]
    if problems:
        badge = (f'<span class="cb-status cb-bad"><span class="cb-dot"></span>{" · ".join(problems)}</span>'
                 f'<span class="cb-fix">{t["status_fix"]}</span>')
    else:
        badge = f'<span class="cb-status cb-ok"><span class="cb-dot"></span>{t["status_ok"]}</span>'
    return (f'<div class="cb-head">{LOGO_SVG}<div><p class="cb-title">CarBot</p>'
            f'<p class="cb-sub">{t["subtitle"]}</p>{badge}</div></div>')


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
        header_html(lang),
        welcome(lang) if only_welcome else history,
        gr.update(placeholder=t["placeholder"]),
        gr.update(value=t["send"]),
        gr.update(value=t["stop"]),
        gr.update(value=t["new_chat"]),
        gr.update(label=t["details"]),
        t["quick"],
        t["examples"],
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

    with gr.Row(elem_id="topbar"):
        header = gr.HTML(header_html("uz"), elem_id="header")
        language = gr.Radio(list(LANGUAGES.values()), value=LANGUAGES["uz"], show_label=False,
                            container=False, elem_id="lang")

    chatbot = gr.Chatbot(value=welcome("uz"), elem_id="chat", show_label=False, layout="bubble",
                         avatar_images=(None, str(BOT_AVATAR)), buttons=[],
                         feedback_options=("Like", "Dislike"), scale=1)

    with gr.Row(equal_height=True, elem_id="askrow"):
        ask = gr.Textbox(placeholder=TEXT["uz"]["placeholder"], show_label=False, container=False, scale=8,
                         lines=1, max_lines=4, autofocus=True, elem_id="ask")
        send = gr.Button(TEXT["uz"]["send"], variant="primary", scale=1, min_width=120, elem_id="send")
        stop = gr.Button(TEXT["uz"]["stop"], variant="stop", scale=1, min_width=120, visible=False, elem_id="stop")

    quick_title = gr.Markdown(TEXT["uz"]["quick"], elem_classes="cb-label")
    with gr.Row(elem_classes="chips"):
        quick_buttons = [gr.Button(label_, size="sm", variant="secondary", min_width=0)
                         for label_, _ in TEXT["uz"]["quick_actions"]]

    examples_title = gr.Markdown(TEXT["uz"]["examples"], elem_classes="cb-label")
    with gr.Row(elem_classes=["chips", "examples"]):
        example_buttons = [gr.Button(q, size="sm", variant="secondary", min_width=0)
                           for q in TEXT["uz"]["examples_list"]]

    with gr.Row(elem_id="toolbar"):
        new = gr.Button(TEXT["uz"]["new_chat"], size="sm", variant="secondary", elem_id="newchat")
        details = gr.Checkbox(label=TEXT["uz"]["details"], value=False, container=False, elem_id="details")
    with gr.Accordion(TEXT["uz"]["about"], open=False, elem_id="about") as about:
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
        outputs=[lang, header, chatbot, ask, send, stop, new, details, quick_title, examples_title,
                 about, about_text, disclaimer, *quick_buttons, *example_buttons],
    )
    demo.load(header_html, inputs=lang, outputs=header)
    demo.load(about_md, inputs=lang, outputs=about_text)


if __name__ == "__main__":
    demo.queue(default_concurrency_limit=1).launch(server_name="127.0.0.1", server_port=7860, theme=THEME, css=CSS,
                                                   allowed_paths=[str(BOT_AVATAR.parent)])
