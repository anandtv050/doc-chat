"""A throwaway database on the local server, shared by the security tests."""
import unittest
from urllib.parse import urlsplit, urlunsplit

import psycopg

from pipeline.config import DATABASE_URL
from pipeline.storage import pg_store as store

_url = urlsplit(DATABASE_URL)
if _url.hostname not in ("localhost", "127.0.0.1", "::1"):
    raise unittest.SkipTest("these tests create a database: local server only")


def _server():
    return psycopg.connect(DATABASE_URL, autocommit=True)


def create_database(name: str):
    """Point the app at a new, empty database with the schema applied."""
    with _server() as conn:
        conn.execute(f"DROP DATABASE IF EXISTS {name} WITH (FORCE)")
        conn.execute(f"CREATE DATABASE {name}")
    store.DATABASE_URL = urlunsplit(_url._replace(path=f"/{name}"))
    with store.get_conn() as conn:
        store.init_db(conn)


def drop_database(name: str):
    store.DATABASE_URL = DATABASE_URL
    with _server() as conn:
        conn.execute(f"DROP DATABASE IF EXISTS {name} WITH (FORCE)")
