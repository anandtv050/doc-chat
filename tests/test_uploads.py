"""Upload checks and the parser process.

    python -m unittest tests.test_uploads
"""
import tempfile
import unittest
from pathlib import Path
from unittest import mock
from urllib.parse import urlsplit

import pymupdf

from pipeline import config
from pipeline.ingestion.sandbox import Rejected, parse_pdf
from pipeline.storage import pg_store as store
from tests.support import create_database, drop_database

TEST_DB = "docchat_test_uploads"


def make_pdf(pages: int = 1, password: str | None = None) -> bytes:
    pdf = pymupdf.open()
    for number in range(pages):
        pdf.new_page().insert_text((72, 72), f"Report injuries to your supervisor. Page {number + 1}.")
    options = {"encryption": pymupdf.PDF_ENCRYPT_AES_256, "user_pw": password, "owner_pw": password} if password else {}
    return pdf.tobytes(**options)


def setUpModule():
    global rate_limit, app, files, create_access_token, TestClient, Reply
    create_database(TEST_DB)
    from fastapi.testclient import TestClient
    from pipeline.storage import files
    from app.core.security import create_access_token
    from app.core import rate_limit
    from app.main import app
    from pipeline.generation.llm import Reply


def test_storage(folder: str):
    """The configured S3 stand-in if it runs on this machine, else a temporary folder."""
    if urlsplit(config.AWS_ENDPOINT_URL_S3).hostname in ("localhost", "127.0.0.1") and config.S3_BUCKET:
        return files.S3Storage()
    return files.LocalStorage(Path(folder))


def tearDownModule():
    drop_database(TEST_DB)


class ParserTest(unittest.TestCase):
    def setUp(self):
        rate_limit.reset()
        self.folder = tempfile.TemporaryDirectory()
        self.addCleanup(self.folder.cleanup)

    def parse(self, data: bytes, max_pages=50, timeout=60):
        path = Path(self.folder.name, "file.pdf")
        path.write_bytes(data)
        return parse_pdf(str(path), "d", max_pages, timeout)

    def test_reads_a_normal_file(self):
        self.assertIn("supervisor", self.parse(make_pdf(2))[1].text)

    def test_rejects(self):
        for data, options, expected in (
            (make_pdf(password="secret"), {}, "password"),
            (make_pdf(3), {"max_pages": 2}, "up to 2"),
            (b"%PDF-1.7 this is not one", {}, "damaged"),
            (make_pdf(), {"timeout": 0.01}, "too long"),
        ):
            with self.subTest(expected=expected), self.assertRaisesRegex(Rejected, expected):
                self.parse(data, **options)


class UploadTest(unittest.TestCase):
    def setUp(self):
        rate_limit.reset()
        self.db = store.get_conn()
        self.addCleanup(self.db.close)
        self.db.execute("TRUNCATE users CASCADE")
        user_id, plan = store.upsert_google_user(self.db, "u@e2e.invalid", "u@e2e.invalid", "Test")
        self.headers = {"Authorization": "Bearer " + create_access_token(user_id, plan)}
        self.client = TestClient(app)
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.storage = test_storage(folder.name)
        patches = (mock.patch("app.api.documents.storage", self.storage),
                   mock.patch("pipeline.ingest.storage", self.storage),
                   mock.patch("pipeline.generation.suggest.chat",
                              lambda *a, **kw: Reply('{"questions": []}', "gpt-4o", 1, 1, 1)))
        for patch in patches:
            patch.start()
            self.addCleanup(patch.stop)

    def upload(self, data: bytes):
        return self.client.post("/documents", headers=self.headers, files={"file": ("a.pdf", data, "application/pdf")})

    def status_of(self, response):
        self.assertEqual(response.status_code, 200, response.text)
        return self.client.get(f"/documents/{response.json()['document_id']}", headers=self.headers).json()

    def used(self):
        return self.client.get("/me", headers=self.headers).json()["documents_used"]

    def test_a_renamed_file_is_refused_before_it_is_counted(self):
        response = self.upload(b"MZ this is a program")
        self.assertEqual((response.status_code, response.json()["detail"]), (400, "That file isn't a PDF."))
        self.assertEqual(self.used(), 0)

    def test_a_rejected_file_says_why_and_is_given_back(self):
        for data, expected in ((make_pdf(password="x"), "password"), (make_pdf(51), "up to 50")):
            with self.subTest(expected=expected):
                document = self.status_of(self.upload(data))
                self.assertEqual(document["status"], "failed")
                self.assertIn(expected, document["error"])
                self.assertEqual(self.used(), 0)

    def test_a_good_file_becomes_ready(self):
        data = make_pdf(2)
        document = self.status_of(self.upload(data))
        url = f"/documents/{document['id']}"
        self.assertEqual(self.client.get(f"{url}/file", headers=self.headers).content, data)
        self.assertEqual((document["status"], document["error"]), ("ready", None))
        self.assertEqual(self.used(), 1)
        self.assertEqual(self.client.delete(url, headers=self.headers).status_code, 200)
        self.assertIsNone(self.storage.open(files.file_name(document["id"])))


if __name__ == "__main__":
    unittest.main()
