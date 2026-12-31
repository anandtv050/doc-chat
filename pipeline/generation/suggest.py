import json
import re

from pipeline.config import MIN_SIMILARITY
from pipeline.embedding.embedder import embed_query
from pipeline.generation.llm import chat
from pipeline.generation.safety import RULES, wrap
from pipeline.schemas import Chunk
from pipeline.storage.pg_store import vector_search

SAMPLE_CHUNKS = 9
MAX_WORDS = 12
MAX_CHARS = 90
TIMEOUT_SECONDS = 20  # the user is waiting: after this the document is ready without suggestions

PROMPT = """You are given excerpts from different parts of one document.
Write 6 questions that a regular reader of this document would really want to ask.
Each question must:
- be practical: about what the reader can do, gets, or must know (not titles, authors, dates of the
  document or who signed it),
- be short (12 words or fewer), natural and grammatically correct,
- be open (What, How, When, Who...), not a yes/no question,
- be clearly answered by the excerpts, using the document's own words.
Reply with JSON only, best question first: {"questions": ["...?"]}

""" + RULES

# Pages that describe the document rather than tell the reader something.
TITLE_OR_SIGNATURE_MAX_CHARS = 300
CONTENTS = re.compile(r"table of contents|(\.\s?){6,}\s*\d+", re.I)
LETTER = re.compile(r"^\s*dear\b|\bsincerely\b", re.I | re.M)
SIGNATURE = re.compile(r"\bsignature\b|\bsigned\s*:|_{8,}", re.I)


def is_front_or_back_matter(text: str) -> bool:
    """Title, contents, cover letter and signature pages."""
    return (len(text) < TITLE_OR_SIGNATURE_MAX_CHARS
            or any(pattern.search(text) for pattern in (CONTENTS, LETTER, SIGNATURE)))


def sample_chunks(chunks: list[Chunk], count: int = SAMPLE_CHUNKS) -> list[Chunk]:
    """Up to `count` chunks, evenly spread over the pages worth asking about."""
    page_text = {}
    for chunk in chunks:
        page_text[chunk.page_number] = page_text.get(chunk.page_number, "") + chunk.text
    skip = {page for page, text in page_text.items() if is_front_or_back_matter(text)}
    useful = [c for c in chunks if c.page_number not in skip] or chunks  # a short document
    if len(useful) <= count:
        return useful
    # The middle of each of `count` equal slices.
    return [useful[int((i + 0.5) * len(useful) / count)] for i in range(count)]


def parse_questions(reply: str) -> list[str]:
    """The questions from the JSON reply (with or without a code fence) that are short enough."""
    found = re.search(r"\{.*\}", reply, re.S)
    questions = json.loads(found.group())["questions"] if found else []
    clean = [q.strip() for q in questions if isinstance(q, str)]
    return [q for q in dict.fromkeys(clean)
            if q.endswith("?") and len(q) <= MAX_CHARS and len(q.split()) <= MAX_WORDS]


def suggest_questions(conn, chunks: list[Chunk], user_id: str, document_id: str, on_reply=None) -> list[str]:
    """Up to 3 questions the document can answer. One LLM call, reported to on_reply."""
    excerpts = wrap((c.page_number, c.text[:1500]) for c in sample_chunks(chunks))
    reply = chat(PROMPT, excerpts, timeout=TIMEOUT_SECONDS, max_tokens=400)
    if on_reply:
        on_reply(reply)  # before parsing: the call is paid for even if the reply is unusable
    candidates = parse_questions(reply.text)

    # answer() refuses questions below MIN_SIMILARITY, so only offer ones that pass it:
    # a suggestion must not use up the free question on "not found".
    good = []
    for question in candidates:
        top = vector_search(conn, embed_query(question), user_id, [document_id], top_k=1)
        if top and top[0][3] >= MIN_SIMILARITY:
            good.append(question)
        if len(good) == 3:
            break
    return good
