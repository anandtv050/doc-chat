import os

from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = (os.getenv("DATABASE_URL") or "postgresql://docchat:docchat@localhost:5432/docchat")
CHUNK_SIZE = int((os.getenv("CHUNK_SIZE") or "700"))
CHUNK_OVERLAP = int((os.getenv("CHUNK_OVERLAP") or "100"))
INGEST_TIMEOUT_SECONDS = int((os.getenv("INGEST_TIMEOUT_SECONDS") or "120"))
TOP_K = int((os.getenv("TOP_K") or "3"))
MIN_SIMILARITY = float((os.getenv("MIN_SIMILARITY") or "0.45"))

# Uploaded PDFs go to S3-compatible storage (Neon Object Storage) when the endpoint and bucket are
# set, else to data/uploads on this machine. The names are the AWS standard ones, as Neon issues them.
AWS_ENDPOINT_URL_S3 = os.getenv("AWS_ENDPOINT_URL_S3", "").strip()
AWS_ACCESS_KEY_ID = os.getenv("AWS_ACCESS_KEY_ID", "").strip()
AWS_SECRET_ACCESS_KEY = os.getenv("AWS_SECRET_ACCESS_KEY", "").strip()
AWS_REGION = os.getenv("AWS_REGION", "").strip()
S3_BUCKET = os.getenv("S3_BUCKET", "").strip()
