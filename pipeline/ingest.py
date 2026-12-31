import logging
import time

from pipeline.chunking.token_splitter import encoder, split_pages
from pipeline.embedding.embedder import MODEL_NAME, embed_texts
from pipeline.generation.llm import ChatError
from pipeline.generation.suggest import suggest_questions
from pipeline.ingestion.pdf_loader import load_pdf
from pipeline.storage.pg_store import (
    DOCUMENTS, get_user_conn, mark_document_failed, mark_document_ready, release_usage,
    save_chunks, save_hidden_chars, save_suggestions, set_progress,
)
from pipeline.usage import log_call, log_failure


log = logging.getLogger("docchat.ingest")


def ingest_pdf(user_id: str, document_id: str, path: str, period_start=None) -> None:
    """Runs in the background: load -> split -> embed -> save -> suggest -> ready.

    period_start: where the upload was counted. A failed document is given back.
    """
    conn = get_user_conn(user_id)
    try:
        pages = load_pdf(path, document_id)
        hidden = sum(page.hidden_chars for page in pages)
        if hidden:
            save_hidden_chars(conn, document_id, hidden)
        log.info("document=%s hidden_chars_dropped=%d", document_id, hidden)
        chunks = split_pages(pages)
        if not chunks:
            raise ValueError("no text in this PDF (scanned images?)")

        # Embed page by page so the progress bar moves.
        set_progress(conn, document_id, 0, len(pages))
        by_page = {}
        for chunk in chunks:
            by_page.setdefault(chunk.page_number, []).append(chunk.text)
        vectors = []
        started = time.perf_counter()
        embedding_model = MODEL_NAME.split("/")[-1]
        for page in pages:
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
            print("SUGGESTIONS FAILED:", document_id, e)
        mark_document_ready(conn, document_id, len(pages))
    except Exception as e:
        print("INGEST FAILED:", document_id, e)
        with conn.transaction():
            mark_document_failed(conn, document_id, f"{type(e).__name__}: {e}"[:500])
            if period_start:
                release_usage(conn, user_id, period_start, DOCUMENTS)
    finally:
        conn.close()
