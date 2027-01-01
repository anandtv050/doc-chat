import logging
from pathlib import Path

from fastapi import FastAPI

from app.api import admin, auth, chat, documents, me, messages, plans
from app.api.admin.gate import admin_gate
from app.core.config import IS_PROD
from app.core.logs import setup_logging
from app.core.web_security import security_headers
from app.web_pages import add_robots, serve_web_app
from pipeline.storage.files import S3Storage, storage
from pipeline.storage.pg_store import get_conn, init_db

DIST = Path(__file__).parent.parent / "frontend" / "dist"

setup_logging()
# No API explorer or schema in production.
app = FastAPI(title="docchat", **({"docs_url": None, "redoc_url": None, "openapi_url": None} if IS_PROD else {}))
with get_conn() as conn:
    init_db(conn)

app.include_router(auth.router)
app.include_router(documents.router)
app.include_router(chat.router)
app.include_router(me.router)
app.include_router(plans.router)
app.include_router(messages.router)
# Not listed in /docs: the panel is not advertised.
app.include_router(admin.router, include_in_schema=False)
app.middleware("http")(admin_gate)
app.middleware("http")(security_headers)  # outermost, so refusals carry the headers too


@app.get("/health")
def health():
    """For Render and the keep-alive ping. No database, so Neon may sleep."""
    return {"ok": True}


if IS_PROD:
    add_robots(app)
    if not isinstance(storage, S3Storage):
        logging.getLogger("docchat").warning(
            "Object storage is not set up: uploaded files are kept on local disk and will not survive a restart")


# Production serves the built web app too. In development there may be no build; Vite serves
# the app on :5173 instead.
if DIST.is_dir():
    serve_web_app(app, DIST, analytics=IS_PROD)
