import json
import uuid

import gradio as gr

from app.agent.agent import stream_answer
from app.config import settings

TOOL_TITLES = {
    "market_stats": "Lokal bozor statistikasi",
    "search_listings": "E'lonlarni qidirish",
    "budget_options": "Byudjet bo'yicha modellar",
    "landed_cost": "Olib kelish narxi",
    "fx_rate": "Valyuta kursi (CBU)",
    "knowledge_search": "Bilimlar bazasi",
    "web_search": "Internetdan qidirish",
    "fetch_page": "Sahifani o'qish",
}

EXAMPLES = [
    "2018–2020 Chevrolet Gentra avtomat o'rtacha qancha turadi?",
    "Koreyadan 2023 yilgi Malibu 25 000 dollarga olib kelsam, 1.5 turbo, shu yerdan olgandan arzonroqmi?",
    "Сколько будет стоить Hyundai Sonata 2021 из Кореи за 18 000 000 вон, двигатель 2.0?",
    "Cobalt yaxshimi, kamchiliklari nima?",
    "Toshkentda 12 000$ gacha 2020 yilgi Cobalt e'lonlarini ko'rsat",
    "What should I check before buying a used car with a gas cylinder?",
]


def pretty(value) -> str:
    try:
        data = json.loads(value) if isinstance(value, str) else value
        return json.dumps(data, ensure_ascii=False, indent=1)[:1500]
    except (TypeError, ValueError):
        return str(value)[:1500]


def chat(message: str, history: list, session_id: str):
    steps: list[gr.ChatMessage] = []
    pending: dict[str, gr.ChatMessage] = {}
    answer = gr.ChatMessage(role="assistant", content="")
    for event in stream_answer(message, thread_id=session_id):
        if event["type"] == "tool_call":
            step = gr.ChatMessage(
                role="assistant",
                content=f"```json\n{pretty(event['args'])}\n```",
                metadata={"title": f"🔧 {TOOL_TITLES.get(event['tool'], event['tool'])}", "status": "pending"},
            )
            pending[event["tool"]] = step
            steps.append(step)
        elif event["type"] == "tool_result":
            step = pending.pop(event["tool"], None)
            if step is not None:
                step.content += f"\n**Natija:**\n```json\n{pretty(event['content'])}\n```"
                step.metadata["status"] = "done"
        elif event["type"] == "token":
            answer.content += event["text"]
        elif event["type"] == "replace":
            answer.content = event["text"]
        elif event["type"] == "retry":
            answer.content = ""
            steps.append(gr.ChatMessage(
                role="assistant", content=event["reason"],
                metadata={"title": "🛡️ Tekshiruv: javob qayta yozilmoqda", "status": "done"},
            ))
        elif event["type"] == "done":
            answer.content += f"\n\n<sub>⏱ {event['seconds']} s · {settings.llm_model}</sub>"
        yield [*steps, answer] if answer.content else steps


with gr.Blocks(title="CarBot") as demo:
    session_id = gr.State(lambda: str(uuid.uuid4()))
    gr.Markdown(
        "# 🚗 CarBot\n"
        "O'zbekiston avtomobil bozori bo'yicha AI agent: lokal narxlar (OLX.uz, Avtoelon.uz), "
        "xorijdan olib kelish narxi, modellar bo'yicha maslahat.\n\n"
        "<sub>Bojxona hisobi taxminiy. Lokal model 8 GB RAM'da javob berishi 30–90 soniya oladi.</sub>"
    )
    gr.ChatInterface(
        fn=chat,
        additional_inputs=[session_id],
        examples=[[q] for q in EXAMPLES],
        chatbot=gr.Chatbot(height=560, show_label=False),
        textbox=gr.Textbox(placeholder="Savolingizni yozing...", scale=7),
        fill_height=True,
    )


if __name__ == "__main__":
    demo.launch(server_name="127.0.0.1", server_port=7860)
