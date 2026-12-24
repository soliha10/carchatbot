import json
import re
from typing import Any

from langchain.agents.middleware import AgentMiddleware, hook_config
from langchain_core.messages import AIMessage, HumanMessage, ToolMessage

GUARD_TAG = "[guard]"
MAX_RETRIES = 1
MIN_KEPT_CHARS = 30
CUSTOMS_RE = re.compile(
    r"utilizatsiya|bojxona boji|\bboj\b|qqs|пошлин|утилизац|ндс|растаможк|customs duty|\bvat\b|utilization fee",
    re.I,
)
MIN_CHECKED = 100
NUMBER_RE = re.compile(r"\d{1,3}(?:[ ,.'\u00a0\u202f]\d{3})+(?!\d)|\d+(?:\.\d+)?")


def numbers_in(text: str) -> set[str]:
    found = set()
    for raw in NUMBER_RE.findall(text):
        if re.fullmatch(r"\d+\.\d{1,2}", raw):
            found.add(raw.split(".")[0])
        else:
            found.add(re.sub(r"\D", "", raw))
    return found


def current_turn(messages: list) -> tuple[HumanMessage | None, list]:
    for i in range(len(messages) - 1, -1, -1):
        m = messages[i]
        if isinstance(m, HumanMessage) and not str(m.content).startswith(GUARD_TAG):
            return m, messages[i + 1:]
    return None, messages


def unsupported_numbers(answer: str, allowed_text: str) -> list[str]:
    allowed = numbers_in(allowed_text)
    bad = []
    for n in numbers_in(answer):
        if n.isdigit() and int(n) >= MIN_CHECKED and n not in allowed:
            bad.append(n)
    return sorted(bad)


def redact(answer: str, bad: list[str]) -> str:
    bad_set = set(bad)

    def clean(fragment: str) -> bool:
        return not (numbers_in(fragment) & bad_set)

    kept = []
    for line in answer.splitlines():
        if line.lstrip().startswith("|"):
            if clean(line):
                kept.append(line)
            continue
        sentences = re.split(r"(?<=[.!?])\s+", line)
        kept.append(" ".join(x for x in sentences if clean(x)))
    return re.sub(r"\n{3,}", "\n\n", "\n".join(kept)).strip()


FALLBACK = {
    "uz": "Kechirasiz, bu savolga ishonchli manbaga tayangan raqamlar bilan javob bera olmadim. "
          "Model, yil va (xorijiy bozor bo'lsa) u yerdagi narxni aniq yozib, qayta so'rang.",
    "ru": "Извините, не удалось ответить с цифрами из надёжных источников. "
          "Уточните модель, год и (для зарубежного рынка) цену там, и спросите ещё раз.",
    "en": "Sorry, I could not answer with numbers backed by reliable sources. "
          "Please specify the model, year and (for a foreign market) the price there, and ask again.",
}


def reply_language(user_text: str) -> str:
    if "Russian" in user_text[:120]:
        return "ru"
    if "English" in user_text[:120]:
        return "en"
    return "uz"


class GroundingGuard(AgentMiddleware):
    @hook_config(can_jump_to=["model"])
    def after_model(self, state: dict, runtime: Any) -> dict | None:
        messages = state["messages"]
        last = messages[-1]
        if not isinstance(last, AIMessage) or last.tool_calls:
            return None
        user, turn = current_turn(messages)
        if user is None:
            return None
        tool_text = " ".join(str(m.content) for m in turn if isinstance(m, ToolMessage))
        args_text = " ".join(json.dumps(c["args"]) for m in turn if isinstance(m, AIMessage) for c in m.tool_calls)
        bad = unsupported_numbers(str(last.content), f"{user.content} {tool_text} {args_text}")
        called = {c["name"] for m in turn if isinstance(m, AIMessage) for c in m.tool_calls}
        invented_customs = ("foreign market:" in str(user.content) and "landed_cost" not in called
                            and bool(CUSTOMS_RE.search(str(last.content))))
        if not bad and not invented_customs:
            return None

        retries = sum(1 for m in turn if isinstance(m, HumanMessage) and str(m.content).startswith(GUARD_TAG))
        if retries >= MAX_RETRIES:
            if invented_customs:
                return {"messages": [AIMessage(id=last.id, content=FALLBACK[reply_language(str(user.content))])]}
            text = redact(str(last.content), bad)
            if len(text) < MIN_KEPT_CHARS:
                text = FALLBACK[reply_language(str(user.content))]
            return {"messages": [AIMessage(id=last.id, content=text)]}
        problems = []
        if invented_customs:
            problems.append("You described customs costs without calling landed_cost. Call landed_cost with "
                            "the foreign price and its URL as price_source, or ask the user for the price.")
        if bad:
            problems.append(f"These numbers are not in any tool result: {', '.join(bad)}. Remove them or get "
                            "them from a tool (for a foreign price use web_search; if no price is found, say "
                            "so and ask the user).")
        note = (f"{GUARD_TAG} Your answer was not shown to the user. " + " ".join(problems) +
                " Never estimate or compute numbers yourself. Then write the final answer again, "
                "in the same language, without mentioning this check.")
        return {"messages": [HumanMessage(content=note)], "jump_to": "model"}
