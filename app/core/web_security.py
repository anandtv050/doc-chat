"""Protections the browser enforces for us: response headers."""
from fastapi import Request

# Our own origin, plus Google Fonts. Answers and documents can therefore never make the page
# load or send anything elsewhere.
CSP = "; ".join((
    "default-src 'self'",
    "script-src 'self' 'wasm-unsafe-eval'",        # PDF.js image decoders are WebAssembly
    "style-src 'self' https://fonts.googleapis.com",
    "font-src 'self' data: https://fonts.gstatic.com",
    "img-src 'self' data: blob:",                  # pictures inside a PDF page
    "connect-src 'self' blob:",
    "worker-src 'self' blob:",
    "object-src 'none'",
    "base-uri 'self'",
    "form-action 'self'",
    "frame-ancestors 'none'",
))
# Swagger UI loads its scripts from a CDN.
NO_CSP = ("/docs", "/redoc")


async def security_headers(request: Request, call_next):
    response = await call_next(request)
    if not request.url.path.startswith(NO_CSP):
        response.headers["Content-Security-Policy"] = CSP
    return response
