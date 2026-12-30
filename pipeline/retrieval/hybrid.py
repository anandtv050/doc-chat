from pipeline.embedding.embedder import embed_query
from pipeline.storage.pg_store import keyword_search, vector_search

RRF_K = 60


def hybrid_search(conn, question: str, user_id: str, document_ids: list[str], top_k: int = 3):
    """Vector, keyword results-ന്റെ ranks RRF വഴി ചേർത്ത് ഒരു list ആക്കും."""
    vector_rows = vector_search(conn, embed_query(question), user_id, document_ids, top_k=10)
    keyword_rows = keyword_search(conn, question, user_id, document_ids, top_k=10)

    scores, rows_by_id = {}, {}
    for rows in (vector_rows, keyword_rows):
        for rank, row in enumerate(rows, start=1):
            chunk_index = row[0]
            scores[chunk_index] = scores.get(chunk_index, 0) + 1 / (RRF_K + rank)
            rows_by_id[chunk_index] = row

    best = sorted(scores, key=scores.get, reverse=True)[:top_k]
    return [(rows_by_id[i], round(scores[i], 4)) for i in best]