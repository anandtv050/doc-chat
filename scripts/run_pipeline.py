import sys
from pathlib import Path

from pipeline.chunking.token_splitter import split_pages
from pipeline.embedding.embedder import embed_query, embed_texts
from pipeline.ingestion.pdf_loader import load_pdf
from pipeline.retrieval.hybrid import hybrid_search
from pipeline.storage.pg_store import get_conn, init_db, keyword_search, save_chunks, vector_search

pdf_path = sys.argv[1] if len(sys.argv) > 1 else "sample.pdf"
document_id = Path(pdf_path).stem          # ഉദാ: "hr_manual"

pages = load_pdf(pdf_path, document_id)
chunks = split_pages(pages)
empty = [p.page_number for p in pages if not p.text]
print(f"{pdf_path}: pages={len(pages)} chunks={len(chunks)} empty_pages={len(empty)}")

vectors = embed_texts([c.text for c in chunks])
conn = get_conn()
init_db(conn)
save_chunks(conn, chunks, vectors)
print("saved", len(chunks), "chunks as document_id =", document_id)

for q in ["What is the notice period for managers?", "Rs 3,000 hotel"]:
    print("\nQ:", q)
    print("  vector:", [(r[0], r[1]) for r in vector_search(conn, embed_query(q))])
    print("  keyword:", [(r[0], r[1]) for r in keyword_search(conn, q)])
    for row, score in hybrid_search(conn, q):
        print(f"  hybrid -> chunk {row[0]} | page {row[1]} | rrf {score}")
