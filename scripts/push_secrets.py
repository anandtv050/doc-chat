"""Copies the settings in .env.prod to the Cloudflare Worker as secrets. Prints names, never values.

    python scripts/push_secrets.py            (after `npx wrangler login`)

The hosted database's connection string is read from the CLOUD_DATABASE_URL line of .env.prod
and sent as DATABASE_URL.
"""
import json
import shutil
import subprocess
import sys
from pathlib import Path

from dotenv import dotenv_values

ROOT = Path(__file__).resolve().parent.parent
# FRONTEND_URL and GOOGLE_REDIRECT_URI are not secret: they are in wrangler.jsonc.
SECRETS = (
    "JWT_SECRET", "JWT_EXPIRE_HOURS", "GOOGLE_CLIENT_ID", "GOOGLE_CLIENT_SECRET",
    "AZURE_OPENAI_ENDPOINT", "AZURE_OPENAI_API_KEY", "AZURE_OPENAI_CHAT_DEPLOYMENT", "OPENAI_API_VERSION",
    "CHUNK_SIZE", "CHUNK_OVERLAP", "TOP_K", "MIN_SIMILARITY",
)


def main():
    values = dotenv_values(ROOT / ".env.prod", encoding="utf-8-sig")
    if not values:
        sys.exit(".env.prod was not found or is empty")
    secrets = {name: values[name] for name in SECRETS if values.get(name)}

    database = (values.get("CLOUD_DATABASE_URL") or "").strip()
    if not database.startswith(("postgresql://", "postgres://")) or "localhost" in database:
        sys.exit("add a CLOUD_DATABASE_URL line with the hosted database's connection string to .env.prod")
    secrets["DATABASE_URL"] = database

    print("sending:", ", ".join(secrets))
    npx = shutil.which("npx") or sys.exit("npx was not found: install Node.js")
    done = subprocess.run([npx, "wrangler", "secret", "bulk"], input=json.dumps(secrets), text=True, cwd=ROOT)
    sys.exit(done.returncode)


main()
