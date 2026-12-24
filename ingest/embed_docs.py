import re

from psycopg.types.json import Jsonb

from app.db import get_pool
from app.embeddings import get_embedder, to_pgvector
from ingest.common import SEED_DIR

DOCS_DIR = SEED_DIR / "docs"
MAX_CHARS = 900
SOURCE_RE = re.compile(r"^Manba:\s*(\S+)\s*$", re.M)


def parse_doc(text: str) -> tuple[str, str | None, list[str]]:
    lines = text.strip().splitlines()
    title = lines[0].lstrip("# ").strip()
    body = "\n".join(lines[1:])
    m = SOURCE_RE.search(body)
    url = m.group(1) if m else None
    body = SOURCE_RE.sub("", body)
    paragraphs = [p.strip() for p in re.split(r"\n\s*\n", body) if p.strip()]
    return title, url, paragraphs


def chunk_paragraphs(paragraphs: list[str], max_chars: int = MAX_CHARS) -> list[str]:
    chunks, current = [], []
    for p in paragraphs:
        if current and len("\n\n".join(current + [p])) > max_chars:
            chunks.append("\n\n".join(current))
            current = [current[-1]] if len(current[-1]) < max_chars // 3 else []
        current.append(p)
    if current:
        chunks.append("\n\n".join(current))
    return chunks


def main():
    embedder = get_embedder()
    paths = sorted(DOCS_DIR.glob("*.md"))
    total = 0
    with get_pool().connection() as conn:
        conn.execute("DELETE FROM documents WHERE kind = 'guide'")
        for path in paths:
            title, url, paragraphs = parse_doc(path.read_text(encoding="utf-8"))
            chunks = chunk_paragraphs(paragraphs)
            vectors = embedder.embed_documents([f"{title}\n\n{c}" for c in chunks])
            doc_id = conn.execute(
                "INSERT INTO documents (kind, title, url, lang) VALUES ('guide', %s, %s, 'uz') RETURNING id",
                (title, url),
            ).fetchone()["id"]
            for i, (chunk, vec) in enumerate(zip(chunks, vectors)):
                conn.execute(
                    """INSERT INTO chunks (document_id, content, metadata, embedding)
                       VALUES (%s, %s, %s, %s::vector)""",
                    (doc_id, chunk, Jsonb({"file": path.name, "part": i}), to_pgvector(vec)),
                )
            total += len(chunks)
            print(f"  {path.name}: {len(chunks)} bo'lak")
    print(f"Tayyor: {len(paths)} hujjat, {total} bo'lak")


if __name__ == "__main__":
    main()
