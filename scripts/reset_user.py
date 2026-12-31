"""Dev only: give a user their questions back for the current period. Documents and history stay.

    python scripts/reset_user.py <email>
"""
import sys
from pathlib import Path
from urllib.parse import urlsplit

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))  # so `app` and `pipeline` can be imported

from app.core.entitlements import get_entitlements  # noqa: E402
from pipeline.config import DATABASE_URL  # noqa: E402
from pipeline.storage.pg_store import get_conn  # noqa: E402

if len(sys.argv) != 2:
    sys.exit("usage: python scripts/reset_user.py <email>")
if urlsplit(DATABASE_URL).hostname not in ("localhost", "127.0.0.1", "::1"):
    sys.exit("refused: DATABASE_URL is not a local database (this script is for development)")

email = sys.argv[1].strip().lower()
conn = get_conn()
row = conn.execute("SELECT id FROM users WHERE email = %s", (email,)).fetchone()
if not row:
    sys.exit(f"no user with email {email}")
conn.execute(
    "UPDATE usage_counters SET questions_used = 0 WHERE user_id = %s AND period_start = %s",
    (row[0], get_entitlements(conn, str(row[0]))["period_start"]),
)
print(f"{email}: questions_used = 0")
