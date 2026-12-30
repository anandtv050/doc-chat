from pipeline.generation.answer import answer
from pipeline.storage.pg_store import get_conn

conn = get_conn()
for q in [
    "What is the notice period for managers?",
    "How many sick leave days do I get?",
    "What is the company's work from home policy?",   # document-ൽ ഇല്ല
]:
    result = answer(conn, q)
    pages = ", ".join(str(p) for p in result["pages"]) or "-"
    print(f"\nQ: {q}\nA: {result['answer']}\npages: {pages} | llm_called: {result['llm_called']}")
