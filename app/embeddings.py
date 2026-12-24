from functools import lru_cache

from langchain_ollama import OllamaEmbeddings

from app.config import settings


@lru_cache
def get_embedder() -> OllamaEmbeddings:
    return OllamaEmbeddings(model=settings.embed_model, base_url=settings.ollama_base_url,
                            keep_alive=1800)


def to_pgvector(vec: list[float]) -> str:
    return "[" + ",".join(f"{x:.6f}" for x in vec) + "]"
