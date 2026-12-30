from pipeline.chunking.token_splitter import split_pages
from pipeline.ingestion.pdf_loader import load_pdf

pages = load_pdf("sample.pdf", "doc1")
chunks = split_pages(pages, chunk_size=50, overlap=10)   # ചെറിയ size: test-ൽ മുറിയുന്നത് കാണാൻ

print("pages:", len(pages), "chunks:", len(chunks))
for c in chunks[:4]:
    print(f"\n[chunk {c.chunk_index} | page {c.page_number}]\n{c.text}")


from pipeline.embedding.embedder import embed_query, embed_texts

vectors = embed_texts([c.text for c in chunks])
print("\nvector size:", len(vectors[0]))

from pipeline.storage.pg_store import get_conn, init_db, keyword_search, save_chunks, vector_search

conn = get_conn()
init_db(conn)
save_chunks(conn, chunks, vectors)
print("\nsaved", len(chunks), "chunks to Postgres")

question = "What is the notice period for managers?"
for row in vector_search(conn, embed_query(question), top_k=3):
    print(row)


from pipeline.retrieval.hybrid import hybrid_search

for q in ["What is the notice period for managers?", "Rs 3,000 hotel"]:
    print("\nQ:", q)
    print("  keyword:", [(r[0], r[1]) for r in keyword_search(conn, q)])
    for row, score in hybrid_search(conn, q):
        print(f"  hybrid -> chunk {row[0]} | page {row[1]} | rrf {score}")