"""Hides /api/3eye from everyone but admins, before routing and validation.

The route dependency alone would still answer 405 or 422 to outsiders, which reveals the panel.
"""
from fastapi import Request
from fastapi.responses import JSONResponse
from starlette.concurrency import run_in_threadpool

from app.core.security import SESSION_COOKIE, admin_user_id
from pipeline.storage.pg_store import get_conn


def _is_admin(token: str | None) -> bool:
    if not token:
        return False
    conn = get_conn()
    try:
        return admin_user_id(conn, token) is not None
    finally:
        conn.close()


async def admin_gate(request: Request, call_next):
    if request.url.path.startswith("/api/3eye"):
        header = request.headers.get("authorization", "")
        token = header[7:] if header.lower().startswith("bearer ") else request.cookies.get(SESSION_COOKIE)
        if not await run_in_threadpool(_is_admin, token):
            return JSONResponse({"detail": "Not Found"}, status_code=404)
    return await call_next(request)
