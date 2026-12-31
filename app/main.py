from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.api import auth, chat, documents
from pipeline.storage.pg_store import get_conn, init_db

STATIC_DIR = Path(__file__).parent / "static"

app = FastAPI(title="docchat")
init_db(get_conn())

app.include_router(auth.router)
app.include_router(documents.router)
app.include_router(chat.router, prefix="/chat")
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


@app.get("/", include_in_schema=False)
def home():
    return FileResponse(STATIC_DIR / "home.html")


@app.get("/pdf", include_in_schema=False)
def pdf_page():
    return FileResponse(STATIC_DIR / "pdf.html")


@app.get("/how-it-works", include_in_schema=False)
def how_it_works():
    return FileResponse(STATIC_DIR / "how-it-works.html")


@app.get("/health")
def health():
    return {"status": "ok"}
