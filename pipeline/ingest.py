from pipeline.chunking.token_splitter import split_pages
from pipeline.embedding.embedder import embed_texts
from pipeline.ingestion.pdf_loader import load_pdf
from pipeline.storage.pg_store import (
    get_conn, mark_document_failed, mark_document_ready, save_chunks,
)


def ingest_pdf(user_id: str, document_id: str, path: str) -> None:
    """Runs in the background: load -> split -> embed -> save -> ready."""
    conn = get_conn()
    try:
        pages = load_pdf(path, document_id)
        chunks = split_pages(pages)
        vectors = embed_texts([c.text for c in chunks])
        save_chunks(conn, user_id, chunks, vectors)
        mark_document_ready(conn, document_id, len(pages))
    except Exception as e:
        print("INGEST FAILED:", document_id, e)
        mark_document_failed(conn, document_id)
    finally:
        conn.close()
