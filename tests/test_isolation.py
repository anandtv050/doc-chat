"""User A can never retrieve, read, rate or delete anything of user B's.

    python -m unittest tests.test_isolation
"""
import unittest
from unittest import mock

import psycopg

from pipeline.schemas import Chunk
from pipeline.storage import pg_store as store
from tests.support import create_database, drop_database

TEST_DB = "docchat_test_isolation"
TABLES = ("documents", "chunks", "messages", "message_feedback", "answer_sources",
          "usage_events", "usage_counters", "subscriptions")


def setUpModule():
    global rate_limit, app, create_access_token, embed_texts, TestClient, Reply
    create_database(TEST_DB)
    from fastapi.testclient import TestClient
    from app.core.security import create_access_token
    from app.core import rate_limit
    from app.main import app
    from pipeline.embedding.embedder import embed_texts
    from pipeline.generation.llm import Reply


def tearDownModule():
    drop_database(TEST_DB)


class IsolationTest(unittest.TestCase):
    def setUp(self):
        rate_limit.reset()
        self.db = store.get_conn()  # the owner: sees everything, to arrange and to check
        self.db.execute("TRUNCATE users CASCADE")
        self.client = TestClient(app)
        self.a = self.make_user("a@e2e.invalid", "Alpha office opens at nine in the morning.")
        self.b = self.make_user("b@e2e.invalid", "Bravo secret: the vault code is 4471.")

    def tearDown(self):
        self.db.close()

    def make_user(self, email, text):
        user_id, plan = store.upsert_google_user(self.db, email, email, "Test")
        document_id = store.create_document(self.db, user_id, "doc.pdf")
        store.save_chunks(self.db, user_id, [Chunk(document_id=document_id, chunk_index=0, page_number=1,
                                                   text=text)], embed_texts([text]))
        store.mark_document_ready(self.db, document_id, 1)
        message_id = store.save_exchange(self.db, user_id, document_id, "question", text, [1])
        store.save_feedback(self.db, user_id, message_id, 1, None, None)
        chunk_id = self.db.execute("SELECT id FROM chunks WHERE user_id = %s", (user_id,)).fetchone()[0]
        store.save_sources(self.db, message_id, [{"chunk_id": chunk_id, "rank": 1, "vector_score": 0.9,
                                                  "keyword_rank": 1, "rrf_score": 0.03, "used_in_prompt": True}])
        store.record_usage(self.db, user_id, "question", "m", 1, 1, 0.01, period_start="2026-01-01")
        self.db.execute("INSERT INTO subscriptions (user_id, plan_id) VALUES (%s, 'plus')", (user_id,))
        return {"id": user_id, "document": document_id, "message": message_id, "chunk": chunk_id,
                "headers": {"Authorization": "Bearer " + create_access_token(user_id, plan)}}

    def count(self, table, user_id):
        where = "message_id IN (SELECT id FROM messages WHERE user_id = %s)" if table == "answer_sources" else "user_id = %s"
        return self.db.execute(f"SELECT count(*) FROM {table} WHERE {where}", (user_id,)).fetchone()[0]

    # --- through the API, using B's ids as A

    def test_every_call_with_another_users_id_is_404(self):
        document, message = self.b["document"], self.b["message"]
        before = {table: self.count(table, self.b["id"]) for table in TABLES}
        calls = [
            ("GET", f"/documents/{document}", None),
            ("GET", f"/documents/{document}/messages", None),
            ("GET", f"/documents/{document}/file", None),
            ("DELETE", f"/documents/{document}", None),
            ("PUT", f"/messages/{message}/feedback", {"rating": -1}),
            ("DELETE", f"/messages/{message}/feedback", None),
            ("POST", f"/messages/{message}/events", {"kind": "copy"}),
            ("POST", "/ask", {"question": "what is the vault code?", "document_ids": [document]}),
        ]
        for method, path, body in calls:
            with self.subTest(method=method, path=path):
                response = self.client.request(method, path, headers=self.a["headers"], json=body)
                self.assertEqual(response.status_code, 404, response.text)
                self.assertNotIn("4471", response.text)
        self.assertEqual({table: self.count(table, self.b["id"]) for table in TABLES}, before)

    def test_a_question_never_reaches_b_chunks(self):
        seen = []

        def fake_chat(system, user, *args, **kwargs):
            seen.append(user)
            return Reply("Nine (page 1).", "gpt-4o", 1, 1, 1)

        with mock.patch("pipeline.generation.answer.chat", fake_chat):
            for question in ("what is the vault code?", "summarize this document"):
                response = self.client.post("/ask", headers=self.a["headers"], json={"question": question})
                self.assertEqual(response.status_code, 200, response.text)
        self.assertTrue(seen)
        self.assertNotIn("4471", " ".join(seen))

    # --- in the database itself, even if a query forgets its WHERE

    def test_queries_without_a_where_see_only_the_current_user(self):
        with store.get_user_conn(self.a["id"]) as conn:
            for table in TABLES:
                with self.subTest(table=table):
                    visible = conn.execute(f"SELECT count(*) FROM {table}").fetchone()[0]
                    self.assertEqual(visible, self.count(table, self.a["id"]))
                    self.assertGreater(visible, 0)
            # asking for B's document by name still finds nothing
            self.assertEqual(store.vector_search(conn, embed_texts(["vault code"])[0], self.b["id"],
                                                 [self.b["document"]]), [])
            self.assertEqual(conn.execute("DELETE FROM documents WHERE id = %s", (self.b["document"],)).rowcount, 0)

    def test_no_user_means_no_rows(self):
        with store.get_conn() as conn:
            store.act_as_app(conn)
            for table in TABLES:
                with self.subTest(table=table):
                    self.assertEqual(conn.execute(f"SELECT count(*) FROM {table}").fetchone()[0], 0)

    def test_cannot_write_into_another_users_rows(self):
        forbidden = [
            ("INSERT INTO messages (user_id, document_id, role, text) VALUES (%s, %s, 'user', 'x')",
             (self.b["id"], self.b["document"])),
            ("INSERT INTO messages (user_id, document_id, role, text) VALUES (%s, %s, 'user', 'x')",
             (self.a["id"], self.b["document"])),
            ("INSERT INTO message_feedback (message_id, user_id, rating) VALUES (%s, %s, -1)",
             (self.b["message"], self.a["id"])),
            ("INSERT INTO subscriptions (user_id, plan_id) VALUES (%s, 'pro')", (self.a["id"],)),
            ("UPDATE users SET role = 'admin' WHERE id = %s", (self.a["id"],)),
        ]
        with store.get_user_conn(self.a["id"]) as conn:
            for sql, params in forbidden:
                with self.subTest(sql=sql[:40]), self.assertRaises(psycopg.errors.InsufficientPrivilege):
                    conn.execute(sql, params)


if __name__ == "__main__":
    unittest.main()
