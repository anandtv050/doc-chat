import logging
import os
import tempfile
import threading
import time
from pathlib import Path

from pipeline.chunking.token_splitter import encoder, split_pages
from pipeline.config import INGEST_TIMEOUT_SECONDS
from pipeline.embedding.embedder import MODEL_NAME, embed_texts
from pipeline.generation.llm import ChatError
from pipeline.generation.suggest import suggest_questions
from pipeline.ingestion.sandbox import TOO_SLOW, Rejected, parse_pdf
from pipeline.storage.files import file_name, storage
from pipeline.storage.pg_store import (
    DOCUMENTS, get_user_conn, mark_document_failed, mark_document_ready, release_usage,
    save_chunks, save_hidden_chars, save_suggestions, set_progress,
)
from pipeline.usage import log_call, log_failure


log = logging.getLogger("docchat.ingest")

# One document at a time: two being parsed and embedded together do not fit in a small server.
_one_at_a_time = threading.Lock()


def download(document_id: str) -> str:
    """A temporary copy of the stored PDF, for the parser to read."""
    found = storage.open(file_name(document_id))
    if not found:
        raise FileNotFoundError("the uploaded file is not in storage")
    handle, path = tempfile.mkstemp(suffix=".pdf")
    with os.fdopen(handle, "wb") as copy:
        for piece in found[1]:
            copy.write(piece)
    return path


def ingest_pdf(user_id: str, document_id: str, period_start=None, max_pages: int | None = None) -> None:
    """Runs in the background: fetch -> parse -> split -> embed -> save -> suggest -> ready.

    period_start: where the upload was counted. A failed document is given back.
    """
    with _one_at_a_time:
        _ingest(user_id, document_id, period_start, max_pages)


def _ingest(user_id: str, document_id: str, period_start, max_pages: int | None) -> None:
    conn = get_user_conn(user_id)
    began = time.monotonic()
    path = None
    try:
        path = download(document_id)
        pages = parse_pdf(path, document_id, max_pages, timeout=INGEST_TIMEOUT_SECONDS)
        hidden = sum(page.hidden_chars for page in pages)
        if hidden:
            save_hidden_chars(conn, document_id, hidden)
        log.info("document=%s hidden_chars_dropped=%d", document_id, hidden)
        chunks = split_pages(pages)
        if not chunks:
            raise Rejected("This PDF has no readable text. It may be made of scanned images.")

        # Embed page by page so the progress bar moves.
        set_progress(conn, document_id, 0, len(pages))
        by_page = {}
        for chunk in chunks:
            by_page.setdefault(chunk.page_number, []).append(chunk.text)
        vectors = []
        started = time.perf_counter()
        embedding_model = MODEL_NAME.split("/")[-1]
        for page in pages:
            if time.monotonic() - began > INGEST_TIMEOUT_SECONDS:
                raise Rejected(TOO_SLOW)
            if page.page_number in by_page:
                try:
                    vectors += embed_texts(by_page[page.page_number])
                except Exception as e:
                    log_failure(conn, user_id, "embedding", embedding_model, e, document_id=document_id)
                    raise
            set_progress(conn, document_id, page.page_number, len(pages))
        log_call(conn, user_id, "embedding", embedding_model,
                 tokens_in=sum(len(encoder.encode(chunk.text)) for chunk in chunks),
                 latency_ms=round((time.perf_counter() - started) * 1000),
                 document_id=document_id, period_start=period_start)
        save_chunks(conn, user_id, chunks, vectors)

        def log_suggestions(reply):
            log_call(conn, user_id, "suggestions", reply.model, reply.tokens_in, reply.tokens_out,
                     latency_ms=reply.latency_ms, document_id=document_id, period_start=period_start)

        # Suggestions are a nice extra: a failure here must not fail the document.
        try:
            questions = suggest_questions(conn, chunks, user_id, document_id, on_reply=log_suggestions)
            save_suggestions(conn, document_id, questions)
        except Exception as e:
            if isinstance(e, ChatError):
                log_failure(conn, user_id, "suggestions", e.model, e,
                            latency_ms=e.latency_ms, document_id=document_id)
            log.warning("document=%s suggestions_failed error=%s", document_id, type(e).__name__)
        mark_document_ready(conn, document_id, len(pages))
        log.info("document=%s status=ready pages=%d seconds=%.1f", document_id, len(pages), time.monotonic() - began)
    except Exception as e:
        log.warning("document=%s status=failed error=%s seconds=%.1f",
                    document_id, type(e).__name__, time.monotonic() - began)
        # "rejected: ..." is shown to the user; anything else is for the admin panel only.
        error = f"rejected: {e}" if isinstance(e, Rejected) else f"{type(e).__name__}: {e}"
        with conn.transaction():
            mark_document_failed(conn, document_id, error[:500])
            if period_start:
                release_usage(conn, user_id, period_start, DOCUMENTS)
    finally:
        conn.close()
        if path:
            Path(path).unlink(missing_ok=True)
