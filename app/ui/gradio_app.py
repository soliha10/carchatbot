import html
import json
import re
import time
import uuid
from datetime import datetime
from pathlib import Path

import gradio as gr

from app.agent.agent import stream_answer
from app.agent.memory import claim, forget, latest_session, list_sessions, owner_of, transcript
from app.config import settings
from app.health import snapshot
from app.ui.style import CSS, THEME
from app.ui.texts import LANGUAGES, TEXT

FEEDBACK_FILE = Path("eval/feedback.jsonl")
SESSION_SECRET = settings.session_secret or "carbot-local-session"
MOBILE_JS = """() => { if (window.innerWidth < 768) { setTimeout(() => {
  const nav = document.querySelector('#nav'); const toggle = nav && nav.querySelector('.toggle-button');
  if (nav && toggle && nav.classList.contains('open')) toggle.click(); }, 300); } }"""
BOT_AVATAR = Path(__file__).parent / "assets" / "bot.svg"
LOGO_SVG = BOT_AVATAR.read_text(encoding="utf-8").replace("<svg ", '<svg class="cb-logo" ', 1)
LOADER = ('<span class="cb-loader" aria-label="loading"><span class="cb-road"></span>'
          '<span class="cb-car">🚗</span><span class="cb-dust"></span></span>')
TOKEN_RE = re.compile(r"\*\*.+?\*\*|\[[^\]]+\]\([^)]+\)|<sub>.*?</sub>|\S+|\s+")
TYPE_STEP = 3
TYPE_DELAY = 0.025
FLAGS = {"uz": "🇺🇿", "ru": "🇷🇺", "en": "🇬🇧"}
LANGUAGE_CHOICES = [(FLAGS[code], code) for code in LANGUAGES]

LOGOUT_ICON = ('<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" '
               'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M9 21H5a2 2 0 0 1-2-2V5a2 '
               '2 0 0 1 2-2h4"/><path d="m16 17 5-5-5-5"/><path d="M21 12H9"/></svg>')
TITLE_CHARS = 48

TOOL_ICONS = {
    "market_stats": "📊", "search_listings": "🔎", "budget_options": "💰", "landed_cost": "🚢",
    "fx_rate": "💱", "knowledge_search": "📚", "decode_vin": "🔑", "web_search": "🌐", "fetch_page": "📄",
}


def account_html(username: str | None, lang: str) -> str:
    if not username:
        return ""
    t, name = TEXT[lang], html.escape(username)
    return (f'<div class="cb-account"><span class="cb-avatar">{name[:1].upper()}</span>'
            f'<span class="cb-who"><b>@{name}</b><small>{t["signed_in"]}</small></span>'
            f'<a class="cb-logout" href="/auth/logout" title="{t["logout"]}" aria-label="{t["logout"]}">'
            f'{LOGOUT_ICON}</a></div>')


def chat_title(text: str) -> str:
    text = " ".join(text.split())
    return text if len(text) <= TITLE_CHARS else text[:TITLE_CHARS - 1].rstrip() + "…"


def section(label: str, hint: str | None = None) -> str:
    hint_html = f'<div class="cb-empty">{html.escape(hint)}</div>' if hint else ""
    return f'<div class="cb-section">{html.escape(label)}</div>{hint_html}'


def history_update(username: str | None, current: str | None, lang: str = "uz"):
    rows = list_sessions(username) if username else []
    choices = [(chat_title(r["title"]), r["session_id"]) for r in rows]
    value = current if any(sid == current for _, sid in choices) else None
    t = TEXT[lang]
    return gr.update(choices=choices, value=value), section(t["chats"], None if choices else t["no_chats"])


def brand_html() -> str:
    return f'<div class="cb-brand">{LOGO_SVG}<span class="cb-name">CarBot</span></div>'


def problems_html(lang: str) -> str:
    t = TEXT[lang]
    s = snapshot()
    problems = [t[key] for key, ok in (("status_db", s["db"]["ok"]), ("status_llm", s["llm"]["ok"]),
                                       ("status_search", s["search"]["ok"])) if not ok]
    if not problems:
        return ""
    return f'<div class="cb-alert">⚠️ <b>{" · ".join(problems)}</b><span>{t["status_fix"]}</span></div>'


def empty_state(lang: str) -> str:
    t = TEXT[lang]
    return f"## {t['greeting']}\n{t['greeting_sub']}"


def suggestions(lang: str) -> list[dict]:
    return [{"text": prompt, "display_text": label} for label, prompt in TEXT[lang]["quick_actions"]]


def about_md(lang: str) -> str:
    t = TEXT[lang]
    db = snapshot()["db"]
    body = t["about_body"].format(listings=db["listings"], models=db["models"], date=db["data_date"]) \
        if db["ok"] else t["status_db"]
    return body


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


def respond(message: str, history: list, session_id: str, lang: str, details: bool, request: gr.Request):
    message = (message or "").strip()
    if not message:
        yield history, ""
        return
    if request.username and not claim(session_id, request.username):
        raise gr.Error("Session belongs to another account. Refresh the page.")
    t = TEXT[lang]
    history = [*history, {"role": "user", "content": message}]
    steps: list[dict] = []
    open_steps: dict[str, tuple[dict, float]] = {}
    agent_steps: dict[str, dict] = {}
    active: list[str] = []
    cards: list[str] = []
    text = ""
    draft = ""
    status = t["thinking"]

    def render(shown: str | None = None, with_cards: bool = False) -> list[dict]:
        if shown is None:
            body = LOADER
        else:
            body = "\n\n".join([shown, *cards] if with_cards else [shown])
        return [*history, *(steps if details else []), {"role": "assistant", "content": body}]

    def typewriter():
        tokens = TOKEN_RE.findall(text.strip())
        for i in range(0, len(tokens), TYPE_STEP):
            yield render("".join(tokens[:i + TYPE_STEP]) + " ▍"), ""
            time.sleep(TYPE_DELAY)
        yield render(text.strip()), ""
        for n in range(1, len(cards) + 1):
            yield [*history, *(steps if details else []),
                   {"role": "assistant", "content": "\n\n".join([text.strip(), *cards[:n]])}], ""
            time.sleep(0.12)

    yield render(), ""
    for event in stream_answer(message, thread_id=session_id, ui_language=lang):
        kind = event["type"]
        if kind == "agent":
            name = event["agent"]
            if event["status"] == "start":
                active.append(name)
                step = {"role": "assistant", "content": "",
                        "metadata": {"title": t["agents"].get(name, name), "status": "pending"}}
                agent_steps[name] = step
                steps.append(step)
            else:
                if name in active:
                    active.remove(name)
                if name in agent_steps:
                    agent_steps[name]["metadata"]["status"] = "done"
                    agent_steps[name]["metadata"]["duration"] = event.get("seconds")
        elif kind == "tool_call" and event.get("agent") in agent_steps:
            shown = {k: v for k, v in event["args"].items() if v not in (None, "") and k != "price_source"}
            agent_steps[event["agent"]]["content"] += f"`{event['tool']}` " + ", ".join(
                f"{k}={v}" for k, v in shown.items()) + "\n\n"
        elif kind == "tool_result" and event.get("agent") in agent_steps:
            agent_steps[event["agent"]]["content"] += short_result(event["content"]) + "\n\n"
        elif kind == "tool_call":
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
            if event.get("position") == "top":
                cards.insert(0, event["markdown"])
            else:
                cards.append(event["markdown"])
        elif kind == "token":
            draft += event["text"]
            status = t["writing"]
        elif kind == "replace":
            draft = event["text"]
        elif kind == "retry":
            draft = ""
            status = t["checking"]
        elif kind == "done":
            text = draft + (f"\n\n<sub>⏱ {event['seconds']} s</sub>" if details else "")
            yield from typewriter()
            return
        yield render(), ""


def pick_suggestion(evt: gr.SelectData) -> str:
    return evt.value["text"]


def save_feedback(data: gr.LikeData, session_id: str, lang: str):
    FEEDBACK_FILE.parent.mkdir(exist_ok=True)
    record = {"time": datetime.now().isoformat(timespec="seconds"), "session": session_id, "ui_language": lang,
              "liked": data.liked, "index": data.index, "message": str(data.value)[:2000]}
    with FEEDBACK_FILE.open("a", encoding="utf-8") as f:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")


def switch_language(lang: str, session: str | None, request: gr.Request):
    t = TEXT[lang]
    return (
        account_html(request.username, lang),
        lang,
        problems_html(lang),
        gr.update(placeholder=empty_state(lang), examples=suggestions(lang)),
        gr.update(placeholder=t["placeholder"], label=t["ask_label"]),
        gr.update(value=f"＋  {t['new_chat']}"),
        f"<sub>{t['disclaimer']}</sub>",
        gr.update(label=t["details"]),
        about_md(lang),
        section(t["settings"]),
        gr.update(value=t["delete_chat"]),
        *history_update(request.username, session, lang),
        gr.update(label=t["about"]),
    )


def new_chat(lang: str, request: gr.Request):
    return [], str(uuid.uuid4()), "", *history_update(request.username, None, lang)


def open_chat(session: str | None, request: gr.Request):
    if not session or owner_of(session) != request.username:
        return gr.update(), gr.update()
    return session, transcript(session)


def delete_chat(session: str | None, lang: str, request: gr.Request):
    if session and owner_of(session) == request.username:
        forget(session)
    return [], str(uuid.uuid4()), *history_update(request.username, None, lang)


def refresh_history(session: str | None, lang: str, request: gr.Request):
    return history_update(request.username, session, lang)


def restore(session: str | None, lang: str | None, request: gr.Request):
    lang = lang if lang in LANGUAGES else "uz"
    if not session or owner_of(session) != request.username:
        session = latest_session(request.username) if request.username else None
        session = session or str(uuid.uuid4())
    t = TEXT[lang]
    return (session, transcript(session), gr.update(value=lang), account_html(request.username, lang),
            *history_update(request.username, session, lang), section(t["settings"]),
            gr.update(value=t["delete_chat"]), gr.update(value=f"＋  {t['new_chat']}"), gr.update(label=t["about"]))


with gr.Blocks(title="CarBot", fill_height=True, fill_width=True) as demo:
    lang = gr.BrowserState("uz", storage_key="carbot_lang", secret=SESSION_SECRET)
    session_id = gr.BrowserState(None, storage_key="carbot_session", secret=SESSION_SECRET)

    with gr.Sidebar(open=True, position="left", width=290, elem_id="nav"):
        gr.HTML(brand_html(), elem_id="nav-brand")
        new = gr.Button(f"＋  {TEXT['uz']['new_chat']}", variant="secondary", elem_id="newchat")
        chats_label = gr.HTML(section(TEXT["uz"]["chats"]), elem_id="chats-label")
        history = gr.Radio([], label=TEXT["uz"]["chats"], show_label=False, container=False, elem_id="history")
        with gr.Column(elem_id="nav-bottom"):
            settings_label = gr.HTML(section(TEXT["uz"]["settings"]), elem_id="settings-label")
            language = gr.Radio(LANGUAGE_CHOICES, value="uz", label=TEXT["uz"]["language"], show_label=False,
                                container=False, elem_id="lang")
            details = gr.Checkbox(label=TEXT["uz"]["details"], value=False, elem_id="details")
            delete = gr.Button(TEXT["uz"]["delete_chat"], size="sm", variant="secondary", elem_id="delete-chat")
            with gr.Accordion(TEXT["uz"]["about"], open=False, elem_id="about-box") as about_box:
                about = gr.Markdown(elem_id="about")
            account = gr.HTML(elem_id="account")

    with gr.Column(elem_id="app"):
        with gr.Row(elem_id="topbar"):
            gr.HTML(brand_html(), elem_id="brand")
        alert = gr.HTML(elem_id="alert")

        chatbot = gr.Chatbot(
            value=[], label="CarBot", elem_id="chat", show_label=False, layout="bubble", buttons=[],
            avatar_images=(None, str(BOT_AVATAR)), feedback_options=("Like", "Dislike"),
            placeholder=empty_state("uz"), examples=suggestions("uz"), scale=1, height="100%",
        )

        ask = gr.Textbox(placeholder=TEXT["uz"]["placeholder"], label=TEXT["uz"]["ask_label"], show_label=False, container=False, lines=1,
                         max_lines=6, autofocus=True, submit_btn=True, stop_btn=False, elem_id="ask")
        disclaimer = gr.Markdown(f"<sub>{TEXT['uz']['disclaimer']}</sub>", elem_id="disclaimer")

    inputs = [ask, chatbot, session_id, lang, details]
    busy = gr.update(submit_btn=False, stop_btn=True)
    idle = gr.update(submit_btn=True, stop_btn=False)
    free = {"concurrency_limit": None, "show_progress": "hidden"}

    def run(event):
        answer = event.then(lambda: busy, outputs=ask, show_progress="hidden").then(
            respond, inputs=inputs, outputs=[chatbot, ask], concurrency_limit=1, show_progress="hidden")
        answer.then(lambda: idle, outputs=ask, show_progress="hidden").then(
            refresh_history, inputs=[session_id, lang], outputs=[history, chats_label], **free)
        return answer

    submit_event = run(ask.submit(lambda: None, show_progress="hidden"))
    example_event = run(chatbot.example_select(pick_suggestion, outputs=ask, show_progress="hidden"))
    ask.stop(lambda: idle, outputs=ask, cancels=[submit_event, example_event], show_progress="hidden")

    running = [submit_event, example_event]
    new.click(new_chat, inputs=lang, outputs=[chatbot, session_id, ask, history, chats_label], cancels=running, **free).then(
        lambda: idle, outputs=ask, **free)
    history.input(open_chat, inputs=history, outputs=[session_id, chatbot], cancels=running, **free).then(
        lambda: idle, outputs=ask, **free)
    delete.click(delete_chat, inputs=[session_id, lang], outputs=[chatbot, session_id, history, chats_label], cancels=running,
                 **free)
    chatbot.like(save_feedback, inputs=[session_id, lang], **free)
    language.input(switch_language, inputs=[language, session_id],
                   outputs=[account, lang, alert, chatbot, ask, new, disclaimer, details, about, settings_label,
                            delete, history, chats_label, about_box], **free)
    demo.load(restore, inputs=[session_id, lang],
              outputs=[session_id, chatbot, language, account, history, chats_label, settings_label, delete, new,
                       about_box],
              **free)
    demo.load(problems_html, inputs=lang, outputs=alert, **free)
    demo.load(about_md, inputs=lang, outputs=about, **free)
