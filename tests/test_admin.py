"""Admin panel security and actions, against a throwaway database on the local server.

    python -m unittest tests.test_admin
"""
import unittest
from urllib.parse import urlsplit, urlunsplit
from unittest import mock

import psycopg

from pipeline.config import DATABASE_URL
from pipeline.storage import pg_store as store

TEST_DB = "docchat_test_admin"
_url = urlsplit(DATABASE_URL)
if _url.hostname not in ("localhost", "127.0.0.1", "::1"):
    raise unittest.SkipTest("these tests create a database: local server only")


def _server():
    return psycopg.connect(DATABASE_URL, autocommit=True)


def setUpModule():
    global app, admin_api, create_access_token, TestClient, FastAPI
    with _server() as conn:
        conn.execute(f"DROP DATABASE IF EXISTS {TEST_DB} WITH (FORCE)")
        conn.execute(f"CREATE DATABASE {TEST_DB}")
    store.DATABASE_URL = urlunsplit(_url._replace(path=f"/{TEST_DB}"))
    from fastapi import FastAPI
    from fastapi.testclient import TestClient
    from app.api import admin as admin_api
    from app.core.security import create_access_token
    from app.main import app  # creates the tables


def tearDownModule():
    store.DATABASE_URL = DATABASE_URL
    with _server() as conn:
        conn.execute(f"DROP DATABASE IF EXISTS {TEST_DB} WITH (FORCE)")


class AdminTest(unittest.TestCase):
    def setUp(self):
        self.db = store.get_conn()
        self.db.execute("TRUNCATE admin_audit_log, users CASCADE")
        self.client = TestClient(app)
        self.admin_id, self.admin = self.make_user("admin@e2e.invalid", role="admin")
        self.user_id, self.user = self.make_user("user@e2e.invalid")

    def tearDown(self):
        self.db.close()

    def make_user(self, email, role="user"):
        user_id, plan = store.upsert_google_user(self.db, email, email, "Test")
        self.db.execute("UPDATE users SET role = %s WHERE id = %s", (role, user_id))
        return user_id, {"Authorization": "Bearer " + create_access_token(user_id, plan)}

    def value(self, sql, *params):
        return self.db.execute(sql, params).fetchone()[0]

    def audit_rows(self):
        return self.value("SELECT count(*) FROM admin_audit_log")

    def act(self, action, body=None, user_id=None):
        return self.client.post(f"/api/3eye/users/{user_id or self.user_id}/{action}",
                                headers=self.admin, json=body or {})

    def admin_routes(self):
        """(method, path) of every admin route, from the router itself."""
        probe = FastAPI()
        probe.include_router(admin_api.router)
        return [(method.upper(), path.replace("{user_id}", self.user_id))
                for path, methods in probe.openapi()["paths"].items() for method in methods]

    # --- hidden from everyone else

    def test_outsiders_get_404_everywhere(self):
        routes = self.admin_routes()
        self.assertGreaterEqual(len(routes), 11)
        _, blocked_admin = self.make_user("gone@e2e.invalid", role="admin")
        self.db.execute("UPDATE users SET status = 'blocked' WHERE email = 'gone@e2e.invalid'")
        outsiders = {"signed out": {}, "bad token": {"Authorization": "Bearer nonsense"},
                     "normal user": self.user, "blocked admin": blocked_admin}
        for who, headers in outsiders.items():
            for method, path in routes:
                with self.subTest(who=who, method=method, path=path):
                    response = self.client.request(method, path, headers=headers, json={"plan": "pro", "blocked": True})
                    self.assertEqual((response.status_code, response.json()), (404, {"detail": "Not Found"}))
        self.assertEqual(self.audit_rows(), 0)

    def test_nothing_reveals_the_panel(self):
        """Wrong method, broken JSON, unknown paths and /docs look like any missing route."""
        path = f"/api/3eye/users/{self.user_id}/plan"
        for response in (
            self.client.get(path),
            self.client.delete("/api/3eye/me"),
            self.client.post(path, content=b"{broken", headers={"Content-Type": "application/json"}),
            self.client.get("/api/3eye/users?page=abc"),
            self.client.get("/api/3eye/nothing/here"),
            self.client.get("/api/3eye/users/", follow_redirects=False),
        ):
            self.assertEqual(response.status_code, 404)
        self.assertNotIn("3eye", self.client.get("/openapi.json").text)

    def test_role_comes_from_the_database(self):
        self.assertEqual(self.client.get("/api/3eye/me", headers=self.admin).status_code, 200)
        self.db.execute("UPDATE users SET role = 'user' WHERE id = %s", (self.admin_id,))
        # same token, no longer an admin
        self.assertEqual(self.client.get("/api/3eye/me", headers=self.admin).status_code, 404)

    def test_admin_can_read_every_page(self):
        for method, path in self.admin_routes():
            if method == "GET":
                with self.subTest(path=path):
                    self.assertEqual(self.client.get(path, headers=self.admin).status_code, 200)

    def test_user_detail_has_no_chat_text(self):
        document_id = store.create_document(self.db, self.user_id, "a.pdf")
        store.save_exchange(self.db, self.user_id, document_id, "secret question", "secret answer", [1])
        response = self.client.get(f"/api/3eye/users/{self.user_id}", headers=self.admin)
        self.assertNotIn("secret", response.text)

    # --- actions

    def assert_one_audit_row(self, name, response):
        self.assertEqual(response.status_code, 200, response.text)
        self.assertEqual(self.audit_rows(), 1)
        action, admin_id, target, details = self.db.execute(
            "SELECT action, admin_id, target_user_id, details FROM admin_audit_log").fetchone()
        self.assertEqual((action, str(admin_id), str(target)), (name, self.admin_id, self.user_id))
        self.assertEqual(set(details), {"before", "after"})
        self.db.execute("TRUNCATE admin_audit_log")
        return details

    def test_each_action_writes_one_audit_row(self):
        details = self.assert_one_audit_row("change_plan", self.act("plan", {"plan": "plus"}))
        self.assertEqual((details["before"]["plan"], details["after"]["plan"]), ("free", "plus"))
        self.assertEqual(self.value("SELECT provider FROM subscriptions WHERE status = 'active'"), "manual")

        self.db.execute("INSERT INTO usage_counters (user_id, period_start, questions_used, cost_usd) "
                        "VALUES (%s, (now() AT TIME ZONE 'UTC')::date, 7, 0.5) ON CONFLICT (user_id, period_start) "
                        "DO UPDATE SET questions_used = 7, cost_usd = 0.5", (self.user_id,))
        details = self.assert_one_audit_row("renew_period", self.act("renew"))
        self.assertEqual((details["before"]["questions"], details["after"]["questions"]), (7, 0))
        self.assertEqual(float(self.value("SELECT sum(cost_usd) FROM usage_counters")), 0.5)

        self.db.execute("UPDATE usage_counters SET questions_used = 3")
        details = self.assert_one_audit_row("reset_usage", self.act("reset-usage"))
        self.assertEqual((details["before"]["questions"], details["after"]["questions"]), (3, 0))

        self.assert_one_audit_row("block_user", self.act("block", {"blocked": True}))
        self.assert_one_audit_row("unblock_user", self.act("block", {"blocked": False}))

        details = self.assert_one_audit_row("change_plan", self.act("plan", {"plan": "free"}))
        self.assertEqual((details["before"]["plan"], details["after"]["plan"]), ("plus", "free"))
        self.assertEqual(self.value("SELECT count(*) FROM subscriptions WHERE status = 'active'"), 0)

    def test_refused_actions_write_nothing(self):
        self.assertEqual(self.act("renew").status_code, 400)  # free has no period
        self.assertEqual(self.act("block", {"blocked": True}, user_id=self.admin_id).status_code, 400)
        self.assertEqual(self.act("plan", {"plan": "gold"}).status_code, 422)
        self.assertEqual(self.act("reset-usage", user_id="00000000-0000-0000-0000-000000000000").status_code, 404)
        self.assertEqual(self.audit_rows(), 0)

    def test_action_is_undone_if_the_audit_row_fails(self):
        with mock.patch("app.api.admin.actions.audit", side_effect=RuntimeError("audit failed")):
            client = TestClient(app, raise_server_exceptions=False)
            response = client.post(f"/api/3eye/users/{self.user_id}/block", headers=self.admin, json={"blocked": True})
        self.assertEqual(response.status_code, 500)
        self.assertEqual(self.value("SELECT status FROM users WHERE id = %s", self.user_id), "active")

    def test_blocked_user_gets_403(self):
        self.act("block", {"blocked": True})
        ask = self.client.post("/ask", headers=self.user, json={"question": "hello"})
        self.assertEqual((ask.status_code, ask.json()), (403, {"detail": "Your account is suspended"}))
        for path in ("/me", "/documents", "/auth/session"):
            self.assertEqual(self.client.get(path, headers=self.user).status_code, 403, path)
        self.act("block", {"blocked": False})
        self.assertEqual(self.client.get("/me", headers=self.user).status_code, 200)

    def test_last_seen_at_most_every_five_minutes(self):
        seen = lambda: self.value("SELECT last_seen_at FROM users WHERE id = %s", self.user_id)
        self.client.get("/me", headers=self.user)
        first = seen()
        self.assertIsNotNone(first)
        self.client.get("/me", headers=self.user)
        self.assertEqual(seen(), first)
        self.db.execute("UPDATE users SET last_seen_at = now() - interval '6 minutes' WHERE id = %s", (self.user_id,))
        self.client.get("/me", headers=self.user)
        self.assertGreater(seen(), first)

    def test_plan_edits_survive_a_restart(self):
        self.db.execute("UPDATE plans SET monthly_questions = 5 WHERE id = 'plus'")
        store.init_db(self.db)
        self.assertEqual(self.value("SELECT monthly_questions FROM plans WHERE id = 'plus'"), 5)


if __name__ == "__main__":
    unittest.main()
