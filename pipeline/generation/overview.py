"""Questions about the document as a whole ("summarize this", "what is this about").

No single passage resembles them, so search can't answer them: send passages
spread across the whole document instead.
"""
import re
from typing import NamedTuple

from pipeline.generation.safety import RULES
from pipeline.generation.suggest import sample_chunks
from pipeline.storage.pg_store import document_chunks

OVERVIEW_CHUNKS = 12

PROMPT = f"""You describe a document using ONLY the excerpts below, taken from across the whole document.
Each excerpt is in a <document page="N"> tag that gives its page number.
Rules:
- Say what the document is and list its main topics. Keep it short.
- After each point, cite the page like (page 2). For several pages write (page 15) (page 16), never ranges.
- Reply in the language the question asks for.

{RULES}"""

_DOC = r"(?:pdf|document|doc|file|book|handbook|report)"
_THIS = r"(?:this|thsi|the|that)"
_WHOLE = r"(?:(?:whole|entire|full) )?"
_SUMMARY = r"(?:summari[sz]e|summary|overview|gist)"
_MAIN = r"(?:main|major|key) (?:content|contents|points?|topics?|ideas?)"
PATTERNS = [re.compile(pattern) for pattern in (
    # "summarize", "give me a summary", "main points?" with nothing else named
    rf"^(?:please |can you |give me |what is |what are |what's )*(?:a |an |the )?"
    rf"(?:{_SUMMARY}|{_MAIN})(?: it| this)?(?: please)?$",
    # "summary of this pdf", "summarize the whole handbook"
    rf"\b{_SUMMARY} (?:of )?(?:{_THIS} )?{_WHOLE}{_DOC}\b",
    # "what is the major content of this whole pdf"
    rf"\b{_MAIN} (?:of|in) (?:{_THIS} )?{_WHOLE}{_DOC}\b",
    # "what is this pdf about", "what is this about"
    rf"\bwhat(?:'s| is| does)? (?:{_THIS} {_WHOLE}{_DOC}|this|thsi)(?: all)? about$",
)]


def is_overview(question: str) -> bool:
    text = " ".join(re.sub(r"[^\w\s']", " ", question.lower()).split())
    return any(pattern.search(text) for pattern in PATTERNS)


class _Passage(NamedTuple):
    page_number: int
    text: str
    row: tuple


def overview_passages(conn, user_id: str, document_ids: list[str]) -> list[dict]:
    """Passages spread over the document, in the shape of hybrid.rank_chunks."""
    rows = document_chunks(conn, user_id, document_ids)
    spread = sample_chunks([_Passage(r[1], r[2], r) for r in rows], OVERVIEW_CHUNKS)
    return [{"chunk_id": p.row[4], "row": p.row, "rank": rank, "vector_score": None,
             "keyword_rank": None, "rrf_score": 0} for rank, p in enumerate(spread, start=1)]
