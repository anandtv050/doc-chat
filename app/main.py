from fastapi import FastAPI

from app.api import auth, chat, documents
from pipeline.storage.pg_store import get_conn, init_db

app = FastAPI(title="docchat")
init_db(get_conn())

app.include_router(auth.router)
app.include_router(documents.router)
app.include_router(chat.router, prefix="/chat")


@app.get("/health")
def health():
    return {"status": "ok"}