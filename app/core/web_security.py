"""Protections for browser requests: response headers and cross-site request forgery."""
from urllib.parse import urlsplit

from fastapi import Request
from fastapi.responses import JSONResponse

from app.core.config import COOKIE_SECURE, FRONTEND_URL, IS_PROD
from app.core.pages import indexable, measured
from app.core.security import SESSION_COOKIE

SAFE_METHODS = ("GET", "HEAD", "OPTIONS")

# Our own origin, plus Google Fonts. Answers and documents can therefore never make the page
# load or send anything elsewhere.
POLICY = {
    "default-src": "'self'",
    "script-src": "'self' 'wasm-unsafe-eval'",       # PDF.js image decoders are WebAssembly
    "style-src": "'self' https://fonts.googleapis.com",
    "font-src": "'self' data: https://fonts.gstatic.com",
    "img-src": "'self' data: blob:",                 # pictures inside a PDF page
    "connect-src": "'self' blob:",
    "worker-src": "'self' blob:",
    "object-src": "'none'",
    "base-uri": "'self'",
    "form-action": "'self'",
    "frame-ancestors": "'none'",
}
# Microsoft Clarity, in production and only on the pages that may be measured.
CLARITY_HOSTS = "https://*.clarity.ms https://c.bing.com"


def _csp(policy: dict) -> str:
    return "; ".join(f"{name} {value}" for name, value in policy.items())


CSP = _csp(POLICY)
CSP_MEASURED = _csp(POLICY | {name: f"{POLICY[name]} {CLARITY_HOSTS}"
                              for name in ("script-src", "img-src", "connect-src")})
# Swagger UI loads its scripts from a CDN.
NO_CSP = ("/docs", "/redoc")


def _origin(url: str) -> str:
    parts = urlsplit(url)
    return f"{parts.scheme}://{parts.netloc}".lower()


def is_forged(request: Request) -> bool:
    """A change must come from our own web app. Another site can make a browser send the login
    cookie, but cannot choose the Origin header.

    In production every change needs our Origin. In development only cookie requests do, so
    scripts and /docs can send a Bearer token instead."""
    if request.method in SAFE_METHODS:
        return False
    if not IS_PROD:
        if SESSION_COOKIE not in request.cookies:
            return False
        if request.headers.get("authorization", "").lower().startswith("bearer "):
            return False  # then the header is used, not the cookie, and no other site can set it
    return request.headers.get("origin", "").lower() != _origin(FRONTEND_URL)


async def security_headers(request: Request, call_next):
    if is_forged(request):
        response = JSONResponse({"detail": "This request did not come from the docchat web app."}, status_code=403)
    else:
        response = await call_next(request)
    path = request.url.path
    policy = CSP_MEASURED if IS_PROD and measured(path) else CSP
    response.headers["Content-Security-Policy"] = "frame-ancestors 'none'" if path.startswith(NO_CSP) else policy
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    if IS_PROD and not indexable(path):
        response.headers["X-Robots-Tag"] = "noindex"
    if COOKIE_SECURE:  # served over HTTPS: tell the browser never to use plain HTTP
        response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
    return response
