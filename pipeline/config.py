import os

from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://docchat:docchat@localhost:5432/docchat")
CHUNK_SIZE = int(os.getenv("CHUNK_SIZE", "700"))
CHUNK_OVERLAP = int(os.getenv("CHUNK_OVERLAP", "100"))
INGEST_TIMEOUT_SECONDS = int(os.getenv("INGEST_TIMEOUT_SECONDS", "120"))
TOP_K = int(os.getenv("TOP_K", "3"))
MIN_SIMILARITY = float(os.getenv("MIN_SIMILARITY", "0.45"))