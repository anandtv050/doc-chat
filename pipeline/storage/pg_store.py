from contextlib import contextmanager, nullcontext
from pathlib import Path

import numpy as np
import psycopg
from pgvector.psycopg import register_vector
from psycopg.pq import TransactionStatus
from psycopg.types.json import Jsonb

from pipeline.config import DATABASE_URL
from pipeline.schemas import Chunk

SCHEMA_FILE = Path(__file__).with_name("schema.sql")


class ScopedConnection(psycopg.Connection):
    """A connection whose database role and user last only as long as each transaction.

    The database may sit behind a transaction pooler (Neon's is), which runs each transaction on
    whichever server connection is free. A setting made for the whole session would be lost, or
    worse, be left behind for someone else's request. So the role and the user are set again at
    the start of every transaction, and end with it.
    """
    role: str | None = None
    user_id: str | None = None

    def apply_scope(self):
        if self.role:  # a plain cursor: ScopedCursor would come back here
            psycopg.Cursor(self).execute(
                "SELECT set_config('role', %s, true), set_config('app.user_id', %s, true)",
                (self.role, self.user_id or ""),
            )

    def in_transaction(self) -> bool:
        return self.info.transaction_status != TransactionStatus.IDLE

    @contextmanager
    def transaction(self, *args, **kwargs):
        outermost = not self.in_transaction()
        with super().transaction(*args, **kwargs) as tx:
            if outermost:
                self.apply_scope()
            yield tx


class ScopedCursor(psycopg.Cursor):
    """Gives a statement that is not already in a transaction one of its own, with the scope."""

    def _scope(self):
        conn = self.connection
        return conn.transaction() if conn.role and not conn.in_transaction() else nullcontext()

    def execute(self, *args, **kwargs):
        with self._scope():
            return super().execute(*args, **kwargs)

    def executemany(self, *args, **kwargs):
        with self._scope():
            return super().executemany(*args, **kwargs)


def get_conn() -> ScopedConnection:
    # prepare_threshold=None: a prepared statement belongs to one server connection, and behind
    # a pooler the next transaction may get another.
    conn = ScopedConnection.connect(DATABASE_URL, autocommit=True, prepare_threshold=None, connect_timeout=15)
    conn.cursor_factory = ScopedCursor
    try:
        register_vector(conn)
    except psycopg.ProgrammingError:  # a new database: the extension is not there yet
        conn.execute("CREATE EXTENSION IF NOT EXISTS vector")
        register_vector(conn)
    return conn


def act_as_app(conn, user_id: str | None = None):
    """From here on this connection sees only that user's rows (none without a user)."""
    conn.role = "docchat_app"
    if user_id:
        set_user(conn, user_id)


def set_user(conn, user_id: str):
    conn.user_id = str(user_id)
    if conn.in_transaction():
        conn.apply_scope()


def act_as_admin(conn):
    conn.role = "docchat_admin"


def get_user_conn(user_id: str):
    """For work done on one user's behalf outside a request (ingest)."""
    conn = get_conn()
    act_as_app(conn, user_id)
    return conn


def init_db(conn):
    """Create or update the tables. Safe to run at every start."""
    conn.execute(SCHEMA_FILE.read_text(encoding="utf-8"))


def get_or_create_user(conn, email: str) -> str:
    return str(conn.execute(
        "INSERT INTO users (email) VALUES (%s) "
        "ON CONFLICT (email) DO UPDATE SET email = EXCLUDED.email RETURNING id",
        (email,),
    ).fetchone()[0])


def upsert_google_user(conn, google_sub: str, email: str, name: str) -> tuple[str, str]:
    """Create or update the user for a Google login. Returns (user_id, plan)."""
    row = conn.execute(
        "INSERT INTO users (email, google_sub, name) VALUES (%s, %s, %s) "
        "ON CONFLICT (email) DO UPDATE SET google_sub = EXCLUDED.google_sub, name = EXCLUDED.name "
        "RETURNING id, plan",
        (email, google_sub, name),
    ).fetchone()
    return str(row[0]), row[1]


def get_user(conn, user_id: str):
    """(email, name), or None."""
    return conn.execute("SELECT email, name FROM users WHERE id = %s", (user_id,)).fetchone()


# The two counters of usage_counters. Only these names are ever put into SQL.
QUESTIONS, DOCUMENTS = "questions_used", "documents_uploaded"


def get_usage(conn, user_id: str, period_start) -> dict:
    """{questions_used, documents_uploaded} for one period."""
    row = conn.execute(
        "SELECT questions_used, documents_uploaded FROM usage_counters "
        "WHERE user_id = %s AND period_start = %s", (user_id, period_start),
    ).fetchone()
    return dict(zip((QUESTIONS, DOCUMENTS), row or (0, 0)))


def reserve_usage(conn, user_id: str, period_start, counter: str, limit: int | None) -> bool:
    """Count one more, unless that would pass the limit (None = no limit). False if it would.

    One UPDATE does both the check and the count, so requests arriving together cannot
    both take the last one.
    """
    assert counter in (QUESTIONS, DOCUMENTS)
    conn.execute(
        "INSERT INTO usage_counters (user_id, period_start) VALUES (%s, %s) ON CONFLICT DO NOTHING",
        (user_id, period_start),
    )
    return conn.execute(
        f"UPDATE usage_counters SET {counter} = {counter} + 1, updated_at = now() "
        f"WHERE user_id = %s AND period_start = %s AND (%s::int IS NULL OR {counter} < %s) "
        f"RETURNING {counter}",
        (user_id, period_start, limit, limit),
    ).fetchone() is not None


def release_usage(conn, user_id: str, period_start, counter: str):
    """Give back one reserved with reserve_usage, when the work failed."""
    assert counter in (QUESTIONS, DOCUMENTS)
    conn.execute(
        f"UPDATE usage_counters SET {counter} = GREATEST({counter} - 1, 0), updated_at = now() "
        "WHERE user_id = %s AND period_start = %s",
        (user_id, period_start),
    )


def get_document(conn, user_id: str, document_id: str):
    """(file_name, status, page_count, pages_done, suggested_questions, error) of one of this user's documents, or None."""
    return conn.execute(
        "SELECT file_name, status, page_count, pages_done, suggested_questions, error "
        "FROM documents WHERE id = %s AND user_id = %s",
        (document_id, user_id),
    ).fetchone()


def create_document(conn, user_id: str, file_name: str, size_bytes: int | None = None) -> str:
    return str(conn.execute(
        "INSERT INTO documents (user_id, file_name, size_bytes) VALUES (%s, %s, %s) RETURNING id",
        (user_id, file_name, size_bytes),
    ).fetchone()[0])


def set_progress(conn, document_id: str, pages_done: int, page_count: int):
    conn.execute(
        "UPDATE documents SET pages_done = %s, page_count = %s WHERE id = %s",
        (pages_done, page_count, document_id),
    )


def save_hidden_chars(conn, document_id: str, count: int):
    conn.execute("UPDATE documents SET hidden_chars = %s WHERE id = %s", (count, document_id))


def save_suggestions(conn, document_id: str, questions: list[str]):
    conn.execute(
        "UPDATE documents SET suggested_questions = %s WHERE id = %s",
        (Jsonb(questions), document_id),
    )


def save_exchange(conn, user_id: str, document_id: str, question: str, reply: str, pages: list[int],
                  top_score: float | None = None, llm_called: bool | None = None):
    """A question and its answer, in that order. Returns the answer's message id."""
    rows = conn.execute(
        "INSERT INTO messages (user_id, document_id, role, text, pages, top_score, llm_called) "
        "VALUES (%s, %s, 'user', %s, '[]', NULL, NULL), (%s, %s, 'assistant', %s, %s, %s, %s) "
        "RETURNING id, role",
        (user_id, document_id, question, user_id, document_id, reply, Jsonb(pages), top_score, llm_called),
    ).fetchall()
    return next(message_id for message_id, role in rows if role == "assistant")


def save_sources(conn, message_id: int, sources: list[dict]):
    """The chunks behind one answer (see hybrid.answer_sources)."""
    with conn.cursor() as cur:
        cur.executemany(
            "INSERT INTO answer_sources (message_id, chunk_id, rank, vector_score, keyword_rank, "
            "rrf_score, used_in_prompt) VALUES (%s, %s, %s, %s, %s, %s, %s)",
            [(message_id, s["chunk_id"], s["rank"], s["vector_score"], s["keyword_rank"],
              s["rrf_score"], s["used_in_prompt"]) for s in sources],
        )


def record_usage(conn, user_id: str, kind: str, model: str, tokens_in: int, tokens_out: int, cost: float,
                 latency_ms: int | None = None, document_id: str | None = None,
                 message_id: int | None = None, period_start=None, error: str | None = None):
    """One usage_events row, and its cost added to the period's counter, together."""
    with conn.transaction():
        conn.execute(
            "INSERT INTO usage_events (user_id, document_id, message_id, kind, model, tokens_in, "
            "tokens_out, cost_usd, latency_ms, error) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)",
            (user_id, document_id, message_id, kind, model, tokens_in, tokens_out, cost, latency_ms, error),
        )
        if period_start:
            conn.execute(
                "INSERT INTO usage_counters (user_id, period_start, cost_usd) VALUES (%s, %s, %s) "
                "ON CONFLICT (user_id, period_start) DO UPDATE SET "
                "cost_usd = usage_counters.cost_usd + EXCLUDED.cost_usd, updated_at = now()",
                (user_id, period_start, cost),
            )


def list_messages(conn, user_id: str, document_id: str):
    """(id, role, text, pages, my_rating) of this user's conversation about a document, oldest first."""
    return conn.execute(
        "SELECT m.id, m.role, m.text, m.pages, f.rating FROM messages m "
        "LEFT JOIN message_feedback f ON f.message_id = m.id AND f.user_id = m.user_id "
        "WHERE m.user_id = %s AND m.document_id = %s ORDER BY m.id",
        (user_id, document_id),
    ).fetchall()


def get_answer_document(conn, user_id: str, message_id: int) -> str | None:
    """The document id, if this is one of this user's assistant messages."""
    row = conn.execute(
        "SELECT document_id FROM messages WHERE id = %s AND user_id = %s AND role = 'assistant'",
        (message_id, user_id),
    ).fetchone()
    return str(row[0]) if row else None


def save_feedback(conn, user_id: str, message_id: int, rating: int, reason: str | None, comment: str | None):
    conn.execute(
        "INSERT INTO message_feedback (message_id, user_id, rating, reason, comment) "
        "VALUES (%s, %s, %s, %s, %s) ON CONFLICT (message_id, user_id) DO UPDATE SET "
        "rating = EXCLUDED.rating, reason = EXCLUDED.reason, comment = EXCLUDED.comment, updated_at = now()",
        (message_id, user_id, rating, reason, comment),
    )


def delete_feedback(conn, user_id: str, message_id: int):
    conn.execute("DELETE FROM message_feedback WHERE message_id = %s AND user_id = %s", (message_id, user_id))


def mark_document_ready(conn, document_id: str, page_count: int):
    conn.execute(
        "UPDATE documents SET status = 'ready', page_count = %s WHERE id = %s",
        (page_count, document_id),
    )


def mark_document_failed(conn, document_id: str, error: str | None = None):
    conn.execute("UPDATE documents SET status = 'failed', error = %s WHERE id = %s", (error, document_id))


def delete_document(conn, user_id: str, document_id: str) -> bool:
    """Delete one of this user's documents (its chunks go with it). False if not found."""
    row = conn.execute(
        "DELETE FROM documents WHERE id = %s AND user_id = %s RETURNING id",
        (document_id, user_id),
    ).fetchone()
    return row is not None


def list_documents(conn, user_id: str):
    return conn.execute(
        "SELECT id, file_name, page_count, status FROM documents "
        "WHERE user_id = %s ORDER BY created_at DESC",
        (user_id,),
    ).fetchall()


def ready_document_ids(conn, user_id: str) -> list[str]:
    """IDs of this user's documents that finished processing."""
    return [str(row[0]) for row in list_documents(conn, user_id) if row[3] == "ready"]


def save_chunks(conn, user_id: str, chunks: list[Chunk], vectors: list[list[float]]):
    """Replace the chunks of the document(s) in this batch with the new ones."""
    document_ids = {c.document_id for c in chunks}
    conn.execute("DELETE FROM chunks WHERE document_id = ANY(%s::uuid[])", (list(document_ids),))
    with conn.cursor() as cur:
        cur.executemany(
            "INSERT INTO chunks (document_id, user_id, chunk_index, page_number, text, embedding) "
            "VALUES (%s, %s, %s, %s, %s, %s)",
            [(c.document_id, user_id, c.chunk_index, c.page_number, c.text, np.array(v))
             for c, v in zip(chunks, vectors)],
        )


def vector_search(conn, query_vector: list[float], user_id: str, document_ids: list[str], top_k: int = 3):
    """cosine similarity search, only over this user's chunks in the given documents"""
    vec = np.array(query_vector)
    return conn.execute(
        "SELECT chunk_index, page_number, text, 1 - (embedding <=> %s) AS score, id "
        "FROM chunks WHERE user_id = %s AND document_id = ANY(%s::uuid[]) "
        "ORDER BY embedding <=> %s LIMIT %s",
        (vec, user_id, document_ids, vec, top_k),
    ).fetchall()


def document_chunks(conn, user_id: str, document_ids: list[str]):
    """Every chunk of this user's given documents, in reading order. Rows look like a search result."""
    return conn.execute(
        "SELECT chunk_index, page_number, text, NULL::real AS score, id "
        "FROM chunks WHERE user_id = %s AND document_id = ANY(%s::uuid[]) "
        "ORDER BY document_id, chunk_index",
        (user_id, document_ids),
    ).fetchall()


def keyword_search(conn, question: str, user_id: str, document_ids: list[str], top_k: int = 3):
    """Postgres full-text search: any matching word counts (OR), more matches rank higher."""
    # plainto_tsquery joins words with AND; swap to OR so one matching word is enough.
    # Stop-words like "what", "the" are dropped by Postgres itself.
    or_query = "to_tsquery('english', replace(plainto_tsquery('english', %s)::text, ' & ', ' | '))"
    return conn.execute(
        "SELECT chunk_index, page_number, text, "
        f"ts_rank(text_search, {or_query}) AS score, id "
        f"FROM chunks WHERE user_id = %s AND document_id = ANY(%s::uuid[]) "
        f"AND text_search @@ {or_query} "
        "ORDER BY score DESC LIMIT %s",
        (question, user_id, document_ids, question, top_k),
    ).fetchall()
