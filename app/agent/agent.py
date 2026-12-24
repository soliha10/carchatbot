import json
import sys
import time
import uuid
from collections.abc import Iterator
from datetime import date
from functools import lru_cache

from langchain.agents import create_agent
from langchain_core.messages import AIMessage, AIMessageChunk, HumanMessage, ToolMessage
from langgraph.checkpoint.memory import InMemorySaver

from app.agent.guard import GUARD_TAG, GroundingGuard
from app.agent.prompts import SYSTEM_PROMPT
from app.context import CarContext
from app.agent.rewriter import parse_request
from app.llm import llm
from app.tools.fx import fx_rate
from app.tools.knowledge import hybrid_search, knowledge_search
from app.tools.listings import search_listings
from app.tools.market import budget_options, landed_cost, market_stats
from app.tools.web import fetch_page, web_search

TOOLS = [market_stats, search_listings, budget_options, landed_cost, fx_rate,
         knowledge_search, web_search, fetch_page]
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


@lru_cache
def get_agent():
    return create_agent(llm, tools=TOOLS,
                        system_prompt=SYSTEM_PROMPT.format(today=date.today().isoformat()),
                        middleware=[GroundingGuard()], context_schema=CarContext,
                        checkpointer=InMemorySaver())


def stream_answer(user_text: str, thread_id: str) -> Iterator[dict]:
    started = time.perf_counter()
    request = parse_request(user_text)
    yield {"type": "request", "request": request.model_dump(exclude_none=True)}
    config = {"configurable": {"thread_id": thread_id}, "recursion_limit": RECURSION_LIMIT}
    content = f"{request.hint()}\n{user_text}"
    if request.intent == "advice":
        query = f"{request.make or ''} {request.model or ''} {user_text}".strip()
        yield {"type": "tool_call", "tool": "knowledge_search", "args": {"query": query}}
        try:
            hits = hybrid_search(query, k=3)
        except Exception:
            hits = []
        yield {"type": "tool_result", "tool": "knowledge_search", "content": json.dumps(hits, ensure_ascii=False)}
        if hits:
            context = "\n\n".join(f"Source: {h['source']}\n{h['content']}" for h in hits)
            content += ("\n\n[knowledge base results — answer from these, cite the source names]\n"
                        f"{context}")
    message = {"role": "user", "content": content}
    try:
        context = CarContext(make=request.make, model=request.model, language=request.language)
        for mode, data in get_agent().stream({"messages": [message]}, config=config, context=context,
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
