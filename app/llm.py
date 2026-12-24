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
    keep_alive="30m",
)

if __name__ == "__main__":
    print(llm.invoke("Assalomu alaykum! O'zingizni qisqacha tanishtiring.").content)
