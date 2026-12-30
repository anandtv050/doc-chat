import json

from pipeline.generation.answer import answer
from pipeline.retrieval.hybrid import hybrid_search
from pipeline.storage.pg_store import get_conn, get_or_create_user, ready_document_ids

USER_EMAIL = "dev@local"   # same local dev user as run_pipeline.py

conn = get_conn()
user_id = get_or_create_user(conn, USER_EMAIL)
document_ids = ready_document_ids(conn, user_id)
cases = json.load(open("eval/golden.json", encoding="utf-8"))

hits = correct = retrieval_cases = 0
for case in cases:
    q = case["question"]

    if case["page"] is not None:
        retrieval_cases += 1
        pages = [row[1] for row, _ in hybrid_search(conn, q, user_id, document_ids, top_k=3)]
        hit = case["page"] in pages
        hits += hit
    else:
        hit = None

    reply = answer(conn, q, user_id, document_ids)["answer"]
    ok = case["expect"].lower() in reply.lower()
    correct += ok

    print(f"{'✅' if ok else '❌'} hit={hit} | {q}\n    -> {reply}")

print(f"\nHit rate@3: {hits}/{retrieval_cases} = {hits / retrieval_cases:.0%}")
print(f"Answer accuracy: {correct}/{len(cases)} = {correct / len(cases):.0%}")
