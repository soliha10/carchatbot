import json
import sys
import time
import uuid
from collections.abc import Iterator
from datetime import date
from functools import lru_cache

from langchain.agents import create_agent
from langchain_core.messages import AIMessage, AIMessageChunk, HumanMessage, ToolMessage

from app.agent.cards import render_card
from app.agent.guard import GUARD_TAG, GroundingGuard
from app.agent.orchestrator import can_orchestrate
from app.agent.orchestrator import run as orchestrate
from app.agent.memory import clean_output, history, last_request, last_user_message, remember
from app.agent.prompts import SYSTEM_PROMPT
from app.context import CarContext
from app.agent.rewriter import Request, apply_followup, apply_vin, parse_request
from app.llm import llm
from app.tools.fx import fx_rate
from app.tools.knowledge import hybrid_search, knowledge_search
from app.tools.listings import search_listings
from app.tools.market import budget_options, landed_cost, market_stats
from app.tools.vin import decode_vin
from app.tools.web import fetch_page, web_search

TOOLS = [market_stats, search_listings, budget_options, landed_cost, fx_rate,
         knowledge_search, decode_vin, web_search, fetch_page]
RECURSION_LIMIT = 14
DB_DOWN_TEXT = {
    "uz": "Ma'lumotlar bazasi ishlamayapti. Docker Desktop'ni yoqing va `docker compose up -d --wait` ni ishga tushiring.",
    "ru": "База данных недоступна. Запустите Docker Desktop и выполните `docker compose up -d --wait`.",
    "en": "The database is not running. Start Docker Desktop and run `docker compose up -d --wait`.",
}
DB_ERRORS = {"PoolTimeout", "OperationalError"}
ERROR_TEXT = {
    "uz": "Kechirasiz, javob tayyorlashda xatolik bo'ldi ({error}). Savolni aniqroq qilib qayta bering.",
    "ru": "Извините, произошла ошибка ({error}). Попробуйте переформулировать вопрос.",
    "en": "Sorry, something went wrong ({error}). Please rephrase the question.",
}


LAST_REQUEST: dict[str, Request] = {}


@lru_cache
def get_agent():
    return create_agent(llm, tools=TOOLS,
                        system_prompt=SYSTEM_PROMPT.format(today=date.today().isoformat()),
                        middleware=[GroundingGuard()], context_schema=CarContext)


def previous_request(thread_id: str) -> Request | None:
    if thread_id in LAST_REQUEST:
        return LAST_REQUEST[thread_id]
    saved = last_request(thread_id)
    try:
        return Request(**saved) if saved else None
    except Exception:
        return None


def stream_answer(user_text: str, thread_id: str, ui_language: str = "uz") -> Iterator[dict]:
    answer_text = ""
    cards: list[str] = []
    request_meta: dict | None = None
    for event in _stream(user_text, thread_id, ui_language):
        kind = event["type"]
        if kind == "request":
            request_meta = event["request"]
        elif kind == "card":
            if event.get("position") == "top":
                cards.insert(0, event["markdown"])
            else:
                cards.append(event["markdown"])
        elif kind == "token":
            answer_text += event["text"]
        elif kind == "replace":
            answer_text = event["text"]
        elif kind == "retry":
            answer_text = ""
        elif kind == "done":
            cleaned = clean_output(answer_text)
            if cleaned != answer_text:
                yield {"type": "replace", "text": cleaned}
                answer_text = cleaned
            remember(thread_id, "user", user_text)
            display = "\n\n".join([answer_text.strip(), *cards]) if answer_text.strip() else "\n\n".join(cards)
            remember(thread_id, "assistant", answer_text, display=display, meta=request_meta)
        yield event


def _stream(user_text: str, thread_id: str, ui_language: str = "uz") -> Iterator[dict]:
    started = time.perf_counter()
    previous_question = last_user_message(thread_id)
    past = history(thread_id)
    request = apply_followup(parse_request(user_text, ui_language), previous_request(thread_id), user_text)
    vin_result = None
    if request.vin:
        yield {"type": "tool_call", "tool": "decode_vin", "args": {"vin": request.vin}}
        vin_result = decode_vin.invoke({"vin": request.vin})
        vin_json = json.dumps(vin_result, ensure_ascii=False)
        yield {"type": "tool_result", "tool": "decode_vin", "content": vin_json}
        if card := render_card("decode_vin", vin_json, request.language):
            yield {"type": "card", "tool": "decode_vin", "markdown": card}
        request = apply_vin(request, vin_result)
    LAST_REQUEST[thread_id] = request
    if can_orchestrate(request):
        yield {"type": "request", "request": request.model_dump(exclude_none=True)}
        try:
            yield from orchestrate(request, user_text, past, previous_question if request.followup else None)
        except Exception as e:
            name = type(e).__name__
            text = DB_DOWN_TEXT if name in DB_ERRORS else ERROR_TEXT
            yield {"type": "token", "text": text[request.language].format(error=name)}
        yield {"type": "done", "seconds": round(time.perf_counter() - started, 1)}
        return
    yield {"type": "request", "request": request.model_dump(exclude_none=True)}
    config = {"recursion_limit": RECURSION_LIMIT}
    content = f"{request.hint()}\n{user_text}"
    if vin_result is not None:
        content += f"\n\n[decode_vin result — already shown to the user]\n{json.dumps(vin_result, ensure_ascii=False)}"
    if request.intent == "advice":
        query = f"{request.make or ''} {request.model or ''} {user_text}".strip()
        yield {"type": "tool_call", "tool": "knowledge_search", "args": {"query": query}}
        try:
            hits = hybrid_search(query, k=3)
        except Exception:
            hits = []
        yield {"type": "tool_result", "tool": "knowledge_search", "content": json.dumps(hits, ensure_ascii=False),
               "sources": sorted({h["source"] for h in hits})}
        if hits:
            context = "\n\n".join(f"Source: {h['source']}\n{h['content']}" for h in hits)
            content += ("\n\n[knowledge base results — answer from these, cite the source names]\n"
                        f"{context}")
    if request.intent == "price" and request.model and not request.from_country:
        args = {k: v for k, v in {"model": request.model, "make": request.make, "year_from": request.year_from,
                                  "year_to": request.year_to, "transmission": request.transmission,
                                  "city": request.city}.items() if v}
        yield {"type": "tool_call", "tool": "market_stats", "args": args}
        try:
            result = json.dumps(market_stats.invoke(args), ensure_ascii=False)
        except Exception as e:
            result = json.dumps({"error": type(e).__name__})
        yield {"type": "tool_result", "tool": "market_stats", "content": result}
        if card := render_card("market_stats", result, request.language):
            yield {"type": "card", "tool": "market_stats", "markdown": card}
        content += ("\n\n[market_stats result — already shown to the user as a table; do not call it again, "
                    f"write the short conclusion]\n{result}")
    if request.intent == "budget":
        args = {"max_price_usd": request.budget_usd}
        yield {"type": "tool_call", "tool": "budget_options", "args": args}
        try:
            result = json.dumps(budget_options.invoke(args), ensure_ascii=False)
        except Exception:
            result = "[]"
        yield {"type": "tool_result", "tool": "budget_options", "content": result}
        if card := render_card("budget_options", result, request.language):
            yield {"type": "card", "tool": "budget_options", "markdown": card}
        content += ("\n\n[budget_options result — already shown to the user as a table; recommend 2-3 of these "
                    f"models for the user's need, do not invent other cars or numbers]\n{result}")
    message = {"role": "user", "content": content}
    try:
        context = CarContext(make=request.make, model=request.model, language=request.language,
                             engine_cc=request.engine_cc, from_country=request.from_country)
        for mode, data in get_agent().stream({"messages": [*past, message]}, config=config, context=context,
                                             stream_mode=["messages", "updates"]):
            if mode == "messages":
                chunk, meta = data
                if (isinstance(chunk, AIMessageChunk) and meta.get("langgraph_node") == "model"
                        and chunk.content and not chunk.tool_call_chunks):
                    yield {"type": "token", "text": chunk.content}
                continue
            for node, update in data.items():
                for m in (update or {}).get("messages", []):
                    if isinstance(m, AIMessage) and not m.tool_calls and "Guard" in node:
                        yield {"type": "replace", "text": str(m.content)}
                    elif isinstance(m, AIMessage) and m.tool_calls:
                        for call in m.tool_calls:
                            yield {"type": "tool_call", "tool": call["name"], "args": call["args"]}
                    elif isinstance(m, HumanMessage) and str(m.content).startswith(GUARD_TAG):
                        yield {"type": "retry", "reason": str(m.content)[len(GUARD_TAG):].strip()}
                    elif isinstance(m, ToolMessage):
                        yield {"type": "tool_result", "tool": m.name, "content": str(m.content)}
                        if card := render_card(m.name, str(m.content), request.language):
                            yield {"type": "card", "tool": m.name, "markdown": card}
    except Exception as e:
        name = type(e).__name__
        text = DB_DOWN_TEXT if name in DB_ERRORS else ERROR_TEXT
        yield {"type": "token", "text": text[request.language].format(error=name)}
    yield {"type": "done", "seconds": round(time.perf_counter() - started, 1)}


def answer(user_text: str, thread_id: str) -> dict:
    out = {"answer": "", "steps": [], "request": {}, "seconds": 0.0}
    for event in stream_answer(user_text, thread_id):
        if event["type"] == "token":
            out["answer"] += event["text"]
        elif event["type"] == "replace":
            out["answer"] = event["text"]
        elif event["type"] == "retry":
            out["answer"] = ""
            out["retries"] = out.get("retries", 0) + 1
        elif event["type"] == "tool_call":
            out["steps"].append({"tool": event["tool"], "args": event["args"]})
        elif event["type"] == "request":
            out["request"] = event["request"]
        elif event["type"] == "done":
            out["seconds"] = event["seconds"]
    return out


def main():
    thread_id = str(uuid.uuid4())
    questions = sys.argv[1:] or [input("Savol: ")]
    for q in questions:
        print(f"\n>>> {q}")
        for event in stream_answer(q, thread_id):
            if event["type"] == "request":
                print(json.dumps(event["request"], ensure_ascii=False))
            elif event["type"] == "tool_call":
                print(f"  -> {event['tool']}({json.dumps(event['args'], ensure_ascii=False)})")
            elif event["type"] == "card":
                print(f"\n{event['markdown']}\n")
            elif event["type"] == "token":
                print(event["text"], end="", flush=True)
            elif event["type"] == "replace":
                print(f"\n  [guard] javob almashtirildi:\n{event['text']}")
            elif event["type"] == "retry":
                print(f"\n  [guard] javob rad etildi, qayta yozilmoqda: {event['reason'][:160]}")
            elif event["type"] == "done":
                print(f"\n({event['seconds']} s)")


if __name__ == "__main__":
    main()
