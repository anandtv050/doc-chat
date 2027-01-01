"""Run once: copies the local production database (docchat_prod) into an empty hosted one.

    python scripts/copy_db_to_cloud.py

The target is the CLOUD_DATABASE_URL line of .env.prod.
"""
import subprocess
import sys
from pathlib import Path

import psycopg
from dotenv import dotenv_values

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from pipeline.storage.pg_store import init_db  # noqa: E402

CONTAINER, SOURCE = "doc-chat-db-1", "docchat_prod"


def docker(*command, **kwargs):
    return subprocess.run(["docker", "exec", "-i", CONTAINER, *command], check=True, **kwargs)


def main():
    env = Path(__file__).resolve().parent.parent / ".env.prod"
    target = (dotenv_values(env, encoding="utf-8-sig").get("CLOUD_DATABASE_URL") or "").strip()
    if not target:
        sys.exit("add a CLOUD_DATABASE_URL line to .env.prod first")
    with psycopg.connect(target, autocommit=True) as conn:
        init_db(conn)  # tables, roles and security rules
        if conn.execute("SELECT count(*) FROM users").fetchone()[0]:
            sys.exit("refused: the hosted database already has users")
        conn.execute("TRUNCATE plans CASCADE")  # the copy brings its own
    data = docker("pg_dump", "-U", "docchat", "--data-only", "--no-owner", SOURCE, capture_output=True).stdout
    # One transaction: all of it arrives, or none.
    docker("psql", target, "-q", "-v", "ON_ERROR_STOP=1", "-1", input=data, stdout=subprocess.DEVNULL)
    with psycopg.connect(target) as conn:
        for table in ("users", "documents", "document_files", "chunks", "messages"):
            print(table, conn.execute(f"SELECT count(*) FROM {table}").fetchone()[0])


main()
