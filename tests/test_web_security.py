"""Rate limits, forged requests, cookies and headers.

    python -m unittest tests.test_web_security
"""
import unittest
from unittest import mock

from pipeline.storage import pg_store as store
from tests.support import create_database, drop_database

TEST_DB = "docchat_test_web"


def setUpModule():
    global app, rate_limit, web_security, security, create_access_token, TestClient
    create_database(TEST_DB)
    from fastapi.testclient import TestClient
    from app.core import rate_limit, security, web_security
    from app.core.security import create_access_token
    from app.main import app


def tearDownModule():
    drop_database(TEST_DB)


class WebSecurityTest(unittest.TestCase):
    def setUp(self):
        rate_limit.reset()
        with store.get_conn() as db:
            db.execute("TRUNCATE users CASCADE")
            self.user_id, plan = store.upsert_google_user(db, "u@e2e.invalid", "u@e2e.invalid", "Test")
        self.token = create_access_token(self.user_id, plan)
        self.bearer = {"Authorization": "Bearer " + self.token}
        self.ours = web_security._origin(web_security.FRONTEND_URL)
        self.client = TestClient(app, follow_redirects=False)

    def signed_in_browser(self):
        client = TestClient(app, follow_redirects=False)
        client.cookies.set(security.SESSION_COOKIE, self.token)
        return client

    def statuses(self, times, call):
        return [call().status_code for _ in range(times)]

    def test_ask_is_limited_to_20_a_minute(self):
        call = lambda: self.client.post("/ask", headers=self.bearer, json={"question": ""})
        self.assertEqual(self.statuses(21, call), [400] * 20 + [429])
        refused = call()
        self.assertIn("Too many requests", refused.json()["detail"])
        self.assertGreater(int(refused.headers["retry-after"]), 0)

    def test_uploads_are_limited_to_5_an_hour(self):
        call = lambda: self.client.post("/documents", headers=self.bearer, files={"file": ("a.txt", b"x")})
        self.assertEqual(self.statuses(6, call), [400] * 5 + [429])

    def test_sign_in_is_limited_to_10_a_minute(self):
        self.assertEqual(self.statuses(11, lambda: self.client.get("/auth/google/login"))[-2:], [307, 429])

    def test_limit_applies_to_the_address_even_without_a_user(self):
        call = lambda: self.client.post("/ask", json={"question": "x"})
        self.assertEqual(self.statuses(21, call)[-2:], [401, 429])

    def test_changes_from_another_origin_are_refused(self):
        browser = self.signed_in_browser()
        for origin in ("https://attacker.example", "null", None):
            headers = {"Origin": origin} if origin else {}
            for method, path in (("POST", "/ask"), ("DELETE", "/documents/00000000-0000-0000-0000-000000000000"),
                                 ("PUT", "/messages/1/feedback"), ("POST", "/auth/logout")):
                with self.subTest(origin=origin, method=method, path=path):
                    response = browser.request(method, path, headers=headers, json={"question": "x", "rating": 1})
                    self.assertEqual(response.status_code, 403, response.text)

    def test_our_own_origin_reads_and_scripts_are_allowed(self):
        browser = self.signed_in_browser()
        ours = browser.post("/ask", headers={"Origin": self.ours}, json={"question": ""})
        self.assertEqual(ours.status_code, 400)  # got through to the route
        self.assertEqual(browser.get("/me", headers={"Origin": "https://attacker.example"}).status_code, 200)
        self.assertEqual(self.client.post("/ask", headers=self.bearer, json={"question": ""}).status_code, 400)

    def test_cookie_flags_and_expiry(self):
        cookie = self.signed_in_browser().post("/auth/logout", headers={"Origin": self.ours}).headers["set-cookie"].lower()
        for part in ("docchat_session=", "max-age=0", "httponly", "samesite=lax"):
            self.assertIn(part, cookie)

    def test_production_needs_our_origin_for_every_change(self):
        with mock.patch.object(web_security, "IS_PROD", True):
            for origin, expected in ((None, 403), ("https://attacker.example", 403), (self.ours, 400)):
                with self.subTest(origin=origin):
                    headers = {**self.bearer, **({"Origin": origin} if origin else {})}
                    response = self.client.post("/ask", headers=headers, json={"question": ""})
                    self.assertEqual(response.status_code, expected)
            self.assertEqual(self.client.get("/health").headers["x-robots-tag"], "noindex")

    def test_production_lets_only_public_pages_be_indexed_and_measured(self):
        with mock.patch.object(web_security, "IS_PROD", True):
            for path in ("/", "/chat-with-pdf", "/sitemap.xml"):
                with self.subTest(path=path):
                    self.assertNotIn("x-robots-tag", self.client.get(path).headers)
            for path in ("/pdf", "/3eye", "/api/3eye/me", "/auth/session", "/no-such-page"):
                with self.subTest(path=path):
                    self.assertEqual(self.client.get(path).headers["x-robots-tag"], "noindex")
            self.assertIn("clarity.ms", self.client.get("/pdf").headers["content-security-policy"])
            self.assertNotIn("clarity.ms", self.client.get("/3eye").headers["content-security-policy"])

    def test_headers(self):
        headers = self.client.get("/health").headers
        self.assertIn("frame-ancestors 'none'", headers["content-security-policy"])
        self.assertEqual(headers["x-content-type-options"], "nosniff")
        self.assertIn("referrer-policy", headers)
        with mock.patch.object(web_security, "COOKIE_SECURE", True):
            self.assertIn("max-age", self.client.get("/health").headers["strict-transport-security"])


if __name__ == "__main__":
    unittest.main()
