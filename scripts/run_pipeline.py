import sys
from pathlib import Path

from pipeline.chunking.token_splitter import split_pages
from pipeline.embedding.embedder import embed_texts
from pipeline.ingestion.pdf_loader import load_pdf
from pipeline.storage.pg_store import (create_document, get_conn, get_or_create_user,
                                       init_db, mark_document_failed, mark_document_ready,
                                       save_chunks)

email, pdf_path = sys.argv[1], sys.argv[2]

# Check the file first, so a bad path never creates a document record.
if not Path(pdf_path).is_file():
    sys.exit(f"file not found: {pdf_path}")

conn = get_conn()
init_db(conn)
user_id = get_or_create_user(conn, email)
document_id = create_document(conn, user_id, Path(pdf_path).name)

try:
    pages = load_pdf(pdf_path, document_id)
    chunks = split_pages(pages)
    save_chunks(conn, user_id, chunks, embed_texts([c.text for c in chunks]))
    mark_document_ready(conn, document_id, len(pages))
except Exception:
    mark_document_failed(conn, document_id)   # never leave it stuck in 'processing'
    raise

print(f"user={email} document={document_id} pages={len(pages)} chunks={len(chunks)}")
