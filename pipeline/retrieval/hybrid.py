from pipeline.embedding.embedder import embed_query
from pipeline.storage.pg_store import keyword_search, vector_search

RRF_K = 60


SEARCH_DEPTH = 10  # how many results each search contributes
SOURCES_KEPT = 10  # how many chunks are recorded per answer


def rank_chunks(conn, question: str, user_id: str, document_ids: list[str]) -> list[dict]:
    """Every chunk either search found, best first by RRF, with the scores behind its place."""
    vector_rows = vector_search(conn, embed_query(question), user_id, document_ids, top_k=SEARCH_DEPTH)
    keyword_rows = keyword_search(conn, question, user_id, document_ids, top_k=SEARCH_DEPTH)

    found = {}
    for is_vector, rows in ((True, vector_rows), (False, keyword_rows)):
        for position, row in enumerate(rows, start=1):
            chunk = found.setdefault(row[4], {
                "chunk_id": row[4], "row": row, "vector_score": None, "keyword_rank": None, "rrf_score": 0,
            })
            chunk["rrf_score"] += 1 / (RRF_K + position)
            if is_vector:
                chunk["vector_score"] = row[3]
            else:
                chunk["keyword_rank"] = position

    ranked = sorted(found.values(), key=lambda chunk: chunk["rrf_score"], reverse=True)
    for rank, chunk in enumerate(ranked, start=1):
        chunk["rank"], chunk["rrf_score"] = rank, round(chunk["rrf_score"], 4)
    return ranked


def answer_sources(ranked: list[dict], used: int) -> list[dict]:
    """What to record: the first `used` chunks (sent to the LLM), then the closest
    vector matches that were left out, up to SOURCES_KEPT in all."""
    sent = [{**chunk, "used_in_prompt": True} for chunk in ranked[:used]]
    left_out = sorted((c for c in ranked[used:] if c["vector_score"] is not None),
                      key=lambda c: c["vector_score"], reverse=True)
    return sent + [{**c, "used_in_prompt": False} for c in left_out[:SOURCES_KEPT - len(sent)]]


def hybrid_search(conn, question: str, user_id: str, document_ids: list[str], top_k: int = 3):
    """Vector, keyword results-ന്റെ ranks RRF വഴി ചേർത്ത് ഒരു list ആക്കും."""
    ranked = rank_chunks(conn, question, user_id, document_ids)
    return [(chunk["row"], chunk["rrf_score"]) for chunk in ranked[:top_k]]
