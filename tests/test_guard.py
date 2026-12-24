from langchain_core.messages import AIMessage, HumanMessage, ToolMessage

from app.agent.guard import FALLBACK, GUARD_TAG, GroundingGuard, numbers_in, redact

USER = HumanMessage("[reply language: Uzbek (Latin script); car: Chevrolet Gentra]\nGentra qancha?")
CALL = AIMessage("", tool_calls=[{"name": "market_stats", "args": {"model": "Gentra"}, "id": "1"}])
RESULT = ToolMessage('{"median": 8550.0, "n": 48}', tool_call_id="1", name="market_stats")
GOOD = AIMessage("Median 8 550 USD, 48 ta e'lon", id="good")
BAD = AIMessage("Median 8 550 USD, importda 12 340 USD", id="bad")


def run(messages):
    return GroundingGuard().after_model({"messages": messages}, None)


def test_number_parsing():
    assert numbers_in("14 500 USD, 576,950,000 so'm, 8.550 $, 29.4 mln, 7800.0, 2018, 2019") == {
        "14500", "576950000", "8550", "29", "7800", "2018", "2019"}


def test_grounded_answer_passes():
    assert run([USER, CALL, RESULT, GOOD]) is None


def test_invented_number_triggers_retry():
    out = run([USER, CALL, RESULT, BAD])
    assert out["jump_to"] == "model"
    assert out["messages"][0].content.startswith(GUARD_TAG)
    assert "12340" in out["messages"][0].content


def test_redacts_unsupported_sentences_after_retry():
    retry = HumanMessage(f"{GUARD_TAG} retry")
    long_bad = AIMessage("Median narx 8 550 USD, bazada 48 ta e'lon bor ekan. Importda 12 340 USD bo'ladi.",
                         id="bad")
    out = run([USER, CALL, RESULT, long_bad, retry, long_bad])
    text = out["messages"][0].content
    assert "8 550" in text and "12 340" not in text
    assert out["messages"][0].id == "bad"


def test_fallback_when_nothing_left():
    retry = HumanMessage(f"{GUARD_TAG} retry")
    only_bad = AIMessage("Importda 12 340 USD.", id="bad")
    out = run([USER, CALL, RESULT, only_bad, retry, only_bad])
    assert out["messages"][0].content == FALLBACK["uz"]


def test_redact_table_rows():
    table = "| Model | USD |\n|---|---|\n| Gentra | 9200 |\n| Corolla | 6500 |"
    assert "Corolla" not in redact(table, ["6500"]) and "Gentra" in redact(table, ["6500"])


def test_customs_without_landed_cost_is_rejected():
    user = HumanMessage("[reply language: Uzbek (Latin script); foreign market: KR]\nK5 olib kelsam?")
    search = AIMessage("", tool_calls=[{"name": "web_search", "args": {"query": "K5"}, "id": "w"}])
    found = ToolMessage("Kia K5 price 4352 USD, fee 65", tool_call_id="w", name="web_search")
    answer = AIMessage("Narx 4352 USD, utilizatsiya yig'imi 65 USD.", id="x")
    out = run([user, search, found, answer])
    assert out["jump_to"] == "model" and "landed_cost" in out["messages"][0].content
    retry = HumanMessage(f"{GUARD_TAG} retry")
    out = run([user, search, found, answer, retry, answer])
    assert out["messages"][0].content == FALLBACK["uz"]


def test_invented_percentages_are_flagged():
    from app.agent.guard import unsupported_numbers
    assert unsupported_numbers("15-20% arzonroq e'lonlarni qidiring", '{"median": 8550}') == ["15", "20"]
    assert unsupported_numbers("QQS 12%", '{"vat_pct": 12}') == []


def test_invented_car_names_are_flagged():
    from app.agent.guard import redact, unsupported_cars
    tools = '[{"make": "Chevrolet", "model": "Gentra", "median_usd": 9200}]'
    answer = "Chevrolet Gentra yaxshi tanlov. Toyota Corolla ham bor."
    assert unsupported_cars(answer, tools) == ["corolla", "toyota"]
    assert redact(answer, [], ["toyota", "corolla"]) == "Chevrolet Gentra yaxshi tanlov."


def test_usd_amount_written_as_som_is_flagged():
    from app.agent.guard import unsupported_numbers
    tools = '{"median": 7800.0}'
    assert unsupported_numbers("O'rtacha narx 7800 so'm", tools) == ["7800"]
    assert unsupported_numbers("O'rtacha narx 7800 USD", tools) == []
    assert unsupported_numbers("Jami 577 242 000 so'm", '{"total_uzs": 577242000}') == []
