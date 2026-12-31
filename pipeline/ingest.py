from pipeline.chunking.token_splitter import split_pages
from pipeline.embedding.embedder import embed_texts
from pipeline.generation.suggest import suggest_questions
from pipeline.ingestion.pdf_loader import load_pdf
from pipeline.storage.pg_store import (
    DOCUMENTS, get_conn, mark_document_failed, mark_document_ready, release_usage,
    save_chunks, save_suggestions, set_progress,
)


def ingest_pdf(user_id: str, document_id: str, path: str, period_start=None) -> None:
    """Runs in the background: load -> split -> embed -> save -> suggest -> ready.

    period_start: where the upload was counted. A failed document is given back.
    """
    conn = get_conn()
    try:
        pages = load_pdf(path, document_id)
        chunks = split_pages(pages)
        if not chunks:
            raise ValueError("no text in this PDF (scanned images?)")

        # Embed page by page so the progress bar moves.
        set_progress(conn, document_id, 0, len(pages))
        by_page = {}
        for chunk in chunks:
            by_page.setdefault(chunk.page_number, []).append(chunk.text)
        vectors = []
        for page in pages:
            if page.page_number in by_page:
                vectors += embed_texts(by_page[page.page_number])
            set_progress(conn, document_id, page.page_number, len(pages))
        save_chunks(conn, user_id, chunks, vectors)

        # Suggestions are a nice extra: a failure here must not fail the document.
        try:
            save_suggestions(conn, document_id, suggest_questions(conn, chunks, user_id, document_id))
        except Exception as e:
            print("SUGGESTIONS FAILED:", document_id, e)
        mark_document_ready(conn, document_id, len(pages))
    except Exception as e:
        print("INGEST FAILED:", document_id, e)
        with conn.transaction():
            mark_document_failed(conn, document_id)
            if period_start:
                release_usage(conn, user_id, period_start, DOCUMENTS)
    finally:
        conn.close()
