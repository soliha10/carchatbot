from langchain_core.tools import tool

from app.db import get_pool
from app.embeddings import get_embedder, to_pgvector

HYBRID_SQL = """
WITH v AS (
  SELECT id, row_number() OVER (ORDER BY embedding <=> %(qvec)s::vector) AS r
  FROM chunks
  ORDER BY embedding <=> %(qvec)s::vector
  LIMIT 30
), t AS (
  SELECT id, row_number() OVER (ORDER BY ts_rank(tsv, q) DESC) AS r
  FROM chunks, plainto_tsquery('simple', %(qtext)s) q
  WHERE tsv @@ q
  ORDER BY ts_rank(tsv, q) DESC
  LIMIT 30
)
SELECT c.content, d.title, d.url,
       COALESCE(1.0 / (60 + v.r), 0) + COALESCE(1.0 / (60 + t.r), 0) AS score
FROM chunks c
JOIN documents d ON d.id = c.document_id
LEFT JOIN v ON v.id = c.id
LEFT JOIN t ON t.id = c.id
WHERE v.id IS NOT NULL OR t.id IS NOT NULL
ORDER BY score DESC
LIMIT %(k)s
"""


def hybrid_search(query: str, k: int = 4) -> list[dict]:
    qvec = to_pgvector(get_embedder().embed_query(query))
    with get_pool().connection() as conn:
        rows = conn.execute(HYBRID_SQL, {"qvec": qvec, "qtext": query, "k": k}).fetchall()
    return [{"source": r["url"] or f"CarBot bilimlar bazasi: {r['title']}", "content": r["content"]}
            for r in rows]


@tool(description=(
    "Bilimlar bazasidan qidiradi: mashhur modellarning kuchli va zaif tomonlari, ishlatilgan "
    "mashinani tekshirish, gaz ballon, elektromobillar, bojxona to'lovlari tushuntirishi, "
    "xorijdan olib kelish jarayoni, byudjetga qarab tanlash. Narx statistikasi uchun emas."
))
def knowledge_search(query: str) -> list[dict]:
    return hybrid_search(query)
