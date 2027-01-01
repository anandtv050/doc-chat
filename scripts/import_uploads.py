"""Run once: puts PDFs uploaded before files moved into the database (data/uploads) into it.

    python scripts/import_uploads.py                 # the database in .env
    DATABASE_URL=... python scripts/import_uploads.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from pipeline.storage.pg_store import get_conn, init_db, save_file  # noqa: E402

UPLOADS = Path(__file__).resolve().parent.parent / "data" / "uploads"

conn = get_conn()
init_db(conn)
done = missing = 0
for document_id, user_id in conn.execute(
    "SELECT d.id, d.user_id FROM documents d WHERE NOT EXISTS "
    "(SELECT 1 FROM document_files f WHERE f.document_id = d.id)"
).fetchall():
    path = UPLOADS / f"{document_id}.pdf"
    if path.is_file():
        save_file(conn, user_id, document_id, path.read_bytes())
        done += 1
    else:
        missing += 1
print(f"imported {done}, no file on disk for {missing}")
