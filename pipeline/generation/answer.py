from pipeline.config import MIN_SIMILARITY, TOP_K
from pipeline.embedding.embedder import embed_query
from pipeline.generation.llm import chat
from pipeline.generation.overview import PROMPT as OVERVIEW_PROMPT, is_overview, overview_passages
from pipeline.generation.safety import NOT_FOUND, RULES, escape, is_not_found, wrap
from pipeline.retrieval.hybrid import answer_sources, rank_chunks
from pipeline.storage.pg_store import vector_search

import re

SYSTEM_PROMPT = f"""You answer questions using ONLY the document excerpts below.
Each excerpt is in a <document page="N"> tag that gives its page number.
Rules:
- If the answer is not in the excerpts, reply exactly: {NOT_FOUND}
- After each fact, cite the page like (page 2). For several pages write (page 15) (page 16), never ranges.
- Keep the answer short.

{RULES}"""


def extract_pages(reply: str, allowed: set[int]) -> list[int]:
    """(page 2), (pages 15-16), (pages 3, 5 and 7) പോലുള്ള എല്ലാ formats-ഉം പിടിക്കും."""
    pages = set()
    for group in re.findall(r"\(pages?\s+([\d,\s\-–and]+)\)", reply):
        for start, end in re.findall(r"(\d+)\s*[-–]\s*(\d+)", group):
            pages.update(page for page in allowed if int(start) <= page <= int(end))
        pages.update(int(n) for n in re.findall(r"\d+", group))
    # A citation of a page the model was never shown is made up (or planted): drop it.
    return sorted(pages & allowed)


def answer(conn, question: str, user_id: str, document_ids: list[str]) -> dict:
    if is_overview(question):
        passages = overview_passages(conn, user_id, document_ids)
        if passages:
            return ask_model(OVERVIEW_PROMPT, question, passages, top_score=None,
                             sources=answer_sources(passages, used=len(passages)))

    # 1. Threshold: ഏറ്റവും അടുത്ത chunk പോലും ബന്ധമില്ലെങ്കിൽ LLM വിളിക്കില്ല
    top = vector_search(conn, embed_query(question), user_id, document_ids, top_k=1)
    if not top or top[0][3] < MIN_SIMILARITY:
        # Nothing is sent to the LLM; record what came closest, so a bad "not found" can be checked.
        ranked = rank_chunks(conn, question, user_id, document_ids)
        return {"answer": NOT_FOUND, "pages": [], "llm_called": False,
                "top_score": round(top[0][3], 3) if top else None,
                "sources": answer_sources(ranked, used=0)}

    # 2. Retrieve
    ranked = rank_chunks(conn, question, user_id, document_ids)
    return ask_model(SYSTEM_PROMPT, question, ranked[:TOP_K], top_score=round(top[0][3], 3),
                     sources=answer_sources(ranked, used=TOP_K))


def ask_model(prompt: str, question: str, passages: list[dict], top_score, sources: list[dict]) -> dict:
    context = wrap((c["row"][1], c["row"][2]) for c in passages)

    called = chat(prompt, f"{context}\n\nQuestion: {escape(question)}")
    reply = called.text
    cited_pages = [] if is_not_found(reply) else extract_pages(reply, {c["row"][1] for c in passages})
    return {
        "answer": reply,
        "pages": cited_pages,
        "top_score": top_score,
        "llm_called": True,
        "usage": called,  # for the usage log; not sent to the client
        "sources": sources,  # recorded; not sent to the client
    }