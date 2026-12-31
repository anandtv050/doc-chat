from pipeline.config import MIN_SIMILARITY, TOP_K
from pipeline.embedding.embedder import embed_query
from pipeline.generation.llm import chat
from pipeline.retrieval.hybrid import hybrid_search
from pipeline.storage.pg_store import vector_search

import re

NOT_FOUND = "I couldn't find this in the document."

SYSTEM_PROMPT = """You answer questions using ONLY the context below.
Each context block starts with its page number, like [page 2].
Rules:
- If the answer is not in the context, reply exactly: I couldn't find this in the document.
- After each fact, cite the page like (page 2). For several pages write (page 15) (page 16), never ranges.
- Keep the answer short."""


def extract_pages(reply: str) -> list[int]:
    """(page 2), (pages 15-16), (pages 3, 5 and 7) പോലുള്ള എല്ലാ formats-ഉം പിടിക്കും."""
    pages = set()
    for group in re.findall(r"\(pages?\s+([\d,\s\-–and]+)\)", reply):
        for start, end in re.findall(r"(\d+)\s*[-–]\s*(\d+)", group):
            pages.update(range(int(start), int(end) + 1))
        pages.update(int(n) for n in re.findall(r"\d+", group))
    return sorted(pages)


def answer(conn, question: str, user_id: str, document_ids: list[str]) -> dict:
    # 1. Threshold: ഏറ്റവും അടുത്ത chunk പോലും ബന്ധമില്ലെങ്കിൽ LLM വിളിക്കില്ല
    top = vector_search(conn, embed_query(question), user_id, document_ids, top_k=1)
    if not top or top[0][3] < MIN_SIMILARITY:
        return {"answer": "I couldn't find this in the document.", "pages": [], "llm_called": False}

    # 2. Retrieve
    results = hybrid_search(conn, question, user_id, document_ids, top_k=TOP_K)
    context = "\n\n".join(f"[page {row[1]}]\n{row[2]}" for row, _ in results)

    called = chat(SYSTEM_PROMPT, f"Context:\n{context}\n\nQuestion: {question}")
    reply = called.text
    cited_pages = extract_pages(reply)
    if NOT_FOUND in reply:
        cited_pages = []
    return {
        "answer": reply,
        "pages": cited_pages,
        "top_score": round(top[0][3], 3),
        "llm_called": True,
        "usage": called,  # for the usage log; not sent to the client
    }