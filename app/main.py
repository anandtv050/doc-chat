import logging
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.exception_handlers import http_exception_handler
from fastapi.responses import FileResponse, PlainTextResponse
from fastapi.staticfiles import StaticFiles
from starlette.exceptions import HTTPException as HTTPError

from app.api import admin, auth, chat, documents, me, messages, plans
from app.api.admin.gate import admin_gate
from app.core.config import IS_PROD
from app.core.logs import setup_logging
from app.core.web_security import security_headers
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
    @app.get("/robots.txt", include_in_schema=False)
    def robots():
        return PlainTextResponse("User-agent: *\nDisallow: /\n")

    if not isinstance(storage, S3Storage):
        logging.getLogger("docchat").warning(
            "Object storage is not set up: uploaded files are kept on local disk and will not survive a restart")


# Production: serve the built web app (`npm run build`) from the same domain as the API.
# In development there may be no build; Vite serves the app on :5173 instead.
if DIST.is_dir():
    app.mount("/assets", StaticFiles(directory=DIST / "assets"), name="assets")

    @app.get("/", include_in_schema=False)
    @app.get("/pdf", include_in_schema=False)
    @app.get("/how-it-works", include_in_schema=False)
    def web_app():
        # no-cache: after a deploy, browsers must pick up the new asset file names.
        return FileResponse(DIST / "index.html", headers={"Cache-Control": "no-cache"})

    @app.get("/favicon.svg", include_in_schema=False)
    def favicon():
        return FileResponse(DIST / "favicon.svg")

    @app.exception_handler(404)
    async def not_found(request: Request, exc: HTTPError):
        """A browser opening any other URL gets the app, which shows its own "not found" page
        (/3eye included, so it looks like any unknown address)."""
        wants_page = request.method == "GET" and "text/html" in request.headers.get("accept", "")
        if wants_page and not request.url.path.startswith("/api/"):
            return FileResponse(DIST / "index.html", status_code=404, headers={"Cache-Control": "no-cache"})
        return await http_exception_handler(request, exc)
