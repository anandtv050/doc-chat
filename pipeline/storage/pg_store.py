import numpy as np
import psycopg
from pgvector.psycopg import register_vector

from pipeline.config import DATABASE_URL
from pipeline.schemas import Chunk


def get_conn():
    conn = psycopg.connect(DATABASE_URL, autocommit=True)
    conn.execute("CREATE EXTENSION IF NOT EXISTS vector")
    register_vector(conn)
    return conn


def init_db(conn):
    conn.execute("""
        CREATE TABLE IF NOT EXISTS chunks (
            id           BIGSERIAL PRIMARY KEY,
            document_id  TEXT NOT NULL,
            chunk_index  INT  NOT NULL,
            page_number  INT  NOT NULL,
            text         TEXT NOT NULL,
            embedding    VECTOR(384) NOT NULL,
            text_search  TSVECTOR GENERATED ALWAYS AS (to_tsvector('english', text)) STORED
        )
    """)


def save_chunks(conn, chunks: list[Chunk], vectors: list[list[float]]):
    """resaving of new chunk document from old chunks """
    conn.execute("DELETE FROM chunks WHERE document_id = %s", (chunks[0].document_id,))
    with conn.cursor() as cur:
        cur.executemany(
            "INSERT INTO chunks (document_id, chunk_index, page_number, text, embedding) "
            "VALUES (%s, %s, %s, %s, %s)",
            [(c.document_id, c.chunk_index, c.page_number, c.text, np.array(v))
             for c, v in zip(chunks, vectors)],
        )


def vector_search(conn, query_vector: list[float], top_k: int = 3):
    """cosine similarity search """
    return conn.execute(
        "SELECT chunk_index, page_number, text, 1 - (embedding <=> %s) AS score "
        "FROM chunks ORDER BY embedding <=> %s LIMIT %s",
        (np.array(query_vector), np.array(query_vector), top_k),
    ).fetchall()


def keyword_search(conn, question: str, top_k: int = 3):
    """Postgres full-text search: any matching word counts (OR), more matches rank higher."""
    # plainto_tsquery joins words with AND; swap to OR so one matching word is enough.
    # Stop-words like "what", "the" are dropped by Postgres itself.
    or_query = "to_tsquery('english', replace(plainto_tsquery('english', %s)::text, ' & ', ' | '))"
    return conn.execute(
        "SELECT chunk_index, page_number, text, "
        f"ts_rank(text_search, {or_query}) AS score "
        f"FROM chunks WHERE text_search @@ {or_query} "
        "ORDER BY score DESC LIMIT %s",
        (question, question, top_k),
    ).fetchall()
    