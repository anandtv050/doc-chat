"""Dev only: give a user the admin role. There is no way to do this from the web app or API.

    python scripts/make_admin.py <email>
"""
import sys
from pathlib import Path
from urllib.parse import urlsplit

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))  # so `pipeline` can be imported

from pipeline.config import DATABASE_URL  # noqa: E402
from pipeline.storage.pg_store import get_conn  # noqa: E402

if len(sys.argv) != 2:
    sys.exit("usage: python scripts/make_admin.py <email>")
if urlsplit(DATABASE_URL).hostname not in ("localhost", "127.0.0.1", "::1"):
    sys.exit("refused: DATABASE_URL is not a local database (this script is for development)")

email = sys.argv[1].strip().lower()
row = get_conn().execute("UPDATE users SET role = 'admin' WHERE email = %s RETURNING id", (email,)).fetchone()
if not row:
    sys.exit(f"no user with email {email} (sign in to the app once first)")
print(f"{email} is now an admin")
