import json

from pipeline.generation.answer import answer
from pipeline.retrieval.hybrid import hybrid_search
from pipeline.storage.pg_store import get_conn

conn = get_conn()
cases = json.load(open("eval/golden.json", encoding="utf-8"))

hits = correct = retrieval_cases = 0
for case in cases:
    q = case["question"]

    if case["page"] is not None:
        retrieval_cases += 1
        pages = [row[1] for row, _ in hybrid_search(conn, q, top_k=3)]
        hit = case["page"] in pages
        hits += hit
    else:
        hit = None

    reply = answer(conn, q)["answer"]
    ok = case["expect"].lower() in reply.lower()
    correct += ok

    print(f"{'✅' if ok else '❌'} hit={hit} | {q}\n    -> {reply}")

print(f"\nHit rate@3: {hits}/{retrieval_cases} = {hits / retrieval_cases:.0%}")
print(f"Answer accuracy: {correct}/{len(cases)} = {correct / len(cases):.0%}")