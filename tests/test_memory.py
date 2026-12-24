from app.agent.memory import clean_output, forget, history, last_user_message, remember
from app.agent.rewriter import apply_followup, parse_request


def test_internal_hints_are_removed():
    text = "[hint]Uzbek (Latin script); city: Toshkent\nMen sizga yordam beraman."
    assert clean_output(text) == "Men sizga yordam beraman."
    assert clean_output("[reply language: Uzbek]\nSalom") == "Salom"


def test_mixed_script_words_are_fixed():
    assert clean_output("Toшкentda yashayotganingiz uchun") == "Toshkentda yashayotganingiz uchun"
    assert clean_output("Москва va Toshkent") == "Москва va Toshkent"


def test_memory_keeps_text_without_tables():
    forget("t1")
    remember("t1", "user", "Cobalt qancha?")
    remember("t1", "assistant", "O'rtacha 7 800 $.\n\n#### Lokal bozor narxi\n| a | b |\n|---|---|")
    assert history("t1") == [{"role": "user", "content": "Cobalt qancha?"},
                             {"role": "assistant", "content": "O'rtacha 7 800 $."}]
    assert last_user_message("t1") == "Cobalt qancha?"
    forget("t1")
    assert history("t1") == []


def test_personal_detail_continues_advice_topic():
    first = parse_request("elektromobil xarajatlari benzinli mashinadan arzonmi")
    reply = apply_followup(parse_request("men toshkentda yashayman"), first, "men toshkentda yashayman")
    assert first.intent == "advice" and reply.intent == "advice" and reply.followup
