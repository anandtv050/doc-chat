import os

from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = (os.getenv("DATABASE_URL") or "postgresql://docchat:docchat@localhost:5432/docchat")
CHUNK_SIZE = int((os.getenv("CHUNK_SIZE") or "700"))
CHUNK_OVERLAP = int((os.getenv("CHUNK_OVERLAP") or "100"))
INGEST_TIMEOUT_SECONDS = int((os.getenv("INGEST_TIMEOUT_SECONDS") or "120"))
TOP_K = int((os.getenv("TOP_K") or "3"))
MIN_SIMILARITY = float((os.getenv("MIN_SIMILARITY") or "0.45"))

# Uploaded PDFs go to Cloudflare R2 when these four are set, else to data/uploads on this machine.
R2_ACCOUNT_ID = os.getenv("R2_ACCOUNT_ID", "").strip()
R2_ACCESS_KEY_ID = os.getenv("R2_ACCESS_KEY_ID", "").strip()
R2_SECRET_ACCESS_KEY = os.getenv("R2_SECRET_ACCESS_KEY", "").strip()
R2_BUCKET = os.getenv("R2_BUCKET", "").strip()
# Only for testing against another S3-compatible server. Normally made from the account id.
R2_ENDPOINT_URL = os.getenv("R2_ENDPOINT_URL", "").strip()
