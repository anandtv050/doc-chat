import re

from pipeline.config import MIN_SIMILARITY
from pipeline.embedding.embedder import embed_query
from pipeline.generation.llm import chat
from pipeline.schemas import Chunk
from pipeline.storage.pg_store import vector_search

FIRST_CHUNKS = 5
TIMEOUT_SECONDS = 20  # the user is waiting: after this the document is ready without suggestions

PROMPT = """You are given the beginning of a document.
Write 8 short questions (at most 12 words each) that this text clearly answers.
Use the same words the text uses. Ask about specific facts, not "what is this document about".
One question per line. No numbering, no other text."""


def suggest_questions(conn, chunks: list[Chunk], user_id: str, document_id: str) -> list[str]:
    """Up to 3 questions the document can answer. One LLM call."""
    reply = chat(PROMPT, "\n\n".join(c.text for c in chunks[:FIRST_CHUNKS]), timeout=TIMEOUT_SECONDS)
    lines = [re.sub(r"^\s*(\d+[.)]|[-*•])\s*", "", line).strip() for line in reply.splitlines()]

    # answer() refuses questions below MIN_SIMILARITY, so only offer ones that pass it:
    # a suggestion must not use up the free question on "not found".
    scored = []
    for question in dict.fromkeys(line for line in lines if line.endswith("?")):
        top = vector_search(conn, embed_query(question), user_id, [document_id], top_k=1)
        if top and top[0][3] >= MIN_SIMILARITY:
            scored.append((top[0][3], question))
    return [question for _, question in sorted(scored, reverse=True)[:3]]
