from langchain_ollama import ChatOllama

from app.config import settings

llm = ChatOllama(
    model=settings.llm_model,
    base_url=settings.ollama_base_url,
    temperature=0,
    num_ctx=8192,
    reasoning=False,
    repeat_penalty=1.1,
    num_predict=1024,
    keep_alive="5m",
)

fast_llm = ChatOllama(
    model=settings.llm_model,
    base_url=settings.ollama_base_url,
    temperature=0,
    num_ctx=8192,
    num_predict=320,
    reasoning=False,
    repeat_penalty=1.1,
    keep_alive="5m",
)


def warm_up() -> None:
    from app.embeddings import get_embedder
    try:
        fast_llm.invoke("ok", num_predict=1)
        get_embedder().embed_query("ok")
    except Exception:
        pass


if __name__ == "__main__":
    print(llm.invoke("Assalomu alaykum! O'zingizni qisqacha tanishtiring.").content)
