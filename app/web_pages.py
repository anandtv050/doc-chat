"""Production: serves the built web app (`npm run build`) from the same domain as the API."""
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.exception_handlers import http_exception_handler
from fastapi.responses import FileResponse, HTMLResponse, PlainTextResponse
from fastapi.staticfiles import StaticFiles
from starlette.exceptions import HTTPException as HTTPError

from app.core.pages import APP_PAGE, CLARITY_ID, PUBLIC_PAGES, SITE_URL

ROBOTS = f"""User-agent: *
Allow: /
Disallow: /pdf
Disallow: /3eye
Disallow: /api
Disallow: /auth
Sitemap: {SITE_URL}/sitemap.xml
"""
# no-cache: after a deploy, browsers must pick up the new asset file names.
NO_CACHE = {"Cache-Control": "no-cache"}


def add_robots(app: FastAPI) -> None:
    @app.api_route("/robots.txt", methods=["GET", "HEAD"], include_in_schema=False)
    def robots():
        return PlainTextResponse(ROBOTS)


def serve_web_app(app: FastAPI, dist: Path, analytics: bool) -> None:
    """`dist` holds what frontend/prerender.js wrote. `analytics`: name the Clarity project in
    the pages that may load it (production only)."""
    app.mount("/assets", StaticFiles(directory=dist / "assets"), name="assets")

    def read(file: str, measured: bool) -> str:
        html = (dist / file).read_text(encoding="utf-8")
        if measured and analytics:
            html = html.replace("</head>", f'  <meta name="docchat-clarity" content="{CLARITY_ID}" />\n  </head>', 1)
        return html

    def add_page(path: str, html: str) -> None:
        app.add_api_route(path, lambda: HTMLResponse(html, headers=NO_CACHE),
                          methods=["GET", "HEAD"], include_in_schema=False)

    for path in PUBLIC_PAGES:
        add_page(path, read(f"pages/{path.strip('/') or 'home'}.html", True))
    add_page(APP_PAGE, read("app.html", True))
    unknown = read("app.html", False)

    for name in ("favicon.svg", "og.png", "sitemap.xml"):
        app.add_api_route(f"/{name}", lambda name=name: FileResponse(dist / name),
                          methods=["GET", "HEAD"], include_in_schema=False)

    @app.exception_handler(404)
    async def not_found(request: Request, exc: HTTPError):
        """A browser opening any other URL gets the app, which shows its own "not found" page
        (/3eye included, so it looks like any unknown address)."""
        wants_page = request.method == "GET" and "text/html" in request.headers.get("accept", "")
        if wants_page and not request.url.path.startswith("/api/"):
            return HTMLResponse(unknown, status_code=404, headers=NO_CACHE)
        return await http_exception_handler(request, exc)
