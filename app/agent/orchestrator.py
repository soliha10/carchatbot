import json
import time
from datetime import date
from typing import Annotated, Literal, TypedDict

from langgraph.config import get_stream_writer
from langgraph.graph import END, START, StateGraph
from pydantic import BaseModel, Field

from app.agent.cards import image_card, render_card
from app.agent.guard import FALLBACK, redact, unsupported_cars, unsupported_numbers
from app.agent.prompts import WRITER_PROMPT
from app.agent.rewriter import LANGUAGE_NAMES, Request
from app.agent.summaries import summarize
from app.agent.price_extract import extract_price
from app.llm import fast_llm
from app.tools.knowledge import hybrid_search
from app.tools.listings import search_listings
from app.tools.market import budget_options, landed_cost, market_stats, region_prices, to_usd
from app.tools.finder import car_finder
from app.tools.images import car_image
from app.tools.web import web_search

COUNTRY_NAMES = {"KR": "South Korea", "CN": "China", "AE": "UAE Dubai", "DE": "Germany", "US": "USA", "JP": "Japan"}
COUNTRY_SITES = {"KR": "encar", "CN": "dongchedi", "AE": "dubizzle", "DE": "mobile.de", "US": "cars.com", "JP": ""}
ORCHESTRATED = {"price", "listings", "budget", "import", "advice", "find", "regions"}


def merge(a: dict, b: dict) -> dict:
    return {**a, **b}


class State(TypedDict):
    request: dict
    user_text: str
    history: list
    previous_question: str | None
    results: Annotated[dict, merge]


class ForeignPrice(BaseModel):
    price: float | None = Field(None, description="Asking price as written in the text, a plain number")
    currency: Literal["USD", "KRW", "CNY", "AED", "EUR", "JPY"] | None = None
    url: str | None = Field(None, description="URL of the search result that contains the price")


def emit(event: dict) -> None:
    get_stream_writer()(event)


def run_tool(agent: str, tool, args: dict, language: str):
    emit({"type": "tool_call", "tool": tool.name, "args": args, "agent": agent})
    try:
        data = tool.invoke(args)
    except Exception as e:
        data = {"error": type(e).__name__}
    content = json.dumps(data, ensure_ascii=False, default=str)
    emit({"type": "tool_result", "tool": tool.name, "content": content, "agent": agent})
    if card := render_card(tool.name, content, language):
        emit({"type": "card", "tool": tool.name, "markdown": card})
    return data


def agent_span(name: str):
    def decorator(fn):
        def wrapper(state: State) -> dict:
            started = time.perf_counter()
            emit({"type": "agent", "agent": name, "status": "start"})
            try:
                return fn(state)
            finally:
                emit({"type": "agent", "agent": name, "status": "done",
                      "seconds": round(time.perf_counter() - started, 1)})
        return wrapper
    return decorator


def clean(args: dict) -> dict:
    return {k: v for k, v in args.items() if v not in (None, "")}


@agent_span("local")
def local_agent(state: State) -> dict:
    r = Request(**state["request"])
    if r.intent == "budget":
        data = run_tool("local", budget_options, clean({"max_price_usd": r.budget_usd, "year_from": r.year_from}),
                        r.language)
        return {"results": {"budget": data}}
    base = clean({"model": r.model, "make": r.make, "year_from": r.year_from, "year_to": r.year_to,
                  "transmission": r.transmission, "city": r.city})
    if r.intent == "regions":
        args = clean({k: v for k, v in base.items() if k != "city"})
        return {"results": {"regions": run_tool("local", region_prices, args, r.language)}}
    if r.intent == "listings":
        data = run_tool("local", search_listings, {**base, "max_price_usd": r.budget_usd, "limit": 8}
                        if r.budget_usd else {**base, "limit": 8}, r.language)
        return {"results": {"listings": data}}
    data = run_tool("local", market_stats, base, r.language)
    return {"results": {"market": data}}


@agent_span("finder")
def finder_agent(state: State) -> dict:
    r = Request(**state["request"])
    args = clean({"max_price_usd": r.budget_usd, "year_from": r.year_from, "year_to": r.year_to,
                  "transmission": r.transmission, "fuel": r.fuel, "body_type": r.body_type, "city": r.city,
                  "max_mileage_km": r.max_mileage_km})
    return {"results": {"finder": run_tool("finder", car_finder, args, r.language)}}


@agent_span("knowledge")
def knowledge_agent(state: State) -> dict:
    r = Request(**state["request"])
    query = " ".join(x for x in (r.make, r.model, state.get("previous_question"), state["user_text"]) if x)
    emit({"type": "tool_call", "tool": "knowledge_search", "args": {"query": query}, "agent": "knowledge"})
    try:
        hits = hybrid_search(query, k=3)
    except Exception:
        hits = []
    emit({"type": "tool_result", "tool": "knowledge_search", "content": json.dumps(hits, ensure_ascii=False),
          "agent": "knowledge"})
    return {"results": {"knowledge": hits}}


def find_price_in_results(results: list[dict], r: Request) -> dict | None:
    text = "\n".join(f"[{i}] {x.get('title')}\nURL: {x.get('url')}\n{x.get('snippet')}" for i, x in enumerate(results))
    prompt = (f"Find the asking price of a {r.year_from or ''} {r.make or ''} {r.model} in "
              f"{COUNTRY_NAMES.get(r.from_country, r.from_country)} in these search results. "
              "Copy the number exactly as written. If there is no clear price for this car, return nulls.\n\n" + text)
    try:
        found = fast_llm.with_structured_output(ForeignPrice).invoke(prompt)
    except Exception:
        return None
    if not found.price or not found.currency or not found.url:
        return None
    digits = str(int(found.price))
    if digits not in "".join(ch for ch in text if ch.isdigit()):
        return None
    return {"price": found.price, "currency": found.currency, "url": found.url}


@agent_span("web")
def web_agent(state: State) -> dict:
    r = Request(**state["request"])
    car = " ".join(str(x) for x in (r.make, r.model, r.year_from) if x)
    queries = [f"{car} price {COUNTRY_NAMES.get(r.from_country, '')}",
               f"{car} {COUNTRY_SITES.get(r.from_country, '')} used price"]
    results: list[dict] = []
    for query in queries:
        batch = run_tool("web", web_search, {"query": query.strip(), "max_results": 8}, r.language)
        if isinstance(batch, list):
            results += [x for x in batch if x.get("url") not in {y.get("url") for y in results}]
        found = extract_price(results, r.model, r.from_country, to_usd)
        if found:
            return {"results": {"web": found}}
    found = find_price_in_results(results[:8], r) if results else None
    return {"results": {"web": found or {"error": "price_not_found"}}}


@agent_span("compare")
def compare_agent(state: State) -> dict:
    r = Request(**state["request"])
    web = state["results"].get("web") or {}
    price, currency, source = r.foreign_price, r.foreign_currency, "user"
    if not price and web.get("price"):
        price, currency, source = web["price"], web["currency"], web["url"]
    missing = [name for name, ok in (("price", price), ("year", r.year_from),
                                     ("engine_cc", r.engine_cc or r.fuel == "ev")) if not ok]
    if missing:
        return {"results": {"compare": {"error": "missing", "missing": missing}}}
    args = clean({"price": price, "currency": currency, "year": r.year_from, "price_source": source,
                  "engine_cc": r.engine_cc, "fuel": r.fuel or "petrol", "from_country": r.from_country,
                  "shipping_usd": r.shipping_usd, "model": r.model, "make": r.make})
    data = run_tool("compare", landed_cost, args, r.language)
    if isinstance(data, dict) and "yetkazish" in str(data.get("error", "")):
        data = {"error": "missing", "missing": ["shipping"]}
    return {"results": {"compare": data}}


def compact_facts(results: dict) -> dict:
    facts = {}
    if m := results.get("market"):
        facts["local_market"] = {k: m.get(k) for k in ("n", "median", "p25", "p75", "min", "max", "years", "city",
                                                       "make", "model", "note_code", "warning_code") if m.get(k)}
    if isinstance(listings := results.get("listings"), list):
        facts["listings"] = {"count": len(listings), "cheapest": [
            {k: x.get(k) for k in ("make", "model", "year", "price_usd", "city", "mileage_km")} for x in listings[:3]]}
    if isinstance(budget := results.get("budget"), list):
        facts["budget_models"] = [{k: x.get(k) for k in ("make", "model", "median_usd", "n")} for x in budget[:6]]
    if c := results.get("compare"):
        facts["import"] = c if c.get("error") else {
            "total_usd": c.get("total_usd"), "total_uzs": c.get("total_uzs"),
            "local_median_usd": (c.get("local_uzbekistan") or {}).get("median"),
            "difference_usd": c.get("difference_usd"), "cheaper": c.get("cheaper"), "verdict": c.get("verdict"),
            "car_age_years": c.get("car_age_years")}
    if w := results.get("web"):
        facts["foreign_price_search"] = w
    if hits := results.get("knowledge"):
        facts["knowledge"] = [{"source": h["source"], "text": h["content"][:550]} for h in hits[:2]]
    return facts


@agent_span("writer")
def writer_agent(state: State) -> dict:
    r = Request(**state["request"])
    derived: list[str] = []
    if summary := summarize(r, state["results"], r.language, derived):
        emit({"type": "tool_result", "tool": "summary", "content": " ".join(derived), "agent": "writer"})
        emit({"type": "token", "text": summary})
        return {"results": {"answer": summary}}
    facts = compact_facts(state["results"])
    facts_json = json.dumps(facts, ensure_ascii=False, default=str)
    prompt = WRITER_PROMPT.format(language=LANGUAGE_NAMES[r.language], intent=r.intent, today=date.today().isoformat())
    past = [(m["role"], m["content"]) for m in state.get("history") or []][-6:]
    messages = [("system", prompt), *past, ("user", f"QUESTION: {state['user_text']}\n\nFACTS: {facts_json}")]
    allowed = f"{state['user_text']} {facts_json}"
    text = ""
    for attempt in range(2):
        try:
            text = str(fast_llm.invoke(messages).content).strip()
        except Exception:
            text = ""
            break
        bad = unsupported_numbers(text, allowed)
        cars = unsupported_cars(text, allowed)
        if not bad and not cars:
            break
        emit({"type": "retry", "reason": f"unsupported: {bad + cars}"})
        if attempt == 0:
            messages += [("assistant", text), ("user", f"These are not in FACTS: {', '.join(bad + cars)}. "
                                                       "Rewrite without them. Use only FACTS.")]
        else:
            text = redact(text, bad, cars)
    if len(text) < 20:
        text = FALLBACK[r.language]
    emit({"type": "token", "text": text})
    return {"results": {"answer": text}}


def dispatch(state: State) -> list[str]:
    r = Request(**state["request"])
    if r.intent == "import":
        return ["compare"] if r.foreign_price else ["web"]
    if r.intent == "advice":
        return ["knowledge"]
    if r.intent == "find":
        return ["finder"]
    return ["local"]


def build_graph():
    graph = StateGraph(State)
    graph.add_node("local", local_agent)
    graph.add_node("finder", finder_agent)
    graph.add_node("knowledge", knowledge_agent)
    graph.add_node("web", web_agent)
    graph.add_node("compare", compare_agent)
    graph.add_node("writer", writer_agent)
    graph.add_conditional_edges(START, dispatch, ["local", "finder", "knowledge", "web", "compare"])
    graph.add_edge("finder", "writer")
    graph.add_edge("web", "compare")
    graph.add_edge("compare", "writer")
    graph.add_edge("local", "writer")
    graph.add_edge("knowledge", "writer")
    graph.add_edge("writer", END)
    return graph.compile()


GRAPH = build_graph()


def can_orchestrate(request: Request) -> bool:
    if request.intent == "budget":
        return bool(request.budget_usd)
    if request.intent in ("advice", "find"):
        return True
    return request.intent in ORCHESTRATED and bool(request.model)


def run(request: Request, user_text: str, past: list | None = None, previous_question: str | None = None):
    state = {"request": request.model_dump(), "user_text": user_text, "history": past or [],
             "previous_question": previous_question, "results": {}}
    if request.model and request.intent in ("price", "listings", "import", "advice", "regions"):
        if image := car_image(request.make, request.model):
            yield {"type": "card", "tool": "image", "markdown": image_card(image, request.language), "position": "top"}
    for event in GRAPH.stream(state, stream_mode="custom"):
        yield event
