"""The served web app: one HTML file per public page, robots.txt, and where Clarity is named.
No database and no frontend build: a stand-in `dist` is enough.

    python -m unittest tests.test_web_pages
"""
import re
import tempfile
import unittest
from pathlib import Path

from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.core.pages import PUBLIC_PAGES
from app.web_pages import add_robots, serve_web_app

CONTENT = Path(__file__).parent.parent / "frontend" / "src" / "content" / "pages.js"
BROWSER = {"Accept": "text/html"}


def client(dist: Path, analytics: bool) -> TestClient:
    (dist / "assets").mkdir(exist_ok=True)
    (dist / "pages").mkdir(exist_ok=True)
    for path in PUBLIC_PAGES:
        name = path.strip("/") or "home"
        (dist / "pages" / f"{name}.html").write_text(f"<head></head>page {name}", encoding="utf-8")
    (dist / "app.html").write_text("<head></head>shell", encoding="utf-8")
    app = FastAPI()
    add_robots(app)
    serve_web_app(app, dist, analytics)
    return TestClient(app)


class WebPagesTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.dist = Path(folder.name)

    def test_server_and_web_app_list_the_same_public_pages(self):
        paths = re.findall(r"^\s*path: '([^']+)'", CONTENT.read_text(encoding="utf-8"), re.MULTILINE)
        self.assertEqual(sorted(paths), sorted(PUBLIC_PAGES))

    def test_each_address_gets_its_own_page(self):
        web = client(self.dist, analytics=False)
        self.assertIn("page home", web.get("/").text)
        self.assertIn("page chat-with-pdf", web.get("/chat-with-pdf").text)
        self.assertIn("shell", web.get("/pdf").text)
        unknown = web.get("/3eye", headers=BROWSER)
        self.assertEqual((unknown.status_code, "shell" in unknown.text), (404, True))

    def test_clarity_is_named_only_in_production_and_never_for_unknown_addresses(self):
        web = client(self.dist, analytics=True)
        for path in ("/", "/pdf"):
            self.assertIn("docchat-clarity", web.get(path).text)
        for path in ("/3eye", "/3eye/users", "/nothing"):
            self.assertNotIn("docchat-clarity", web.get(path, headers=BROWSER).text)
        self.assertNotIn("docchat-clarity", client(self.dist, analytics=False).get("/").text)

    def test_robots(self):
        text = client(self.dist, analytics=False).get("/robots.txt").text
        for line in ("Disallow: /pdf", "Disallow: /3eye", "Disallow: /api", "Disallow: /auth",
                     "Sitemap: https://docchat.co-mate.tech/sitemap.xml"):
            self.assertIn(line, text)


if __name__ == "__main__":
    unittest.main()
