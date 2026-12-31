from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.api import auth, chat, documents, me, messages, plans
from pipeline.storage.pg_store import get_conn, init_db

DIST = Path(__file__).parent.parent / "frontend" / "dist"

app = FastAPI(title="docchat")
init_db(get_conn())

app.include_router(auth.router)
app.include_router(documents.router)
app.include_router(chat.router)
app.include_router(me.router)
app.include_router(plans.router)
app.include_router(messages.router)


@app.get("/health")
def health():
    return {"status": "ok"}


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
